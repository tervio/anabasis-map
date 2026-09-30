#!/usr/bin/env python3
"""Fetch Natural Earth coastlines, rivers and lakes; clip, simplify, write data/geo.json.

This is the only script in the project that touches the network, and it runs at
authoring time, not at build time. Its output, data/geo.json, is committed so that
scripts/build.py stays offline, deterministic and standard-library only.

    python3 scripts/fetch_geo.py                       # fetch, process, write
    python3 scripts/fetch_geo.py --cache /tmp/ne       # keep the raw downloads around
    python3 scripts/fetch_geo.py --resolution 50m      # coarser source data
    python3 scripts/fetch_geo.py --tolerance 0.02      # coarser simplification

Needs shapely (see requirements.txt). Nothing else beyond the standard library.

Source: Natural Earth (public domain), fetched as GeoJSON from the
nvkelso/natural-earth-vector GitHub repository at a pinned release tag, so the result
does not depend on naturalearthdata.com being reachable and re-runs give the same
answer.

Pipeline, per layer:
  1. keep every feature whose geometry intersects the map box, minus the modern
     hydrography listed below;
  2. clip to the box (shapely intersection);
  3. simplify with Douglas-Peucker in the page's projected space (lon scaled by
     cos 38N, so the tolerance is in degrees of latitude), topology preserved so
     lake rings and islands never self-intersect;
  4. round to three decimals (about 100 m), drop consecutive duplicates and pieces
     too small to see at the page's scale.
"""

import argparse
import json
import math
import pathlib
import sys
import urllib.request

from shapely import affinity
from shapely.geometry import LineString, MultiLineString, MultiPolygon, Polygon, box, shape

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "geo.json"

NE_TAG = "v5.1.2"
NE_BASE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/{tag}/geojson/"
LAYERS = {
    "coasts": "ne_{res}_coastline",
    "rivers": "ne_{res}_rivers_lake_centerlines",
    "lakes": "ne_{res}_lakes",
}

# The theatre, a little wider than the places the march touches so that the coasts the
# text keeps naming (mainland Greece, Cyprus, the Nile delta, the head of the Persian
# Gulf) are there when the viewer zooms out. [lon_min, lat_min, lon_max, lat_max].
BBOX = [19.0, 29.0, 49.0, 46.0]

# Douglas-Peucker tolerance in degrees of latitude. One unit of the page's coordinate
# space is 0.01 degrees, so 0.015 is 1.5 page units: invisible at the default zoom,
# and still a smooth line at the zooms anyone uses to read the route.
TOLERANCE = 0.015

# Pieces whose bounding box is smaller than this (degrees) are dropped: rocks and
# islets that would render as a single dot, and slivers left behind by clipping.
MIN_EXTENT = 0.06

# Standard parallel of the page's projection (see src/map.template.html).
K = math.cos(math.radians(38))

# Natural Earth records the modern hydrography. These have no place on a map of 401 BC:
# reservoirs are twentieth-century, and these channels are modern canals.
DROP_LAKE_CLASSES = {"Reservoir"}
DROP_RIVER_NAMES = {"Suez Canal", "Ismailiya Canal", "Gharraf Canal", "Hindiyah Channel"}


# ---- fetching --------------------------------------------------------------------

