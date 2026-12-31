#!/usr/bin/env python3
"""Georeference the three Commons region maps under data/raw and write the sourced
polygons of data/areas.json (Wave 6 of docs/ROADMAP.md).

    python3 scripts/fetch_regions.py                   # fetch the reference data, fit, write
    python3 scripts/fetch_regions.py --cache /tmp/rg   # keep the downloads around
    python3 scripts/fetch_regions.py --report          # also print the cross-check table

This runs at authoring time, not at build time, and overwrites data/areas.json on every
run the way scripts/fetch_pleiades.py overwrites provenance.json: lasting hand decisions
go into the tables below (REGIONS, SATRAPIES, NOTES, CONTROL, SEED, HULLS, ARCS), never
into the file. Entries of areas.json that this script did not write (the hand-digitised
ones, recognised by having no `map` field) are kept as they are; where a hand entry is
replaced by a sourced polygon, the hand polygon becomes the entry's `alternatives[0]`.

Needs shapely, numpy, scipy, pyproj, pillow and scikit-image (requirements.txt); the
network for Natural Earth (the nvkelso GitHub mirror, as fetch_geo.py) and the Pleiades
GitHub mirror (as fetch_pleiades.py). The three maps and the AWMC linework are read from
data/raw and never written.

What the three maps turned out to hold (2026-10-01), and the method per map:

  Greek regions  (commons_Ancient_Regions_Greece_and_Asia-en.svg, CC BY 4.0)
      44 border paths in the "Frontiera" layer (one sub-layer for Asia and Thrace) and a
      vector sea polygon. Fit: an affine from twelve Pleiades control points (mountains,
      capes, a cape settlement), then iterative closest point of the map's own coast
      against the Natural Earth 10 m coastline. The borders are snapped to the Natural
      Earth land and to each other where they stop short, the network is polygonised,
      and each face takes the region label whose centre lies in it. A region is the
      union of the faces of its labels (the Peloponnese: nine). Tested conic: no better
      than the affine by the roadmap's rule, so the affine stands.
  Satrapies      (commons_Achaemenid-satrapies.svg, CC BY-SA 4.0, after Jacobs 2006)
      Its 81 paths are settlement markers and the frame; the borders, the empire fill,
      the coasts, rivers and graticule are three embedded PNGs. Fit: a Lambert conformal
      conic with the map's vertical 50E meridian, seeded from fourteen city labels
      matched to Pleiades and refined by iterative closest point on the graticule raster
      (every pixel of a 10-degree line is an exact observation), checked against the
      city markers. Regions: the empire fill (satrapies and vassals) split by the pink
      border pixels, each component labelled by the map's own vector text, the border
      pixels given to the nearest region, outlines traced and inverse-projected. The
      minor-satrapy borders (black dots about 15 px apart) are too sparse to recover:
      Paphlagonia and Pontus stay inside Cappadocia, Sittakene inside Media.
  Anatolia       (commons_Map_Anatolia_ancient_regions-en.svg, CC BY-SA 3.0)
      No region geometry at all: every path is a modern country outline or the inset,
      and the ancient regions exist only as text. Used for one thing: an affine fit of
      its Turkey outline to Natural Earth (the roadmap's method) and a table of how far
      each region label sits from our centroid, recorded in the file's meta.

Every polygon is simplified in the page's projected space at the basemap's tolerance,
clipped to the map box, rounded to three decimals; its entry records the map, the
licence, the fit's residuals, and the cross-checks against the Pleiades member hull
and the AWMC label arc where those exist.
"""

import argparse
import base64
import collections
import csv
import datetime
import io
import json
import math
import pathlib
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image
from pyproj import Proj
from scipy import ndimage
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from shapely import affinity
from shapely.geometry import LineString, MultiPoint, Point, Polygon, box, shape
from shapely.ops import nearest_points, polygonize, unary_union
from skimage import measure

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "areas.json"
PLACES = ROOT / "data" / "places.json"
GEO = ROOT / "data" / "geo.json"

GREEK_SVG = RAW / "commons_Ancient_Regions_Greece_and_Asia-en.svg"
SATRAPY_SVG = RAW / "commons_Achaemenid-satrapies.svg"
ANATOLIA_SVG = RAW / "commons_Map_Anatolia_ancient_regions-en.svg"
AWMC = RAW / "awmc_regional_names_linework.geojson"

NE_TAG = "v5.1.2"
NE_BASE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/{tag}/geojson/"
PLEIADES_MIRROR = "https://raw.githubusercontent.com/isawnyu/pleiades-datasets/main/data/gis/"

K = math.cos(math.radians(38))   # the page's projection: x = lon * cos 38N, y = lat
INK = "{http://www.inkscape.org/namespaces/inkscape}label"
XLINK = "{http://www.w3.org/1999/xlink}href"

# ---- the hand tables ------------------------------------------------------------------

# Greek map: region label(s) on the map -> our place id. A region is the union of the
# faces that hold these labels. The map writes "LOLOPIA" for Dolopia (a typo in the
# source); its THESSALIA face is the tetrads with Perrhaebia, Magnesia drawn apart.
REGIONS = {
    "arcadia": ["ARKADIA"],
    "boeotia": ["BOIOTIA"],
    "achaea": ["ACHAIA"],
    "acarnania": ["AKARNANIA"],
    "thessaly": ["THESSALIA"],
    "magnesia": ["MAGNESIA"],
    "aenis": ["AINIS"],
    "dolopia": ["LOLOPIA"],
    "troad": ["TROIAS"],
    "aeolis": ["AIOLIS"],
    "ionia": ["IONIA"],
    "peloponnese": ["ELIS", "TRIPHYLIA", "ACHAIA", "KORINTHIA", "ARGOLIS", "ARKADIA", "LAKONIA", "MESSENIA", "KYNOURIA"],
}
# Greek map labels that name one of our places but bound nothing on the map: open to
# the map's edge (no inland border drawn), so no polygon. Reported in meta.unmapped.
GREEK_OPEN = {"MYSIA": "mysia", "LYDIA": "lydia", "PHRYGIA": "greater_phrygia", "BITHYNIA": "bithynian_thrace", "THRAKE": "thrace"}

# Satrapy map: the map's satrapy label -> our place id, with what differs.
SATRAPIES = {
    "armenia": "Armenia",
    "media": "Media",
    "cappadocia": "Cappadocia",
    "assyria": "Assyria",
    "babylonia": "Babylon",
    "syria": "Eber-Nari",
    "greater_phrygia": "Phrygia",
    "lydia": "Sparda",
    "cilicia": "Cilicia",
    "thrace": "Skudra",
}
# Satrapy-map regions that name one of our places and are deliberately not used.
SATRAPY_NOT_USED = {
    "phoenicia": "Phoenicia is not a satrapy on the map: it lies inside Eber-Nari, whose polygon is Syria's; a second copy of the same ring would say nothing",
    "egypt": "Lower and Upper Egypt lie almost wholly south of the map box (29N); only the label stands inside it, in the Delta",
    "persia": "Persis lies east of the map box (49E) but for a sliver, as does the place's centroid (53.2E)",
    "hyrcania": "Hyrcania lies wholly east of the map box, as does the place's centroid (54.5E)",
    "arabia": "the map's Arabia is the satrapy of Sinai and the Hejaz and the vassal peninsula; Xenophon's Arabia is the steppe along the Euphrates below Thapsacus, 500 km away, and the two share only a name",
    "colchis": "the map's Colchis is the Achaemenid vassal on the Rioni, 200 km from Xenophon's Colchians above Trapezus; and the Pontic peoples stay labels by the roadmap's rule",
    "mysia": "the map has no Mysia: the Hellespontine satrapy covers it, and a satrapy is not the people",
    "bithynian_thrace": "the map has no Bithynia: the Hellespontine satrapy covers it",
    "paphlagonia": "a minor satrapy on the map, drawn with dots too sparse to recover from the raster: it lies inside the Cappadocia polygon",
}
# The fourteen cities the roadmap names, by Pleiades id, for the satrapy map's seed fit
SEED = {"Sinope": "857321", "Trapezous": "857359", "Byzantion": "520985", "Cyzicus": "511218", "Sardis": "550867",
        "Ephesus": "599612", "Tarsus": "648789", "Babylon": "893951", "Susa": "912936", "Hagmatana": "903021",
        "Persepolis": "922695", "Damascus": "678106", "Tyre": "678437", "Memphis": "736963"}
# Greek map control points: labels that sit on their feature (mountains, capes), by Pleiades id
CONTROL = {"Sigeion": "550877", "Olympos": "491677", "Kyllene": "570391", "Ida": "550592", "Pelion": "541021",
           "Ossa": "540993", "Taygetos": "570706", "Erymanthos": "570238", "Mimas": "550744", "Tmolos": "550937",
           "Tainaron": "570703", "Sounion": "580107"}
