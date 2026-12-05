#!/bin/sh
# Usage: ./run.sh register_a.csv register_b.csv matches.csv
#
# Needs nothing but Python 3 (3.6 or newer) from the standard library.
# No third-party packages, no network, single core.
set -e

if [ "$#" -ne 3 ]; then
    echo "usage: $0 register_a.csv register_b.csv matches.csv" >&2
    exit 2
fi

PY=python3
command -v "$PY" >/dev/null 2>&1 || PY=python
exec "$PY" "$(dirname "$0")/src/reconcile.py" "$1" "$2" "$3"
