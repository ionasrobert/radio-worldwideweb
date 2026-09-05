#!/bin/sh
# Rebuilds this site's data from the live catalog the app reads.
# Run after every build_catalog.py + scp to albums.qrl.ro, then commit.
set -eu
cd "$(dirname "$0")"
python3 build-site-data.py
