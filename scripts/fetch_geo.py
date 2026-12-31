#!/usr/bin/env python3
"""Fetch Natural Earth coastlines, rivers and lakes; clip, simplify, write data/geo.json.

This is the only script in the project that touches the network, and it runs at
authoring time, not at build time. Its output, data/geo.json, is committed so that
scripts/build.py stays offline, deterministic and standard-library only.

    python3 scripts/fetch_geo.py                       # fetch, process, write
    python3 scripts/fetch_geo.py --cache /tmp/ne       # keep the raw downloads around
    python3 scripts/fetch_geo.py --resolution 50m      # coarser source data
    python3 scripts/fetch_geo.py --tolerance 0.02      # coarser simplification

Needs shapely (see requirements.txt). Nothing else beyond the standard library. Reads
data/places.json (for the river places) and data/raw/hydrorivers_v10_box.geojson.gz, which
scripts/fetch_rivers.py makes; without it the river lines already in data/geo.json are kept.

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

Wave 7 adds a second level of detail and the rivers Xenophon names:

  - `fine`: the same coast and lake layers at FINE_TOLERANCE (0.003 degrees), and
    rivers from HydroRIVERS (data/raw/hydrorivers_v10_box.geojson.gz, reaches of
    ORD_FLOW <= FINE_RIVER_ORDER, geometry only, consecutive reaches merged into
    lines at the junctions) at the same tolerance. The interactive map shows the
    coarse layers below a zoom threshold and the fine ones above it; the SVG draws the
    fine coasts and lakes with the coarse rivers.
  - `named_rivers`: one line per river place in data/places.json, the HydroRIVERS main
    stem through the reach NAMED_RIVERS picks for it, so that every river place stands
    on a drawn line at every zoom. A stem runs upstream from the anchor reach along the
    contributor of greatest discharge and downstream until the reach joins a river
    larger than itself, or to the sea where the table says `to_mouth` (the Iris, whose
    name the ancients kept below the larger Lycus, and the Maeander). Where the table
    names a `head` the stem comes down from that reach (the Maeander's, on the side of
    Celaenae). Where the identification is the conventional one among several
    (Teleboas, Harpasus, the Armenian Phasis: docs/DECISIONS.md) the line says so, and
    the point is never moved: the distance from the place to its line is recorded and
    scripts/common.py warns above 5 km. Rivers the table marks `none` get no line and
    the reason is kept in meta.named_rivers_not_drawn.
"""

import argparse
import gzip
import json
import math
import pathlib
import sys
import urllib.request

from shapely import affinity
from shapely.geometry import LineString, MultiLineString, MultiPolygon, Polygon, box, shape
from shapely.ops import linemerge

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "geo.json"
PLACES = ROOT / "data" / "places.json"
HYDRORIVERS = ROOT / "data" / "raw" / "hydrorivers_v10_box.geojson.gz"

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

# The fine level (Wave 7): five times the detail, for the zooms at which a viewer reads
# a single leg of the march. 0.003 degrees is about 300 m, 0.3 page units: a smooth line
# from the zoom at which the interactive map switches to it (k > 3.5) up to its maximum.
FINE_TOLERANCE = 0.003
FINE_MIN_EXTENT = 0.012
# HydroRIVERS reaches drawn at the fine level: ORD_FLOW 5 is a mean discharge of at
# least 10 m3/s (the file holds order 6, 1 m3/s, as well, for the route inference).
FINE_RIVER_ORDER = 5