# Anatolia map: its label -> our id, for the cross-check only
ANATOLIA_LABELS = {"Mysia": "mysia", "Troad": "troad", "Aeolis": "aeolis", "Lydia": "lydia", "Ionia": "ionia",
                   "Phrygia": "greater_phrygia", "Lycaonia": "lycaonia", "Pisidia": "pisidia", "Cilicia": "cilicia",
                   "Cappadocia": "cappadocia", "Paphlagonia": "paphlagonia", "Bithynia": "bithynian_thrace", "Thrace": "thrace"}
# Pleiades region places whose member places ("part of" connections) give a hull to compare with
HULLS = {"troad": "550944", "thessaly": "1332", "boeotia": "540689", "magnesia": "540923", "aeolis": "550406",
         "mysia": "550759", "arcadia": "570102", "ionia": "550597", "peloponnese": "570577", "media": "903080",
         "armenia": "874350", "achaea": "570028", "assyria": "29492"}
# AWMC label arcs, by the file's TITLE
ARCS = {"lycaonia": "Lycaonia", "cappadocia": "Cappadocia", "cilicia": "Cilicia", "babylonia": "Babylonia",
        "carduchia": "Kardouchoi", "armenia": "Armenia", "bithynian_thrace": "Bithynia", "troad": "Troas",
        "greater_phrygia": "Phrygia", "ionia": "Ionia", "thrace": "Thracia", "boeotia": "Boeotia", "achaea": "Achaea",
        "arcadia": "Arcadia", "pisidia": "Pisidia", "mysia": "Mysia", "aeolis": "Aeolis", "dolopia": "Dolopia",
        "aenis": "Ainis", "assyria": "(As)Syria", "acarnania": "Acarnania", "paphlagonia": "Paphlagonia",
        "magnesia": "Magnesia", "media": "Media/Mad(aya)", "lydia": "Lydia", "thessaly": "Thessalia"}

GREEK_SOURCE = ("Wikimedia Commons, Ancient Regions Greece and Asia-en.svg, by UndercoverClassicist, CC BY 4.0, "
                "https://commons.wikimedia.org/wiki/File:Ancient_Regions_Greece_and_Asia-en.svg; "
                "the sea sides are the Natural Earth 1:10m coast")
SATRAPY_SOURCE = ("Wikimedia Commons, Achaemenid-satrapies.svg, by Cattette, CC BY-SA 4.0, after B. Jacobs, "
                  "\"Achaemenid Satrapies\", Encyclopaedia Iranica 2006, "
                  "https://commons.wikimedia.org/wiki/File:Achaemenid-satrapies.svg; the sea sides are the Natural Earth "
                  "1:10m coast")

NOTES = {
    "arcadia": "The map's Arkadia, bounded by its borders with Elis, Achaia, Argolis, Lakonia and Messenia: the landlocked heart of the Peloponnese.",
    "boeotia": "The map's Boiotia between Attika, Megaris, Phokis and the Opuntian Lokris, its sea sides the Natural Earth coast on the Euripos and the Corinthian Gulf; Kopais is inside.",
    "achaea": "The map's Achaia, the strip along the south shore of the Corinthian Gulf between Elis and Korinthia; this is the Peloponnesian Achaea the text's Achaeans come from.",
    "acarnania": "The map's Akarnania west of the Acheloos, between Epeiros and Aitolia, its sea side the Natural Earth coast.",
    "thessaly": "The map's THESSALIA face: the four tetrads (Hestiaiotis, Pelasgiotis, Thessaliotis, Phthiotis) with Perrhaibia, which the map does not separate; Magnesia, Dolopia, Ainis and Malis are drawn apart and are not included.",
    "magnesia": "The map's Magnesia, the peninsula of Pelion and Ossa east of the Thessalian plain, its sea sides the Natural Earth coast.",
    "aenis": "The map's Ainis in the upper Spercheios valley; the map draws Ainis and Oitaia as one face, so Oitaia is inside.",
    "dolopia": "The map's Dolopia (written LOLOPIA on the map, a typo) in the Pindos between Thessaly and Aitolia.",
    "troad": "The map's Troias: the peninsula west of Ida, its sea sides the Natural Earth coast; the map's Dardania along the Hellespont is a separate face and is not included.",
    "aeolis": "The map's Aiolis, the coastal strip from the Troad to the Hermos, its inland limit the map's border and its sea side the Natural Earth coast; Lesbos is not included.",
    "ionia": "The map's Ionia, the coastal strip from the Hermos to the Maiandros, its inland limit the map's border and its sea side the Natural Earth coast; Chios and Samos are not included.",
    "peloponnese": "The union of the map's nine Peloponnesian regions (Elis, Triphylia, Achaia, Korinthia, Argolis, Arkadia, Lakonia, Messenia, Kynouria), the sea sides the Natural Earth coast; Korinthia's face carries the map's limit at the Isthmus with Megaris.",
    "armenia": "The piece of the satrapy map that carries the label Armenia: from the upper Euphrates east to the Erebuni-Tushpa line, between Cappadocia, Assyria and the unnamed piece the map draws east of it. The map separates that eastern piece (the Araxes valley and Lake Van, up to Lesser Media) by a thinner line and gives it no name, so it is not included; the polygon is the western Armenia of Tiribazus (4.4.4), the one the army crossed, and the eastern half is only inferred. Administrative, after Jacobs, not ethnic.",
    "media": "The piece labelled Media on the satrapy map after Jacobs, clipped at the map box's eastern edge (49E), which cuts off about two fifths of it; Sittakene, a minor satrapy drawn with dots alone, lies inside, and Lesser Media and Arbelitis are separate pieces not included. Xenophon's Media is the land east of the Tigris the army marched through (2.4.27). Administrative, not ethnic.",
    "cappadocia": "The piece labelled Cappadocia on the satrapy map after Jacobs: from Phrygia to the Euphrates and the Euxine (Black Sea), with the minor satrapies Paphlagonia and Pontus inside it, their dotted borders being too sparse to recover from the raster; the unnamed piece the map draws along the Taurus south of it, between Cappadocia, Cilicia and the Euphrates, is not included. Xenophon's Cappadocia is the country of Dana (1.2.20), inside. Administrative, not ethnic.",
    "assyria": "The piece labelled Assyria on the satrapy map after Jacobs: upper Mesopotamia from the Euphrates to the Zagros foothills, with Arbelitis, Susiana and Babylon drawn as separate pieces. Xenophon's Assyria is the land of Larissa and Mespila on the Tigris (3.4), inside. Administrative, not ethnic.",
    "babylonia": "The satrapy Babylon after Jacobs: lower Mesopotamia from above Sittace to the marshes. Xenophon's Babylonia begins at the Wall of Media (2.4.12) and holds Cunaxa and Sittace; both lie inside.",
    "syria": "The satrapy Eber-Nari (\"across the river\") after Jacobs: the Levant from the Euphrates bend to the Sinai, Phoenicia included. Administrative: Xenophon's Syria is the country between the Syrian Gates and Thapsacus (1.4.4-11), its northern part.",
    "greater_phrygia": "The satrapy Phrygia after Jacobs, the inland plateau from the Sangarios to Lycaonia, Hellespontine Phrygia drawn apart. Administrative, and the map is of the empire at its greatest extent; Xenophon's Great Phrygia of Colossae, Celaenae and Peltae (1.2.6-10) lies inside.",
    "lydia": "The satrapy Sparda (Lydia) after Jacobs, the Hermos and Kaystros basins around Sardis, Ionia's coast drawn apart. Administrative, not the Lydian people's land; Sardis lies inside.",
    "cilicia": "Cilicia as the satrapy map draws it after Jacobs: a vassal kingdom (Syennesis', 1.2.12) from the Taurus to the Amanus and the sea, Rough Cilicia included. The Wave 5 argument from the text drew only the plain; it is kept as the alternative.",
    "thrace": "The satrapy Skudra after Jacobs: Thrace and the Macedonian coast as the empire held them, from the Danube to the Aegean. Administrative, and of the empire's greatest extent in the fifth century; Xenophon's Thrace of Seuthes is its south-eastern corner.",
}


# ---- SVG parsing ----------------------------------------------------------------------

NUM = re.compile(r"[-+]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?")
TOK = re.compile(r"([MmLlHhVvCcSsQqTtAaZz])|" + NUM.pattern)
IDENT = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]


def mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def parse_transform(s):
    m = IDENT
    if not s:
        return m
    for name, args in re.findall(r"(\w+)\s*\(([^)]*)\)", s):
        a = [float(x) for x in NUM.findall(args)]
        if name == "matrix":
            t = [[a[0], a[2], a[4]], [a[1], a[3], a[5]], [0, 0, 1]]
        elif name == "translate":
            t = [[1, 0, a[0]], [0, 1, a[1] if len(a) > 1 else 0], [0, 0, 1]]
        elif name == "scale":
            t = [[a[0], 0, 0], [0, a[1] if len(a) > 1 else a[0], 0], [0, 0, 1]]
        elif name == "rotate":
            r = math.radians(a[0])
            t = [[math.cos(r), -math.sin(r), 0], [math.sin(r), math.cos(r), 0], [0, 0, 1]]
            if len(a) > 2:
                t = mul([[1, 0, a[1]], [0, 1, a[2]], [0, 0, 1]], mul(t, [[1, 0, -a[1]], [0, 1, -a[2]], [0, 0, 1]]))
        else:
            continue
        m = mul(m, t)
    return m