def fetch(url, cache):
    if cache:
        cached = cache / url.rsplit("/", 1)[1]
        if cached.exists():
            return cached.read_bytes()
    print("fetching", url, file=sys.stderr)
    req = urllib.request.Request(url, headers={"User-Agent": "anabasis-map fetch_geo.py"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = resp.read()
    if cache:
        cache.mkdir(parents=True, exist_ok=True)
        cached.write_bytes(data)
    return data


# ---- geometry --------------------------------------------------------------------

def simplify(geom, tol):
    """Douglas-Peucker in the page's projected space: x = lon * cos 38N, y = lat."""
    g = affinity.scale(geom, xfact=K, yfact=1.0, origin=(0, 0))
    g = g.simplify(tol, preserve_topology=True)
    return affinity.scale(g, xfact=1.0 / K, yfact=1.0, origin=(0, 0))


def finish(coords, min_extent, closed):
    """Round to 3 decimals, drop repeats, and reject pieces too small to see."""
    out = []
    for x, y in coords:
        q = [round(x, 3) + 0.0, round(y, 3) + 0.0]
        if not out or q != out[-1]:
            out.append(q)
    if closed and len(out) > 1 and out[0] == out[-1]:
        out.pop()
    if len(out) < (3 if closed else 2):
        return None
    ext = max(max(p[0] for p in out) - min(p[0] for p in out),
              max(p[1] for p in out) - min(p[1] for p in out))
    if ext < min_extent:
        return None
    return out


def parts(geom, kinds):
    """Flatten any geometry into its parts of the given types."""
    if isinstance(geom, kinds):
        return [geom]
    if hasattr(geom, "geoms"):
        return [p for g in geom.geoms for p in parts(g, kinds)]
    return []


def process_lines(features, clip, tol, min_extent):
    out = []
    for f in features:
        geom = shape(f["geometry"]) if f["geometry"] and f["geometry"]["coordinates"] else None
        if geom is None or geom.is_empty or not geom.intersects(clip):
            continue
        for line in parts(simplify(geom.intersection(clip), tol), LineString):
            done = finish(line.coords, min_extent, closed=False)
            if done:
                out.append((f["properties"], done))
    return out


def process_rings(features, clip, tol, min_extent):
    out = []
    for f in features:
        geom = shape(f["geometry"])
        if geom.is_empty or not geom.intersects(clip):
            continue
        for poly in parts(simplify(geom.intersection(clip), tol), Polygon):
            done = finish(poly.exterior.coords, min_extent, closed=True)
            if done:
                out.append((f["properties"], done))
    return out


# ---- output ----------------------------------------------------------------------

def river_name(props):
    return props.get("name_en") or props.get("name") or ""


def dump(doc):
    """JSON with one polyline per line: valid, compact, and readable in a diff."""
    def row(obj):
        return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    parts_ = ['{\n"meta": ' + json.dumps(doc["meta"], ensure_ascii=False, indent=2) + ",\n"]
    for i, key in enumerate(("coasts", "rivers", "lakes")):
        parts_.append('"%s": [\n' % key)
        parts_.append(",\n".join(row(x) for x in doc[key]))
        parts_.append("\n]" + ("," if i < 2 else "") + "\n")
    parts_.append("}\n")
    return "".join(parts_)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--resolution", choices=("10m", "50m"), default="10m")
    ap.add_argument("--tolerance", type=float, default=TOLERANCE, help="Douglas-Peucker tolerance, degrees")
    ap.add_argument("--min-extent", type=float, default=MIN_EXTENT, help="drop pieces smaller than this, degrees")
    ap.add_argument("--bbox", type=float, nargs=4, default=BBOX, metavar=("LON0", "LAT0", "LON1", "LAT1"))
    ap.add_argument("--cache", type=pathlib.Path, help="directory to keep the raw downloads in")
    ap.add_argument("--out", type=pathlib.Path, default=OUT)
    args = ap.parse_args()

    bbox = args.bbox
    clip = box(*bbox)
    raw = {}
    for layer, name in LAYERS.items():
        fname = name.format(res=args.resolution) + ".geojson"
        raw[layer] = json.loads(fetch(NE_BASE.format(tag=NE_TAG) + fname, args.cache))["features"]

    coasts = process_lines(raw["coasts"], clip, args.tolerance, args.min_extent)

    river_feats = [f for f in raw["rivers"] if river_name(f["properties"]) not in DROP_RIVER_NAMES]
    rivers = process_lines(river_feats, clip, args.tolerance, args.min_extent)

    lake_feats = [f for f in raw["lakes"] if f["properties"].get("featurecla") not in DROP_LAKE_CLASSES]
    lakes = process_rings(lake_feats, clip, args.tolerance, args.min_extent)

    doc = {
        "meta": {
            "source": "Natural Earth, public domain (naturalearthdata.com)",
            "fetched_from": NE_BASE.format(tag=NE_TAG),
            "version": NE_TAG.lstrip("v"),
            "resolution": args.resolution,
            "layers": {k: v.format(res=args.resolution) for k, v in LAYERS.items()},
            "bbox": bbox,
            "simplify_tolerance_deg": args.tolerance,
            "min_extent_deg": args.min_extent,
            "coordinate_system": "WGS84 decimal degrees, [lon, lat], 3 decimals",
            "excluded": {
                "lake_classes": sorted(DROP_LAKE_CLASSES),
                "river_names": sorted(DROP_RIVER_NAMES),
            },
            "counts": {},
        },
        "coasts": [pts for _, pts in coasts],
        "rivers": [{"name": river_name(p), "pts": pts} for p, pts in rivers],
        "lakes": [{"name": p.get("name") or "", "pts": pts} for p, pts in lakes],
    }
    doc["meta"]["counts"] = {
        "coast_pieces": len(coasts),
        "coast_vertices": sum(len(pts) for _, pts in coasts),
        "river_pieces": len(rivers),
        "river_vertices": sum(len(pts) for _, pts in rivers),
        "lake_pieces": len(lakes),
        "lake_vertices": sum(len(pts) for _, pts in lakes),
    }
    text = dump(doc)
    json.loads(text)  # must round-trip
    args.out.write_text(text)
    c = doc["meta"]["counts"]
    print(f"wrote {args.out}  {len(text.encode()) // 1024} KB  "
          f"coasts {c['coast_vertices']} v / {c['coast_pieces']} pieces, "
          f"rivers {c['river_vertices']} v / {c['river_pieces']}, "
          f"lakes {c['lake_vertices']} v / {c['lake_pieces']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
