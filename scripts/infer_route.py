#!/usr/bin/env python3
"""Infer the line of march leg by leg (Wave 8): a least-cost path over the DEM between
each pair of stages, with the water impassable, the rivers priced by discharge, the
Roman roads as an attractor that is tested rather than assumed, and the text's clues
as constraints. Writes data/route.json.

    python3 scripts/infer_route.py                 # every leg, with and without roads
    python3 scripts/infer_route.py --legs 31 32    # a few legs, for trying things
    python3 scripts/infer_route.py --neighbours 8  # faster, coarser

Inputs: data/raw/etopo2022_15s_box.tif (the DEM), data/terrain_mask.png (the water
mask Wave 7 derived from vectors), data/raw/hydrorivers_v10_box.geojson.gz (reaches
with mean discharge), data/raw/itinere_roads_2024_box.geojson.gz (roads of c. AD 150),
data/geo.json (the named river stems, for the bank and corridor constraints),
data/places.json (the stages) and data/legs.json (the legs and their constraints).
Needs numpy, scipy, tifffile, Pillow and shapely (requirements.txt).

The method, which docs/DECISIONS.md describes for a reader who wants to reproduce it:

  Cost. On a window around each leg (the bounding box of its endpoints and via points
  padded by 40 % and at least 30 km), every cell is a node and every cell has edges
  to its 16 neighbours (the 8 adjacent and the 8 knight's moves, so that the path can
  take 22.5-degree headings). The cost of an edge is walking time in hours by Tobler's
  hiking function on the slope in the direction of travel, v = 6 exp(-3.5 |s + 0.05|)
  km/h, over the horizontal distance between the two cell centres: anisotropic, since
  the slope is signed. Water cells (the mask) have no edges. A HydroRIVERS reach is a
  linear barrier drawn one cell wide and priced by its mean discharge: free below
  RIVER_FREE m3/s, a time penalty of RIVER_PENALTY_H + Q / RIVER_PENALTY_PER hours on
  entering its cells above it, impassable above RIVER_BLOCK m3/s except within
  CROSSING_KM of a via point, of an endpoint that is a river place (a river place is
  a crossing by construction) or of an endpoint that itself sits on such a reach,
  which Thapsacus and Corsote do. Roads are attractors: the cells within ROAD_KM
  of an Itiner-e segment multiply the time by ROAD_FACTOR[type, certainty], below one,
  Certain main roads lowest. Every leg is run with and without the attractor, and the
  file records whether and how far the path moved.

  Constraints from data/legs.json. `bank` masks the cells on the wrong side of the
  named river (the river oriented along the leg; "the Euphrates on the right" is the
  left side of the oriented line); `avoid` masks a polygon; `corridor` multiplies the
  time by 1 + CORRIDOR_SLOPE (d - max_km) / max_km beyond max_km from the river or
  the coast; `via` chains the search through the points named. A constraint that
  the endpoints themselves violate is dropped and the file says so.

  Search. Dijkstra over the window's directed graph (scipy.sparse.csgraph), exact and
  deterministic. A window over MAX_CELLS cells is coarsened to 30 arc-seconds (block
  mean of the DEM, majority of the mask) and the file says so.

  Sea legs. The shortest water path between the water cells nearest the two stages,
  over the mask, the distance multiplied by the coast corridor factor where the text
  implies coasting. A mixed leg gets both paths.

  Confidence. `uncertain` when an endpoint's coord_confidence is low or region (a
  representative centroid is not a point the army is known to have reached), when the
  implied kilometres per parasang fall outside PARASANG_DISAGREE, or when no path
  exists (then the chord is kept and said so); else `attested` when data/legs.json
  names the road, pass, valley or crossing the path follows; else `inferred`.

Not modelled, on purpose: marsh, desert going, season and snow, the baggage train,
and anything a commentary says. Parasangs are a diagnostic, not a target.
"""

import argparse
import datetime
import gzip
import json
import math
import platform
import sys
import time

import numpy as np
import scipy
import scipy.ndimage
import scipy.sparse
import scipy.sparse.csgraph
import shapely
import tifffile
import PIL
from PIL import Image, ImageDraw
from shapely.geometry import box

import common

DEM = common.ROOT / "data" / "raw" / "etopo2022_15s_box.tif"
HYDRORIVERS = common.ROOT / "data" / "raw" / "hydrorivers_v10_box.geojson.gz"
ROADS = common.ROOT / "data" / "raw" / "itinere_roads_2024_box.geojson.gz"
LEGS = common.DATA_DIR / "legs.json"
OUT = common.DATA_DIR / "route.json"

# ---- the parameters, all recorded in route.json meta ------------------------------------
PAD_FRACTION = 0.40          # window padding, share of the leg's extent
PAD_MIN_KM = 30.0            # and at least this
SAIL_PAD_FRACTION = 1.0      # sea legs need room to go round headlands and through straits
SAIL_PAD_MIN_KM = 60.0
MAX_CELLS = 1_500_000        # above this the window is coarsened to 30 arc-seconds
NEIGHBOURS = 16              # 8 adjacent plus 8 knight's moves
TOBLER_A, TOBLER_B, TOBLER_C = 6.0, 3.5, 0.05
RIVER_FREE = 10.0            # m3/s: below this a reach costs nothing
RIVER_BLOCK = 300.0          # m3/s: at or above this a reach cannot be crossed except at a crossing
RIVER_PENALTY_H = 1.0        # hours to cross a reach between the two, plus
RIVER_PENALTY_PER = 100.0    # one more hour per this many m3/s
CROSSING_KM = 3.0            # a via point or a river-place endpoint allows a crossing within this
ROAD_KM = 1.0                # cells within this of a road segment take the factor
ROAD_FACTOR = {("Main Road", "Certain"): 0.60, ("Secondary Road", "Certain"): 0.70,
               ("Main Road", "Conjectured"): 0.80, ("Secondary Road", "Conjectured"): 0.85,
               ("Main Road", "Hypothetical"): 0.95, ("Secondary Road", "Hypothetical"): 0.95}
