#!/bin/sh
# Run under the dedicated backup account. The environment file is private.
set -eu
umask 077
set -a
. /etc/zhixing-backup/environment
set +a
exec /opt/zhixing-backup/venv/bin/python /opt/zhixing-backup/backup.py "$1" --config /etc/zhixing-backup/config.json