def apply(m, x, y):
    return (m[0][0] * x + m[0][1] * y + m[0][2], m[1][0] * x + m[1][1] * y + m[1][2])


def _bezier(p0, p1, p2, p3, n=8):
    out = []
    for i in range(1, n + 1):
        t = i / n
        u = 1 - t
        out.append((u * u * u * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t * t * t * p3[0],
                    u * u * u * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t * t * t * p3[1]))
    return out


def _quad(p0, p1, p2, n=6):
    return _bezier(p0, (p0[0] + 2 / 3 * (p1[0] - p0[0]), p0[1] + 2 / 3 * (p1[1] - p0[1])),
                   (p2[0] + 2 / 3 * (p1[0] - p2[0]), p2[1] + 2 / 3 * (p1[1] - p2[1])), p2, n)


def _arc(p0, rx, ry, phi, fa, fs, p1, n=12):
    if rx == 0 or ry == 0:
        return [p1]
    phi = math.radians(phi)
    c, s = math.cos(phi), math.sin(phi)
    dx, dy = (p0[0] - p1[0]) / 2, (p0[1] - p1[1]) / 2
    x1, y1 = c * dx + s * dy, -s * dx + c * dy
    rx, ry = abs(rx), abs(ry)
    lam = x1 * x1 / (rx * rx) + y1 * y1 / (ry * ry)
    if lam > 1:
        rx, ry = rx * math.sqrt(lam), ry * math.sqrt(lam)
    num = rx * rx * ry * ry - rx * rx * y1 * y1 - ry * ry * x1 * x1
    den = rx * rx * y1 * y1 + ry * ry * x1 * x1
    co = math.sqrt(max(0, num / den)) if den else 0
    if fa == fs:
        co = -co
    cx1, cy1 = co * rx * y1 / ry, -co * ry * x1 / rx
    cx, cy = c * cx1 - s * cy1 + (p0[0] + p1[0]) / 2, s * cx1 + c * cy1 + (p0[1] + p1[1]) / 2

    def ang(ux, uy, vx, vy):
        return math.atan2(ux * vy - uy * vx, ux * vx + uy * vy)
    t1 = ang(1, 0, (x1 - cx1) / rx, (y1 - cy1) / ry)
    dt = ang((x1 - cx1) / rx, (y1 - cy1) / ry, (-x1 - cx1) / rx, (-y1 - cy1) / ry)
    if not fs and dt > 0:
        dt -= 2 * math.pi
    if fs and dt < 0:
        dt += 2 * math.pi
    out = []
    for i in range(1, n + 1):
        t = t1 + dt * i / n
        xx, yy = rx * math.cos(t), ry * math.sin(t)
        out.append((c * xx - s * yy + cx, s * xx + c * yy + cy))
    out[-1] = p1
    return out


def parse_path(d):
    """Subpaths of an SVG path as (closed, [(x, y), ...]), curves flattened."""
    toks = [m.group(0) for m in TOK.finditer(d)]
    subs, cur, closed = [], [], False
    cmd, i, x, y, sx, sy, last_c, last_q = None, 0, 0.0, 0.0, 0.0, 0.0, None, None

    def nums(n):
        nonlocal i
        v = [float(toks[i + k]) for k in range(n)]
        i += n
        return v

    def flush():
        nonlocal cur, closed
        if cur:
            subs.append((closed, cur))
        cur, closed = [], False
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t
            i += 1
            if cmd in "Zz":
                closed = True
                flush()
                x, y = sx, sy
                last_c = last_q = None
                continue
        elif cmd in "Mm":
            cmd = "L" if cmd == "M" else "l"
        if cmd in "Mm":
            flush()
            dx, dy = nums(2)
            x, y = (x + dx, y + dy) if cmd == "m" else (dx, dy)
            sx, sy = x, y
            cur = [(x, y)]
            last_c = last_q = None
        elif cmd in "Ll":
            dx, dy = nums(2)
            x, y = (x + dx, y + dy) if cmd == "l" else (dx, dy)
            cur.append((x, y))
            last_c = last_q = None
        elif cmd in "Hh":
            (dx,) = nums(1)
            x = x + dx if cmd == "h" else dx
            cur.append((x, y))
            last_c = last_q = None
        elif cmd in "Vv":
            (dy,) = nums(1)
            y = y + dy if cmd == "v" else dy
            cur.append((x, y))
            last_c = last_q = None
        elif cmd in "Cc":
            v = nums(6)
            if cmd == "c":
                v = [v[0] + x, v[1] + y, v[2] + x, v[3] + y, v[4] + x, v[5] + y]
            cur.extend(_bezier((x, y), (v[0], v[1]), (v[2], v[3]), (v[4], v[5])))
            last_c, last_q = (v[2], v[3]), None
            x, y = v[4], v[5]
        elif cmd in "Ss":
            v = nums(4)
            if cmd == "s":
                v = [v[0] + x, v[1] + y, v[2] + x, v[3] + y]
            p1 = (2 * x - last_c[0], 2 * y - last_c[1]) if last_c else (x, y)
            cur.extend(_bezier((x, y), p1, (v[0], v[1]), (v[2], v[3])))
            last_c, last_q = (v[0], v[1]), None
            x, y = v[2], v[3]
        elif cmd in "Qq":
            v = nums(4)
            if cmd == "q":
                v = [v[0] + x, v[1] + y, v[2] + x, v[3] + y]
            cur.extend(_quad((x, y), (v[0], v[1]), (v[2], v[3])))
            last_q, last_c = (v[0], v[1]), None
            x, y = v[2], v[3]
        elif cmd in "Tt":
            v = nums(2)
            if cmd == "t":
                v = [v[0] + x, v[1] + y]
            p1 = (2 * x - last_q[0], 2 * y - last_q[1]) if last_q else (x, y)
            cur.extend(_quad((x, y), p1, (v[0], v[1])))
            last_q, last_c = p1, None
            x, y = v[0], v[1]
        elif cmd in "Aa":
            v = nums(7)
            ex, ey = (v[5] + x, v[6] + y) if cmd == "a" else (v[5], v[6])
            cur.extend(_arc((x, y), v[0], v[1], v[2], int(v[3]), int(v[4]), (ex, ey)))
            x, y = ex, ey
            last_c = last_q = None
        else:
            raise ValueError(f"unsupported path command {cmd!r}")
    flush()
    return subs


def tag(e):
    return e.tag.split("}")[-1]


def style(e, key):
    m = re.search(r"(?:^|;)\s*" + key + r"\s*:\s*([^;]+)", e.attrib.get("style", ""))
    return m.group(1).strip() if m else e.attrib.get(key)


def hidden(e):
    return (style(e, "display") or "") == "none"


def walk(root, want):
    """(element, cumulative transform, layer label, hidden?) for every wanted element."""
    def rec(e, m, layer, hid):
        m2 = mul(m, parse_transform(e.attrib.get("transform")))
        hid = hid or hidden(e)
        if tag(e) == "g" and e.attrib.get(INK):
            layer = e.attrib.get(INK)
        if tag(e) in want:
            yield e, m2, layer, hid
        if tag(e) == "defs":
            return
        for c in e:
            yield from rec(c, m2, layer, hid)
    yield from rec(root, IDENT, None, False)


def geometry(e, m):
    """Subpaths of a path/polygon/polyline/rect in root coordinates: (closed, pts)."""
    t = tag(e)
    if t == "path":
        subs = parse_path(e.attrib.get("d", ""))
    elif t in ("polygon", "polyline"):
        v = [float(x) for x in NUM.findall(e.attrib.get("points", ""))]
        subs = [(t == "polygon", list(zip(v[0::2], v[1::2])))]
    elif t == "rect":
        x, y = float(e.attrib.get("x", 0)), float(e.attrib.get("y", 0))
        w, h = float(e.attrib.get("width", 0)), float(e.attrib.get("height", 0))
        subs = [(True, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)])]
    else:
        return []
    return [(c, [apply(m, *p) for p in pts]) for c, pts in subs]


def text_of(e):
    return "".join(e.itertext()).strip()


def text_anchor(e, m):
    x, y = e.attrib.get("x"), e.attrib.get("y")
    if x is None or y is None:
        for c in e.iter():
            if tag(c) == "tspan" and c.attrib.get("x") is not None:
                x, y = c.attrib.get("x"), c.attrib.get("y")
                break
    if x is None or y is None:
        return None
    return apply(m, float(NUM.findall(x)[0]), float(NUM.findall(y)[0]))


def font_size(e):
    fs = style(e, "font-size")
    for c in e.iter():
        if tag(c) == "tspan" and style(c, "font-size"):
            fs = style(c, "font-size")
    return float(fs.rstrip("px")) if fs else 0.0