CORRIDOR_SLOPE = 4.0         # time factor grows by this per corridor width beyond the corridor
BANK_EXEMPT_KM = 2.0         # cells this close to the river line are not sided (a river place sits on it)
SNAP_KM = 6.0                # an endpoint on a water cell is routed from the nearest land cell within this
SEA_SNAP_KM = 25.0           # a harbour (or an inland stage of a mixed leg) is routed from the nearest water cell within this
SIMPLIFY_DEG = 0.003         # the basemap's fine tolerance
PARASANG_RANGE = (4.5, 6.5)  # km per parasang: outside this is flagged
PARASANG_DISAGREE = (2.5, 8.0)   # outside this the diagnostics disagree with the text: uncertain
MOVED_KM = 1.0               # the road attractor "moved" a path when the paths differ by more than this
UNCERTAIN_CONFIDENCE = {"low", "region"}

K = common.K
EARTH_KM_PER_DEG = 111.32


def offsets(n):
    base = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]
    if n == 16:
        base += [(-2, -1), (-2, 1), (2, -1), (2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2)]
    return base


def haversine_km(lon1, lat1, lon2, lat2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(a))


def polyline_km(pts):
    return sum(haversine_km(a[0], a[1], b[0], b[1]) for a, b in zip(pts, pts[1:]))


# ---- the inputs -----------------------------------------------------------------------

class Terrain:
    def __init__(self, ctx):
        with tifffile.TiffFile(DEM) as t:
            page = t.pages[0]
            tie, scale = page.tags["ModelTiepointTag"].value, page.tags["ModelPixelScaleTag"].value
            self.z = page.asarray()
        self.h, self.w = self.z.shape
        self.x0, self.y1 = float(tie[3]), float(tie[4])
        self.cell = float(scale[0])
        self.bbox = [self.x0, self.y1 - self.h * self.cell, self.x0 + self.w * self.cell, self.y1]
        if [round(v, 6) for v in self.bbox] != ctx.geo["meta"]["bbox"]:
            raise SystemExit(f"the DEM covers {self.bbox}, geo.json {ctx.geo['meta']['bbox']}")
        mw, mh, rows = ctx.mask
        if (mw, mh) != (self.w, self.h):
            raise SystemExit("the mask and the DEM differ in size; re-run scripts/fetch_terrain.py")
        packed = np.frombuffer(b"".join(rows), dtype=np.uint8).reshape(mh, -1)
        self.land = np.unpackbits(packed, axis=1)[:, :mw].astype(bool)

    def col(self, lon):
        return (lon - self.x0) / self.cell

    def row(self, lat):
        return (self.y1 - lat) / self.cell

    def lon(self, col):
        return self.x0 + (col + 0.5) * self.cell

    def lat(self, row):
        return self.y1 - (row + 0.5) * self.cell


def load_lines(path, key_props):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        feats = json.load(f)["features"]
    out = []
    for f in feats:
        g = f["geometry"]
        if g["type"] == "LineString":
            lines = [g["coordinates"]]
        elif g["type"] == "MultiLineString":
            lines = g["coordinates"]
        elif g["type"] == "GeometryCollection":
            lines = [x["coordinates"] for x in g["geometries"] if x["type"] == "LineString"]
        else:
            continue   # a point is not a line
        props = {k: f["properties"].get(k) for k in key_props}
        for l in lines:
            if len(l) > 1:
                out.append((props, [(c[0], c[1]) for c in l]))
    return out


# ---- the window -----------------------------------------------------------------------

