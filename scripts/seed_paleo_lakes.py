#!/usr/bin/env python3
"""Seed data/paleo_lakes.json: large lakes of c. 400 BC that the Natural Earth basemap lacks,
because they have been drained or because its 1:10m file leaves them out.

    python3 scripts/seed_paleo_lakes.py              # write data/paleo_lakes.json from data/raw
    python3 scripts/seed_paleo_lakes.py --check      # report, write nothing
    python3 scripts/seed_paleo_lakes.py --extract F  # first cut the raw extract from AWMC's inland_water GeoJSON

Needs shapely, numpy, scipy and tifffile. The outlines are those of the Ancient World Mapping
Center's inland_water (after the Barrington Atlas, ODbL 1.0), except Copais, whose outline there
climbs the hills round the basin: it is taken from the committed elevation data at a level inside
the range recorded for the lake. Which lakes, and why the others are not drawn, is in the tables
here; the labels are in data/lakes.json. The file is separate because its licence is (ODbL).
Re-running overwrites it; run fetch_terrain.py (the mask) and infer_route.py afterwards.
"""

import argparse
import json
import math
import sys

from shapely.geometry import Polygon, box, shape
from shapely.ops import unary_union

import common

RAW = common.DATA_DIR / "raw" / "awmc_inland_water_lakes.geojson"
OUT = common.PALEO_LAKES
SOURCE = ("Ancient World Mapping Center, University of North Carolina at Chapel Hill, geodata: inland_water, after the "
          "Barrington Atlas of the Greek and Roman World (2000) (github.com/AWMC/geodata), ODbL 1.0; Copais from the "
          "ETOPO 2022 elevation data (NOAA, public domain)")
AWMC = "AWMC inland_water (ODbL 1.0)"
TOLERANCE = 0.003
K = math.cos(math.radians(38))
COPAIS_LEVEL, COPAIS_SEED = 95.0, (23.05, 38.46)
STILL = "The lake is there today; Natural Earth's 1:10m file leaves it out. The outline is the atlas's, and its level about 400 BC was not looked into."

# id, AWMC OBJECTID, a point in it, name, confidence, note
LAKES = [
    ("boebeis", 2607, (22.80, 39.52), "Boebeis", "medium", "Drained in 1962 and partly refilled since. Shallow, on a flat floor, so its shore moved with the seasons; the elevation data put 86% of the ground below 46 m inside the atlas's outline."),
    ("prasias", 2725, (23.67, 40.95), "Prasias", "low", "The lake of the lower Strymon, drained in the 1930s. That it is Herodotus' Prasias is the atlas's identification; others look further up the river."),
    ("kerkinitis", 2724, (23.18, 41.21), "Kerkinitis", "low", "Now a reservoir (Lake Kerkini, 1932) on the site of a natural lake or marsh, whose size in antiquity is not known."),
    ("gygaea", 1590, (28.01, 38.62), "Gygaea", "medium", "Lake Marmara beside Sardis, dry in recent years. Its level is reported to have changed much in historical times (Besonen, Roosevelt and Luke, conference abstract, 2013); the outline is the atlas's, not a shore of 400 BC."),
    ("aksehir", 660, (31.42, 38.53), "Lake Akşehir", "medium", "Shrunk almost to nothing in recent years. The elevation data give the atlas's outline within 5% at 956 m. Beside the march between Thymbrium and Tyriaeum; Xenophon does not mention it."),
    ("eber", 913, (31.19, 38.67), "Lake Eber", "medium", STILL),
    ("ascania", 650, (29.52, 40.45), "Ascania", "medium", STILL),
    ("burdur", 1041, (30.21, 37.76), "Lake Burdur", "medium", STILL),
    ("anaua", 1068, (29.84, 37.83), "Lake of Anaua", "medium", "Acıgöl, a shallow salt lake that spreads and shrinks with the seasons, between Colossae and Celaenae. " + STILL),
    ("dascylitis", 2748, (27.96, 40.18), "Dascylitis", "medium", STILL),
    ("apolloniatis", 2754, (28.59, 40.17), "Apolloniatis", "medium", STILL),
    ("jabbul", 2803, (37.64, 36.02), "Jabbul", "low", "A salt lake that spreads and shrinks with the rains, and with irrigation water in modern times. " + STILL),
    ("cildir", 1706, (43.25, 41.05), "Lake Çıldır", "medium", STILL),
    ("ercek", 1536, (43.59, 38.67), "Arsissa", "medium", STILL),
    ("trichonis", 2604, (21.56, 38.56), "Trichonis", "medium", STILL),
    ("bolbe", 2738, (23.48, 40.67), "Bolbe", "medium", STILL),
    ("dead-sea", 1446, (35.48, 31.41), "Dead Sea", "low", "Drawn in place of Natural Earth's two pieces, today's shrunken lake and the salt works south of it. The level rose and fell by tens of metres in antiquity, and the shallow southern basin may have been dry."),
]
REPLACES = {"dead-sea": ["Dead Sea"]}
NOT_DRAWN = [
    ("The lake of Antioch (Amik Gölü)", "near the march between Myriandus and the Chalus, and drained in modern times; but farms stood on its bed in the late third century BC, so it was very small or absent then, and it grew only under Rome (El Ouahabi et al., The Holocene 28, 2018, after Casana and Wilkinson)"),
    ("Moeris", "Herodotus (2.149) describes a lake far larger than today's Birket Qarun, which the atlas draws; its shore in his time is not settled, and it is far from the march"),
    ("Loudias", "the lake of Pella formed as the Thermaic Gulf silted up; the modern coast is kept there, and drawing the lake alone would mislead"),
    ("The lagoons of the Nile delta, the Danube and the Black Sea coast", "far from the march, and much changed"),
    ("Lakes under 90 km²", "except Gygaea and Bolbe, which Herodotus and Thucydides name"),
]


