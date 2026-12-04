import datetime as dt
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

MODULE = Path(__file__).resolve().parents[1] / "backup.py"
spec = importlib.util.spec_from_file_location("backup_tool", MODULE)
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)


class Missing(Exception):
    status = 404
    code = "NoSuchKey"


class Bucket:
    def __init__(self):
        self.objects = {}

    def head_object(self, key):
        if key not in self.objects:
            raise Missing()
        data, version, crc = self.objects[key]
        return types.SimpleNamespace(content_length=len(data), headers={"x-oss-hash-crc64ecma": crc, "x-oss-version-id": version})

    def put_object_from_file(self, key, path):
        self.put_object(key, Path(path).read_bytes())

    def put_object(self, key, value):
        self.objects[key] = (value, "backup-v1", "123")


def config(directory):
    return {"region": "cn-beijing", "endpoint": "https://example.invalid", "source_bucket": "source-bucket", "backup_bucket": "backup-bucket", "source_prefixes": ["media/"], "gpg_recipient": "fingerprint", "gpg_home": directory, "ossutil_config": "config", "state_dir": directory, "webhook_file": "webhook"}


class TestBackup(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.cfg = config(self.tmp.name)
        self.src = Bucket()
        self.dst = Bucket()
        self.src.objects["media/lesson.mp4"] = (b"video", "source-v1", "456")
        self.oss = types.SimpleNamespace(ObjectIteratorV2=lambda bucket, prefix: [types.SimpleNamespace(key=k, size=len(v[0])) for k, v in bucket.objects.items() if k.startswith(prefix)])

    def copy(self, args, **kwargs):
        self.assertIn("source-v1", args)
        self.dst.objects["files/media/lesson.mp4"] = (b"video", "backup-v1", "456")
        return types.SimpleNamespace(returncode=0)

    def test_incremental_copy_and_manifest(self):
        with patch.object(tool.subprocess, "run", side_effect=self.copy) as call:
            first = tool.copy_files(self.cfg, self.src, self.dst, self.oss)
            second = tool.copy_files(self.cfg, self.src, self.dst, self.oss)
        self.assertEqual(call.call_count, 1)
        self.assertEqual(first, second)
        self.assertEqual(first[0]["source_version"], "source-v1")
        self.assertEqual(first[0]["crc64"], "456")

    def test_changed_same_key_is_rejected(self):
        self.dst.objects["files/media/lesson.mp4"] = (b"other", "backup-v1", "999")
        with self.assertRaisesRegex(RuntimeError, "overwritten"):
            tool.copy_files(self.cfg, self.src, self.dst, self.oss)

    def test_missing_crc_and_missing_version_rejected(self):
        self.src.objects["media/lesson.mp4"] = (b"video", "source-v1", None)
        with self.assertRaisesRegex(RuntimeError, "CRC64"):
            tool.copy_files(self.cfg, self.src, self.dst, self.oss)
        self.src.objects["media/lesson.mp4"] = (b"video", "null", "456")
        with self.assertRaisesRegex(RuntimeError, "version ID"):
            tool.copy_files(self.cfg, self.src, self.dst, self.oss)

    def test_source_changes_during_copy_is_rejected(self):
        def changed(args, **kwargs):
            self.copy(args, **kwargs)
            self.src.objects["media/lesson.mp4"] = (b"video2", "source-v2", "789")
            return types.SimpleNamespace(returncode=0)
        with patch.object(tool.subprocess, "run", side_effect=changed):
            with self.assertRaisesRegex(RuntimeError, "changed during backup"):
                tool.copy_files(self.cfg, self.src, self.dst, self.oss)

    def test_success_marker_only_after_full_run(self):
        sdk = types.ModuleType("oss2")
        sdk.ProviderAuthV4 = lambda provider: object()
        sdk.Bucket = lambda auth, endpoint, bucket, region: self.src if bucket == "source-bucket" else self.dst
        sdk.ObjectIteratorV2 = self.oss.ObjectIteratorV2
        credentials = types.ModuleType("oss2.credentials")
        credentials.EnvironmentVariableCredentialsProvider = lambda: object()
        def dump(config, output):
            output.write_bytes(b"encrypted-test-database")
        with patch.dict(sys.modules, {"oss2": sdk, "oss2.credentials": credentials}), patch.object(tool, "dump_encrypted", side_effect=dump), patch.object(tool.subprocess, "run", side_effect=self.copy):
            tool.backup(self.cfg)
        state = json.loads((Path(self.tmp.name) / "last-success.json").read_text())
        manifest = json.loads(self.dst.objects[state["manifest"]][0])
        self.assertEqual(manifest["files"][0]["source_version"], "source-v1")
        self.assertEqual(manifest["database"]["sha256"], tool.hashlib.sha256(b"encrypted-test-database").hexdigest())

    def test_failure_does_not_advance_marker(self):
        sdk = types.ModuleType("oss2")
        sdk.ProviderAuthV4 = lambda provider: object()
        sdk.Bucket = lambda auth, endpoint, bucket, region: self.src if bucket == "source-bucket" else self.dst
        sdk.ObjectIteratorV2 = self.oss.ObjectIteratorV2
        credentials = types.ModuleType("oss2.credentials")
        credentials.EnvironmentVariableCredentialsProvider = lambda: object()
        marker = Path(self.tmp.name) / "last-success.json"
        marker.write_text("old", encoding="utf-8")
        with patch.dict(sys.modules, {"oss2": sdk, "oss2.credentials": credentials}), patch.object(tool, "dump_encrypted", side_effect=lambda c, p: p.write_bytes(b"encrypted")), patch.object(tool, "copy_files", side_effect=RuntimeError("simulated failure")):
            with self.assertRaisesRegex(RuntimeError, "simulated failure"):
                tool.backup(self.cfg)
        self.assertEqual(marker.read_text(encoding="utf-8"), "old")

    def test_watchdog_reports_stale_and_new_install(self):
        start = Path(self.tmp.name) / "monitor-start"
        start.touch()
        with patch.object(tool, "alert") as notify:
            self.assertEqual(tool.watchdog(self.cfg), 0)
            old = (tool.now() - dt.timedelta(hours=25)).timestamp()
            os.utime(start, (old, old))
            self.assertEqual(tool.watchdog(self.cfg), 1)
            notify.assert_called_once()

    def test_run_failure_attempts_notification(self):
        path = Path(self.tmp.name) / "config.json"
        path.write_text(json.dumps(self.cfg), encoding="utf-8")
        fake_lock = types.SimpleNamespace(LOCK_EX=1, LOCK_NB=2, flock=lambda *args: None)
        with patch.object(sys, "argv", ["backup.py", "run", "--config", str(path)]), patch.object(tool, "fcntl", fake_lock), patch.object(tool, "backup", side_effect=RuntimeError("simulated failure")), patch.object(tool, "alert") as notify:
            self.assertEqual(tool.main(), 1)
            notify.assert_called_once()

    def test_head_without_error_body_means_object_missing(self):
        class HeadMissing(Exception):
            status = 404
            code = ""
        with patch.object(self.dst, "head_object", side_effect=HeadMissing()):
            self.assertIsNone(tool.object_meta(self.dst, "missing"))

    def test_config_rejects_same_bucket_and_overlapping_prefixes(self):
        path = Path(self.tmp.name) / "config.json"
        self.cfg["backup_bucket"] = "source-bucket"
        path.write_text(json.dumps(self.cfg), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "different"):
            tool.load_config(path)
        self.cfg["backup_bucket"] = "backup-bucket"
        self.cfg["source_prefixes"] = ["media/", "media/sub/"]
        path.write_text(json.dumps(self.cfg), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "overlap"):
            tool.load_config(path)


if __name__ == "__main__":
    unittest.main()
