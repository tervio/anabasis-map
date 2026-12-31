#!/usr/bin/env python3
"""Seed data/paleo.json: the head of the Persian Gulf as it was about 400 BC, from
the committed digitisation of Geyer and Sauvage 2020 (data/raw/, CC BY 4.0).

    python3 scripts/seed_paleo.py           # write data/paleo.json
    python3 scripts/seed_paleo.py --check   # report what would be written, write nothing

Offline and standard library only: the source file is in data/raw. The script chooses
the lines (the table LINES below), reverses each river to run downstream, cuts the
rivers where they meet the reconstructed coast, clips every line to its layer's
replace_box, simplifies with Douglas-Peucker at the basemap's own tolerance in the
page's projected space (vertices are kept or dropped, never moved), rounds to three
decimals, and writes the file with a source, a confidence and a note on every line.
The build (scripts/common.py) then drops the modern Natural Earth geometry inside each
replace_box and draws these lines instead, keeping the dropped modern coast aside to be
drawn dotted, with the modern course of the rivers Xenophon names. Re-running overwrites data/paleo.json; lasting hand decisions go into the
tables here, not into the file.

What is taken and what is not, and why, is in docs/DECISIONS.md and docs/SOURCES.md.
"""

import argparse
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "gulf_delta_geyer_sauvage_2020_degraauw.geojson"
OUT = ROOT / "data" / "paleo.json"

SOURCE = ("B. Geyer and M. Sauvage, maps of the head of the Gulf in M. Sauvage (ed.), Atlas "
          "historique du Proche-Orient ancien, Les Belles Lettres, 2020, as digitised by "
          "Arthur de Graauw (Ancient Ports - Ports Antiques, ancientportsantiques.com), "
          "file TigrisEuphrates.kml, CC BY 4.0")
SOURCE_SHORT = "Geyer and Sauvage 2020, digitised by de Graauw (CC BY 4.0)"
LEGEND = "head of the Persian Gulf after Geyer and Sauvage 2020"

# Standard parallel of the page's projection and the basemap's simplification
# tolerance, both as in scripts/fetch_geo.py.
K = math.cos(math.radians(38))
TOLERANCE = 0.015

# The distance within which a reconstructed line's end on a box edge is joined to the
# cut end of the modern line it replaces (scripts/common.py does the joining; the build
# fails on a coast that cannot be joined within this).
JOIN_TOLERANCE = 0.03

# Where the modern basemap is replaced, per layer: [lon_min, lat_min, lon_max, lat_max].
# The east edge is the map's own edge (49E), where every line simply ends.
#   coast: from west of the bay head, Umm Qasr and the Khor Subiya mouth (the 700-300 BC line ends on the
#          modern Kuwait coast there, 2 km from it) north over the whole reconstructed
#          bay; Bubiyan and Warbah, recent deltaic islands, fall inside and are dropped.
#   rivers: from Nasiriyah, where the source's Euphrates course and the modern one
#          coincide, east to the map's edge; north to 32.2N so that the Karkheh
#          (Choaspes) and the Karun (Eulaeus), which Natural Earth lacks or routes
#          through modern marshes, can be drawn to the head of the bay.
#   lake: Lake Hammar, whose modern outline the source's Euphrates course runs
#          through; the source records a lake here ("Chaldaicus Lacus") as a point only,
#          so nothing is drawn in its place.
BOXES = {
    "coast": [47.55, 29.58, 49.0, 31.0],
    "rivers": [46.24, 29.58, 49.0, 32.2],
    "lake": [46.6, 30.6, 47.7, 31.0],
}