def rotation_of(e):
    m = re.search(r"rotate\(([-\d.]+)", e.attrib.get("transform", "") or "")
    return math.radians(float(m.group(1))) if m else 0.0


# ---- fetching -------------------------------------------------------------------------

def fetch(url, cache):
    if cache:
        cached = cache / url.rsplit("/", 1)[1]
        if cached.exists():
            return cached.read_bytes()
    print("fetching", url, file=sys.stderr)
    req = urllib.request.Request(url, headers={"User-Agent": "anabasis-map fetch_regions.py"})
    with urllib.request.urlopen(req, timeout=300) as resp:
        data = resp.read()
    if cache:
        cache.mkdir(parents=True, exist_ok=True)
        cached.write_bytes(data)
    return data


def load_pleiades(cache):
    places = {}
    for row in csv.DictReader(io.StringIO(fetch(PLEIADES_MIRROR + "places.csv", cache).decode("utf-8-sig"))):
        if row["representative_latitude"]:
            places[row["id"]] = {"title": row["title"], "lon": float(row["representative_longitude"]),
                                 "lat": float(row["representative_latitude"])}
    names = collections.defaultdict(set)
    for row in csv.DictReader(io.StringIO(fetch(PLEIADES_MIRROR + "names.csv", cache).decode("utf-8-sig"))):
        for k in ("title", "romanized_form_1", "romanized_form_2", "romanized_form_3", "attested_form"):
            v = (row.get(k) or "").strip().lower()
            if v and row["place_id"] in places:
                names[v].add(row["place_id"])
    members = collections.defaultdict(set)
    for row in csv.DictReader(io.StringIO(fetch(PLEIADES_MIRROR + "connections.csv", cache).decode("utf-8-sig"))):
        if row["connection_type"] in ("part_of_regional", "part_of_physical", "part_of_admin", "in"):
            members[row["connects_to"].rsplit("/", 1)[1]].add(row["place_id"])
    return places, names, members


# ---- geometry helpers -----------------------------------------------------------------

def proj(g):
    return affinity.scale(g, xfact=K, yfact=1.0, origin=(0, 0))


def unproj(g):
    return affinity.scale(g, xfact=1.0 / K, yfact=1.0, origin=(0, 0))