class Window:
    """A rectangle of the DEM, at the DEM's resolution or coarsened by a block."""

    def __init__(self, terrain, lon0, lat0, lon1, lat1, block):
        t = terrain
        c0 = max(0, int(math.floor(t.col(lon0))))
        c1 = min(t.w, int(math.ceil(t.col(lon1))))
        r0 = max(0, int(math.floor(t.row(lat1))))
        r1 = min(t.h, int(math.ceil(t.row(lat0))))
        if block > 1:
            c0 -= c0 % block
            r0 -= r0 % block
            c1 -= (c1 - c0) % block
            r1 -= (r1 - r0) % block
        self.c0, self.r0, self.block = c0, r0, block
        z = t.z[r0:r1, c0:c1].astype(np.float32)
        land = t.land[r0:r1, c0:c1]
        if block > 1:
            h, w = z.shape
            z = z.reshape(h // block, block, w // block, block).mean(axis=(1, 3))
            land = land.reshape(h // block, block, w // block, block).mean(axis=(1, 3)) >= 0.5
        self.z, self.land = z, land
        self.h, self.w = z.shape
        self.cell = t.cell * block
        self.lon0 = t.x0 + c0 * t.cell
        self.lat1 = t.y1 - r0 * t.cell
        self.lon1 = self.lon0 + self.w * self.cell
        self.lat0 = self.lat1 - self.h * self.cell
        lat = self.lat1 - (np.arange(self.h) + 0.5) * self.cell
        self.celly_km = self.cell * EARTH_KM_PER_DEG
        self.cellx_km = (self.cell * EARTH_KM_PER_DEG * np.cos(np.radians(lat))).astype(np.float32)

    def cell_of(self, lon, lat):
        c = int((lon - self.lon0) / self.cell)
        r = int((self.lat1 - lat) / self.cell)
        return min(max(r, 0), self.h - 1), min(max(c, 0), self.w - 1)

    def lonlat(self, r, c):
        return self.lon0 + (c + 0.5) * self.cell, self.lat1 - (r + 0.5) * self.cell

    def raster_lines(self, lines, width_px=1, mode="F", reduce_max=True):
        """Draw polylines into an array in cell space: value per line, the larger wins."""
        img = Image.new(mode, (self.w, self.h), 0)
        draw = ImageDraw.Draw(img)
        for value, pts in sorted(lines, key=lambda x: x[0]):
            xy = [((x - self.lon0) / self.cell, (self.lat1 - y) / self.cell) for x, y in pts]
            if any(0 <= x <= self.w and 0 <= y <= self.h for x, y in xy) or len(xy) > 1:
                draw.line(xy, fill=value, width=width_px)
        return np.asarray(img)

    def km_grid(self):
        """Distance transform sampling in km: (row km, column km at the window's middle)."""
        return (self.celly_km, float(self.cellx_km[self.h // 2]))


# ---- the cost surface and the search ---------------------------------------------------

def tobler_hours(dist_km, dz_m):
    s = dz_m / (dist_km * 1000.0)
    v = TOBLER_A * np.exp(-TOBLER_B * np.abs(s + TOBLER_C))
    return dist_km / v


def between(arr, dr, dc, r0, r1, c0, c1, how):
    """For a diagonal or knight's move, the cells the move passes between or through,
    combined with `how` (np.minimum for 'both must', np.maximum for 'either'): a
    diagonal step passes between its two side cells, a knight's move through two."""
    if abs(dr) + abs(dc) == 2 and dr and dc:
        cells = [(dr, 0), (0, dc)]
    elif abs(dr) + abs(dc) == 3:
        cells = [(dr // 2, 0), (dr // 2, dc)] if abs(dr) == 2 else [(0, dc // 2), (dr, dc // 2)]
    else:
        return None
    out = None
    for a, b in cells:
        v = arr[r0 + a:r1 + a, c0 + b:c1 + b]
        out = v if out is None else how(out, v)
    return out


def build_graph(win, allowed, river_q, crossing_ok, road_factor, corridor_factor, nbrs):
    """The directed graph of the window as a CSR matrix of hours. allowed: cells a march
    may stand on; river_q: discharge of the reach drawn through a cell (0 elsewhere);
    crossing_ok: cells where a blocking river may be entered; road_factor and
    corridor_factor: per-cell multipliers applied on entering a cell."""
    H, W = win.h, win.w
    idx = np.arange(H * W, dtype=np.int64).reshape(H, W)
    rows, cols, data = [], [], []
    for dr, dc in offsets(nbrs):
        r0, r1 = max(0, -dr), H - max(0, dr)
        c0, c1 = max(0, -dc), W - max(0, dc)
        if r1 <= r0 or c1 <= c0:
            continue
        src = idx[r0:r1, c0:c1]
        dst = idx[r0 + dr:r1 + dr, c0 + dc:c1 + dc]
        ok = allowed[r0:r1, c0:c1] & allowed[r0 + dr:r1 + dr, c0 + dc:c1 + dc]
        qs = river_q[r0:r1, c0:c1]
        qd = river_q[r0 + dr:r1 + dr, c0 + dc:c1 + dc]
        # a diagonal step may not slip between two water cells or across a river drawn
        # corner to corner; a knight's move passes through two cells, which must be
        # allowed and are entered like the destination
        mid_ok = between(allowed, dr, dc, r0, r1, c0, c1, np.maximum if abs(dr) + abs(dc) == 2 else np.minimum)
        if mid_ok is not None:
            ok &= mid_ok
        mid_q = between(river_q, dr, dc, r0, r1, c0, c1, np.minimum if abs(dr) + abs(dc) == 2 else np.maximum)
        if mid_q is not None:
            qd = np.maximum(qd, mid_q)
        entering = (qd >= RIVER_FREE) & (qs < qd)
        blocked = entering & (qd >= RIVER_BLOCK) & ~crossing_ok[r0 + dr:r1 + dr, c0 + dc:c1 + dc]
        ok &= ~blocked
        if not ok.any():
            continue
        cx = win.cellx_km[r0:r1][:, None]
        dist = np.sqrt((dc * cx) ** 2 + (dr * win.celly_km) ** 2).astype(np.float32)
        dist = np.broadcast_to(dist, src.shape)
        dz = win.z[r0 + dr:r1 + dr, c0 + dc:c1 + dc] - win.z[r0:r1, c0:c1]
        hours = tobler_hours(dist, dz)
        hours = hours * road_factor[r0 + dr:r1 + dr, c0 + dc:c1 + dc] * corridor_factor[r0 + dr:r1 + dr, c0 + dc:c1 + dc]
        penalty = np.where(entering & (qd < RIVER_BLOCK), RIVER_PENALTY_H + qd / RIVER_PENALTY_PER, 0.0)
        penalty = np.where(entering & (qd >= RIVER_BLOCK), RIVER_PENALTY_H + qd / RIVER_PENALTY_PER, penalty)
        hours = hours + penalty
        rows.append(src[ok])
        cols.append(dst[ok])
        data.append(hours[ok].astype(np.float64))
    n = H * W
    if not rows:
        return scipy.sparse.csr_matrix((n, n))
    g = scipy.sparse.csr_matrix((np.concatenate(data), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n))
    return g


def sea_graph(win, water, coast_factor, nbrs):
    H, W = win.h, win.w
    idx = np.arange(H * W, dtype=np.int64).reshape(H, W)
    rows, cols, data = [], [], []
    for dr, dc in offsets(nbrs):
        r0, r1 = max(0, -dr), H - max(0, dr)
        c0, c1 = max(0, -dc), W - max(0, dc)
        if r1 <= r0 or c1 <= c0:
            continue
        src = idx[r0:r1, c0:c1]
        dst = idx[r0 + dr:r1 + dr, c0 + dc:c1 + dc]
        ok = water[r0:r1, c0:c1] & water[r0 + dr:r1 + dr, c0 + dc:c1 + dc]
        mid_ok = between(water, dr, dc, r0, r1, c0, c1, np.maximum if abs(dr) + abs(dc) == 2 else np.minimum)
        if mid_ok is not None:
            ok &= mid_ok
        if not ok.any():
            continue
        cx = win.cellx_km[r0:r1][:, None]
        dist = np.broadcast_to(np.sqrt((dc * cx) ** 2 + (dr * win.celly_km) ** 2).astype(np.float32), src.shape)
        cost = dist * coast_factor[r0 + dr:r1 + dr, c0 + dc:c1 + dc]
        rows.append(src[ok])
        cols.append(dst[ok])
        data.append(cost[ok].astype(np.float64))
    n = H * W
    return scipy.sparse.csr_matrix((np.concatenate(data), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n))


def shortest(graph, win, a, b):
    """(cells of the path from a to b, cost) or (None, None) when b is unreachable."""
    src = a[0] * win.w + a[1]
    dst = b[0] * win.w + b[1]
    dist, pred = scipy.sparse.csgraph.dijkstra(graph, directed=True, indices=src, return_predecessors=True)
    if not np.isfinite(dist[dst]):
        return None, None
    path = []
    cur = dst
    while cur != src:
        path.append(cur)
        cur = pred[cur]
        if cur < 0:
            return None, None
    path.append(src)
    path.reverse()
    return [(p // win.w, p % win.w) for p in path], float(dist[dst])


def nearest_cell(win, r, c, good, max_km):
    """The nearest cell of `good` to (r, c) within max_km, as (r, c, km), or None."""
    cy, cx = win.celly_km, float(win.cellx_km[r])
    n = int(math.ceil(max_km / min(cy, cx))) + 1
    r0, r1 = max(0, r - n), min(win.h, r + n + 1)
    c0, c1 = max(0, c - n), min(win.w, c + n + 1)
    sub = good[r0:r1, c0:c1]
    if not sub.any():
        return None
    rr, cc = np.nonzero(sub)
    d = np.hypot((rr + r0 - r) * cy, (cc + c0 - c) * cx)
    i = int(np.argmin(d))
    if d[i] > max_km:
        return None
    return int(rr[i] + r0), int(cc[i] + c0), float(d[i])


# ---- the constraints -----------------------------------------------------------------

def river_lines(ctx, pid):
    return [r["pts"] for r in ctx.geo["named_rivers"] if r["id"] == pid]


def distance_km_to(win, mask_true):
    """Distance in km from every cell to the nearest True cell of mask_true."""
    if not mask_true.any():
        return np.full(mask_true.shape, np.inf, dtype=np.float32)
    return scipy.ndimage.distance_transform_edt(~mask_true, sampling=win.km_grid()).astype(np.float32)


def bank_allowed(win, lines, side, a_ll, b_ll, near_km):
    """Cells on the allowed side of the river, which is oriented along the leg: the
    river 'on the right' of the marchers means the cells left of the oriented line.
    Returns (allowed mask, ok) where ok says both endpoints are on the allowed side."""
    pts = [p for l in lines for p in l]
    if len(pts) < 2:
        return np.ones((win.h, win.w), dtype=bool), False
    # orient the river along the march: the vertex nearest `from` must come before the one nearest `to`
    px_ = lambda p: (p[0] * K, p[1])
    def nearest_index(ll):
        return min(range(len(pts)), key=lambda i: (pts[i][0] - ll[0]) ** 2 * K * K + (pts[i][1] - ll[1]) ** 2)
    ia, ib = nearest_index(a_ll), nearest_index(b_ll)
    seq = list(range(len(pts)))
    # pieces are separate polylines; use direction from a's nearest vertex to b's nearest vertex
    forward = ia <= ib
    rr, cc = np.mgrid[0:win.h, 0:win.w]
    lon = win.lon0 + (cc + 0.5) * win.cell
    lat = win.lat1 - (rr + 0.5) * win.cell
    X, Y = lon * K, lat
    P = np.array([px_(p) for p in pts], dtype=np.float32)
    # nearest vertex of the river to each cell (brute force in chunks; the river is a few hundred vertices)
    best_d = np.full(X.shape, np.inf, dtype=np.float32)
    best_i = np.zeros(X.shape, dtype=np.int32)
    for i in range(len(P)):
        d = (X - P[i, 0]) ** 2 + (Y - P[i, 1]) ** 2
        closer = d < best_d
        best_d = np.where(closer, d, best_d)
        best_i = np.where(closer, i, best_i)
    # local tangent at the nearest vertex
    nxt = np.clip(best_i + 1, 0, len(P) - 1)
    prv = np.clip(best_i - 1, 0, len(P) - 1)
    tx = P[nxt, 0] - P[prv, 0]
    ty = P[nxt, 1] - P[prv, 1]
    if not forward:
        tx, ty = -tx, -ty
    cross = tx * (Y - P[best_i, 1]) - ty * (X - P[best_i, 0])
    left = cross > 0
    allowed = left if side == "right" else ~left
    # cells close to the river line are not sided: the line is one cell wide and a
    # river place sits on it
    allowed = allowed | (near_km < BANK_EXEMPT_KM)
    ra, ca = win.cell_of(*a_ll)
    rb, cb = win.cell_of(*b_ll)
    ok = bool(allowed[ra, ca] and allowed[rb, cb])
    return allowed, ok


def polygon_mask(win, ring):
    img = Image.new("L", (win.w, win.h), 0)
    ImageDraw.Draw(img).polygon([((x - win.lon0) / win.cell, (win.lat1 - y) / win.cell) for x, y in ring], fill=255)
    return np.asarray(img) > 127


# ---- per leg ---------------------------------------------------------------------------

class Inference:
    def __init__(self, ctx, nbrs):
        self.ctx = ctx
        self.nbrs = nbrs
        self.terrain = Terrain(ctx)
        self.by_id = ctx.by_id
        print(f"DEM {self.terrain.w} x {self.terrain.h}, land {int(self.terrain.land.sum())} cells", file=sys.stderr)
        rivers = load_lines(HYDRORIVERS, ["DIS_AV_CMS"])
        self.rivers = [(p["DIS_AV_CMS"], pts) for p, pts in rivers if p["DIS_AV_CMS"] >= RIVER_FREE]
        roads = load_lines(ROADS, ["Type", "Segment_s"])
        self.roads = [(ROAD_FACTOR.get((p["Type"], p["Segment_s"]), 1.0), pts) for p, pts in roads]
        self.areas = ctx.areas["areas"] if ctx.areas else {}
        print(f"{len(self.rivers)} reaches of at least {RIVER_FREE} m3/s, {len(self.roads)} road segments", file=sys.stderr)

    def window_for(self, points, sail):
        lons = [p[0] for p in points]
        lats = [p[1] for p in points]
        frac, min_km = (SAIL_PAD_FRACTION, SAIL_PAD_MIN_KM) if sail else (PAD_FRACTION, PAD_MIN_KM)
        lat_mid = (min(lats) + max(lats)) / 2
        pad_lat = max((max(lats) - min(lats)) * frac, min_km / EARTH_KM_PER_DEG)
        pad_lon = max((max(lons) - min(lons)) * frac, min_km / (EARTH_KM_PER_DEG * math.cos(math.radians(lat_mid))))
        t = self.terrain
        lon0, lon1 = max(t.bbox[0], min(lons) - pad_lon), min(t.bbox[2], max(lons) + pad_lon)
        lat0, lat1 = max(t.bbox[1], min(lats) - pad_lat), min(t.bbox[3], max(lats) + pad_lat)
        cells = ((lon1 - lon0) / t.cell) * ((lat1 - lat0) / t.cell)
        block = 2 if cells > MAX_CELLS else 1
        return Window(t, lon0, lat0, lon1, lat1, block)

    def march(self, leg, a, b, via_pts, roads_on, log):
        """One march run. Returns dict with cells, km, hours, road_share, or None."""
        pts = [(a["lon"], a["lat"]), (b["lon"], b["lat"])] + via_pts
        win = self.window_for(pts, sail=False)
        H, W = win.h, win.w
        nbrs = self.nbrs if H * W <= 600_000 else 8
        # rivers, one cell wide, the discharge as the value
        river_q = win.raster_lines(self.rivers, width_px=1, mode="F")
        # crossings: near via points and river-place endpoints
        crossing_ok = np.zeros((H, W), dtype=bool)
        crossing_pts = list(via_pts)
        for p in (a, b):
            # a river place is a crossing by construction; so is a stage that sits on a
            # blocking river's line (Thapsacus, Corsote), since the army stood on its bank
            if "river" in p["feature_type"]:
                crossing_pts.append((p["lon"], p["lat"]))
            else:
                r, c = win.cell_of(p["lon"], p["lat"])
                n = max(1, int(CROSSING_KM / win.celly_km) + 1)
                if (river_q[max(0, r - n):r + n + 1, max(0, c - n):c + n + 1] >= RIVER_BLOCK).any():
                    crossing_pts.append((p["lon"], p["lat"]))
        if crossing_pts:
            seeds = np.zeros((H, W), dtype=bool)
            for lon, lat in crossing_pts:
                r, c = win.cell_of(lon, lat)
                seeds[r, c] = True
            crossing_ok = distance_km_to(win, seeds) <= CROSSING_KM
        # roads: the factor of the nearest segment within ROAD_KM (lower factors drawn last win)
        road_factor = np.ones((H, W), dtype=np.float32)
        if roads_on:
            px_w = max(1, int(round(2 * ROAD_KM / win.celly_km)))
            rf = win.raster_lines([(1.0 - f, pts) for f, pts in self.roads], width_px=px_w, mode="F")
            road_factor = (1.0 - rf).astype(np.float32)
        # constraints
        allowed = win.land.copy()
        corridor_factor = np.ones((H, W), dtype=np.float32)
        applied, dropped = [], []
        for c in leg["constraints"]:
            if c["kind"] == "bank":
                lines = river_lines(self.ctx, c["river"])
                drawn = win.raster_lines([(1.0, l) for l in lines], width_px=1, mode="F") > 0
                if not drawn.any():
                    dropped.append(f"bank: {c['river']} (not in the window)")
                    continue
                mask, ok = bank_allowed(win, lines, c["side"], (a["lon"], a["lat"]), (b["lon"], b["lat"]), distance_km_to(win, drawn))
                if ok:
                    allowed &= mask
                    applied.append(f"bank: {c['river']} on the {c['side']}")
                else:
                    dropped.append(f"bank: {c['river']} on the {c['side']} (an endpoint lies on the other side)")
            elif c["kind"] == "corridor":
                if c.get("coast"):
                    d = distance_km_to(win, ~win.land)
                    what = "the coast"
                else:
                    lines = river_lines(self.ctx, c["river"])
                    drawn = win.raster_lines([(1.0, l) for l in lines], width_px=1, mode="F") > 0
                    if not drawn.any():
                        dropped.append(f"corridor: {c['river']} (not in the window)")
                        continue
                    d = distance_km_to(win, drawn)
                    what = c["river"]
                over = np.maximum(0.0, d - c["max_km"]) / c["max_km"]
                corridor_factor *= (1.0 + CORRIDOR_SLOPE * over).astype(np.float32)
                applied.append(f"corridor: within {c['max_km']} km of {what}")
            elif c["kind"] == "avoid":
                ring = c.get("polygon") or (self.areas.get(c.get("area"), {}).get("polygon"))
                if ring:
                    allowed &= ~polygon_mask(win, ring)
                    applied.append(f"avoid: {c.get('area') or 'polygon'}")
                else:
                    dropped.append("avoid: no polygon")
        # endpoints on water: route from the nearest land cell
        ra, ca = win.cell_of(a["lon"], a["lat"])
        rb, cb = win.cell_of(b["lon"], b["lat"])
        snapped = {}
        for name, (r, c) in (("from", (ra, ca)), ("to", (rb, cb))):
            if not allowed[r, c]:
                near = nearest_cell(win, r, c, allowed, SNAP_KM)
                if near is None:
                    log.append(f"{name} endpoint {a['id'] if name == 'from' else b['id']} has no land within {SNAP_KM} km")
                    return None, applied, dropped, snapped, win, nbrs
                snapped[name] = round(near[2], 2)
                if name == "from":
                    ra, ca = near[0], near[1]
                else:
                    rb, cb = near[0], near[1]
        graph = build_graph(win, allowed, river_q, crossing_ok, road_factor, corridor_factor, nbrs)
        chain = [(ra, ca)]
        for lon, lat in via_pts:
            r, c = win.cell_of(lon, lat)
            if not allowed[r, c]:
                near = nearest_cell(win, r, c, allowed, SNAP_KM)
                if near is None:
                    log.append("via point on water with no land nearby")
                    return None, applied, dropped, snapped, win, nbrs
                r, c = near[0], near[1]
            chain.append((r, c))
        chain.append((rb, cb))
        cells, hours = [], 0.0
        for p, q in zip(chain, chain[1:]):
            seg, cost = shortest(graph, win, p, q)
            if seg is None:
                return None, applied, dropped, snapped, win, nbrs
            cells.extend(seg if not cells else seg[1:])
            hours += cost
        lonlat = [win.lonlat(r, c) for r, c in cells]
        km = polyline_km(lonlat)
        on_road = sum(1 for r, c in cells if road_factor[r, c] < 1.0) / max(len(cells), 1) if roads_on else None
        if not roads_on:
            # the share of the no-road path that happens to lie on a road, for the comparison
            px_w = max(1, int(round(2 * ROAD_KM / win.celly_km)))
            rf = win.raster_lines([(1.0 - f, pts) for f, pts in self.roads], width_px=px_w, mode="F")
            on_road = sum(1 for r, c in cells if rf[r, c] > 0) / max(len(cells), 1)
        return {"cells": cells, "lonlat": lonlat, "km": km, "hours": hours, "road_share": on_road}, applied, dropped, snapped, win, nbrs

    def sail(self, leg, a, b, log):
        pts = [(a["lon"], a["lat"]), (b["lon"], b["lat"])]
        win = self.window_for(pts, sail=True)
        water = ~win.land
        nbrs = self.nbrs if win.h * win.w <= 600_000 else 8
        coast_factor = np.ones((win.h, win.w), dtype=np.float32)
        applied = []
        for c in leg["constraints"]:
            if c["kind"] == "corridor" and c.get("coast"):
                d = distance_km_to(win, win.land)
                over = np.maximum(0.0, d - c["max_km"]) / c["max_km"]
                coast_factor *= (1.0 + CORRIDOR_SLOPE * over).astype(np.float32)
                applied.append(f"coasting: within {c['max_km']} km of the land")
        ra, ca = win.cell_of(a["lon"], a["lat"])
        rb, cb = win.cell_of(b["lon"], b["lat"])
        snapped = {}
        ends = []
        for name, (r, c) in (("from", (ra, ca)), ("to", (rb, cb))):
            if not water[r, c]:
                near = nearest_cell(win, r, c, water, SEA_SNAP_KM)
                if near is None:
                    log.append(f"{name} harbour has no water within {SEA_SNAP_KM} km")
                    return None, applied, snapped, win
                snapped[name] = round(near[2], 2)
                r, c = near[0], near[1]
            ends.append((r, c))
        graph = sea_graph(win, water, coast_factor, nbrs)
        cells, cost = shortest(graph, win, ends[0], ends[1])
        if cells is None:
            return None, applied, snapped, win
        lonlat = [win.lonlat(r, c) for r, c in cells]
        return {"cells": cells, "lonlat": lonlat, "km": polyline_km(lonlat), "cost": cost}, applied, snapped, win


def crosses_water(terrain, p, q):
    """Whether the straight segment p-q, sampled every 300 m, touches a water cell."""
    n = max(2, int(haversine_km(p[0], p[1], q[0], q[1]) / 0.3) + 1)
    for i in range(1, n):
        x = p[0] + (q[0] - p[0]) * i / n
        y = p[1] + (q[1] - p[1]) * i / n
        c, r = int(terrain.col(x)), int(terrain.row(y))
        if 0 <= r < terrain.h and 0 <= c < terrain.w and not terrain.land[r, c]:
            return True
    return False


def dp_keep(pts, tol):
    """Douglas-Peucker on a list of (x, y): the indices kept, first and last always."""
    keep = [0, len(pts) - 1]
    stack = [(0, len(pts) - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1:
            continue
        (x0, y0), (x1, y1) = pts[i], pts[j]
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        best, bi = 0.0, -1
        for k in range(i + 1, j):
            x, y = pts[k]
            d = abs(dy * (x - x0) - dx * (y - y0)) / L if L else math.hypot(x - x0, y - y0)
            if d > best:
                best, bi = d, k
        if best > tol:
            keep.append(bi)
            stack.append((i, bi))
            stack.append((bi, j))
    return sorted(set(keep))


def simplify(lonlat, a, b, terrain=None):
    """Douglas-Peucker at the basemap's fine tolerance in the page's projected space,
    the exact stage coordinates at both ends. For a march (terrain given) a simplified
    segment that would cut across water is put back as the cell path it replaced, so
    that the drawn line crosses no water the search did not."""
    pts = [(a["lon"], a["lat"])] + [tuple(p) for p in lonlat] + [(b["lon"], b["lat"])]
    if len(pts) < 3:
        return [[round(x, 4), round(y, 4)] for x, y in pts]
    keep = dp_keep([(x * K, y) for x, y in pts], SIMPLIFY_DEG)
    out = [pts[keep[0]]]
    for i, j in zip(keep, keep[1:]):
        if terrain is not None and j > i + 1 and crosses_water(terrain, pts[i], pts[j]):
            out.extend(pts[i + 1:j])
        out.append(pts[j])
    out = [[round(x, 4), round(y, 4)] for x, y in out]
    out[0] = [round(a["lon"], 4), round(a["lat"], 4)]
    out[-1] = [round(b["lon"], 4), round(b["lat"], 4)]
    return out


def path_separation(p, q):
    """How far two polylines lie apart: (max, mean) over the vertices of each of the
    distance to the nearest vertex of the other, in km, in the projected space."""
    if not p or not q:
        return None, None
    P = np.array([(x * K, y) for x, y in p]) * EARTH_KM_PER_DEG
    Q = np.array([(x * K, y) for x, y in q]) * EARTH_KM_PER_DEG
    def one_way(A, B):
        ds = []
        for i in range(0, len(A), max(1, len(A) // 400)):
            ds.append(float(np.min(np.hypot(B[:, 0] - A[i, 0], B[:, 1] - A[i, 1]))))
        return ds
    d = one_way(P, Q) + one_way(Q, P)
    return round(max(d), 2), round(sum(d) / len(d), 2)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--legs", type=int, nargs="*", help="leg numbers to run (default all)")
    ap.add_argument("--neighbours", type=int, choices=(8, 16), default=NEIGHBOURS)
    ap.add_argument("--out", default=OUT)
    args = ap.parse_args()
    t_start = time.time()
    ctx = common.load_context()
    if ctx.mask is None:
        raise SystemExit("data/terrain_mask.png missing; run scripts/fetch_terrain.py first")
    legs_doc = json.loads(LEGS.read_text(encoding="utf-8"))
    inf = Inference(ctx, args.neighbours)
    by_id = ctx.by_id
    out_legs = []
    for leg in legs_doc["legs"]:
        if args.legs and leg["n"] not in args.legs:
            continue
        t0 = time.time()
        a, b = by_id[leg["from"]], by_id[leg["to"]]
        log = []
        chord_km = haversine_km(a["lon"], a["lat"], b["lon"], b["lat"])
        res = {"n": leg["n"], "from": leg["from"], "to": leg["to"], "mode": leg["mode"]}
        diag = {"chord_km": round(chord_km, 1), "stathmoi": leg["stathmoi"], "parasangs": leg["parasangs"]}
        if leg.get("parasangs_partial"):
            diag["parasangs_partial"] = leg["parasangs_partial"]
        if leg.get("covers"):
            diag["covers"] = leg["covers"]
        via_pts = []
        for c in leg["constraints"]:
            if c["kind"] == "via":
                for v in c.get("points", []):
                    via_pts.append(tuple(v) if isinstance(v, list) else (by_id[v]["lon"], by_id[v]["lat"]))
        march = sail = None
        if leg.get("zero_length") or chord_km < 0.01:
            res["points"] = [[round(a["lon"], 4), round(a["lat"], 4)], [round(b["lon"], 4), round(b["lat"], 4)]]
            diag.update({"path_km": 0.0, "zero_length": True})
        else:
            if leg["mode"] in ("march", "mixed"):
                with_roads, applied, dropped, snapped, win, nbrs = inf.march(leg, a, b, via_pts, True, log)
                without, _, _, _, _, _ = inf.march(leg, a, b, via_pts, False, log)
                diag.update({"window_cells": [win.w, win.h], "resolution_arcsec": round(win.cell * 3600, 1), "neighbours": nbrs,
                             "constraints_applied": applied, "constraints_dropped": dropped})
                if snapped:
                    diag["endpoint_snapped_km"] = snapped
                if with_roads is None or without is None:
                    diag["unreachable"] = True
                    diag["note"] = "no land path between the stages within the window and the constraints: the chord is drawn" + (": " + "; ".join(log) if log else "")
                    res["points"] = [[round(a["lon"], 4), round(a["lat"], 4)], [round(b["lon"], 4), round(b["lat"], 4)]]
                    diag["path_km"] = round(chord_km, 1)
                else:
                    march = with_roads
                    res["points"] = simplify(with_roads["lonlat"], a, b, inf.terrain)
                    mx, mean = path_separation(with_roads["lonlat"], without["lonlat"])
                    # lengths over the drawn line, the exact stage coordinates included
                    km_with = polyline_km(res["points"])
                    km_without = polyline_km(simplify(without["lonlat"], a, b, inf.terrain))
                    diag.update({"path_km": round(km_with, 1), "path_km_no_roads": round(km_without, 1),
                                 "detour": round(km_with / chord_km, 2) if chord_km else None,
                                 "hours": round(with_roads["hours"], 1), "hours_no_roads": round(without["hours"], 1),
                                 "road_share": round(with_roads["road_share"], 2), "road_share_no_roads": round(without["road_share"], 2),
                                 "moved_max_km": mx, "moved_mean_km": mean, "moved": bool(mx is not None and mx > MOVED_KM)})
            if leg["mode"] in ("sail", "mixed"):
                s, applied, snapped, win = inf.sail(leg, a, b, log)
                key = "sail_points" if leg["mode"] == "mixed" else "points"
                if s is None:
                    diag["sail_unreachable"] = True
                    diag["sail_note"] = "no water path between the harbours within the window: the chord is drawn" + (": " + "; ".join(log) if log else "")
                    res[key] = [[round(a["lon"], 4), round(a["lat"], 4)], [round(b["lon"], 4), round(b["lat"], 4)]]
                    diag["sail_km"] = round(chord_km, 1)
                else:
                    sail = s
                    res[key] = simplify(s["lonlat"], a, b)
                    diag["sail_km"] = round(polyline_km(res[key]), 1)
                    diag["sail_constraints"] = applied
                    if snapped:
                        diag["harbour_snapped_km"] = snapped
                if leg["mode"] == "sail":
                    diag["path_km"] = diag["sail_km"]
                    diag["window_cells"] = [win.w, win.h]
                    diag["resolution_arcsec"] = round(win.cell * 3600, 1)
        diag["seconds"] = round(time.time() - t0, 1)
        res["diagnostics"] = diag
        out_legs.append(res)
        print(f"leg {leg['n']:2d} {leg['from']} -> {leg['to']} [{leg['mode']}]: path {diag.get('path_km')} km, chord {diag['chord_km']} km"
              + (f", moved {diag.get('moved_max_km')} km by roads" if "moved_max_km" in diag else "")
              + (" UNREACHABLE" if diag.get("unreachable") or diag.get("sail_unreachable") else "")
              + f", {diag['seconds']} s", file=sys.stderr)

    # the parasang diagnostic over the span each figure covers
    by_n = {l["n"]: l for l in out_legs}
    legs_by_n = {l["n"]: l for l in legs_doc["legs"]}
    for l in out_legs:
        leg = legs_by_n[l["n"]]
        d = l["diagnostics"]
        span = leg.get("covers") or [l["n"], l["n"] + 1]
        span_legs = [by_n[n] for n in range(span[0], span[1]) if n in by_n]
        if len(span_legs) != span[1] - span[0]:
            continue
        span_km = sum(x["diagnostics"].get("path_km") or 0.0 for x in span_legs)
        d["span_km"] = round(span_km, 1)
        if leg["parasangs"]:
            d["km_per_parasang"] = round(span_km / leg["parasangs"], 2)
            d["parasang_flag"] = not (PARASANG_RANGE[0] <= d["km_per_parasang"] <= PARASANG_RANGE[1])
        if leg["stathmoi"]:
            d["km_per_stathmos"] = round(span_km / leg["stathmoi"], 1)
        for x in span_legs:
            if x["n"] != l["n"]:
                x["diagnostics"]["covered_by"] = l["n"]
    # confidence
    counts = {"attested": 0, "inferred": 0, "uncertain": 0}
    for l in out_legs:
        leg = legs_by_n[l["n"]]
        d = l["diagnostics"]
        a, b = by_id[leg["from"]], by_id[leg["to"]]
        why = []
        if a["coord_confidence"] in UNCERTAIN_CONFIDENCE or b["coord_confidence"] in UNCERTAIN_CONFIDENCE:
            why.append("an endpoint is " + " and ".join(sorted({p["coord_confidence"] for p in (a, b) if p["coord_confidence"] in UNCERTAIN_CONFIDENCE})))
        if d.get("km_per_parasang") is not None and not (PARASANG_DISAGREE[0] <= d["km_per_parasang"] <= PARASANG_DISAGREE[1]):
            why.append(f"{d['km_per_parasang']} km a parasang disagrees with the text")
        if d.get("unreachable") or d.get("sail_unreachable"):
            why.append("no path was found and the chord is drawn")
        if why:
            l["confidence"] = "uncertain"
            l["why_uncertain"] = "; ".join(why)
        elif leg.get("attested") is not None:
            l["confidence"] = "attested"
            l["attested_by"] = leg["clues"][leg["attested"]]
        else:
            l["confidence"] = "inferred"
        counts[l["confidence"]] += 1
    moved = sum(1 for l in out_legs if l["diagnostics"].get("moved"))
    with_cmp = sum(1 for l in out_legs if "moved_max_km" in l["diagnostics"])
    flagged = sum(1 for l in out_legs if l["diagnostics"].get("parasang_flag"))
    unreachable = [l["n"] for l in out_legs if l["diagnostics"].get("unreachable") or l["diagnostics"].get("sail_unreachable")]
    elapsed = time.time() - t_start
    doc = {
        "meta": {
            "title": "The line of march inferred from the terrain, leg by leg",
            "made_by": "scripts/infer_route.py",
            "run": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "seconds": round(elapsed),
            "method": ("a least-cost path over the DEM per leg: Dijkstra on the window's directed graph of 16 (or 8) neighbours, "
                       "the edge cost being walking time by Tobler's hiking function on the signed slope in the direction of travel, "
                       "water impassable from the vector-derived mask, HydroRIVERS reaches as linear barriers priced by discharge, "
                       "Itiner-e roads as a multiplicative attractor run with and without, the constraints of data/legs.json "
                       "(bank, corridor, via, avoid) applied as masks, penalties and chaining; sea legs the shortest water path, "
                       "kept near the coast where the text implies coasting; parasangs a diagnostic, never a target; "
                       "the stage coordinates never moved"),
            "parameters": {
                "window": {"pad_fraction": PAD_FRACTION, "pad_min_km": PAD_MIN_KM, "sail_pad_fraction": SAIL_PAD_FRACTION, "sail_pad_min_km": SAIL_PAD_MIN_KM,
                           "max_cells_before_coarsening": MAX_CELLS, "neighbours": args.neighbours, "neighbours_above_600k_cells": 8},
                "tobler": {"a_kmh": TOBLER_A, "b": TOBLER_B, "c": TOBLER_C, "formula": "v = a exp(-b |s + c|)"},
                "rivers": {"free_below_m3s": RIVER_FREE, "impassable_at_m3s": RIVER_BLOCK, "penalty_hours": RIVER_PENALTY_H,
                           "penalty_hours_per_m3s": 1.0 / RIVER_PENALTY_PER, "crossing_radius_km": CROSSING_KM,
                           "crossings": "via points, endpoints that are river places, and endpoints within the crossing radius of a blocking reach"},
                "roads": {"buffer_km": ROAD_KM, "factors": {f"{k[0]} / {k[1]}": v for k, v in ROAD_FACTOR.items()},
                          "note": "Itiner-e shows the network of c. AD 150, five centuries after the march; the with/without comparison is the test"},
                "corridor_slope": CORRIDOR_SLOPE, "bank_exempt_km": BANK_EXEMPT_KM,
                "snap_km": SNAP_KM, "sea_snap_km": SEA_SNAP_KM, "simplify_deg": SIMPLIFY_DEG,
                "parasang_flag_range_km": list(PARASANG_RANGE), "parasang_disagree_range_km": list(PARASANG_DISAGREE),
                "moved_km": MOVED_KM, "uncertain_endpoint_confidence": sorted(UNCERTAIN_CONFIDENCE),
            },
            "dem": {"file": "data/raw/etopo2022_15s_box.tif", "source": "ETOPO 2022 15 Arc-Second Global Relief Model, NOAA NCEI, doi:10.25921/fd45-gt74",
                    "cells": [inf.terrain.w, inf.terrain.h], "cell_arcsec": round(inf.terrain.cell * 3600, 3)},
            "mask": "data/terrain_mask.png (scripts/fetch_terrain.py): water from vectors",
            "sources": {
                "rivers": "HydroRIVERS v1.0 (Lehner and Grill 2013), data/raw/hydrorivers_v10_box.geojson.gz, reaches of at least 1 m3/s; HydroSHEDS licence, attribution required",
                "roads": "Itiner-e, static version 2024 (de Soto, Pazout, Brughmans et al. 2025), data/raw/itinere_roads_2024_box.geojson.gz, CC BY 4.0",
                "legs": "data/legs.json (scripts/seed_legs.py): Xenophon's stages, parasangs and clues, cited",
                "stages": "data/places.json, coordinates unchanged",
            },
            "not_modelled": ["marsh", "desert going and water", "season and snow", "the baggage train and the pace of an army", "anything a commentary says"],
            "confidence": {
                "attested": "the text names the road, pass, valley or crossing (data/legs.json attested) and the path follows it",
                "inferred": "the least-cost path meets no contradiction",
                "uncertain": "an endpoint is a low-confidence point or a region's representative centroid, or the implied kilometres per parasang disagree with the text, or no path was found",
            },
            "versions": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
                         "tifffile": tifffile.__version__, "shapely": shapely.__version__, "pillow": PIL.__version__},
            "counts": {"legs": len(out_legs), "by_confidence": counts, "by_mode": {m: sum(1 for l in out_legs if l["mode"] == m) for m in ("march", "sail", "mixed")},
                       "compared_with_and_without_roads": with_cmp, "moved_by_roads": moved,
                       "with_parasang_diagnostic": sum(1 for l in out_legs if "km_per_parasang" in l["diagnostics"]),
                       "parasang_flagged": flagged, "unreachable": unreachable,
                       "path_km_total": round(sum(l["diagnostics"].get("path_km") or 0 for l in out_legs), 1),
                       "chord_km_total": round(sum(l["diagnostics"]["chord_km"] for l in out_legs), 1)},
        },
        "legs": out_legs,
    }
    # the check the roadmap gives this script, not the build: no march path crosses a water cell
    crossings = []
    t = inf.terrain
    for l in out_legs:
        if l["mode"] == "sail" or l["diagnostics"].get("unreachable") or l["diagnostics"].get("zero_length"):
            continue
        pts = l["points"]
        bad = 0
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(2, int(haversine_km(x0, y0, x1, y1) / 0.3) + 1)
            for i in range(n + 1):
                x = x0 + (x1 - x0) * i / n
                y = y0 + (y1 - y0) * i / n
                c, r = int(t.col(x)), int(t.row(y))
                if 0 <= r < t.h and 0 <= c < t.w and not t.land[r, c]:
                    bad += 1
        if bad:
            crossings.append({"leg": l["n"], "water_samples": bad, "endpoint_snapped": l["diagnostics"].get("endpoint_snapped_km")})
    doc["meta"]["water_check"] = {"rule": "every 300 m along every march path sampled against the mask; a sample on water is listed",
                                  "legs_with_water_samples": crossings}
    json_text = json.dumps(doc, ensure_ascii=False, indent=1)
    import pathlib
    pathlib.Path(args.out).write_text(json_text + "\n", encoding="utf-8")
    c = doc["meta"]["counts"]
    print(f"wrote {args.out}: {c['legs']} legs, {c['by_confidence']}, {c['moved_by_roads']} of {c['compared_with_and_without_roads']} moved by the roads, "
          f"{c['parasang_flagged']} parasang flags, unreachable {c['unreachable']}, {len(crossings)} legs with water samples, {elapsed / 60:.1f} min", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