# The lines taken from the source file, by the feature's Name there.
#   layer, name (as the map knows it), feature Name in the file, confidence, note,
#   options: reverse (the file lists the line from the sea up), cut_at_coast (drop
#   the part that lies seaward of the reconstructed coast).
LINES = [
    dict(layer="coast", name="Persian Gulf, head, c. 400 BC", feature="Ancient coastline 700-300 BC",
         confidence="medium",
         note="The 700-300 BC coastline of Geyer and Sauvage 2020: a bay reaching north to about "
              "30.78N near modern Basra, with the Tigris entering at its head; some tens of "
              "kilometres north of today's Faw peninsula, which did not yet exist. An atlas-scale "
              "synthesis, not a survey; its western shore ends on the modern Kuwait coast at the "
              "Khor Subiya mouth."),
    dict(layer="rivers", name="Euphrates", feature="R Euphrates, Purattum, Buranun 3000 BC",
         confidence="low", reverse=True, cut_at_coast=True,
         note="The source's only Euphrates course, labelled 3000 BC after Adams 1981 for its upper "
              "reach; below Nasiriyah it is the course de Graauw carries south of the Hammar to a "
              "separate mouth on the west shore of the bay near Teredon, where Nearchus found the "
              "Euphrates entering the sea in 325 BC (Arrian, Indica 41). Indicative only."),
    dict(layer="rivers", name="Tigris", feature="R Tigris Modern",
         confidence="medium",
         note="The Tigris below Amara on its northern course, which the source gives as the "
              "river's course since 2000 BC; it coincides with the modern course and is here only "
              "because it lies within the box."),
    dict(layer="rivers", name="Tigris, below Qurnah", feature="R Pasitigris",
         confidence="medium", cut_at_coast=True,
         note="The last reach of the Tigris from the confluence at Qurnah to the head of the bay, "
              "which the file labels Pasitigris after the classical name for the lower stream; the "
              "Shatt al-Arab below this point is later, and was sea."),
    dict(layer="rivers", name="Eulaeus (Karun)", feature="R Eulaeus, Ulai, Ulaya",
         confidence="medium",
         note="The Karun on its course K2 from Shushtar past Ahvaz and west to join the Tigris just "
              "above the head of the bay, the Eulaeus of the classical sources, after Heyvaert and "
              "Baeteman 2007 as the source carries it; Natural Earth has no Karun in this box at all."),
    dict(layer="rivers", name="Choaspes (Karkheh)", feature="R Choaspes",
         confidence="medium",
         note="The Karkheh below Susa joining the Eulaeus rather than, as today, losing itself in the "
              "Hawizeh marshes; after Heyvaert 2012 as the source carries it."),
]

# Named features in the file that are deliberately not drawn, with the reason, for the record.
NOT_DRAWN = [
    ("Ancient coastline 4000 BC", "an earlier state"),
    ("Ancient coastline 2000-1800 BC", "an earlier state"),
    ("Ancient coastline 1500-800 BC", "an earlier state"),
    ("R Tigris, Idigna 5000-3000 BC", "an earlier course"),
    ("R Tigris, Idigna, Ninagina, Idnigindu, Id-Nina-se-Du 3000-2000 BC", "an earlier course"),
    ("R Tigris, Idigna 2000-1000 BC", "an earlier course"),
    ("Iturungal 1 canal.", "a third-millennium canal"),
    ("Iturungal 2 canal", "a third-millennium canal"),
    ("Eannatum's boundary canal", "a third-millennium canal"),
    ("R Paleo Karun", "the Karun's course K1, which the source says was eroded by 700-300 BC"),
    ("R Mogaeus, Mogeus, Moaios, Mosaios?", "the Karun's modern course K3, later than AD 750"),
    ("R Coprates", "the Dez; Natural Earth has no counterpart to join it to, so it would start at the box edge"),
    ("R Hedyphon", "east of the map"),
    ("R Arosis, Oroatis", "east of the map"),
    ("Chaldaicus Lacus", "a point, not an extent: the lake at the confluence is not drawn"),
]


# ---- geometry, standard library ---------------------------------------------------

def clip_segment(a, b, box):
    """Liang-Barsky: the part of segment a-b inside box, or None."""
    x0, y0, x1, y1 = box
    dx, dy = b[0] - a[0], b[1] - a[1]
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, a[0] - x0), (dx, x1 - a[0]), (-dy, a[1] - y0), (dy, y1 - a[1])):
        if p == 0:
            if q < 0:
                return None
            continue
        t = q / p
        if p < 0:
            if t > t1:
                return None
            t0 = max(t0, t)
        else:
            if t < t0:
                return None
            t1 = min(t1, t)
    return [a[0] + t0 * dx, a[1] + t0 * dy], [a[0] + t1 * dx, a[1] + t1 * dy]