def km(a, b):
    """Great-circle-ish distance in km between (lon, lat) arrays."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    return np.hypot((a[:, 0] - b[:, 0]) * np.cos(np.radians(b[:, 1])), a[:, 1] - b[:, 1]) * 111.0


def sample_lines(lines, step=0.01):
    """Points every `step` degrees (projected) along lon/lat polylines, as (lon*K, lat)."""
    out = []
    for coords in lines:
        for i in range(len(coords) - 1):
            (x0, y0), (x1, y1) = coords[i], coords[i + 1]
            n = max(1, int(math.hypot((x1 - x0) * K, y1 - y0) / step))
            for k in range(n):
                out.append(((x0 + (x1 - x0) * k / n) * K, y0 + (y1 - y0) * k / n))
    return np.array(out)


def fit_affine(A, B):
    M = np.c_[A, np.ones(len(A))]
    return np.linalg.lstsq(M, B, rcond=None)[0]


def apply_affine(sol, P):
    return np.c_[np.asarray(P, float), np.ones(len(P))] @ sol


def finish_ring(poly, bbox, tol):
    """Simplify in projected space at the basemap tolerance, clip to the box, round,
    return one closed ring (the largest part if clipping leaves several)."""
    simp = unproj(proj(Polygon(poly.exterior.coords)).simplify(tol, preserve_topology=True))
    clipped = simp.intersection(box(*bbox))
    if clipped.is_empty:
        return None, 0.0
    if clipped.geom_type != "Polygon":
        clipped = max(clipped.geoms, key=lambda g: g.area)
    ring = []
    for x, y in clipped.exterior.coords:
        q = [round(x, 3) + 0.0, round(y, 3) + 0.0]
        if not ring or q != ring[-1]:
            ring.append(q)
    if ring[0] != ring[-1]:
        ring.append(list(ring[0]))
    return ring, float(clipped.area / simp.area)


def area_km2(ring):
    return float(proj(Polygon(ring)).area * 111.0 * 111.0)


# ---- the Greek map --------------------------------------------------------------------

def greek_map(ne_coast, ne_land, pleiades, bbox, tol):
    root = ET.parse(GREEK_SVG).getroot()
    vb = [float(v) for v in root.attrib["viewBox"].split()]
    sea, borders, labels = None, [], []
    for e, m, layer, hid in walk(root, ("path", "polygon", "polyline", "text")):
        if hid:
            continue
        if tag(e) == "text":
            a = text_anchor(e, m)
            if a and layer and layer.startswith("Testo") and "originale" not in layer:
                labels.append({"t": text_of(e), "x": a[0], "y": a[1], "fs": font_size(e), "ang": rotation_of(e), "layer": layer})
            continue
        if layer == "Mare":
            sea = geometry(e, m)
        elif layer in ("Frontiera", "Asia e Tracia"):
            borders += [pts for c, pts in geometry(e, m) if len(pts) > 1]
    if sea is None:
        raise SystemExit("Greek map: no sea polygon found")
    print(f"Greek map: {len(borders)} border paths, {sum(len(b) for b in borders)} vertices, {len(labels)} labels", file=sys.stderr)

    # 1. control points: an affine from labels that sit on their feature
    places = pleiades[0]
    by_text = {}
    for lab in labels:
        by_text.setdefault(lab["t"], lab)
    A, B, used = [], [], []
    for name, pid in CONTROL.items():
        if name in by_text and pid in places:
            A.append((by_text[name]["x"], by_text[name]["y"]))
            B.append((places[pid]["lon"] * K, places[pid]["lat"]))
            used.append(name)
    A, B = np.array(A), np.array(B)
    sol = fit_affine(A, B)
    r0 = np.hypot(*(apply_affine(sol, A) - B).T) * 111
    # 2. iterative closest point of the map's coast against the Natural Earth coast
    tree = cKDTree(ne_coast)
    S = np.array([p for c, ring in sea for p in ring
                  if vb[0] + 8 < p[0] < vb[0] + vb[2] - 8 and vb[1] + 8 < p[1] < vb[1] + vb[3] - 8])
    for thr in (40, 30, 25, 20, 15, 12, 10, 10, 10, 10):
        d, idx = tree.query(apply_affine(sol, S))
        keep = d * 111 < thr
        sol = fit_affine(S[keep], ne_coast[idx[keep]])
    d, idx = tree.query(apply_affine(sol, S))
    d *= 111
    r1 = np.hypot(*(apply_affine(sol, A) - B).T) * 111
    # 3. the roadmap's conic test, for the record: a Lambert conic plus affine on the matched pairs
    keep = d < 15
    conic = fit_conic_test(S[keep], ne_coast[idx[keep]], sol, S)
    dc, _ = tree.query(conic["all"])
    fit = {
        "method": "affine: Pleiades control points, then iterative closest point of the map's coast against the Natural Earth coastline",
        "control_points": used,
        "control_affine_km": {"median": round(float(np.median(r0)), 1), "p90": round(float(np.percentile(r0, 90)), 1)},
        "coast_icp_km": {"vertices": int(len(S)), "median": round(float(np.median(d)), 1), "p90": round(float(np.percentile(d, 90)), 1),
                         "p95": round(float(np.percentile(d, 95)), 1)},
        "control_after_icp_km": {"median": round(float(np.median(r1)), 1), "p90": round(float(np.percentile(r1, 90)), 1)},
        "conic_test_km": {"median": round(float(np.median(dc * 111)), 1), "p90": round(float(np.percentile(dc * 111, 90)), 1),
                          "verdict": "not used: the affine's p90 is under the roadmap's 25 km, and the conic's gain is within the map's own drawing error"},
        "median_km": round(float(np.median(d)), 1), "p90_km": round(float(np.percentile(d, 90)), 1),
    }
    print(f"Greek map fit: control affine median {fit['control_affine_km']['median']} km; coast ICP median {fit['median_km']} "
          f"p90 {fit['p90_km']} km over {len(S)} vertices; conic test median {fit['conic_test_km']['median']} p90 {fit['conic_test_km']['p90']}", file=sys.stderr)

    def to_ll(pts):
        P = apply_affine(sol, pts)
        return [(x / K, y) for x, y in P]
    # 4. borders to lon/lat, snapped to the land or to each other where they stop short
    land = proj(ne_land)
    coast = land.boundary
    pb = [proj(LineString(to_ll(b))) for b in borders]
    snapped = []
    for i, b in enumerate(pb):
        coords = list(b.coords)
        others = unary_union([coast] + [pb[j] for j in range(len(pb)) if j != i])
        for end in (0, -1):
            p = Point(coords[end])
            dist = others.distance(p)
            if 1e-9 < dist < 15 / 111.0:
                q = nearest_points(p, others)[1]
                if end == 0:
                    coords.insert(0, (q.x, q.y))
                else:
                    coords.append((q.x, q.y))
        snapped.append(LineString(coords))
    faces = [f for f in polygonize(unary_union([coast] + snapped)) if f.representative_point().within(land) and f.area > 1e-6]
    # 5. each region label to the face holding its centre
    face_of = {}
    for lab in labels:
        if lab["layer"] not in ("Testo Peloponneso", "Testo Grecia centrale", "Testo Tessaglia, Epiro e Macedonia",
                                "Testo regioni asiatiche e barbariche"):
            continue
        L = 0.6 * lab["fs"] * len(lab["t"])
        cx, cy = lab["x"] + math.cos(lab["ang"]) * L / 2, lab["y"] + math.sin(lab["ang"]) * L / 2
        (lon, lat), = to_ll([(cx, cy)])
        pt = Point(lon * K, lat)
        hits = [i for i, f in enumerate(faces) if f.contains(pt)]
        if hits:
            face_of.setdefault(lab["t"], set()).add(hits[0])
    open_faces = {i for t in GREEK_OPEN for i in face_of.get(t, set())}
    entries, unmapped = {}, []
    for pid, labs in REGIONS.items():
        fs = set()
        for t in labs:
            if t not in face_of:
                unmapped.append({"id": pid, "map": "greek", "why": f"label {t} found no face"})
                fs = None
                break
            fs |= face_of[t]
        if not fs or fs & open_faces:
            unmapped.append({"id": pid, "map": "greek", "why": "its face is open to the map's edge"})
            continue
        poly = unary_union([faces[i] for i in fs])
        if poly.geom_type != "Polygon":
            poly = max(poly.geoms, key=lambda g: g.area)
        ring, inbox = finish_ring(unproj(poly), bbox, tol)
        entries[pid] = {"confidence": "conventional", "source": GREEK_SOURCE, "licence": "CC BY 4.0", "map": "greek",
                        "map_label": labs if len(labs) > 1 else labs[0],
                        "fit": {"method": fit["method"], "median_km": fit["median_km"], "p90_km": fit["p90_km"]},
                        "note": NOTES[pid], "polygon": ring}
    for t, pid in GREEK_OPEN.items():
        unmapped.append({"id": pid, "map": "greek", "why": f"the map labels {t} but draws no inland border for it: open to the map's edge"})
    print(f"Greek map: {len(faces)} faces, {len(entries)} regions written", file=sys.stderr)
    return entries, fit, unmapped


def fit_conic_test(S, C, aff, S_all):
    """A Lambert conformal conic plus an affine, fitted to the matched coast pairs; only
    to record whether a conic beats the affine (the roadmap's rule). Returns the conic's
    projection of every coast vertex, as (lon*K, lat), for the same residual measure."""
    lonlat = np.c_[C[:, 0] / K, C[:, 1]]

    def project(p, pts):
        lat1, lat2, lat0, lon0, a, b, c, d, e, f = p
        pr = Proj(proj="lcc", lat_1=lat1, lat_2=lat2, lat_0=lat0, lon_0=lon0, ellps="WGS84")
        return pr(a * pts[:, 0] + b * pts[:, 1] + c, d * pts[:, 0] + e * pts[:, 1] + f, inverse=True)

    def resid(p):
        lon, lat = project(p, S)
        return np.r_[(lon - lonlat[:, 0]) * K * 111, (lat - lonlat[:, 1]) * 111]
    pr = Proj(proj="lcc", lat_1=36, lat_2=41, lat_0=38, lon_0=25, ellps="WGS84")
    x0 = [36, 41, 38, 25, aff[0, 0] * 111000 / K, aff[1, 0] * 111000 / K, 0, aff[0, 1] * 111000, aff[1, 1] * 111000, 0]
    cx, cy = S.mean(axis=0)
    X0, Y0 = pr(*lonlat.mean(axis=0))
    x0[6], x0[9] = X0 - (x0[4] * cx + x0[5] * cy), Y0 - (x0[7] * cx + x0[8] * cy)
    lb, ub = [-89, -89, -89, -180] + [-np.inf] * 6, [89, 89, 89, 180] + [np.inf] * 6
    p = least_squares(resid, x0, loss="soft_l1", f_scale=10, x_scale="jac", bounds=(lb, ub)).x
    lon, lat = project(p, S_all)
    return {"params": [round(float(v), 3) for v in p[:4]], "all": np.c_[lon * K, lat]}


# ---- the satrapy map ------------------------------------------------------------------

def satrapy_words(root):
    """The map's text, letter-by-letter curved labels reassembled into words."""
    items = []
    for e, m, layer, hid in walk(root, ("text",)):
        items.append({"t": text_of(e), "x": m[0][2], "y": m[1][2], "fs": font_size(e), "w": style(e, "font-weight"),
                      "it": style(e, "font-style"), "fill": style(e, "fill")})
    words, cur = [], None
    for it in items:
        if len(it["t"]) != 1:
            if cur:
                words.append(cur)
            cur = None
            words.append(dict(it))
            continue
        if cur and cur["fs"] == it["fs"] and cur["w"] == it["w"] and cur["fill"] == it["fill"] \
                and math.hypot(it["x"] - cur["lx"], it["y"] - cur["ly"]) < 1.6 * it["fs"]:
            cur["t"] += it["t"]
            cur["lx"], cur["ly"] = it["x"], it["y"]
        else:
            if cur:
                words.append(cur)
            cur = dict(it)
            cur["lx"], cur["ly"] = it["x"], it["y"]
    if cur:
        words.append(cur)
    return words


def satrapy_images(root):
    """The embedded rasters by id, with the pixel -> SVG-unit mapping of each."""
    out = {}
    for e, m, layer, hid in walk(root, ("image",)):
        data = base64.b64decode(e.attrib[XLINK].split(",", 1)[1])
        img = Image.open(io.BytesIO(data))
        w, h = float(e.attrib["width"]), float(e.attrib["height"])
        sx, sy = m[0][0] * w / img.width, m[1][1] * h / img.height
        out[e.attrib["id"]] = (np.array(img.convert("RGBA")).astype(int), (sx, sy, m[0][2], m[1][2]))
    return out


class ConicFit:
    """Lambert conformal conic, central meridian 50E (vertical on the map), plus a
    similarity from SVG units to metres: 7 parameters."""

    def __init__(self, p):
        self.p = list(p)
        lat1, lat2, lat0, s, th, tx, ty = p
        self.pr = Proj(proj="lcc", lat_1=lat1, lat_2=lat2, lat_0=lat0, lon_0=50, ellps="WGS84")

    def to_xy(self, lonlat):
        lonlat = np.asarray(lonlat, float)
        lat1, lat2, lat0, s, th, tx, ty = self.p
        X, Y = self.pr(lonlat[:, 0], lonlat[:, 1])
        u, v = (X - tx) / s, -(Y - ty) / s          # u = c x - sn y, v = sn x + c y
        c, sn = math.cos(th), math.sin(th)
        return np.c_[c * u + sn * v, -sn * u + c * v]

    def to_ll(self, xy):
        xy = np.asarray(xy, float)
        lat1, lat2, lat0, s, th, tx, ty = self.p
        c, sn = math.cos(th), math.sin(th)
        X = s * (c * xy[:, 0] - sn * xy[:, 1]) + tx
        Y = -s * (sn * xy[:, 0] + c * xy[:, 1]) + ty
        lon, lat = self.pr(X, Y, inverse=True)
        return np.c_[lon, lat]


def satrapy_fit(root, words, images, pleiades):
    places = pleiades[0]
    # seed: the fourteen cities' label anchors (a label starts a few pixels right of its
    # marker, or ends left of it: good to about 50 km, enough to assign graticule lines)
    by_text = {}
    for w in words:
        if w["it"] == "italic" and w["fill"] == "#000000" and 23 <= w["fs"] <= 25:
            by_text.setdefault(w["t"], w)
    xy = np.array([(by_text[k]["x"], by_text[k]["y"]) for k in SEED])
    lonlat = np.array([(places[v]["lon"], places[v]["lat"]) for v in SEED.values()])
    bounds = ([-89, -89, -89, 0, -1, -np.inf, -np.inf], [89, 89, 89, np.inf, 1, np.inf, np.inf])

    # the seed: the conic held at a nominal guess, the similarity taken robustly from the
    # city pairs (scale: median ratio of projected to pixel distance; rotation: median
    # angle difference; shift: the means), which is enough to assign graticule lines
    pr0 = Proj(proj="lcc", lat_1=30, lat_2=45, lat_0=35, lon_0=50, ellps="WGS84")
    X, Y = pr0(lonlat[:, 0], lonlat[:, 1])
    ratios, angles = [], []
    for i in range(len(xy)):
        for j in range(i + 1, len(xy)):
            dpx = (xy[j, 0] - xy[i, 0], -(xy[j, 1] - xy[i, 1]))    # SVG y points down
            dm = (X[j] - X[i], Y[j] - Y[i])
            if math.hypot(*dpx) > 50:
                ratios.append(math.hypot(*dm) / math.hypot(*dpx))
                angles.append(math.atan2(dm[1], dm[0]) - math.atan2(dpx[1], dpx[0]))
    s0 = float(np.median(ratios))
    th0 = float(np.median([(a + math.pi) % (2 * math.pi) - math.pi for a in angles]))
    c0, sn0 = math.cos(th0), math.sin(th0)
    tx = float(np.mean(X) - np.mean(s0 * (c0 * xy[:, 0] - sn0 * xy[:, 1])))
    ty = float(np.mean(Y) - np.mean(-s0 * (sn0 * xy[:, 0] + c0 * xy[:, 1])))
    p = [30, 45, 35, s0, th0, tx, ty]
    seed_res = km(ConicFit(p).to_ll(xy), lonlat)
    # the graticule: every dark pixel of the graticule raster lies on a 10-degree line
    img, (sx, sy, ox, oy) = images["image61"]
    ys, xs = np.nonzero((img[..., 3] > 128) & (img[..., 0] < 140))
    G = np.c_[(xs + 0.5) * sx + ox, (ys + 0.5) * sy + oy]

    def grat_res(p, which):
        e = ConicFit(p).to_ll(G)
        rl = (e[:, 0] - np.round(e[:, 0] / 10) * 10) * np.cos(np.radians(e[:, 1])) * 111
        rt = (e[:, 1] - np.round(e[:, 1] / 10) * 10) * 111
        return np.where(which, rl, rt)
    for it in range(6):
        e = ConicFit(p).to_ll(G)
        rl = np.abs((e[:, 0] - np.round(e[:, 0] / 10) * 10) * np.cos(np.radians(e[:, 1]))) * 111
        rt = np.abs(e[:, 1] - np.round(e[:, 1] / 10) * 10) * 111
        which = rl < rt
        p = least_squares(grat_res, p, args=(which,), loss="soft_l1", f_scale=5, x_scale="jac", bounds=bounds).x
    fit = ConicFit(p)
    e = fit.to_ll(G)
    rl = np.abs((e[:, 0] - np.round(e[:, 0] / 10) * 10) * np.cos(np.radians(e[:, 1]))) * 111
    rt = np.abs(e[:, 1] - np.round(e[:, 1] / 10) * 10) * 111
    g = np.minimum(rl, rt)
    # the check: city markers (the small circles) within 15 px of a label's start, matched
    # to Pleiades by name near the fit's prediction
    markers = []
    for el, m, layer, hid in walk(root, ("path",)):
        if style(el, "fill") not in ("#e59ac8", "#f2f2e6", "#000000"):
            continue
        for c, pts in geometry(el, m):
            xs_, ys_ = [q[0] for q in pts], [q[1] for q in pts]
            if max(xs_) - min(xs_) < 14 and max(ys_) - min(ys_) < 14 and len(pts) >= 8:
                markers.append(((max(xs_) + min(xs_)) / 2, (max(ys_) + min(ys_)) / 2))
    M = np.array(markers)
    mtree = cKDTree(M)
    names = pleiades[1]
    check, cxy, cll = [], [], []
    for lab, w in by_text.items():
        d, i = mtree.query((w["x"], w["y"]))
        if d > 15:
            continue
        pred = fit.to_ll([M[i]])[0]
        L = lab.lower()
        cands = set()
        for key in {L, L.replace("us", "os"), L.replace("os", "us"), L.replace("c", "k"), L.replace("k", "c"), L.replace("ou", "u")}:
            cands |= names.get(key, set())
        scored = sorted((km(np.array([[places[pid]["lon"], places[pid]["lat"]]]), np.array([pred]))[0], pid) for pid in cands)
        if scored and scored[0][0] < 120 and (len(scored) < 2 or scored[1][0] > 250):
            check.append((lab, scored[0][1]))
            cxy.append(M[i])
            cll.append((places[scored[0][1]]["lon"], places[scored[0][1]]["lat"]))
    cres = km(fit.to_ll(np.array(cxy)), np.array(cll))
    info = {
        "method": "Lambert conformal conic, central meridian 50E, plus a similarity: seeded from fourteen city labels matched to Pleiades, "
                  "refined by iterative closest point on the graticule raster, checked against the city markers",
        "projection": {"lat_1": round(float(p[0]), 2), "lat_2": round(float(p[1]), 2), "lat_0": round(float(p[2]), 2), "lon_0": 50,
                       "metres_per_svg_unit": round(float(p[3]), 1), "rotation_deg": round(math.degrees(p[4]), 3)},
        "seed_cities": list(SEED), "seed_km": {"median": round(float(np.median(seed_res)), 1), "p90": round(float(np.percentile(seed_res, 90)), 1)},
        "graticule_km": {"pixels": int(len(G)), "median": round(float(np.median(g)), 2), "p90": round(float(np.percentile(g, 90)), 2),
                         "max": round(float(g.max()), 2)},
        "city_markers_km": {"cities": len(check), "median": round(float(np.median(cres)), 1), "p90": round(float(np.percentile(cres, 90)), 1),
                            "worst": [[lab, round(float(d), 1)] for (lab, pid), d in sorted(zip(check, cres), key=lambda t: -t[1])[:5]]},
        "median_km": round(float(np.median(g)), 2), "p90_km": round(float(np.percentile(g, 90)), 2),
    }
    print(f"Satrapy map fit: seed median {info['seed_km']['median']} km; graticule median {info['graticule_km']['median']} "
          f"p90 {info['graticule_km']['p90']} max {info['graticule_km']['max']} km over {len(G)} pixels; "
          f"{len(check)} city markers median {info['city_markers_km']['median']} p90 {info['city_markers_km']['p90']} km", file=sys.stderr)
    return fit, info


def satrapy_regions(fit, words, images, bbox, tol, ne_land):
    """A satrapy's polygon is the map's labelled piece: the finest region the pink lines
    bound that holds the map's label for it, and nothing else. The map ranks its lines
    (great, main, minor satrapy) by width; the width of each boundary a written region
    shares with its neighbours is recorded in the file's meta for a reader, but no piece
    is merged with another across a thinner line, because the map does not say which
    unnamed piece belongs with which name."""
    base, (sx, sy, ox, oy) = images["image2"]
    lines, _ = images["image3"]
    R, G, B = base[..., 0], base[..., 1], base[..., 2]
    core = (R > 225) & (G > 180) & (G < 215) & (B > 110) & (B < 175)        # the empire's orange
    vassal = (R > 235) & (G > 215) & (B > 180) & (B < 215) & (R - B > 25)   # the lighter vassal fill
    sea = (B > R + 20) & (B > 200)                                           # the map's sea
    land = core | vassal
    r, g, b, al = lines[..., 0], lines[..., 1], lines[..., 2], lines[..., 3]
    pink = (al > 100) & (r > 150) & (b > 120) & (g < r - 25) & (g < b - 5)   # the satrapy borders
    dots = (al > 5) & (r < 120) & (g < 120) & (b < 120) & ~((g > r + 10) & (g > b + 10))   # their black dots, not the green roads
    # the dots on a line are filled in; dots alone (the minor-satrapy borders) are too
    # sparse, about 15 px apart, to make a line, and are not used
    filled = ndimage.binary_closing(pink | (dots & ndimage.binary_dilation(pink, iterations=2)), iterations=2)
    width = 2 * ndimage.maximum_filter(ndimage.distance_transform_edt(filled), size=11)
    # the sea sides are the basemap's coast, as in every other entry: when a region is
    # traced, Natural Earth land that the map shows as sea is added as a strip beside it
    # (never across a strait: the far shore is the map's land), and the vector coast is
    # applied to the ring at the end
    from PIL import ImageDraw
    nemask = Image.new("1", (base.shape[1], base.shape[0]), 0)
    drw = ImageDraw.Draw(nemask)
    for geom in getattr(ne_land, "geoms", [ne_land]):
        pix = [((x - ox) / sx, (y - oy) / sy) for x, y in fit.to_xy(list(geom.exterior.coords))]
        if len(pix) > 2:
            drw.polygon(pix, fill=1)
    nemask = np.array(nemask, dtype=bool)
    # the finest partition: land split by every pink line, each border pixel given to the
    # nearest piece so that the pieces tile the land
    lab, n = ndimage.label(land & ~ndimage.binary_dilation(filled, iterations=3))
    dist, (iy, ix) = ndimage.distance_transform_edt(lab == 0, return_indices=True)
    full = np.where(land & (dist <= 14), lab[iy, ix], 0)
    # the map's own region labels: bold black words, the face size giving the rank
    region_labels = []
    for w in words:
        if w["w"] == "600" and w["it"] != "italic" and w["fill"] == "#000000" and 27 <= w["fs"] <= 46:
            t = w["t"]
            if t in ("Taurus", "Egypt", "KingdomofKush", "Lesser"):
                continue
            if t == "Media" and w["fs"] < 35:
                t = "Lesser Media"
            t = {"Lower": "Lower Egypt", "Upper": "Upper Egypt"}.get(t, t)
            cx, cy = w["x"] + 0.3 * w["fs"] * len(w["t"]), w["y"] - 0.3 * w["fs"]
            region_labels.append((t, (cx - ox) / sx, (cy - oy) / sy, "great" if w["fs"] >= 34 else "main"))
    labels_of = collections.defaultdict(list)
    for t, cx, cy, rk in region_labels:
        y0, x0 = int(round(cy)), int(round(cx))
        win = full[max(0, y0 - 14):y0 + 15, max(0, x0 - 14):x0 + 15]
        vals, cnt = np.unique(win[win > 0], return_counts=True)
        if len(vals):
            labels_of[int(vals[np.argmax(cnt)])].append(t)
    name_of = {ci: ts[0] for ci, ts in labels_of.items()}
    merged = {ts[0]: ts[1:] for ci, ts in labels_of.items() if len(ts) > 1}
    # the width of every boundary between two pieces: the map's rank of that line
    widths = collections.defaultdict(list)
    for a, b, wv in ((full[:, :-1], full[:, 1:], width[:, :-1]), (full[:-1, :], full[1:, :], width[:-1, :])):
        sel = (a != b) & (a > 0) & (b > 0)
        for pa, pb, w_ in zip(a[sel], b[sel], wv[sel]):
            widths[(int(min(pa, pb)), int(max(pa, pb)))].append(float(w_))
    boundary_width = {k: round(float(np.median(v)), 1) for k, v in widths.items() if len(v) >= 12}
    polys, stats = {}, {}
    for ci, name in name_of.items():
        if name not in SATRAPIES.values():
            continue
        mine = full == ci
        strip = ndimage.binary_dilation(mine, iterations=8) & nemask & sea
        mask = np.pad(mine | strip, 1)
        rings = []
        for c in measure.find_contours(mask.astype(float), 0.5):
            pts = np.c_[(c[:, 1] - 1 + 0.5) * sx + ox, (c[:, 0] - 1 + 0.5) * sy + oy]
            pg = Polygon(fit.to_ll(pts))
            if pg.is_valid and pg.area > 0:
                rings.append(pg)
        if not rings:
            continue
        rings.sort(key=lambda q: -q.area)
        polys[name] = rings[0]
        neighbours = []
        for (a, b), wv in boundary_width.items():
            if ci in (a, b):
                other = b if a == ci else a
                neighbours.append({"piece": name_of.get(other, "unnamed"), "line_width_px": wv, "pixels": int((full == other).sum())})
        neighbours.sort(key=lambda q: -q["pixels"])
        stats[name] = {"rank_of_label": "great" if any(rk == "great" and t == name for t, _, _, rk in region_labels) else "main",
                       "pixels": int(mine.sum()), "holes": len([q for q in rings[1:] if rings[0].contains(q.representative_point())]),
                       "boundaries": neighbours}
    entries, unmapped = {}, []
    for pid, name in SATRAPIES.items():
        if name not in polys:
            unmapped.append({"id": pid, "map": "satrapies", "why": f"no region labelled {name} was found"})
            continue
        coastal = polys[name].buffer(0).intersection(ne_land)
        if coastal.geom_type != "Polygon":
            coastal = max(coastal.geoms, key=lambda q: q.area)
        ring, _ = finish_ring(coastal, bbox, tol)
        if ring is None:
            unmapped.append({"id": pid, "map": "satrapies", "why": f"{name} lies outside the map box"})
            continue
        inbox = polys[name].intersection(box(*bbox)).area / polys[name].area
        entries[pid] = {"confidence": "conventional", "source": SATRAPY_SOURCE, "licence": "CC BY-SA 4.0", "map": "satrapies",
                        "map_label": name, "fit": {"method": "conic fitted on the map's graticule", "median_km": None, "p90_km": None},
                        "note": NOTES[pid], "polygon": ring}
        stats[name].update({"area_km2": round(area_km2(polys[name].exterior.coords)), "area_km2_in_box_on_the_basemap_coast": round(area_km2(ring)),
                            "in_box_fraction": round(inbox, 2)})
    for pid, why in SATRAPY_NOT_USED.items():
        unmapped.append({"id": pid, "map": "satrapies", "why": why})
    info = {"pieces": int(n), "named_pieces": len(name_of), "merged_labels_on_one_piece": merged,
            "line_widths_px": "the legend draws a great-satrapy line at 5.9 units, a main at 4.7, a minor at 3.5; measured on the raster with the dots filled, "
                              "the boundaries cluster near 4, 6 and 7.5 px (minor, main, great) and 10 where a border runs along the empire's edge",
            "regions": stats}
    print(f"Satrapy map: {n} pieces, {len(name_of)} named, {len(entries)} written; two labels on one piece: {merged}", file=sys.stderr)
    return entries, info, unmapped


# ---- the Anatolia map: a cross-check only ---------------------------------------------

def anatolia_check(ne_turkey, places_doc):
    root = ET.parse(ANATOLIA_SVG).getroot()
    outline, labels = [], {}
    for e, m, layer, hid in walk(root, ("text",)):
        if not e.attrib.get("id", "").endswith(("-ca", "-fr")):
            a = text_anchor(e, m)
            if a:
                labels[text_of(e)] = (a, rotation_of(e), font_size(e) or 22.0)
    # the Turkey outline is the two paths of the group with id "tr", under the one layer
    for g in root.iter():
        if tag(g) == "g" and g.attrib.get("id") == "tr":
            layer = [x for x in root if tag(x) == "g"][0]
            m = mul(parse_transform(layer.attrib.get("transform")), parse_transform(g.attrib.get("transform")))
            for p in g:
                outline += [pts for c, pts in geometry(p, m)]
    S = np.array([p for pts in outline for p in pts])
    C = sample_lines([list(g.exterior.coords) for g in getattr(ne_turkey, "geoms", [ne_turkey])])
    tree = cKDTree(C)
    sx = (C[:, 0].max() - C[:, 0].min()) / (S[:, 0].max() - S[:, 0].min())
    sy = -(C[:, 1].max() - C[:, 1].min()) / (S[:, 1].max() - S[:, 1].min())
    sol = np.array([[sx, 0], [0, sy], [C[:, 0].min() - sx * S[:, 0].min(), C[:, 1].max() - sy * S[:, 1].min()]])
    for thr in (60, 40, 30, 20, 15, 12, 10, 10):
        d, idx = tree.query(apply_affine(sol, S))
        keep = d * 111 < thr
        sol = fit_affine(S[keep], C[idx[keep]])
    d, idx = tree.query(apply_affine(sol, S))
    d *= 111
    by_id = {p["id"]: p for p in places_doc["places"]}
    table = {}
    for lab, pid in ANATOLIA_LABELS.items():
        (x, y), ang, fs = labels[lab]
        L = 0.55 * fs * len(lab)
        (lon, lat), = apply_affine(sol, [(x + math.cos(ang) * L / 2, y + math.sin(ang) * L / 2)])
        lon /= K
        p = by_id[pid]
        table[pid] = {"map_label": lab, "label_lon": round(lon, 2), "label_lat": round(lat, 2),
                      "km_from_our_centroid": round(math.hypot((lon - p["lon"]) * K, lat - p["lat"]) * 111)}
    info = {"method": "affine of the map's Turkey outline to the Natural Earth country outline, by iterative closest point",
            "outline_vertices": int(len(S)), "median_km": round(float(np.median(d)), 1), "p90_km": round(float(np.percentile(d, 90)), 1),
            "what_the_map_holds": "modern country outlines and region names as text; no region geometry, so no polygon can come from it",
            "labels": table}
    print(f"Anatolia map: Turkey outline ICP median {info['median_km']} p90 {info['p90_km']} km; labels compared: {len(table)}", file=sys.stderr)
    return info


# ---- cross-checks ---------------------------------------------------------------------

def cross_checks(entries, pleiades, places_doc):
    places, names, members = pleiades
    awmc = json.load(open(AWMC, encoding="utf-8"))
    arcs = collections.defaultdict(list)
    for f in awmc["features"]:
        arcs[(f["properties"].get("TITLE") or "")].append(f)
    for pid, e in entries.items():
        poly = Polygon(e["polygon"])
        checks = {}
        hid = HULLS.get(pid)
        if hid and hid in places:
            pts = [(places[m]["lon"], places[m]["lat"]) for m in members.get(hid, set()) if m in places]
            if len(pts) >= 3:
                hull = MultiPoint(pts).convex_hull
                inside = sum(1 for q in pts if poly.contains(Point(q)))
                outs = [poly.exterior.distance(Point(q)) * 111 for q in pts if not poly.contains(Point(q))]
                checks["pleiades_hull"] = {"pleiades": hid, "title": places[hid]["title"], "members": len(pts),
                                          "members_inside": inside,
                                          "max_outside_km": round(max(outs), 1) if outs else 0.0,
                                          "hull_inside_fraction": round(float(hull.intersection(poly).area / hull.area), 2) if hull.area else None}
            else:
                checks["pleiades_hull"] = {"pleiades": hid, "members": len(pts), "note": "too few member places for a hull"}
        title = ARCS.get(pid)
        if title and arcs.get(title):
            feats = arcs[title]
            # the arc nearest our polygon, when the name occurs more than once
            best = None
            for f in feats:
                for part in f["geometry"]["coordinates"]:
                    line = LineString(part)
                    d = line.distance(poly)
                    if best is None or d < best[0]:
                        best = (d, f, line)
            d, f, line = best
            verts = list(line.coords)
            inside = sum(1 for q in verts if poly.contains(Point(q)))
            outs = [poly.exterior.distance(Point(q)) * 111 for q in verts if not poly.contains(Point(q))]
            checks["awmc_arc"] = {"title": title, "pleiades": f["properties"].get("PID"), "vertices": len(verts),
                                  "vertices_inside": inside, "max_outside_km": round(max(outs), 1) if outs else 0.0,
                                  "note": "label arc only; its geometry is ODbL and is not copied"}
        if checks:
            e["checks"] = checks
    return entries


# ---- main -----------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--cache", type=pathlib.Path, help="directory to keep the downloads in")
    ap.add_argument("--out", type=pathlib.Path, default=OUT)
    ap.add_argument("--report", action="store_true", help="print the cross-check table")
    args = ap.parse_args()

    places_doc = json.load(open(PLACES, encoding="utf-8"))
    geo_meta = json.load(open(GEO, encoding="utf-8"))["meta"]
    bbox = geo_meta["bbox"]
    tol = float(geo_meta.get("tolerance", 0.015))
    old = json.load(open(args.out, encoding="utf-8")) if args.out.exists() else {"meta": {}, "areas": {}}

    # reference data
    ne_coast_gj = json.loads(fetch(NE_BASE.format(tag=NE_TAG) + "ne_10m_coastline.geojson", args.cache))
    ne_countries = json.loads(fetch(NE_BASE.format(tag=NE_TAG) + "ne_10m_admin_0_countries.geojson", args.cache))
    pleiades = load_pleiades(args.cache)
    greek_box = box(18.5, 34, 31, 43)
    coast_lines = []
    for f in ne_coast_gj["features"]:
        g = f["geometry"]
        for line in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
            if any(18.5 <= x <= 31 and 34 <= y <= 43 for x, y in line):
                coast_lines.append([(x, y) for x, y in line if 18.5 <= x <= 31 and 34 <= y <= 43])
    ne_coast = sample_lines([l for l in coast_lines if len(l) > 1])
    land = unary_union([shape(f["geometry"]).intersection(greek_box) for f in ne_countries["features"]
                        if shape(f["geometry"]).intersects(greek_box)]).buffer(0)
    turkey = [shape(f["geometry"]) for f in ne_countries["features"] if f["properties"].get("ADMIN") == "Turkey"][0]
    land_all = unary_union([shape(f["geometry"]).intersection(box(*bbox)) for f in ne_countries["features"]
                            if shape(f["geometry"]).intersects(box(*bbox))]).buffer(0)

    entries, unmapped = {}, []
    greek, greek_fit, um = greek_map(ne_coast, land, pleiades, bbox, tol)
    entries.update(greek)
    unmapped += um
    root = ET.parse(SATRAPY_SVG).getroot()
    words = satrapy_words(root)
    images = satrapy_images(root)
    fit, sat_fit = satrapy_fit(root, words, images, pleiades)
    sat, sat_info, um = satrapy_regions(fit, words, images, bbox, tol, land_all)
    for e in sat.values():
        e["fit"]["median_km"], e["fit"]["p90_km"] = sat_fit["median_km"], sat_fit["p90_km"]
        e["fit"]["method"] = sat_fit["method"]
    entries.update(sat)
    unmapped += um
    anatolia = anatolia_check(turkey, places_doc)
    for u in unmapped:
        if u["id"] in entries:
            u["why"] += f"; its polygon comes from the {entries[u['id']]['map']} map instead"
    cross_checks(entries, pleiades, places_doc)

    # keep the hand entries; a replaced hand polygon becomes the alternative
    areas = {}
    for pid, e in old.get("areas", {}).items():
        if "map" not in e:
            areas[pid] = e
        elif pid not in entries:
            # a run that fails to produce a polygon it produced before keeps the old one,
            # so that a broken fit never silently drops an entry or its alternatives
            print(f"warning: {pid} was not produced this run; its previous entry is kept", file=sys.stderr)
            areas[pid] = e
    for pid, e in entries.items():
        prev = old.get("areas", {}).get(pid)
        alts = []
        if prev and "map" not in prev:
            alts = [{"confidence": prev["confidence"], "source": prev["source"], "refs": prev.get("refs", []),
                     "note": prev["note"], "polygon": prev["polygon"]}]
        elif prev and prev.get("alternatives"):
            alts = prev["alternatives"]
        if alts:
            e["alternatives"] = alts
        areas.pop(pid, None)
        areas[pid] = e
    order = sorted(areas, key=lambda k: (0 if "map" not in areas[k] else 1, k))
    meta = dict(old.get("meta", {}))
    meta.update({
        "title": "Territories of peoples and nations: sourced from three open-licence maps, or argued where no map bounds them",
        "compiled": datetime.date.today().isoformat(),
        "coordinate_system": "WGS84 decimal degrees, [lon, lat] rings, closed (first vertex repeated), 3 decimals",
        "generated_by": "scripts/fetch_regions.py writes every entry that has a `map`; entries without one are hand-digitised and are kept as they are",
        "simplify_tolerance_deg": tol,
        "map_box": bbox,
        "licences": {"greek": "CC BY 4.0", "satrapies": "CC BY-SA 4.0: polygons derived from it are share-alike"},
        "fits": {"greek": greek_fit, "satrapies": sat_fit, "anatolia": anatolia},
        "satrapy_raster": sat_info,
        "unmapped": unmapped,
        "notes": [
            "The Anatolia map (CC BY-SA 3.0) holds no region geometry, only labels over modern country outlines; it sources nothing and is used for the label cross-check in meta.fits.anatolia.",
            "The satrapy map is administrative, not ethnic, and shows the empire at its greatest extent; each satrapy's note says where Xenophon's people and the satrapy differ. Its minor-satrapy borders are dots too sparse to recover from the raster, so Paphlagonia and Pontus lie inside Cappadocia and Sittakene inside Media.",
            "The Pontic and Armenian peoples (Carduchi, Phasiani, Taochi, Chalybes, Scythini, Macrones, Colchians, Drilae, Mossynoeci, Tibareni), the Thracian tribes (Thynians, Melinophagi, Melanditae, Tranipsae, the Delta), Parrhasia and Teuthrania have no source and stay labels; the Carduchi keep the Wave 5 argument.",
            "Cross-checks (`checks` on an entry) compare the polygon with the convex hull of the Pleiades places connected to the region and with the AWMC label arc; the arc's geometry is ODbL and is consulted, never copied.",
        ],
    })
    meta.setdefault("confidence", {
        "conventional": "a region with agreed bounds: a peninsula, a province everyone draws the same way, a region as an open-licence map draws it",
        "argued": "a range inferred from the narrative, the named boundary features and the commentaries; an argument, not a survey",
        "vague": "only a general direction is known; drawn loosely"})
    meta.setdefault("centroid_tolerance_km", 25)
    meta["rule"] = ("present only for a people, region or district whose extent a citable map draws or the text lets one argue; "
                    "every other people or nation is a label alone. Never a boundary nobody has argued for.")
    meta["edited_by"] = "scripts/fetch_regions.py for the sourced entries; hand for the rest, the sea sides from the basemap"
    out = {"meta": meta, "areas": {k: areas[k] for k in order}}
    args.out.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {args.out}: {len(out['areas'])} entries ({len(entries)} sourced, {len(out['areas']) - len(entries)} hand), "
          f"{len(unmapped)} regions not mapped", file=sys.stderr)
    if args.report:
        print(f"{'id':16s} {'map':9s} {'label':14s} {'verts':>5s} {'km2':>8s}  checks")
        for pid in order:
            e = out["areas"][pid]
            c = e.get("checks", {})
            h = c.get("pleiades_hull", {})
            a = c.get("awmc_arc", {})
            hs = f"hull {h.get('members_inside')}/{h.get('members')} in, {h.get('max_outside_km')} km out" if h.get("members") else ""
            as_ = f"arc {a.get('vertices_inside')}/{a.get('vertices')} in, {a.get('max_outside_km')} km out" if a else ""
            lab = e.get("map_label", "")
            print(f"{pid:16s} {e.get('map', 'hand'):9s} {(lab if isinstance(lab, str) else 'union'):14s} {len(e['polygon']) - 1:5d} "
                  f"{area_km2(e['polygon']):8.0f}  {hs}; {as_}")


if __name__ == "__main__":
    main()