# The rivers Xenophon names, each mapped to the HydroRIVERS reach (HYRIV_ID) its main
# stem is traced through, so that the river place stands on a drawn line at every zoom
# (Natural Earth has no line for most of them). The anchor is the reach of the intended
# river nearest the place, checked by hand against the discharge and the modern course;
# the distance from the place to the stem is recorded in geo.json and warned about by
# scripts/common.py above 5 km, and the point is never moved. `identification` is
# `secure` where the river is not in doubt, `conventional` where the dataset's reading
# is the usual one among several (docs/DECISIONS.md), and `none` where no line is drawn,
# with the reason. Reach ids are HydroRIVERS v1.0 (data/raw/README.md).
NAMED_RIVERS = {
    "maeander_river": {"reach": 20655939, "head": 20647181, "to_mouth": True, "identification": "secure", "note": "the Büyük Menderes, from the branch that comes down from Işıklı, the side of Celaenae where Xenophon has it rise (1.2.7), to the sea; the other branch, the Banaz, carries a little more water"},
    "marsyas_river": {"reach": None, "identification": "none", "note": "the spring-fed stream at Dinar is below 1 m3/s and is not in HydroRIVERS at this cut; the nearest reach is 32 km away and is a different stream"},
    "cydnus_river": {"reach": 20678190, "identification": "secure", "note": "the Berdan (Tarsus) Çayı"},
    "psarus_river": {"reach": 20677533, "identification": "secure", "note": "the Seyhan (Sarus); the stem is the Zamanti branch, the greater discharge above the Göksu junction"},
    "pyramus_river": {"reach": 20678782, "identification": "secure", "note": "the Ceyhan"},
    "carsus_river": {"reach": None, "identification": "none", "note": "the Merkez Su between the walls of the Gates is below 1 m3/s; the nearest reach, 16 km away, is a different stream"},
    "chalus_river": {"reach": 20690406, "identification": "secure", "note": "the Quwayq (Queiq) at Aleppo"},
    "dardas_river": {"reach": None, "identification": "none", "note": "the Dardas (Daradax) is a short stream or spring by Belesys' park whose identification is uncertain; nothing but the Euphrates itself is within 15 km in HydroRIVERS"},
    "euphrates": {"reach": 20695274, "identification": "secure", "note": "the Euphrates at Thapsacus; the stem runs upstream along the greater discharge and downstream to the Gulf, where the reconstruction of c. 400 BC replaces it (data/paleo.json)"},
    "araxes_river_syria": {"reach": 20706059, "identification": "secure", "note": "the Khabur, Xenophon's Araxes of Book I"},
    "mascas_river": {"reach": None, "identification": "none", "note": "the Mascas 'flows round' Corsote (1.5.4) and is read as a channel or loop of the Euphrates; HydroRIVERS has no separate line, and the Euphrates stem passes 1 km from the point"},
    "tigris": {"reach": 20735156, "identification": "secure", "note": "the Tigris at the crossing near Sittace; the stem runs to the Gulf, where the reconstruction of c. 400 BC replaces it"},
    "physcus_river": {"reach": None, "identification": "none", "note": "read as the Adhaim by some and the Diyala by others (the dataset says 'probably the Adhaim or Diyala'); the point lies 24 km from either, so neither is drawn as the Physcus"},
    "zapatas_river": {"reach": 20693357, "identification": "secure", "note": "the Great Zab, from its last reach above the Tigris, where the crossing has been placed since the owner's answer to b1 of docs/CORRECTIONS.md (until then the point and this stem stood on the Lesser Zab)"},
    "centrites_river": {"reach": 20657989, "identification": "secure", "note": "the Botan (Bohtan) Su, the usual identification; the crossing has stood at its mouth since the owner's answer to b3 of docs/CORRECTIONS.md (until then 40 km south of the river, in the Carduchian mountains)"},
    "teleboas_river": {"reach": 20639898, "identification": "conventional", "note": "the Karasu of Muş, the conventional reading; other editors read the Murat itself or a stream further east"},
    "euphrates_sources": {"reach": 20632132, "identification": "conventional", "note": "the headwater stem of the Murat nearest the point; which branch Xenophon's 'sources' are is not settled"},
    "phasis_river_armenia": {"reach": 20615314, "identification": "conventional", "note": "the upper Aras in the Pasinler plain, the usual identification of Book IV's Phasis"},
    "harpasus_river": {"reach": 20604424, "identification": "conventional", "note": "the Çoruh, the conventional reading; others read the Kelkit or a stream nearer Bayburt"},
    "phasis_colchis": {"reach": 20565620, "identification": "secure", "note": "the Rioni at Poti; the place is the city and river together"},
    # the rivers added on the owner's answers to docs/MISSING_PLACES.md (2026-10-21)
    "carcasus_river": {"reach": 20631068, "identification": "conventional", "note": "the İlyas Çayı, Barrington's Karkasos, a tributary of the Bakırçay (the Caicus); whether it is the stream the raiders crossed depends on where the tower stood"},
    "selinus_scillus": {"reach": None, "identification": "none", "note": "the stream past Krestena is below 1 m3/s and is not in HydroRIVERS at this cut; the nearest reach, 3 km away, is the Alpheus itself"},
    "thermodon_river": {"reach": 20587798, "identification": "secure", "note": "the Terme Çayı to its mouth, which the fleet passed"},
    "iris_river": {"reach": 20607078, "identification": "secure", "to_mouth": True, "note": "the Yeşilırmak from Tokat (Comana) by Amasya to the sea; traced down to the mouth past the Kelkit, the ancient Lycus, which carries about as much water and would otherwise be taken for the main stem"},
    "halys_river": {"reach": 20576932, "identification": "secure", "note": "the Kızılırmak, traced up from its mouth by Kırıkkale and Kayseri to Sivas"},
    "parthenius_river": {"reach": 20577133, "identification": "secure", "note": "the Bartın Çayı to its mouth"},
    "lycus_river": {"reach": 20585622, "identification": "conventional", "note": "the Gülüç Çayı east of Karadeniz Ereğli, Barrington's Lykos at Heraclea"},
}

