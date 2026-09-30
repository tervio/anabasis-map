#!/usr/bin/env python3
"""Build dist/anabasis_map.html by inlining data/places.json and data/geo.json into
src/map.template.html.

The page is deliberately a single self-contained file: no bundler, no runtime
fetch, no network at view time (the only external request is the Google Fonts
stylesheet). Run this after any edit to the template or either data file.
data/geo.json is produced by scripts/fetch_geo.py and committed; this script never
touches the network.

    python3 scripts/build.py          # build
    python3 scripts/build.py --check  # validate data only, write nothing
"""

import argparse
import collections
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "places.json"
GEO = ROOT / "data" / "geo.json"
TEMPLATE = ROOT / "src" / "map.template.html"
OUT = ROOT / "dist" / "anabasis_map.html"

VALID_KINDS = {"route", "route_nearby", "person_origin", "contingent_origin", "referenced"}
VALID_CONFIDENCE = {"high", "medium", "low", "region"}


def validate(doc):
    """Return a list of problems. Empty list means the data is sound."""
    problems = []
    places = doc["places"]

    ids = [p["id"] for p in places]
    for pid, n in collections.Counter(ids).items():
        if n > 1:
            problems.append(f"duplicate id: {pid} ({n}x)")

    seqs = sorted(p["route_sequence"] for p in places if p.get("route_sequence"))
    if seqs:
        for s, n in collections.Counter(seqs).items():
            if n > 1:
                problems.append(f"duplicate route_sequence: {s} ({n}x)")
        missing = [n for n in range(1, seqs[-1] + 1) if n not in seqs]
        if missing:
            problems.append(f"gaps in route_sequence: {missing}")

    for p in places:
        where = p.get("id", "<no id>")
        for field in ("id", "name", "feature_type", "lat", "lon", "coord_confidence", "mentions"):
            if field not in p:
                problems.append(f"{where}: missing field '{field}'")
        if not -90 <= p.get("lat", 999) <= 90:
            problems.append(f"{where}: lat out of range ({p.get('lat')})")
        if not -180 <= p.get("lon", 999) <= 180:
            problems.append(f"{where}: lon out of range ({p.get('lon')})")
        if p.get("coord_confidence") not in VALID_CONFIDENCE:
            problems.append(f"{where}: bad coord_confidence '{p.get('coord_confidence')}'")
        if not p.get("mentions"):
            problems.append(f"{where}: no mentions")
        for m in p.get("mentions", []):
            if m.get("kind") not in VALID_KINDS:
                problems.append(f"{where}: bad mention kind '{m.get('kind')}'")
            if not isinstance(m.get("book"), int) or not 1 <= m.get("book", 0) <= 7:
                problems.append(f"{where}: mention book should be 1-7, got {m.get('book')}")
            if not m.get("detail"):
                problems.append(f"{where}: mention with no detail")

    return problems


def validate_geo(geo):
    """Return a list of problems with data/geo.json. Structure and range only: the
    geometry itself comes from Natural Earth and is not second-guessed here."""
    problems = []
    meta = geo.get("meta", {})
    bbox = meta.get("bbox")
    if not (isinstance(bbox, list) and len(bbox) == 4):
        problems.append("meta.bbox missing or malformed")
        bbox = [-180, -90, 180, 90]
    x0, y0, x1, y1 = bbox
    layers = (("coasts", lambda c: c), ("rivers", lambda r: r["pts"]), ("lakes", lambda l: l["pts"]))
    for key, pts_of in layers:
        items = geo.get(key)
        if not isinstance(items, list) or not items:
            problems.append(f"{key}: missing or empty")
            continue
        for i, item in enumerate(items):
            try:
                pts = pts_of(item)
            except (KeyError, TypeError):
                problems.append(f"{key}[{i}]: malformed entry")
                continue
            if len(pts) < (3 if key == "lakes" else 2):
                problems.append(f"{key}[{i}]: too few vertices ({len(pts)})")
            for lon, lat in pts:
                if not (x0 - 1e-9 <= lon <= x1 + 1e-9 and y0 - 1e-9 <= lat <= y1 + 1e-9):
                    problems.append(f"{key}[{i}]: vertex outside bbox ({lon}, {lat})")
                    break
    return problems


def counts(doc):
    places = doc["places"]
    kinds = collections.Counter(m["kind"] for p in places for m in p["mentions"])
    return {
        "places_total": len(places),
        "on_route": sum(1 for p in places if p.get("route_sequence")),
        "mentions_total": sum(kinds.values()),
        "mentions_by_kind": dict(sorted(kinds.items())),
        "coord_confidence": dict(sorted(collections.Counter(
            p["coord_confidence"] for p in places).items())),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="validate only, write nothing")
    args = ap.parse_args()

    raw = DATA.read_text()
    doc = json.loads(raw)

    problems = validate(doc)
    if problems:
        print(f"{len(problems)} problem(s) in {DATA.name}:", file=sys.stderr)
        for p in problems:
            print("  -", p, file=sys.stderr)
        return 1

    geo = json.loads(GEO.read_text())
    problems = validate_geo(geo)
    if problems:
        print(f"{len(problems)} problem(s) in {GEO.name}:", file=sys.stderr)
        for p in problems:
            print("  -", p, file=sys.stderr)
        return 1

    # keep meta.counts honest on every build
    doc["meta"]["counts"] = counts(doc)
    raw = json.dumps(doc, ensure_ascii=False, indent=2)
    DATA.write_text(raw + "\n")
    # the basemap is inlined compactly: it is bulk, not something anyone reads in the page
    geo_raw = json.dumps(geo, ensure_ascii=False, separators=(",", ":"))

    if args.check:
        print("data ok:", json.dumps(doc["meta"]["counts"]))
        print("geo ok:", json.dumps(geo["meta"]["counts"]))
        return 0

    tpl = TEMPLATE.read_text()
    for slot in ("__DATA__", "__GEO__"):
        if tpl.count(slot) != 1:
            print(f"template must contain exactly one {slot} placeholder", file=sys.stderr)
            return 1
    for name, text in ((DATA.name, raw), (GEO.name, geo_raw)):
        if "</script" in text.lower():
            print(f"{name} contains a </script sequence and cannot be inlined safely", file=sys.stderr)
            return 1

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(tpl.replace("__DATA__", raw).replace("__GEO__", geo_raw))
    c = doc["meta"]["counts"]
    g = geo["meta"]["counts"]
    print(f"built {OUT.relative_to(ROOT)}  "
          f"{OUT.stat().st_size // 1024} KB  "
          f"{c['places_total']} places, {c['on_route']} on route; "
          f"basemap {g['coast_vertices'] + g['river_vertices'] + g['lake_vertices']} vertices")
    return 0


if __name__ == "__main__":
    sys.exit(main())
