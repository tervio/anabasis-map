#!/usr/bin/env python3
"""Seed data/paleo_aegean.json: the gulfs of Miletus and Ephesus as they were in the
Classical period, from the open-water shapefiles of the Ancient World Mapping Center
(github.com/AWMC/geodata, after the Barrington Atlas; ODbL 1.0).

    python3 scripts/seed_paleo_aegean.py              # write data/paleo_aegean.json from data/raw
    python3 scripts/seed_paleo_aegean.py --check      # report, write nothing
    python3 scripts/seed_paleo_aegean.py --extract D  # first cut the raw extract from the shapefiles in D

Needs shapely. AWMC keeps the sea in two parts: a base that holds for every period
(open_water_base) and what each period adds to it (classical_open_water: the gulfs the
Maeander and the Cayster have since filled). Neither is a coast without the other. The
extract, data/raw/awmc_open_water_classical_miletus_ephesus.geojson, is their union cut to
the two boxes below and is never edited. From it this script takes the shoreline inside each
box, simplified at the fine basemap's tolerance, and the ancient sea itself, so that the
build can end the rivers where they reached it.

The output is a separate file because its licence is separate: ODbL asks that a database
derived from it stay under it. Nothing from it is copied into another data file, except that
the water mask and the relief are cut with it (LICENSE-DATA.md). Re-running overwrites the
file; lasting decisions go into the tables here.
"""

import argparse
import json
import math
import pathlib
import struct
import sys

from shapely.geometry import LineString, MultiPolygon, Polygon, box, mapping, shape
from shapely.ops import linemerge, unary_union

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "awmc_open_water_classical_miletus_ephesus.geojson"
OUT = ROOT / "data" / "paleo_aegean.json"

SOURCE = ("Ancient World Mapping Center, University of North Carolina at Chapel Hill, geodata: Physical "
          "Data/open_water_awmc_work, open_water_base and classical_open_water, after the Barrington Atlas of "
          "the Greek and Roman World (2000), with AWMC modifications to OpenStreetMap "
          "(github.com/AWMC/geodata), ODbL 1.0")
SOURCE_SHORT = "AWMC open water, Classical (ODbL 1.0)"
K = math.cos(math.radians(38))
TOLERANCE = 0.003        # degrees, the fine basemap's: the gulfs are too small for the coarse one
JOIN_TOLERANCE = 0.03
MIN_ISLAND_KM2 = 0.5

# Each region: the box in which the modern coast is replaced. Its edges cross the coast where
# the AWMC base and Natural Earth run within a kilometre of each other, so that they join.
REGIONS = [
    dict(id="miletus", title="The gulf of Miletus", box=[27.13, 37.43, 27.57, 37.78], confidence="medium",
         name="Gulf of Latmus, Classical",
         note="The Maeander has since filled the gulf: Miletus stood on its southern headland, and Lake Bafa is what "
              "is left of its south-eastern arm. The shore is the atlas's reading for the whole Classical period, "
              "not a survey of one year; cores and the ancient authors put the river's front between Myous and "
              "Priene then, advancing from the north (Brückner 2003, CIESM Workshop Monographs 24, pp. 53-54), so "
              "the head of the gulf is its least certain part."),
    dict(id="ephesus", title="The gulf of Ephesus", box=[27.20, 37.92, 27.40, 38.02], confidence="medium",
         name="Gulf of Ephesus, Classical",
         note="The Cayster has since filled the bay on which the harbour of Ephesus lay. The shore is the atlas's "
              "reading for the whole Classical period; the city's own site moved about the bay as the river advanced."),
]
NOT_DRAWN = [
    ("classical_open_water, the head of the Thermaic Gulf", "far from the march; the modern coast is kept"),
    ("classical_open_water, the mouth of the Achelous", "far from the march; the modern coast is kept"),
    ("archaic, hellenistic, roman and late open water", "other periods"),
]


def rings_of(path):
    """The rings of a polygon shapefile (.shp), standard library only."""
    b = pathlib.Path(path).read_bytes()
    if struct.unpack(">i", b[:4])[0] != 9994:
        raise SystemExit(f"{path}: not a shapefile")
    out, pos = [], 100
    while pos < len(b):
        size = struct.unpack(">i", b[pos + 4:pos + 8])[0] * 2
        if struct.unpack("<i", b[pos + 8:pos + 12])[0] in (5, 15, 25):
            np, n = struct.unpack("<2i", b[pos + 44:pos + 52])
            at = pos + 52 + 4 * np
            parts = list(struct.unpack(f"<{np}i", b[pos + 52:at])) + [n]
            xy = struct.unpack(f"<{2 * n}d", b[at:at + 16 * n])
            pts = list(zip(xy[::2], xy[1::2]))
            out.append([pts[i:j] for i, j in zip(parts, parts[1:])])
        pos += 8 + size
    return out


def sea_from(path, clip):
    """The even-odd union of a shapefile's polygons inside a box. A shapefile's outer rings
    run clockwise and its holes the other way."""
    x0, y0, x1, y1 = clip.bounds
    outer, holes = [], []
    for record in rings_of(path):
        for r in record:
            if len(r) < 4 or max(p[0] for p in r) < x0 or min(p[0] for p in r) > x1 or max(p[1] for p in r) < y0 or min(p[1] for p in r) > y1:
                continue
            signed = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:]))
            (outer if signed < 0 else holes).append(Polygon(r).buffer(0).intersection(clip))
    return unary_union(outer).difference(unary_union(holes)) if outer else Polygon()