# Standard parallel of the page's projection (see src/map.template.html).
K = math.cos(math.radians(38))

# Natural Earth records the modern hydrography. These have no place on a map of 401 BC:
# reservoirs are twentieth-century, and these channels are modern canals.
DROP_LAKE_CLASSES = {"Reservoir"}
# Lake Razazah (Bahr al-Milh, west of Karbala) is a basin filled in the twentieth century with the
# Euphrates' surplus from Lake Habbaniyah, which Natural Earth does not class as a reservoir.
DROP_LAKE_NAMES = {"Lake Razazah"}
DROP_RIVER_NAMES = {"Suez Canal", "Ismailiya Canal", "Gharraf Canal", "Hindiyah Channel"}
# Natural Earth rivers kept at the fine level too, where HydroRIVERS has no line: the Hilla branch,
# on which Babylon stood, carries too little of the river today to pass the discharge cut.
FINE_KEEP_RIVERS = {"Shatt al Hillah"}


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


# ---- HydroRIVERS: the fine river level and the named stems (Wave 7) --------------

def load_hydrorivers():
    with gzip.open(HYDRORIVERS, "rt", encoding="utf-8") as f:
        feats = json.load(f)["features"]
    by_id = {f["properties"]["HYRIV_ID"]: f for f in feats}
    ups = {}
    for f in feats:
        ups.setdefault(f["properties"]["NEXT_DOWN"], []).append(f["properties"]["HYRIV_ID"])
    return feats, by_id, ups


def reach_lines(f):
    g = f["geometry"]
    return [g["coordinates"]] if g["type"] == "LineString" else list(g["coordinates"])


def stem(anchor, by_id, ups, to_mouth=False, head=None):
    """The main stem through a reach: upstream along the contributor of greatest
    discharge to the source, downstream while the reach stays the largest contributor
    of the next one (it stops where the river joins a larger river), or to the sea with
    to_mouth, for a river whose name the ancients kept below a larger tributary. With a
    head, the stem comes down from that reach instead of up the greatest discharge."""
    dis = lambda i: by_id[i]["properties"]["DIS_AV_CMS"]
    down, cur = [anchor], anchor
    while True:
        nd = by_id[cur]["properties"]["NEXT_DOWN"]
        if nd == 0 or nd not in by_id:
            break
        if not to_mouth and any(dis(u) > dis(cur) for u in ups.get(nd, []) if u != cur and u in by_id):
            break
        down.append(nd)
        cur = nd
    if head is not None:
        above, cur = [], head
        while cur != anchor:
            above.append(cur)
            cur = by_id[cur]["properties"]["NEXT_DOWN"]
            if cur not in by_id:
                raise SystemExit(f"NAMED_RIVERS: the head {head} does not flow to the anchor {anchor}")
        return above + down
    up, cur = [], anchor
    while True:
        us = [u for u in ups.get(cur, []) if u in by_id]
        if not us:
            break
        cur = max(us, key=dis)
        up.append(cur)
    return list(reversed(up)) + down


