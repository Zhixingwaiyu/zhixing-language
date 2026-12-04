#!/usr/bin/env python3
"""Small, explicit backup utility for Linux cron; see README.md before use."""
import argparse
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import urllib.request
import uuid
from pathlib import Path

try:
    import fcntl
except ImportError:  # Allows offline unit tests on Windows; production is Linux.
    fcntl = None

UTC = dt.timezone.utc


def now():
    return dt.datetime.now(UTC)


def log(event, **details):
    print(json.dumps({"time": now().isoformat(), "event": event, **details}, ensure_ascii=False), flush=True)


def load_config(path):
    config = json.loads(Path(path).read_text(encoding="utf-8"))
    for key in ("region", "endpoint", "source_bucket", "backup_bucket", "gpg_recipient", "gpg_home", "ossutil_config", "state_dir", "webhook_file"):
        if not isinstance(config.get(key), str) or not config[key].strip() or config[key].startswith("replace-"):
            raise ValueError(f"Missing or placeholder configuration: {key}")
    if not config["endpoint"].startswith("https://"):
        raise ValueError("OSS endpoint must use HTTPS")
    if config["source_bucket"] == config["backup_bucket"]:
        raise ValueError("Source and backup buckets must be different")
    prefixes = config.get("source_prefixes")
    if not isinstance(prefixes, list) or not prefixes or any(not isinstance(p, str) or not p or not p.endswith("/") or p.startswith("/") or ".." in p for p in prefixes):
        raise ValueError("Configure at least one explicit source prefix ending in /")
    if any(a.startswith(b) for i, a in enumerate(prefixes) for j, b in enumerate(prefixes) if i != j):
        raise ValueError("Source prefixes must not overlap")
    return config


def alert(config, message):
    # Never include credentials, webhook URL, database contents, or command output.
    try:
        url = Path(config["webhook_file"]).read_text(encoding="utf-8").strip()
        if not url.startswith("https://"):
            raise ValueError("Webhook must use HTTPS")
        body = json.dumps({"text": message}).encode("utf-8")
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=10) as response:
            if not 200 <= response.status < 300:
                raise RuntimeError("Webhook returned an error")
        log("alert_sent")
    except Exception:
        log("alert_failed", message="Check webhook configuration and connectivity")
        return False
    return True