def extract(folder):
    folder = pathlib.Path(folder)
    feats = []
    for r in REGIONS:
        clip = box(*r["box"])
        sea = unary_union([sea_from(folder / "open_water_base.shp", clip), sea_from(folder / "classical_open_water.shp", clip)])
        sea = sea.buffer(1e-4).buffer(-1e-4).intersection(clip)      # the seam between the two files
        feats.append({"type": "Feature", "properties": {"region": r["id"], "box": r["box"], "period": "Classical",
                                                        "source": SOURCE}, "geometry": mapping(sea)})
    RAW.write_text(json.dumps({"type": "FeatureCollection", "licence": "ODbL 1.0", "features": feats}) + "\n", encoding="utf-8")
    print(f"wrote {RAW.relative_to(ROOT)}  {RAW.stat().st_size // 1024} KB")


def polygons(g):
    return [g] if g.geom_type == "Polygon" else [p for x in getattr(g, "geoms", []) for p in polygons(x)]


def scaled(coords, k):
    return [(x * k, y) for x, y in coords]


def simplified(line):
    """Douglas-Peucker in the page's projected space, rounded to three decimals."""
    s = LineString(scaled(line.coords, K)).simplify(TOLERANCE, preserve_topology=True)
    out = []
    for x, y in scaled(s.coords, 1 / K):
        q = [round(x, 3) + 0.0, round(y, 3) + 0.0]
        if not out or out[-1] != q:
            out.append(q)
    return out


def lines_of(g):
    return [g] if g.geom_type in ("LineString", "LinearRing") else [l for x in getattr(g, "geoms", []) for l in lines_of(x)]


def region_doc(spec, sea, report):
    clip = box(*spec["box"])
    # the open sea in the box and the gulf joined to it; ponds the atlas draws beside them are left out
    parts = [p for p in polygons(sea) if p.intersects(clip.boundary) and p.intersection(clip.boundary).length > 1e-3]
    shore = unary_union([p.boundary for p in parts]).difference(clip.boundary.buffer(1e-7))
    merged = linemerge(shore) if shore.geom_type != "LineString" else shore
    lines = []
    for l in sorted(lines_of(merged), key=lambda l: -l.length):
        if l.is_ring and Polygon(l).area * 111.32 ** 2 * K < MIN_ISLAND_KM2:
            continue
        pts = simplified(l)
        if len(pts) < (4 if l.is_ring else 2):
            continue
        x0, y0, x1, y1 = spec["box"]
        if not l.is_ring:       # the ends stand exactly on the box's edge, where the build joins them
            for at in (0, -1):
                x, y = l.coords[at]
                d = {"x0": abs(x - x0), "x1": abs(x - x1), "y0": abs(y - y0), "y1": abs(y - y1)}
                side = min(d, key=d.get)
                if d[side] > 1e-5:
                    raise SystemExit(f"{spec['id']}: a shore ends inside the box at {x:.4f}, {y:.4f}")
                pts[at][0 if side[0] == "x" else 1] = {"x0": x0, "x1": x1, "y0": y0, "y1": y1}[side]
        lines.append({"name": spec["name"] + (", island" if l.is_ring else ""), "feature": "open_water_base with classical_open_water",
                      "source": SOURCE_SHORT, "confidence": spec["confidence"], "note": spec["note"], "pts": pts})
        report.append(f"{spec['id']:8} {len(l.coords):4} -> {len(pts):3} vertices{' (island)' if l.is_ring else ''}")
    water = [[[round(x, 4), round(y, 4)] for x, y in p.exterior.coords][:-1] for p in
             (Polygon(scaled(Polygon(scaled(q.exterior.coords, K)).simplify(TOLERANCE / 2).exterior.coords, 1 / K)) for q in parts)]
    return {"id": spec["id"], "title": spec["title"],
            "layers": {"coast": {"replace_box": spec["box"], "lines": lines, "water": water}}}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="report, write nothing")
    ap.add_argument("--extract", metavar="DIR", help="cut the raw extract from open_water_base.shp and classical_open_water.shp in DIR")
    args = ap.parse_args()
    if args.extract:
        extract(args.extract)
    seas = {f["properties"]["region"]: shape(f["geometry"]) for f in json.loads(RAW.read_text(encoding="utf-8"))["features"]}
    report = []
    regions = [region_doc(r, seas[r["id"]], report) for r in REGIONS]
    doc = {"meta": {
        "title": "The gulfs of Miletus and Ephesus in the Classical period, drawn in place of the modern basemap",
        "source": SOURCE, "source_file": str(RAW.relative_to(ROOT)),
        "licence": "ODbL 1.0, as the source: this file is a derivative database of it and stays under that licence, unlike the rest of data/",
        "seeded_by": "scripts/seed_paleo_aegean.py", "seeded": "2026-12-31",
        "coordinate_system": "WGS84 decimal degrees, [lon, lat], 3 decimals",
        "processing": f"the base and the Classical open water united and cut to each region's box; its shore simplified by Douglas-Peucker at {TOLERANCE} degrees in the page's projected space; islands under {MIN_ISLAND_KM2} km2 left out; `water` is the ancient sea inside the box, at which the build ends the rivers",
        "join_tolerance_deg": JOIN_TOLERANCE,
        "legend": "gulfs of Miletus and Ephesus after the Ancient World Mapping Center",
        "confidence": {"high": "the source draws it and independent evidence agrees", "medium": "the source draws it; an atlas-scale synthesis, not a survey",
                       "low": "the source's line is of another period or carried forward as a conjecture; indicative only"},
        "not_drawn": [{"feature": n, "why": w} for n, w in NOT_DRAWN]},
        "regions": regions}
    print("\n".join(report))
    if not args.check:
        OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {OUT.relative_to(ROOT)}  {OUT.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