def nearest_km(lon, lat, pts):
    """Distance in km from a point to a polyline, in the page's projected space."""
    best = None
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        ax, bx, x = ax * K, bx * K, lon * K
        dx, dy = bx - ax, by - ay
        t = 0.0 if dx == 0 and dy == 0 else max(0.0, min(1.0, ((x - ax) * dx + (lat - ay) * dy) / (dx * dx + dy * dy)))
        d = math.hypot(x - (ax + t * dx), lat - (ay + t * dy))
        best = d if best is None or d < best else best
    return (best if best is not None else 0.0) * 111.0


def named_rivers(places, by_id, ups, clip, tol, min_extent):
    """One merged, simplified line per river place with an anchor reach, with the
    distance from the place to it; and the list of reach ids the lines use, so the
    fine layer can leave them out. Returns (drawn, not_drawn, used_reaches)."""
    by_pid = {p["id"]: p for p in places}
    drawn, not_drawn, used = [], [], set()
    for pid, spec in NAMED_RIVERS.items():
        p = by_pid.get(pid)
        if p is None:
            raise SystemExit(f"NAMED_RIVERS: {pid} is not a place")
        if "river" not in p["feature_type"]:
            raise SystemExit(f"NAMED_RIVERS: {pid} is not a river place ({p['feature_type']})")
        if spec["reach"] is None:
            not_drawn.append({"id": pid, "name": p["name"], "why": spec["note"]})
            continue
        if spec["reach"] not in by_id:
            raise SystemExit(f"NAMED_RIVERS: reach {spec['reach']} for {pid} is not in the file")
        chain = stem(spec["reach"], by_id, ups, spec.get("to_mouth", False), spec.get("head"))
        used.update(chain)
        geom = linemerge(MultiLineString([LineString(l) for i in chain for l in reach_lines(by_id[i]) if len(l) > 1]))
        pieces = []
        for line in parts(simplify(geom.intersection(clip), tol), LineString):
            done = finish(line.coords, min_extent, closed=False)
            if done:
                pieces.append(done)
        if not pieces:
            raise SystemExit(f"NAMED_RIVERS: nothing left of {pid} after clipping")
        dist = min(nearest_km(p["lon"], p["lat"], pts) for pts in pieces)
        anchor_pts = [c for l in reach_lines(by_id[spec["reach"]]) for c in l]
        anchor_dist = nearest_km(p["lon"], p["lat"], anchor_pts)
        pr = by_id[spec["reach"]]["properties"]
        for pts in pieces:
            drawn.append({"id": pid, "name": p["name"], "reach": spec["reach"], "main_riv": pr["MAIN_RIV"],
                          "identification": spec["identification"], "distance_km": round(dist, 1),
                          "anchor_distance_km": round(anchor_dist, 1), "reaches": len(chain),
                          "mouth_discharge_m3s": round(by_id[chain[-1]]["properties"]["DIS_AV_CMS"], 1),
                          "note": spec["note"], "pts": pts})
    return drawn, not_drawn, used


def fine_rivers(feats, used, clip, tol, min_extent, order):
    """HydroRIVERS reaches of the given flow order or better, the named stems left out,
    merged into lines at the junctions, clipped, simplified. Geometry only."""
    lines = [LineString(l) for f in feats
             if f["properties"]["ORD_FLOW"] <= order and f["properties"]["HYRIV_ID"] not in used
             for l in reach_lines(f) if len(l) > 1]
    merged = linemerge(MultiLineString(lines))
    out = []
    for line in parts(simplify(merged.intersection(clip), tol), LineString):
        done = finish(line.coords, min_extent, closed=False)
        if done:
            out.append(done)
    return out, len(lines)


# ---- output ----------------------------------------------------------------------

def river_name(props):
    return props.get("name_en") or props.get("name") or ""


