#!/bin/sh
# Pulls the catalog the iOS app reads into this site, so the "Where the stations
# come from" section always shows what the app is actually serving.
# Run after every `build_catalog.py` + scp to albums.qrl.ro, then commit.
set -eu
cd "$(dirname "$0")"
curl -fsS -A "radio-worldwideweb-site/1.0" \
     https://albums.qrl.ro/radio/catalog.json -o catalog.json.tmp
python3 -c "import json,sys; d=json.load(open('catalog.json.tmp')); \
print('version', d['version'], '-', len(d['stations']), 'stations,', \
len({s['countryCode'] for s in d['stations']}), 'countries')"
mv catalog.json.tmp catalog.json
