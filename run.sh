#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
for python in python3.11 python3.12 python3.13 python3; do
    if command -v "$python" >/dev/null 2>&1 && "$python" -c 'import sys; assert (3,11)<=sys.version_info[:2]<=(3,13)' 2>/dev/null; then
        exec "$python" launch.py
    fi
done
echo "Install Python 3.11, 3.12 or 3.13 (with venv and pip), then rerun."
exit 1