def dump(doc):
    """JSON with one polyline per line: valid, compact, and readable in a diff."""
    def row(obj):
        return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    parts_ = ['{\n"meta": ' + json.dumps(doc["meta"], ensure_ascii=False, indent=2) + ",\n"]
    for key in ("coasts", "rivers", "lakes"):
        parts_.append('"%s": [\n' % key)
        parts_.append(",\n".join(row(x) for x in doc[key]))
        parts_.append("\n],\n")
    parts_.append('"named_rivers": [\n' + ",\n".join(row(x) for x in doc["named_rivers"]) + "\n],\n")
    parts_.append('"fine": {\n"meta": ' + json.dumps(doc["fine"]["meta"], ensure_ascii=False, indent=2) + ",\n")
    for i, key in enumerate(("coasts", "rivers", "lakes")):
        parts_.append('"%s": [\n' % key)
        parts_.append(",\n".join(row(x) for x in doc["fine"][key]))
        parts_.append("\n]" + ("," if i < 2 else "") + "\n")
    parts_.append("}\n}\n")
    return "".join(parts_)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--resolution", choices=("10m", "50m"), default="10m")
    ap.add_argument("--tolerance", type=float, default=TOLERANCE, help="Douglas-Peucker tolerance, degrees")
    ap.add_argument("--min-extent", type=float, default=MIN_EXTENT, help="drop pieces smaller than this, degrees")
    ap.add_argument("--fine-tolerance", type=float, default=FINE_TOLERANCE, help="the fine level's tolerance, degrees")
    ap.add_argument("--fine-min-extent", type=float, default=FINE_MIN_EXTENT, help="the fine level's smallest piece, degrees")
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

    lake_feats = [f for f in raw["lakes"] if f["properties"].get("featurecla") not in DROP_LAKE_CLASSES and f["properties"].get("name") not in DROP_LAKE_NAMES]
    lakes = process_rings(lake_feats, clip, args.tolerance, args.min_extent)

    # Wave 7: the fine level and the named rivers
    fine_coasts = process_lines(raw["coasts"], clip, args.fine_tolerance, args.fine_min_extent)
    fine_lakes = process_rings(lake_feats, clip, args.fine_tolerance, args.fine_min_extent)
    places = json.loads(PLACES.read_text(encoding="utf-8"))["places"]
    if HYDRORIVERS.exists():
        feats, by_id, ups = load_hydrorivers()
        named, not_drawn, used = named_rivers(places, by_id, ups, clip, args.fine_tolerance, args.fine_min_extent)
        fine_riv, n_reaches = fine_rivers(feats, used, clip, args.fine_tolerance, args.fine_min_extent, FINE_RIVER_ORDER)
    else:       # the extract is not in the repository: keep what was drawn from it
        print(f"{HYDRORIVERS.name} is missing (scripts/fetch_rivers.py makes it): the HydroRIVERS lines of {OUT.name} are kept "
              "as they are, and changes to NAMED_RIVERS have no effect", file=sys.stderr)
        old = json.loads(OUT.read_text(encoding="utf-8"))
        named, not_drawn = old["named_rivers"], old["meta"]["named_rivers"]["not_drawn"]
        fine_riv, n_reaches = [r["pts"] for r in old["fine"]["rivers"] if not r["name"]], old["fine"]["meta"]["rivers_reaches"]
    fine_kept = process_lines([f for f in river_feats if river_name(f["properties"]) in FINE_KEEP_RIVERS], clip, args.fine_tolerance, args.fine_min_extent)
    for n in named:
        flag = "  (more than 5 km: recorded, not corrected)" if n["distance_km"] > 5 else ""
        print(f"named river {n['id']}: {n['reaches']} reaches, {len(n['pts'])} vertices, {n['distance_km']} km from the place{flag}", file=sys.stderr)
    for n in not_drawn:
        print(f"named river {n['id']}: no line ({n['why']})", file=sys.stderr)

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
                "lake_names": sorted(DROP_LAKE_NAMES),
                "river_names": sorted(DROP_RIVER_NAMES),
            },
            "counts": {},
        },
        "coasts": [pts for _, pts in coasts],
        "rivers": [{"name": river_name(p), "pts": pts} for p, pts in rivers],
        "lakes": [{"name": p.get("name") or "", "pts": pts} for p, pts in lakes],
        "named_rivers": named,
        "fine": {
            "meta": {
                "what": "the same coasts and lakes at a finer tolerance, and rivers from HydroRIVERS; the interactive map shows these above its zoom threshold",
                "simplify_tolerance_deg": args.fine_tolerance,
                "min_extent_deg": args.fine_min_extent,
                "rivers_source": "HydroRIVERS v1.0 (Lehner and Grill 2013), data/raw/hydrorivers_v10_box.geojson.gz, geometry only",
                "rivers_licence": "HydroSHEDS licence: free for non-commercial and commercial use with attribution",
                "rivers_order": FINE_RIVER_ORDER,
                "rivers_rule": f"reaches of ORD_FLOW <= {FINE_RIVER_ORDER} (mean discharge of at least 10 m3/s), the named stems left out, consecutive reaches merged into lines at the junctions; and from Natural Earth, for want of a reach: " + ", ".join(sorted(FINE_KEEP_RIVERS)),
                "rivers_reaches": n_reaches,
                "counts": {},
            },
            "coasts": [pts for _, pts in fine_coasts],
            "rivers": [{"name": "", "pts": pts} for pts in fine_riv] + [{"name": river_name(p), "pts": pts} for p, pts in fine_kept],
            "lakes": [{"name": p.get("name") or "", "pts": pts} for p, pts in fine_lakes],
        },
    }
    doc["meta"]["named_rivers"] = {
        "what": "one HydroRIVERS main stem per river place in data/places.json, drawn at every zoom so the place stands on a line; traced through the anchor reach in NAMED_RIVERS (scripts/fetch_geo.py), upstream along the greatest discharge, downstream to the junction with a larger river",
        "source": "HydroRIVERS v1.0 (Lehner and Grill 2013), data/raw/hydrorivers_v10_box.geojson.gz",
        "licence": "HydroSHEDS licence: free for non-commercial and commercial use with attribution",
        "identification": {"secure": "the river is not in doubt", "conventional": "the usual reading among several; docs/DECISIONS.md", "none": "no line is drawn"},
        "warn_above_km": 5,
        "not_drawn": not_drawn,
    }
    doc["fine"]["meta"]["counts"] = {
        "coast_pieces": len(fine_coasts), "coast_vertices": sum(len(pts) for _, pts in fine_coasts),
        "river_pieces": len(fine_riv) + len(fine_kept), "river_vertices": sum(len(pts) for pts in fine_riv) + sum(len(pts) for _, pts in fine_kept),
        "lake_pieces": len(fine_lakes), "lake_vertices": sum(len(pts) for _, pts in fine_lakes),
    }
    doc["meta"]["counts"] = {
        "coast_pieces": len(coasts),
        "coast_vertices": sum(len(pts) for _, pts in coasts),
        "river_pieces": len(rivers),
        "river_vertices": sum(len(pts) for _, pts in rivers),
        "lake_pieces": len(lakes),
        "lake_vertices": sum(len(pts) for _, pts in lakes),
        "named_river_pieces": len(named),
        "named_river_vertices": sum(len(n["pts"]) for n in named),
        "named_rivers_drawn": len({n["id"] for n in named}),
        "named_rivers_not_drawn": len(not_drawn),
    }
    text = dump(doc)
    json.loads(text)  # must round-trip
    args.out.write_text(text)
    c = doc["meta"]["counts"]
    fc = doc["fine"]["meta"]["counts"]
    print(f"wrote {args.out}  {len(text.encode()) // 1024} KB  "
          f"coasts {c['coast_vertices']} v / {c['coast_pieces']} pieces, "
          f"rivers {c['river_vertices']} v / {c['river_pieces']}, "
          f"lakes {c['lake_vertices']} v / {c['lake_pieces']}; "
          f"named rivers {c['named_river_vertices']} v / {c['named_rivers_drawn']} rivers ({c['named_rivers_not_drawn']} without a line); "
          f"fine: coasts {fc['coast_vertices']} v / {fc['coast_pieces']}, rivers {fc['river_vertices']} v / {fc['river_pieces']}, "
          f"lakes {fc['lake_vertices']} v / {fc['lake_pieces']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