def digest(path):
    value = hashlib.sha256()
    with open(path, "rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def dump_encrypted(config, output):
    # Credentials for pg_dump come from a protected PGPASSFILE, never argv.
    for variable in ("PGHOST", "PGPORT", "PGUSER", "PGDATABASE", "PGPASSFILE"):
        if not os.environ.get(variable):
            raise ValueError(f"Missing PostgreSQL configuration: {variable}")
    if os.environ.get("PGPASSWORD") or not Path(os.environ["PGPASSFILE"]).is_file():
        raise ValueError("Use a protected PGPASSFILE, not PGPASSWORD")
    dump = subprocess.Popen(["pg_dump", "--format=custom", "--no-owner", "--no-privileges"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    try:
        encrypt = subprocess.run(["gpg", "--batch", "--yes", "--homedir", config["gpg_home"], "--trust-model", "always", "--recipient", config["gpg_recipient"], "--encrypt", "--output", str(output)], stdin=dump.stdout, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    except Exception:
        dump.kill()
        dump.wait()
        raise
    finally:
        dump.stdout.close()
    dump_code = dump.wait()
    if dump_code != 0 or encrypt.returncode != 0 or not output.exists() or output.stat().st_size == 0:
        raise RuntimeError("Database export or encryption failed")


def object_meta(bucket, key):
    try:
        info = bucket.head_object(key)
    except Exception as exc:
        # HEAD can return an empty error body for a missing key.
        if getattr(exc, "status", None) == 404 and getattr(exc, "code", "") in ("", "NoSuchKey", "NoSuchObject"):
            return None
        raise
    crc = info.headers.get("x-oss-hash-crc64ecma")
    if crc is None:
        raise RuntimeError("Object has no OSS CRC64; verify or re-upload before backup")
    return {"size": int(info.content_length), "crc64": str(crc), "version_id": info.headers.get("x-oss-version-id")}


def copy_files(config, source, dest, oss2):
    records = []
    for prefix in config["source_prefixes"]:
        for item in oss2.ObjectIteratorV2(source, prefix=prefix):
            key = item.key
            if key.endswith("/") and item.size == 0:
                continue
            target = "files/" + key
            before = object_meta(source, key)
            if before is None or not before["version_id"] or before["version_id"] == "null":
                raise RuntimeError("Source object is missing or lacks a version ID")
            existing = object_meta(dest, target)
            if existing is None:
                result = subprocess.run(["ossutil", "--config-file", config["ossutil_config"], "cp", f"oss://{config['source_bucket']}/{key}", f"oss://{config['backup_bucket']}/{target}", "--version-id", before["version_id"]], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
                if result.returncode:
                    raise RuntimeError("OSS file copy failed")
                existing = object_meta(dest, target)
            if existing is None or (before["size"], before["crc64"]) != (existing["size"], existing["crc64"]):
                raise RuntimeError("File mismatch or overwritten source key; use a new object name")
            if not existing["version_id"] or existing["version_id"] == "null":
                raise RuntimeError("Backup object lacks a version ID; enable backup bucket versioning")
            after = object_meta(source, key)
            if after != before:
                raise RuntimeError("Source changed during backup; retry after upload completes")
            records.append({"source_key": key, "source_version": before["version_id"], "backup_key": target, "backup_version": existing["version_id"], "size": before["size"], "crc64": before["crc64"]})
    return records


def backup(config):
    import oss2
    from oss2.credentials import EnvironmentVariableCredentialsProvider
    auth = oss2.ProviderAuthV4(EnvironmentVariableCredentialsProvider())
    source = oss2.Bucket(auth, config["endpoint"], config["source_bucket"], region=config["region"])
    dest = oss2.Bucket(auth, config["endpoint"], config["backup_bucket"], region=config["region"])
    run_id = now().strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:8]
    started = now().isoformat()
    with tempfile.TemporaryDirectory(prefix="zhixing-backup-", dir=config["state_dir"]) as tmp:
        encrypted = Path(tmp) / "database.dump.gpg"
        dump_encrypted(config, encrypted)
        db_key = f"database/{run_id}/database.dump.gpg"
        dest.put_object_from_file(db_key, str(encrypted))
        metadata = object_meta(dest, db_key)
        if metadata is None or metadata["size"] != encrypted.stat().st_size or not metadata["version_id"] or metadata["version_id"] == "null":
            raise RuntimeError("Database backup upload verification failed")
        files = copy_files(config, source, dest, oss2)
        manifest = {"run_id": run_id, "started_at": started, "completed_at": now().isoformat(), "database": {"key": db_key, "size": encrypted.stat().st_size, "sha256": digest(encrypted), "crc64": metadata["crc64"], "version_id": metadata["version_id"]}, "files": files}
        manifest_key = f"database/{run_id}/manifest.json"
        manifest_bytes = json.dumps(manifest, ensure_ascii=False).encode("utf-8")
        dest.put_object(manifest_key, manifest_bytes)
        manifest_meta = object_meta(dest, manifest_key)
        if manifest_meta is None or manifest_meta["size"] != len(manifest_bytes) or not manifest_meta["version_id"] or manifest_meta["version_id"] == "null":
            raise RuntimeError("Manifest upload verification failed")
        # Only completed runs create or advance this local marker.
        state = Path(config["state_dir"])
        marker = state / "last-success.json"
        temporary = state / ("last-success-" + run_id + ".tmp")
        temporary.write_text(json.dumps({"completed_at": manifest["completed_at"], "manifest": manifest_key}), encoding="utf-8")
        os.replace(temporary, marker)
        log("backup_succeeded", run_id=run_id, file_count=len(files), database_bytes=metadata["size"])


def watchdog(config):
    state = Path(config["state_dir"])
    marker = state / "last-success.json"
    if marker.exists():
        timestamp = dt.datetime.fromisoformat(json.loads(marker.read_text(encoding="utf-8"))["completed_at"])
    else:
        # The installer creates this marker once; watchdog never resets it.
        timestamp = dt.datetime.fromtimestamp((state / "monitor-start").stat().st_mtime, UTC)
    if now() - timestamp > dt.timedelta(hours=float(config.get("startup_grace_hours", 24))):
        log("backup_stale")
        alert(config, "知行外语备份超过24小时没有完整成功，请检查维护日志。")
        return 1
    log("backup_fresh")
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("run", "watchdog"))
    parser.add_argument("--config", required=True)
    args = parser.parse_args()
    config = None
    try:
        config = load_config(args.config)
        state = Path(config["state_dir"])
        state.mkdir(mode=0o700, parents=True, exist_ok=True)
        if args.command == "watchdog":
            return watchdog(config)
        if fcntl is None:
            raise RuntimeError("Backup must run on Linux")
        with (state / "backup.lock").open("a") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise RuntimeError("Another backup is already running")
            backup(config)
        return 0
    except Exception as exc:
        # Avoid outputting external-service errors, which may contain sensitive values.
        log("backup_failed", error_type=type(exc).__name__, reason=str(exc) if isinstance(exc, (ValueError, RuntimeError)) else "Check service connectivity and permissions")
        if config:
            alert(config, "知行外语备份失败，请检查维护日志。")
        return 1


if __name__ == "__main__":
    sys.exit(main())