def clip_inside(pts, box):
    """The pieces of a polyline inside box, cut at the box edges."""
    pieces, cur = [], []
    for a, b in zip(pts, pts[1:]):
        seg = clip_segment(a, b, box)
        if seg is None:
            if len(cur) > 1:
                pieces.append(cur)
            cur = []
            continue
        p, q = seg
        if not cur or cur[-1] != p:
            if cur and len(cur) > 1:
                pieces.append(cur)
            cur = [p]
        cur.append(q)
    if len(cur) > 1:
        pieces.append(cur)
    return pieces


def seg_intersection(p, p2, q, q2):
    """Parameter t along p-p2 of its crossing with q-q2, or None."""
    rx, ry = p2[0] - p[0], p2[1] - p[1]
    sx, sy = q2[0] - q[0], q2[1] - q[1]
    den = rx * sy - ry * sx
    if abs(den) < 1e-15:
        return None
    qx, qy = q[0] - p[0], q[1] - p[1]
    t = (qx * sy - qy * sx) / den
    u = (qx * ry - qy * rx) / den
    if 0 <= t <= 1 and 0 <= u <= 1:
        return t
    return None


def foot(p, a, b):
    """The nearest point to p on segment a-b, and the distance, in the page's projected
    space (lon scaled by cos 38N), in degrees of latitude."""
    ax, ay, bx, by, px, py = a[0] * K, a[1], b[0] * K, b[1], p[0] * K, p[1]
    dx, dy = bx - ax, by - ay
    t = 0.0 if dx == 0 and dy == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    fx, fy = ax + t * dx, ay + t * dy
    return [fx / K, fy], math.hypot(px - fx, py - fy)


def cut_at_line(pts, cutter, near=TOLERANCE):
    """Truncate a downstream polyline where it reaches another (the coast): at its
    first crossing, or at the first vertex within `near` of it, in which case the foot
    of that vertex on the coast is appended so the mouth touches. Returns
    (points, mouth) or (points, None) if it never gets there."""
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        best_f, best_d = None, None
        for c, d in zip(cutter, cutter[1:]):
            f, dist = foot(a, c, d)
            if best_d is None or dist < best_d:
                best_f, best_d = f, dist
        if best_d <= near:
            return pts[:i + 1] + [best_f], best_f
        best = None
        for c, d in zip(cutter, cutter[1:]):
            t = seg_intersection(a, b, c, d)
            if t is not None and (best is None or t < best):
                best = t
        if best is not None:
            end = [a[0] + best * (b[0] - a[0]), a[1] + best * (b[1] - a[1])]
            return pts[:i + 1] + [end], end
    return pts, None


def simplify(pts, tol):
    """Douglas-Peucker in the page's projected space (lon scaled by cos 38N)."""
    if len(pts) < 3:
        return pts
    def dist(p, a, b):
        ax, ay, bx, by, px, py = a[0] * K, a[1], b[0] * K, b[1], p[0] * K, p[1]
        dx, dy = bx - ax, by - ay
        if dx == 0 and dy == 0:
            return math.hypot(px - ax, py - ay)
        t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
        return math.hypot(px - (ax + t * dx), py - (ay + t * dy))
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1:
            continue
        far, at = -1.0, None
        for m in range(i + 1, j):
            d = dist(pts[m], pts[i], pts[j])
            if d > far:
                far, at = d, m
        if far > tol:
            keep[at] = True
            stack.append((i, at))
            stack.append((at, j))
    return [p for p, k in zip(pts, keep) if k]


def rounded(pts):
    out = []
    for x, y in pts:
        q = [round(x, 3) + 0.0, round(y, 3) + 0.0]
        if not out or q != out[-1]:
            out.append(q)
    return out


# ---- main --------------------------------------------------------------------------