def polygons(g):
    return [g] if g.geom_type == "Polygon" else [p for x in getattr(g, "geoms", []) for p in polygons(x)]


def km2(p):
    return p.area * 111.32 ** 2 * math.cos(math.radians(p.centroid.y))


def extract(path):
    doc, want = json.load(open(path, encoding="utf-8")), {l[1]: l for l in LAKES}
    feats = []
    for f in doc["features"]:
        p = f["properties"]
        l = want.get(p.get("OBJECTID"))
        if l and p.get("TYPE") == "lake" and shape(f["geometry"]).buffer(0.02).intersects(box(*l[2], *l[2]).buffer(0.01)):
            feats.append({"type": "Feature", "properties": {k: p[k] for k in ("OBJECTID", "TYPE", "NAME", "TITLE", "PID", "AWMC_ID", "ORIGIN") if p.get(k)}, "geometry": f["geometry"]})
    if len(feats) != len(LAKES):
        raise SystemExit(f"{len(feats)} features for {len(LAKES)} lakes")
    RAW.write_text(json.dumps({"type": "FeatureCollection", "licence": "ODbL 1.0", "source": SOURCE, "features": feats}, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {RAW.relative_to(common.ROOT)}  {RAW.stat().st_size // 1024} KB")


def copais():
    """The basin's floor below COPAIS_LEVEL joined to COPAIS_SEED, on the DEM's grid, its
    staircase smoothed."""
    from scipy import ndimage
    import fetch_terrain
    dem, bbox, cell = fetch_terrain.read_dem()
    x0, y0, x1, y1 = 22.7, 38.3, 23.4, 38.6
    c0, r0 = round((x0 - bbox[0]) / cell), round((bbox[3] - y1) / cell)
    d = dem[r0:round((bbox[3] - y0) / cell), c0:round((x1 - bbox[0]) / cell)]
    lab, _ = ndimage.label(d <= COPAIS_LEVEL)
    k = lab[int((y1 - COPAIS_SEED[1]) / cell), int((COPAIS_SEED[0] - x0) / cell)]
    if not k:
        raise SystemExit("the seed of Copais is above its level")
    cells = [box(x0 + c * cell, y1 - (r + 1) * cell, x0 + (c + 1) * cell, y1 - r * cell) for r, c in zip(*(lab == k).nonzero())]
    g = unary_union(cells).buffer(cell).buffer(-2 * cell).buffer(cell)
    return max(polygons(g), key=lambda p: p.area)


def ring(p):
    q = Polygon([(x * K, y) for x, y in p.exterior.coords]).simplify(TOLERANCE)
    out = []
    for x, y in q.exterior.coords:
        v = [round(x / K, 3), round(y, 3)]
        if not out or out[-1] != v:
            out.append(v)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="report, write nothing")
    ap.add_argument("--extract", metavar="FILE", help="cut the raw extract from AWMC's inland_water GeoJSON")
    args = ap.parse_args()
    if args.extract:
        extract(args.extract)
    raw = {f["properties"]["OBJECTID"]: shape(f["geometry"]) for f in json.loads(RAW.read_text(encoding="utf-8"))["features"]}
    c = copais()
    lines = [{"id": "copais", "name": "Copais", "feature": f"ETOPO 2022 below {COPAIS_LEVEL:g} m", "source": "ETOPO 2022 (public domain)", "confidence": "medium",
              "note": "Drained at the end of the nineteenth century. A shallow lake on a flat floor, its level moving between 92 and 97 m with the year (the "
                      "Mamassis, Moustakas and Zarkadoulas, National Technical University of Athens, on the ancient works at Copais, after Constantinidis 1984). Drawn at 95 m on today's ground, "
                      "which gives about 200 km²; at 97 m it would be about 240. The Bronze Age drainage had failed long before 400 BC.", "pts": ring(c)}]
    print(f"copais: {km2(c):.0f} km2, {len(lines[0]['pts'])} vertices")
    for lid, oid, _, name, conf, note in LAKES:
        p = max(polygons(raw[oid]), key=lambda q: q.area)
        l = {"id": lid, "name": name, "feature": f"inland_water {oid}", "source": AWMC, "confidence": conf, "note": note, "pts": ring(p)}
        if lid in REPLACES:
            l["replaces"] = REPLACES[lid]
        lines.append(l)
        print(f"{lid}: {km2(p):.0f} km2, {len(p.exterior.coords)} -> {len(l['pts'])} vertices")
    doc = {"meta": {
        "title": "Large lakes of c. 400 BC that the modern basemap lacks", "source": SOURCE, "source_file": str(RAW.relative_to(common.ROOT)),
        "licence": "ODbL 1.0 (AWMC); this file is a derived database and carries the same licence",
        "seeded_by": "scripts/seed_paleo_lakes.py", "seeded": "2026-12-31", "coordinate_system": "WGS84 decimal degrees, [lon, lat], 3 decimals",
        "processing": f"the atlas's outlines simplified at {TOLERANCE} degrees, islands left out; Copais from the elevation data",
        "join_tolerance_deg": 0.03, "legend": "added lakes after the Ancient World Mapping Center",
        "not_drawn": [{"feature": f, "why": w} for f, w in NOT_DRAWN]},
        "regions": [{"id": "lakes", "title": "Lakes the basemap lacks", "layers": {"added_lakes": {"lines": lines}}}]}
    if not args.check:
        OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {OUT.relative_to(common.ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
