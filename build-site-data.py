#!/usr/bin/env python3
"""Turn the live catalog into the two small files this site actually serves.

The catalog is ~10 MB now; a landing page has no business downloading that. It
stays where the app reads it (albums.qrl.ro), linked, and the site gets:

  catalog-summary.json  — totals, the permissions, per-country counts
  directory.json        — every station grouped by country, without stream URLs
                          (the page is a listing, not a distribution point)
"""
import json, sys, collections, urllib.request

SRC = "https://albums.qrl.ro/radio/catalog.json"

req = urllib.request.Request(SRC, headers={"User-Agent": "radio-worldwideweb-site/1.0"})
cat = json.load(urllib.request.urlopen(req, timeout=180))

rights = {r["id"]: r for r in cat["rights"]}
by = collections.defaultdict(list)
for s in cat["stations"]:
    by[s["countryCode"]].append(s)

countries = []
for cc, rows in by.items():
    rows.sort(key=lambda s: s["name"].lower())
    bases = sorted({s["rightsBasis"] for s in rows})
    countries.append({
        "cc": cc,
        "flag": rows[0]["flag"],
        "name": rows[0]["country"],
        "n": len(rows),
        "bases": bases,
        "s": [[s["name"], s["genre"], s["rightsBasis"], s["format"]] for s in rows],
    })
countries.sort(key=lambda c: (-c["n"], c["name"]))

summary = {
    "version": cat["version"],
    "updated": cat["updated"],
    "source": SRC,
    "register": "https://albums.qrl.ro/radio/rights.html",
    "stations": len(cat["stations"]),
    "countries": len(countries),
    "rights": [
        {"id": r["id"], "broadcaster": r["broadcaster"], "policyTitle": r["policyTitle"],
         "policyURL": r["policyURL"], "allowsAds": r["allowsAds"],
         "summary": r["summary"],
         "count": sum(1 for s in cat["stations"] if s["rightsBasis"] == r["id"])}
        for r in cat["rights"]
    ],
    "countryList": [{k: c[k] for k in ("cc", "flag", "name", "n", "bases")} for c in countries],
}

directory = {
    "version": cat["version"], "updated": cat["updated"], "source": SRC,
    "stations": len(cat["stations"]), "countries": len(countries),
    "fields": ["name", "genre", "rightsBasis", "format"],
    "rights": {r["id"]: r["broadcaster"] for r in cat["rights"]},
    "countryList": countries,
}

for name, doc in (("catalog-summary.json", summary), ("directory.json", directory)):
    with open(name, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, separators=(",", ":"))
    print(f"{name}: {len(json.dumps(doc, ensure_ascii=False))/1024:.0f} KB")

print(f"catalog {cat['version']}: {len(cat['stations'])} stations, {len(countries)} countries")