def features():
    doc = json.loads(RAW.read_text(encoding="utf-8"))
    out = {}
    for f in doc["features"]:
        name = f["properties"].get("Name")
        if name in out:
            raise ValueError(f"duplicate feature name in the source file: {name}")
        out[name] = f
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="report, write nothing")
    args = ap.parse_args()

    feats = features()
    for name, _ in NOT_DRAWN:
        if name not in feats:
            raise ValueError(f"NOT_DRAWN names a feature the source file lacks: {name}")

    def line_of(name):
        f = feats[name]
        if f["geometry"]["type"] != "LineString":
            raise ValueError(f"{name}: expected a LineString, got {f['geometry']['type']}")
        return [[p[0], p[1]] for p in f["geometry"]["coordinates"]]

    coast_raw = line_of(next(l["feature"] for l in LINES if l["layer"] == "coast"))
    layers = {k: {"replace_box": v, "lines": []} for k, v in BOXES.items()}
    layers["lake"]["note"] = ("Lake Hammar is dropped: the source's Euphrates runs through its modern "
                              "outline, and the lake it records here, the Chaldaean lake at the "
                              "confluence, is a point in the file, not an extent. Nothing is drawn in "
                              "its place.")
    report = []
    for spec in LINES:
        pts = line_of(spec["feature"])
        if spec.get("reverse"):
            pts = pts[::-1]
        mouth = None
        if spec.get("cut_at_coast"):
            pts, mouth = cut_at_line(pts, coast_raw)
            if mouth is None:
                raise ValueError(f"{spec['name']}: never meets the reconstructed coast")
        pieces = clip_inside(pts, BOXES[spec["layer"]])
        if not pieces:
            raise ValueError(f"{spec['name']}: nothing inside its layer's box")
        pieces.sort(key=len, reverse=True)
        for i, piece in enumerate(pieces):
            done = rounded(simplify(piece, TOLERANCE))
            if len(done) < 2:
                continue
            entry = {
                "name": spec["name"] + ("" if i == 0 else " (fragment at the map's east edge)"),
                "feature": spec["feature"],
                "source": SOURCE_SHORT,
                "confidence": spec["confidence"],
                "note": spec["note"],
                "pts": done,
            }
            if mouth is not None and i == 0:
                entry["mouth"] = [round(mouth[0], 3), round(mouth[1], 3)]
            layers[spec["layer"]]["lines"].append(entry)
            report.append(f"{spec['layer']:6} {entry['name']:60} {len(piece):3} -> {len(done):3} vertices"
                          + (f"  mouth at {entry['mouth']}" if "mouth" in entry else ""))

    counts = {k: {"lines": len(v["lines"]), "vertices": sum(len(l["pts"]) for l in v["lines"])}
              for k, v in layers.items()}
    doc = {
        "meta": {
            "title": "The head of the Persian Gulf about 400 BC, drawn in place of the modern basemap",
            "source": SOURCE,
            "source_file": str(RAW.relative_to(ROOT)),
            "licence": "CC BY 4.0 (the source); this file is a selection and simplification of it and carries the same licence",
            "seeded_by": "scripts/seed_paleo.py",
            "seeded": "2026-09-30",
            "coordinate_system": "WGS84 decimal degrees, [lon, lat], 3 decimals",
            "processing": ("lines selected by feature name; rivers reversed to run downstream and cut at the "
                           "reconstructed coast; clipped to the layer's replace_box; Douglas-Peucker at "
                           f"{TOLERANCE} degrees in the page's projected space, as the basemap; rounded to 3 decimals"),
            "join_tolerance_deg": JOIN_TOLERANCE,
            "legend": LEGEND,
            "confidence": {
                "high": "the source draws it and independent evidence agrees",
                "medium": "the source draws it; an atlas-scale synthesis, not a survey",
                "low": "the source's line is of another period or carried forward as a conjecture; indicative only",
            },
            "not_drawn": [{"feature": n, "why": w} for n, w in NOT_DRAWN],
            "notes": [
                "The other three coastlines in the source file (4000, 2000-1800 and 1500-800 BC) are earlier states and are not drawn.",
                "The AWMC/Barrington shoreline in data/raw (ODbL) is not used; nothing here inherits its licence.",
                "The Shatt al-Arab is later than 400 BC and is dropped; the Tigris reaches the sea at the head of the bay and the Euphrates at Teredon on its west shore, as the source draws them.",
                "The reconstructed coast is joined to the Natural Earth coast at the replace_box edge by scripts/common.py, within join_tolerance_deg; the east edge of every box is the map's own edge.",
            ],
            "counts": counts,
        },
        "layers": layers,
    }
    text = json.dumps(doc, ensure_ascii=False, indent=1) + "\n"
    print("\n".join(report))
    print("counts:", json.dumps(counts))
    if args.check:
        return 0
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}  {len(text.encode()) // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
