#!/usr/bin/env python3
"""Infer the line of march leg by leg (Waves 8-9): a least-cost path over the DEM
between consecutive point stages, chained through the regions the leg passes, with the
water impassable, the rivers priced by discharge, the Roman roads and the researchers'
reconstructions as attractors that are tested rather than assumed, and the text's clues
as constraints. Writes data/route.json.

    python3 scripts/infer_route.py                 # every leg, four runs each
    python3 scripts/infer_route.py --legs 20 21    # a few legs, for trying things
    python3 scripts/infer_route.py --neighbours 8  # faster, coarser

Inputs: data/raw/etopo2022_15s_box.tif (the DEM), data/terrain_mask.png (the water
mask Wave 7 derived from vectors), data/raw/hydrorivers_v10_box.geojson.gz (reaches
with mean discharge), data/raw/itinere_roads_2024_box.geojson.gz (roads of c. AD 150),
data/geo.json (the named river stems, for the bank, corridor and extent constraints),
data/areas.json (the region polygons), data/places.json (the stages), data/legs.json
(the legs, their constraints and the regions passed with their extents) and
data/reconstructions.json (what researchers identify, as cited waypoints). Needs numpy,
scipy, tifffile, Pillow and shapely (requirements.txt).

The method, which docs/DECISIONS.md describes for a reader who wants to reproduce it:

  Stages. A stage is a point or a region (common.stage_kind). A leg runs between
  consecutive point stages; the regions between them (data/legs.json `through`) are
  constraints the path must enter, in order, each with an extent: the data/areas.json
  polygon, or an argued disc, corridor or polygon, or unknown (constrains nothing).
  A region's coordinates are its label's position and are never an endpoint, a via
  point or a snapped point.

  Cost. On a window around each leg (the bounding box of its endpoints, via points and
  disc extents padded by 40 % and at least 30 km), every cell is a node and every cell
  has edges to its 16 neighbours (the 8 adjacent and the 8 knight's moves, so that the
  path can take 22.5-degree headings). The cost of an edge is walking time in hours by
  Tobler's hiking function on the slope in the direction of travel, v = 6 exp(-3.5
  |s + 0.05|) km/h, over the horizontal distance between the two cell centres:
  anisotropic, since the slope is signed. Water cells (the mask) have no edges. A
  HydroRIVERS reach is a linear barrier drawn one cell wide and priced by its mean
  discharge: free below RIVER_FREE m3/s, a time penalty of RIVER_PENALTY_H + Q /
  RIVER_PENALTY_PER hours on entering its cells above it, impassable above RIVER_BLOCK
  m3/s except within CROSSING_KM of a via point, of an endpoint that is a river place (a
  river place is a crossing by construction) or of an endpoint that itself sits on such
  a reach, which Thapsacus and Corsote do. Roads are attractors: the cells within
  ROAD_KM of an Itiner-e segment multiply the time by ROAD_FACTOR[type, certainty],
  below one, Certain main roads lowest. The reconstructions are attractors too: the
  cells within RECON_KM of a waypoint multiply the time by RECON_FACTOR to the power of
  the number of sources whose waypoints cover the cell, not below RECON_FLOOR; a
  waypoint is never a hard via point. Every leg is run four times, with and without the
  roads and with and without the reconstructions, and the file records how far the path
  moved each time; the drawn line is the run with both.

  Constraints from data/legs.json. `bank` masks the cells on the wrong side of the
  named river (the river oriented along the leg; "the Euphrates on the right" is the
  left side of the oriented line); `avoid` masks a polygon; `corridor` multiplies the
  time by 1 + CORRIDOR_SLOPE (d - max_km) / max_km beyond max_km from the river or
  the coast; `via` chains the search through the points named. A constraint with
  `until` or `after` applies only to the part of the leg before or after the named
  region is entered. A constraint that the endpoints themselves violate is dropped and
  the file says so.

  Search. Dijkstra over the window's directed graph (scipy.sparse.csgraph), exact and
  deterministic. The regions are chained by dynamic programming over the sequence: a
  first search from the start gives the cost to every cell; the cells of the first
  region, each with that cost, are joined to a virtual source and a second search from
  it gives the cost of reaching every cell through the first region; and so on to the
  end, so that the best entry cell of every region is chosen jointly. Via points from
  the text are hard and take their place in the order (all waypoints ordered along the
  leg's chord). A window over MAX_CELLS cells is coarsened to 30 arc-seconds and the
  file says so.

  The sea rule. A march path never touches a water cell: the fetch script fails if
  one does, the segments that join a snapped endpoint to its land cell excepted. An
  endpoint on a water cell is routed from the nearest land cell within SNAP_KM, the
  distance recorded, the point not moved. If no land path exists the leg is
  unroutable, drawn as its chord, never routed by sea. A sail leg is the shortest water
  path between the water cells nearest the two stages, over the mask, the distance
  multiplied by the coast corridor factor where the text implies coasting. A march
  leg whose body first went by ship (data/legs.json `voyage`, leg 55) is that water
  path to the landing and then a march from it, the two joined at `landing_vertex`.

  Branches (Wave 10, Phase 5). Every other large body that went its own way between
  two point stages (data/legs.json `branches`) is run as a leg is: a march branch four
  times, with and without the roads and the reconstructions, through its own regions
  and under its own constraints, never on water; a sail branch as the shortest water
  path. A branch takes the reconstructions' stage waypoints of its ends and regions,
  never the waypoints of a leg, which belong to the main line. The legs a branch spans
  are marked `divided`, and their sentence names the bodies.

  Markers. Every stage gets a marker on the line (stages[]): a point stage its own
  coordinate; a region stage the midpoint of the path's run inside its extent after
  the previous marker (the entry point when the run is the whole leg), inserted as a
  vertex of the leg's points; an excursion the point of the line nearest its label; an
  unknown extent the midpoint between its neighbours. Figures are measured between
  the markers their span names.

  Confidence. `uncertain` when an endpoint's coord_confidence is low, when a figure's
  implied kilometres per parasang fall outside PARASANG_DISAGREE, or when no path
  exists; else `attested` when data/legs.json names the road, pass, valley or crossing
  the path follows; else `inferred`. Both maps draw every march leg solid whatever its
  confidence (Wave 9); the uncertainty is said in words.

Not modelled, on purpose: marsh, desert going, season and snow, the baggage train,
and anything a commentary says beyond the cited waypoints. Parasangs are a diagnostic,
not a target.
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

import common

DEM = common.ROOT / "data" / "raw" / "etopo2022_15s_box.tif"
HYDRORIVERS = common.ROOT / "data" / "raw" / "hydrorivers_v10_box.geojson.gz"
ROADS = common.ROOT / "data" / "raw" / "itinere_roads_2024_box.geojson.gz"
LEGS = common.DATA_DIR / "legs.json"
RECON = common.DATA_DIR / "reconstructions.json"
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
RECON_KM = 3.0               # cells within this of a reconstruction's waypoint take the factor
RECON_FACTOR = 0.80          # per source whose waypoint covers the cell ...
RECON_FLOOR = 0.50           # ... but never below this
CORRIDOR_SLOPE = 4.0         # time factor grows by this per corridor width beyond the corridor
BANK_EXEMPT_KM = 2.0         # cells this close to the river line are not sided (a river place sits on it)
SNAP_KM = 6.0                # an endpoint on a water cell is routed from the nearest land cell within this
SEA_SNAP_KM = 25.0           # a harbour (or an inland stage whose detachment sailed) is routed from the nearest water cell within this
SIMPLIFY_DEG = 0.003         # the basemap's fine tolerance
PARASANG_RANGE = (4.5, 6.5)  # km per parasang: outside this is flagged
PARASANG_DISAGREE = (2.5, 8.0)   # outside this the diagnostics disagree with the text: uncertain
MOVED_KM = 1.0               # an attractor "moved" a path when the paths differ by more than this
UNCERTAIN_CONFIDENCE = {"low"}   # an endpoint with this coord_confidence makes a leg uncertain (regions are no longer endpoints)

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


def disc_mask(win, lon, lat, radius_km):
    """Cells within radius_km of a point."""
    rr, cc = np.mgrid[0:win.h, 0:win.w]
    clon = win.lon0 + (cc + 0.5) * win.cell
    clat = win.lat1 - (rr + 0.5) * win.cell
    dx = (clon - lon) * EARTH_KM_PER_DEG * math.cos(math.radians(lat))
    dy = (clat - lat) * EARTH_KM_PER_DEG
    return np.hypot(dx, dy) <= radius_km


def polygon_mask(win, ring):
    img = Image.new("L", (win.w, win.h), 0)
    ImageDraw.Draw(img).polygon([((x - win.lon0) / win.cell, (win.lat1 - y) / win.cell) for x, y in ring], fill=255)
    return np.asarray(img) > 127


# ---- per leg ---------------------------------------------------------------------------

def chord_t(p, a, b):
    """Where a point projects onto the chord a->b, 0 at a, 1 at b (page space)."""
    ax, ay, bx, by = a[0] * K, a[1], b[0] * K, b[1]
    dx, dy = bx - ax, by - ay
    if dx == 0 and dy == 0:
        return 0.0
    return ((p[0] * K - ax) * dx + (p[1] - ay) * dy) / (dx * dx + dy * dy)


class Inference:
    def __init__(self, ctx, nbrs, recon):
        self.ctx = ctx
        self.nbrs = nbrs
        self.terrain = Terrain(ctx)
        self.by_id = ctx.by_id
        print(f"DEM {self.terrain.w} x {self.terrain.h}, land {int(self.terrain.land.sum())} cells", file=sys.stderr)
        if not HYDRORIVERS.exists():
            raise SystemExit(f"{HYDRORIVERS.name} is missing: make it with scripts/fetch_rivers.py")
        rivers = load_lines(HYDRORIVERS, ["DIS_AV_CMS"])
        self.rivers = [(p["DIS_AV_CMS"], pts) for p, pts in rivers if p["DIS_AV_CMS"] >= RIVER_FREE]
        roads = load_lines(ROADS, ["Type", "Segment_s"])
        self.roads = [(ROAD_FACTOR.get((p["Type"], p["Segment_s"]), 1.0), pts) for p, pts in roads]
        self.areas = ctx.areas["areas"] if ctx.areas else {}
        self.waypoints = recon.get("waypoints", []) if recon else []
        print(f"{len(self.rivers)} reaches of at least {RIVER_FREE} m3/s, {len(self.roads)} road segments, {len(self.waypoints)} reconstruction waypoints", file=sys.stderr)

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

    # -- the regions' extents as cell masks --------------------------------------------
    def extent_points(self, t, region):
        """Points that must lie in the window for the extent to be representable."""
        ext = t["extent"]
        if ext["kind"] == "argued" and ext.get("shape") == "disc":
            r = ext["radius_km"]
            dlat = r / EARTH_KM_PER_DEG
            dlon = r / (EARTH_KM_PER_DEG * math.cos(math.radians(region["lat"])))
            return [(region["lon"] - dlon, region["lat"] - dlat), (region["lon"] + dlon, region["lat"] + dlat)]
        return []

    def between_points(self, between):
        out = []
        for x in between:
            if isinstance(x, str):
                p = self.by_id[x]
                out.append((p["lon"], p["lat"]))
            else:
                out.append((x[0], x[1]))
        return out

    def extent_mask(self, win, t, region):
        """Cells inside the region's extent (land only), or None for an unknown extent
        or an excursion, which constrain nothing."""
        ext = t["extent"]
        if ext["kind"] == "unknown" or t.get("excursion"):
            return None
        H, W = win.h, win.w
        if ext["kind"] == "polygon":
            m = polygon_mask(win, self.areas[region["id"]]["polygon"])
        elif ext["shape"] == "polygon":
            m = polygon_mask(win, ext["ring"])
        elif ext["shape"] == "disc":
            rr, cc = np.mgrid[0:H, 0:W]
            lon = win.lon0 + (cc + 0.5) * win.cell
            lat = win.lat1 - (rr + 0.5) * win.cell
            dx = (lon - region["lon"]) * EARTH_KM_PER_DEG * math.cos(math.radians(region["lat"]))
            dy = (lat - region["lat"]) * EARTH_KM_PER_DEG
            m = np.hypot(dx, dy) <= ext["radius_km"]
        else:   # corridor
            if ext.get("coast"):
                d = distance_km_to(win, ~win.land)
            else:
                lines = river_lines(self.ctx, ext["river"])
                drawn = win.raster_lines([(1.0, l) for l in lines], width_px=1, mode="F") > 0
                if not drawn.any():
                    return np.zeros((H, W), dtype=bool)
                d = distance_km_to(win, drawn)
            m = d <= ext["max_km"]
            p, q = self.between_points(ext["between"])
            rr, cc = np.mgrid[0:H, 0:W]
            lon = win.lon0 + (cc + 0.5) * win.cell
            lat = win.lat1 - (rr + 0.5) * win.cell
            ax, ay, bx, by = p[0] * K, p[1], q[0] * K, q[1]
            dx, dy = bx - ax, by - ay
            tt = ((lon * K - ax) * dx + (lat - ay) * dy) / max(dx * dx + dy * dy, 1e-12)
            m &= (tt >= -0.02) & (tt <= 1.02)
        return m & win.land

    def point_in_extent(self, lonlat, t, region):
        """The build's rule, used here to find the run of the path inside the extent."""
        ok, _ = common.marker_in_extent(list(lonlat), t["extent"], region, self.ctx.geo, self.ctx.areas, self.by_id)
        return ok

    # -- one march run -------------------------------------------------------------------
    def march(self, leg, a, b, via_pts, roads_on, recon_on, log, win=None):
        """One march run: the chained least-cost path from a to b through the leg's
        regions and via points. Returns (result or None, info)."""
        regions = [self.by_id[t["id"]] for t in leg["through"]]
        pts = [(a["lon"], a["lat"]), (b["lon"], b["lat"])] + via_pts
        for t, r in zip(leg["through"], regions):
            pts += self.extent_points(t, r)
        if win is None:
            win = self.window_for(pts, sail=False)
        H, W = win.h, win.w
        nbrs = self.nbrs if H * W <= 600_000 else 8
        info = {"win": win, "nbrs": nbrs, "applied": [], "dropped": [], "snapped": {}, "regions": []}
        # the regions' masks; an empty one widens the window once
        masks = []
        for t, r in zip(leg["through"], regions):
            m = self.extent_mask(win, t, r)
            if m is not None and not m.any():
                ext = t["extent"]
                extra = self.between_points(ext["between"]) if ext.get("shape") == "corridor" else \
                        [(x, y) for x, y in ext["ring"]] if ext.get("shape") == "polygon" else \
                        [(x, y) for x, y in self.areas[r["id"]]["polygon"]] if ext["kind"] == "polygon" else [(r["lon"], r["lat"])]
                if not getattr(win, "widened", False):
                    win2 = self.window_for(pts + extra, sail=False)
                    win2.widened = True
                    log.append(f"window widened to reach the extent of {r['id']}")
                    return self.march(leg, a, b, via_pts, roads_on, recon_on, log, win=win2)
                info["dropped"].append(f"region {r['id']}: its extent has no land cell in the window")
                m = None
            masks.append(m)
        # rivers, one cell wide, the discharge as the value
        river_q = win.raster_lines(self.rivers, width_px=1, mode="F")
        crossing_ok = np.zeros((H, W), dtype=bool)
        crossing_pts = list(via_pts)
        for p in (a, b):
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
        px_w = max(1, int(round(2 * ROAD_KM / win.celly_km)))
        rf = win.raster_lines([(1.0 - f, pts_) for f, pts_ in self.roads], width_px=px_w, mode="F")
        road_any = rf > 0
        road_factor = (1.0 - rf).astype(np.float32) if roads_on else np.ones((H, W), dtype=np.float32)
        # the reconstructions: waypoints of this leg, its endpoints and its regions
        wps = self.waypoints_for(leg, a, b)
        recon_count = np.zeros((H, W), dtype=np.int16)
        used_wps, considered = [], []
        if wps:
            by_source = {}
            for w in wps:
                by_source.setdefault(w["source"], []).append(w)
            for src, ws in by_source.items():
                seeds = np.zeros((H, W), dtype=bool)
                hit = False
                for w in ws:
                    inside = win.lon0 <= w["lon"] <= win.lon1 and win.lat0 <= w["lat"] <= win.lat1
                    near_km = min(haversine_km(w["lon"], w["lat"], p["lon"], p["lat"]) for p in (a, b))
                    considered.append({"source": w["source"], "what": w["what"], "identification": w.get("identification"), "stage": w.get("stage"),
                                       "page": w.get("page") or w.get("map"), "in_window": bool(inside), "km_from_nearest_endpoint": round(near_km, 1),
                                       "km_from_our_point": w.get("km_from_our_point")})
                    if inside:
                        r, c = win.cell_of(w["lon"], w["lat"])
                        seeds[r, c] = True
                        hit = True
                        used_wps.append(w)
                if hit:
                    recon_count += (distance_km_to(win, seeds) <= RECON_KM)
        recon_factor = np.ones((H, W), dtype=np.float32)
        if recon_on and used_wps:
            recon_factor = np.maximum(RECON_FLOOR, RECON_FACTOR ** recon_count.astype(np.float32)).astype(np.float32)
        info["waypoints"] = used_wps
        info["considered"] = considered
        # the chain: start, then via points and regions ordered along the chord, then the end
        ra, ca = win.cell_of(a["lon"], a["lat"])
        rb, cb = win.cell_of(b["lon"], b["lat"])
        chain = []   # (kind, id, mask or cell, t)
        for lon, lat in via_pts:
            chain.append(("via", None, (lon, lat), chord_t((lon, lat), (a["lon"], a["lat"]), (b["lon"], b["lat"]))))
        for t, r, m in zip(leg["through"], regions, masks):
            if m is None:
                continue
            chain.append(("region", r["id"], m, chord_t((r["lon"], r["lat"]), (a["lon"], a["lat"]), (b["lon"], b["lat"]))))
        chain.sort(key=lambda x: x[3])
        order = [x[1] or "via" for x in chain]
        # constraints, per segment: segment i runs from chain[i-1] (or the start) to chain[i] (or the end)
        n_seg = len(chain) + 1
        region_index = {x[1]: i for i, x in enumerate(chain) if x[0] == "region"}
        def segments_for(c):
            segs = set(range(n_seg))
            if c.get("until") in region_index:
                segs = {i for i in segs if i <= region_index[c["until"]]}
            elif c.get("until"):
                pass   # the named region constrains nothing here: the constraint applies throughout
            if c.get("after") in region_index:
                segs = {i for i in segs if i > region_index[c["after"]]}
            return frozenset(segs)
        base_allowed = win.land.copy()
        seg_allowed = [base_allowed.copy() for _ in range(n_seg)]
        seg_corridor = [np.ones((H, W), dtype=np.float32) for _ in range(n_seg)]
        for c in leg["constraints"]:
            segs = segments_for(c)
            tag = (f" ({'until' if c.get('until') else 'after'} {c.get('until') or c.get('after')})") if (c.get("until") or c.get("after")) else ""
            if c["kind"] == "bank":
                lines = river_lines(self.ctx, c["river"])
                drawn = win.raster_lines([(1.0, l) for l in lines], width_px=1, mode="F") > 0
                if not drawn.any():
                    info["dropped"].append(f"bank: {c['river']} (not in the window)")
                    continue
                mask, ok = bank_allowed(win, lines, c["side"], (a["lon"], a["lat"]), (b["lon"], b["lat"]), distance_km_to(win, drawn))
                if ok:
                    for i in segs:
                        seg_allowed[i] &= mask
                    info["applied"].append(f"bank: {c['river']} on the {c['side']}{tag}")
                else:
                    info["dropped"].append(f"bank: {c['river']} on the {c['side']} (an endpoint lies on the other side)")
            elif c["kind"] == "corridor":
                if c.get("coast"):
                    d = distance_km_to(win, ~win.land)
                    what = "the coast"
                else:
                    lines = river_lines(self.ctx, c["river"])
                    drawn = win.raster_lines([(1.0, l) for l in lines], width_px=1, mode="F") > 0
                    if not drawn.any():
                        info["dropped"].append(f"corridor: {c['river']} (not in the window)")
                        continue
                    d = distance_km_to(win, drawn)
                    what = c["river"]
                over = np.maximum(0.0, d - c["max_km"]) / c["max_km"]
                f = (1.0 + CORRIDOR_SLOPE * over).astype(np.float32)
                for i in segs:
                    seg_corridor[i] *= f
                info["applied"].append(f"corridor: within {c['max_km']} km of {what}{tag}")
            elif c["kind"] == "avoid":
                ring = c.get("polygon") or (self.areas.get(c.get("area"), {}).get("polygon"))
                if c.get("around"):
                    p = self.by_id[c["around"]]
                    pm = disc_mask(win, p["lon"], p["lat"], c["radius_km"])
                    for i in segs:
                        seg_allowed[i] &= ~pm
                    info["applied"].append(f"avoid: within {c['radius_km']} km of {p['name']}{tag}")
                elif ring:
                    pm = polygon_mask(win, ring)
                    for i in segs:
                        seg_allowed[i] &= ~pm
                    info["applied"].append(f"avoid: {c.get('area') or 'polygon'}{tag}")
                else:
                    info["dropped"].append("avoid: no polygon")
            elif c["kind"] == "inland":
                far = distance_km_to(win, ~win.land) >= c["min_km"]
                for p in (a, b):
                    far |= disc_mask(win, p["lon"], p["lat"], c["ends_km"])
                for i in segs:
                    seg_allowed[i] &= far
                info["applied"].append(f"inland: at least {c['min_km']} km from the sea, except within {c['ends_km']} km of either end{tag}")
        # endpoints on water: route from the nearest land cell, the distance recorded
        for name, (r, c) in (("from", (ra, ca)), ("to", (rb, cb))):
            if not base_allowed[r, c]:
                near = nearest_cell(win, r, c, base_allowed, SNAP_KM)
                if near is None:
                    log.append(f"{name} endpoint {a['id'] if name == 'from' else b['id']} has no land within {SNAP_KM} km")
                    return None, info
                info["snapped"][name] = round(near[2], 2)
                if name == "from":
                    ra, ca = near[0], near[1]
                else:
                    rb, cb = near[0], near[1]
        # graphs per segment, cached by the constraint set
        graphs = {}
        def graph_for(i):
            key = (seg_allowed[i].tobytes().__hash__(), seg_corridor[i].tobytes().__hash__())
            if key not in graphs:
                graphs[key] = build_graph(win, seg_allowed[i], river_q, crossing_ok, road_factor * recon_factor, seg_corridor[i], nbrs)
            return graphs[key]
        N = H * W
        # the chained search
        src = ra * W + ca
        dst = rb * W + cb
        preds = []     # per segment: (pred array, super-source index or None)
        dist = None
        entry_sets = []
        for i in range(n_seg):
            g = graph_for(i)
            if i == 0:
                d, pred = scipy.sparse.csgraph.dijkstra(g, directed=True, indices=src, return_predecessors=True)
                preds.append((pred, None))
            else:
                kind, rid, target, _ = chain[i - 1]
                if kind == "via":
                    r, c = win.cell_of(*target)
                    if not seg_allowed[i][r, c]:
                        near = nearest_cell(win, r, c, seg_allowed[i], SNAP_KM)
                        if near is None:
                            log.append("via point on water with no land nearby")
                            return None, info
                        r, c = near[0], near[1]
                    cells = np.array([r * W + c])
                else:
                    cells = np.flatnonzero(target)
                costs = dist[cells]
                finite = np.isfinite(costs)
                if not finite.any():
                    log.append(f"no path reaches {rid or 'the via point'} within the window and the constraints")
                    return None, info
                cells, costs = cells[finite], costs[finite]
                entry_sets.append((rid, cells, costs))
                # the virtual source: node N, edges to every reachable cell of the region at its cost
                aug = scipy.sparse.vstack([scipy.sparse.hstack([g, scipy.sparse.csr_matrix((N, 1))]),
                                           scipy.sparse.csr_matrix((np.maximum(costs, 1e-9), (np.zeros(len(cells), dtype=np.int64), cells)), shape=(1, N + 1))]).tocsr()
                d, pred = scipy.sparse.csgraph.dijkstra(aug, directed=True, indices=N, return_predecessors=True)
                d, pred = d[:N], pred[:N]
                preds.append((pred, N))
            dist = d
        if not np.isfinite(dist[dst]):
            log.append("no land path between the stages within the window and the constraints")
            return None, info
        hours = float(dist[dst])
        # backtrack segment by segment
        cells_all = []
        entries = {}
        cur = dst
        for i in range(n_seg - 1, -1, -1):
            pred, S = preds[i]
            seg = [cur]
            while True:
                p = pred[cur]
                if p < 0 or p == S:
                    break
                seg.append(int(p))
                cur = int(p)
            # cur is the segment's first cell: the entry cell of chain[i-1], or the start
            if i > 0:
                entries[i - 1] = cur
            seg.reverse()
            cells_all = seg + cells_all[1:] if cells_all else seg
        if cells_all[0] != src:
            log.append("backtracking did not reach the start")
            return None, info
        cells = [(p // W, p % W) for p in cells_all]
        lonlat = [win.lonlat(r, c) for r, c in cells]
        km = polyline_km(lonlat)
        on_road = sum(1 for r, c in cells if road_any[r, c]) / max(len(cells), 1)
        on_recon = sum(1 for r, c in cells if recon_count[r, c] > 0) / max(len(cells), 1) if used_wps else None
        for i, (kind, rid, target, _) in enumerate(chain):
            if kind == "region":
                e = entries.get(i)
                info["regions"].append({"id": rid, "entry": win.lonlat(e // W, e % W) if e is not None else None})
        return {"cells": cells, "lonlat": lonlat, "km": km, "hours": hours, "road_share": on_road, "recon_share": on_recon}, info

    def waypoints_for(self, leg, a, b):
        """The waypoints of the run's ends and regions, and of the leg itself: a
        waypoint given for a leg ([from, to]) belongs to the main line, so a branch
        never takes it."""
        ids = {a["id"], b["id"]} | {t["id"] for t in leg["through"]}
        out = []
        for w in self.waypoints:
            if w.get("stage") in ids or (not leg.get("branch") and w.get("leg") and list(w["leg"]) == [leg["from"], leg["to"]]):
                out.append(w)
        return out

    def sail(self, leg, a, b, log, coasting=None):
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


WATER_STEP_KM = 0.1   # the sampling step of every water check; a water run of two samples is a crossing


def water_runs(terrain, p, q, skip=None):
    """The water samples along the straight segment p-q, sampled every WATER_STEP_KM
    including both ends, as (isolated samples, longest run of consecutive samples).
    An isolated sample is a corner of a water cell grazed by a diagonal step between
    two land cells; a run of two or more is a crossing. `skip(x, y)` excludes samples."""
    n = max(1, int(round(haversine_km(p[0], p[1], q[0], q[1]) / WATER_STEP_KM)))
    isolated = longest = run = 0
    for i in range(n + 1):
        x = p[0] + (q[0] - p[0]) * i / n
        y = p[1] + (q[1] - p[1]) * i / n
        if skip is not None and skip(x, y):
            run = 0
            continue
        c, r = int(terrain.col(x)), int(terrain.row(y))
        wet = 0 <= r < terrain.h and 0 <= c < terrain.w and not terrain.land[r, c]
        if wet:
            run += 1
            longest = max(longest, run)
        else:
            if run == 1:
                isolated += 1
            run = 0
    if run == 1:
        isolated += 1
    return isolated, longest


def crosses_water(terrain, p, q):
    """Whether the straight segment p-q crosses a water cell (two consecutive samples)."""
    return water_runs(terrain, p, q)[1] >= 2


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


def cumulative_km(pts):
    out = [0.0]
    for p, q in zip(pts, pts[1:]):
        out.append(out[-1] + haversine_km(p[0], p[1], q[0], q[1]))
    return out


def point_at_km(pts, cum, target):
    """The point at a distance along a polyline, and the index of the vertex before it."""
    for i in range(len(pts) - 1):
        if cum[i + 1] >= target:
            seg = cum[i + 1] - cum[i]
            f = 0.0 if seg == 0 else (target - cum[i]) / seg
            return [round(pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, 4), round(pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f, 4)], i
    return [round(pts[-1][0], 4), round(pts[-1][1], 4)], len(pts) - 2


def insert_vertex(pts, pt, after):
    """Insert pt after vertex `after` unless it coincides with a neighbour; return its index."""
    if [round(c, 4) for c in pts[after]] == pt:
        return after
    if after + 1 < len(pts) and [round(c, 4) for c in pts[after + 1]] == pt:
        return after + 1
    pts.insert(after + 1, pt)
    return after + 1


def place_markers(inf, leg, res, a, b, regions_by_id):
    """The region markers of one leg, as vertices of its drawn points. Returns a list of
    (region id, vertex index, note or None), in order, and mutates res['points']."""
    pts = res["points"]
    out = []
    unknowns = []
    prev_idx = 0
    for t in leg["through"]:
        r = regions_by_id[t["id"]]
        ext = t["extent"]
        if t.get("excursion"):
            # the point of the line nearest the label
            best = min(range(len(pts)), key=lambda i: haversine_km(pts[i][0], pts[i][1], r["lon"], r["lat"]))
            out.append((t["id"], best, "a sortie from the stage before and back: the marker is the point of the line nearest the label"))
            continue
        if ext["kind"] == "unknown":
            unknowns.append((t["id"], len(out)))
            out.append((t["id"], None, None))
            continue
        cum = cumulative_km(pts)
        # the run inside the extent after the previous marker, sampled every 300 m
        inside = []
        step = 0.3
        d = cum[prev_idx]
        total = cum[-1]
        while d <= total + 1e-9:
            p, _ = point_at_km(pts, cum, d)
            if inf.point_in_extent(p, t, r):
                inside.append(d)
            d += step
        if not inside:
            # the search entered the extent (or the extent is a whole-leg corridor); take the entry cell's position
            entry = next((x["entry"] for x in res.get("entries", []) if x["id"] == t["id"] and x["entry"]), None)
            if entry is None:
                best = min(range(len(pts)), key=lambda i: haversine_km(pts[i][0], pts[i][1], r["lon"], r["lat"]))
                out.append((t["id"], best, "the drawn line does not enter the extent as the build measures it; the marker is the point of the line nearest the label"))
                continue
            best = min(range(len(pts)), key=lambda i: haversine_km(pts[i][0], pts[i][1], entry[0], entry[1]))
            out.append((t["id"], best, "the marker is the search's entry point into the extent"))
            prev_idx = best
            continue
        first, last = inside[0], inside[-1]
        gap = any(b - a > 1.5 * step for a, b in zip(inside, inside[1:]))
        whole = first <= step and last >= total - step and not gap
        target = (first + last) / 2
        note = "the whole leg lies inside the extent: the marker is at the middle of the run, as for any region" if whole else None
        if gap and not inf.point_in_extent(point_at_km(pts, cum, target)[0], t, r):
            # the line leaves the extent and comes back, and the middle falls outside:
            # the marker is at the middle of the length that lies inside
            target = inside[len(inside) // 2]
            note = ("the line leaves the extent and comes back: the marker is at the middle of the "
                    "length inside it")
        pt, after = point_at_km(pts, cum, target)
        idx = insert_vertex(pts, pt, after)
        out.append((t["id"], idx, note))
        prev_idx = idx
    # unknown extents: midway between the neighbouring markers along the line
    for rid, pos in unknowns:
        cum = cumulative_km(pts)
        lo = cum[out[pos - 1][1]] if pos > 0 and out[pos - 1][1] is not None else 0.0
        hi = cum[out[pos + 1][1]] if pos + 1 < len(out) and out[pos + 1][1] is not None else cum[-1]
        pt, after = point_at_km(pts, cum, (lo + hi) / 2)
        idx = insert_vertex(pts, pt, after)
        # inserting shifts the later indices
        out = [(i, (v + 1 if v is not None and v > after and i != rid else v), n) for i, v, n in out]
        out[pos] = (rid, idx, "the extent is unknown; the marker is placed midway along the line between the neighbouring markers")
    return out


def march_runs(inf, leg, a, b, via_pts, log, diag, res):
    """The four runs of a march, with and without the roads and the reconstructions,
    their diagnostics written into diag; the drawn points (the run with both), or None
    where no land path exists (diag says so, and the caller draws the chord)."""
    runs = {}
    info = None
    chord_km = haversine_km(a["lon"], a["lat"], b["lon"], b["lat"])
    for roads_on, recon_on in ((True, True), (False, True), (True, False), (False, False)):
        r, inf_ = inf.march(leg, a, b, via_pts, roads_on, recon_on, log)
        runs[(roads_on, recon_on)] = r
        if roads_on and recon_on:
            info = inf_
    win = info["win"]
    diag.update({"window_cells": [win.w, win.h], "resolution_arcsec": round(win.cell * 3600, 1), "neighbours": info["nbrs"],
                 "constraints_applied": info["applied"], "constraints_dropped": info["dropped"]})
    if info["snapped"]:
        diag["endpoint_snapped_km"] = info["snapped"]
    diag["reconstruction_waypoints"] = info.get("considered", [])
    diag["reconstruction_waypoints_used"] = sum(1 for x in info.get("considered", []) if x["in_window"])
    main_run = runs[(True, True)]
    if main_run is None:
        diag["unroutable"] = True
        diag["note"] = "no land path between the stages within the window and the constraints: the chord is drawn, never a sea path" + (": " + "; ".join(log) if log else "")
        diag["path_km"] = round(chord_km, 1)
        return None
    pts = simplify(main_run["lonlat"], a, b, inf.terrain)
    res["entries"] = info["regions"]
    km_with = polyline_km(pts)
    diag.update({"path_km": round(km_with, 1), "detour": round(km_with / chord_km, 2) if chord_km else None,
                 "hours": round(main_run["hours"], 1), "road_share": round(main_run["road_share"], 2)})
    if main_run["recon_share"] is not None:
        diag["reconstruction_share"] = round(main_run["recon_share"], 2)
    comp = {}
    for key, label in (((False, True), "no_roads"), ((True, False), "no_reconstructions"), ((False, False), "neither")):
        other = runs[key]
        if other is None:
            comp[label] = {"unreachable": True}
            continue
        mx, mean = path_separation(main_run["lonlat"], other["lonlat"])
        comp[label] = {"path_km": round(polyline_km(simplify(other["lonlat"], a, b, inf.terrain)), 1), "hours": round(other["hours"], 1),
                       "moved_max_km": mx, "moved_mean_km": mean, "moved": bool(mx is not None and mx > MOVED_KM)}
    diag["runs"] = comp
    diag["moved_by_roads"] = comp["no_roads"].get("moved", False)
    diag["moved_by_reconstructions"] = comp["no_reconstructions"].get("moved", False) if info.get("waypoints") else None
    if log:
        diag["log"] = list(log)
    return pts


def run_branch(inf, br, by_id):
    """One branch, run as a leg is: a march four times, a sail as the water path."""
    t0 = time.time()
    a, b = by_id[br["from"]], by_id[br["to"]]
    log = []
    chord_km = haversine_km(a["lon"], a["lat"], b["lon"], b["lat"])
    chord_pts = [[round(a["lon"], 4), round(a["lat"], 4)], [round(b["lon"], 4), round(b["lat"], 4)]]
    leg = {"from": br["from"], "to": br["to"], "through": br["through"], "constraints": br["constraints"], "branch": True}
    res = {k: br[k] for k in ("id", "case", "name", "unit", "who", "mode", "from", "to", "from_seq", "to_seq", "legs", "via") if k in br}
    diag = {"chord_km": round(chord_km, 1)}
    if common.is_sortie(br):
        # out and back: one search per stretch between the places it reached, joined
        pts, parts = [], []
        way = [a] + [by_id[v] for v in br["via"]] + [b]
        for p, q in zip(way, way[1:]):
            chord = haversine_km(p["lon"], p["lat"], q["lon"], q["lat"])
            part, tmp = {"from": p["id"], "to": q["id"], "chord_km": round(chord, 1)}, {}
            got = march_runs(inf, {**leg, "from": p["id"], "to": q["id"]}, p, q, [], log, part, tmp)
            if got is None:
                got = [[round(p["lon"], 4), round(p["lat"], 4)], [round(q["lon"], 4), round(q["lat"], 4)]]
                diag["unroutable"] = True
            if part.get("endpoint_snapped_km"):
                raise SystemExit(f"branch {br['id']}: a sortie's place lies in the sea on the mask")
            pts += got if not pts else got[1:]
            parts.append(part)
        res["points"] = pts
        diag.update({"chord_km": round(sum(x["chord_km"] for x in parts), 1), "path_km": round(sum(x["path_km"] for x in parts), 1),
                     "hours": round(sum(x.get("hours", 0) for x in parts), 1), "parts": parts,
                     "reconstruction_waypoints_used": sum(x.get("reconstruction_waypoints_used", 0) for x in parts)})
    elif br["mode"] == "march":
        pts = march_runs(inf, leg, a, b, [], log, diag, res)
        res["points"] = pts if pts is not None else chord_pts
        res.pop("entries", None)
    else:
        s, applied, snapped, win = inf.sail(leg, a, b, log)
        diag["why_sail"] = br["sail"]
        if s is None:
            diag["sail_unroutable"] = True
            diag["note"] = "no water path between the harbours within the window: the chord is drawn"
            res["points"] = chord_pts
            diag["path_km"] = round(chord_km, 1)
        else:
            res["points"] = simplify(s["lonlat"], a, b)
            diag["path_km"] = round(polyline_km(res["points"]), 1)
            diag["sail_constraints"] = applied
            if snapped:
                diag["harbour_snapped_km"] = snapped
    diag["seconds"] = round(time.time() - t0, 1)
    res["diagnostics"] = diag
    print(f"branch {br['case']} {br['id']} [{br['mode']}]: path {diag.get('path_km')} km, chord {diag['chord_km']} km"
          + (" UNROUTABLE" if diag.get("unroutable") or diag.get("sail_unroutable") else "") + f", {diag['seconds']} s", file=sys.stderr)
    return res


def cap(s):
    return s[0].upper() + s[1:]


def source_label(sid):
    """'ainsworth1844' -> 'Ainsworth 1844'."""
    import re
    m = re.match(r"([a-z]+)(\d{4})$", sid)
    return f"{m.group(1).capitalize()} {m.group(2)}" if m else sid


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
    recon = json.loads(RECON.read_text(encoding="utf-8")) if RECON.exists() else None
    if recon is None:
        print("warning: data/reconstructions.json missing; running without the reconstructions", file=sys.stderr)
    inf = Inference(ctx, args.neighbours, recon)
    by_id = ctx.by_id
    out_legs = []
    for leg in legs_doc["legs"]:
        if args.legs and leg["n"] not in args.legs:
            continue
        t0 = time.time()
        a, b = by_id[leg["from"]], by_id[leg["to"]]
        log = []
        chord_km = haversine_km(a["lon"], a["lat"], b["lon"], b["lat"])
        res = {"n": leg["n"], "from": leg["from"], "to": leg["to"], "from_seq": leg["from_seq"], "to_seq": leg["to_seq"], "mode": leg["mode"],
               "through": [t["id"] for t in leg["through"]]}
        diag = {"chord_km": round(chord_km, 1), "stathmoi": leg["stathmoi"], "parasangs": leg["parasangs"]}
        if leg.get("parasangs_partial"):
            diag["parasangs_partial"] = leg["parasangs_partial"]
        via_pts = []
        for c in leg["constraints"]:
            if c["kind"] == "via":
                for v in c.get("points", []):
                    via_pts.append(tuple(v) if isinstance(v, list) else (by_id[v]["lon"], by_id[v]["lat"]))
        chord_pts = [[round(a["lon"], 4), round(a["lat"], 4)], [round(b["lon"], 4), round(b["lat"], 4)]]
        if leg.get("zero_length") or chord_km < 0.01:
            res["points"] = chord_pts
            diag.update({"path_km": 0.0, "zero_length": True})
        elif leg["mode"] == "march":
            a_march = a
            voyage_pts = None
            if leg.get("voyage"):
                # by ship to the landing first, then on foot from it
                v = leg["voyage"]
                a_march = {"id": "landing", "name": v["identification"], "lon": v["lon"], "lat": v["lat"],
                           "feature_type": "landing", "coord_confidence": "medium"}
                sv, _, snapped_v, _ = inf.sail({"constraints": []}, a, a_march, log)
                if sv is None:
                    voyage_pts = [chord_pts[0], [round(v["lon"], 4), round(v["lat"], 4)]]
                    diag["voyage_note"] = "no water path to the landing: the chord is drawn"
                else:
                    voyage_pts = simplify(sv["lonlat"], a, a_march)
                    if snapped_v:
                        diag["voyage_harbour_snapped_km"] = snapped_v
                diag["voyage_km"] = round(polyline_km(voyage_pts), 1)
                diag["landing"] = {"identification": v["identification"], "source": v["source"], "page": v["page"]}
            pts_m = march_runs(inf, leg, a_march, b, via_pts, log, diag, res)
            res["points"] = pts_m if pts_m is not None else [[round(a_march["lon"], 4), round(a_march["lat"], 4)], chord_pts[1]]
            if voyage_pts:
                res["landing_vertex"] = len(voyage_pts) - 1
                res["points"] = voyage_pts + res["points"][1:]
                diag["path_km"] = round(polyline_km(res["points"]), 1)
                diag["detour"] = round(diag["path_km"] / chord_km, 2) if chord_km else None
        else:   # sail
            s, applied, snapped, win = inf.sail(leg, a, b, log)
            diag["why_sail"] = leg["sail"]
            if s is None:
                diag["sail_unroutable"] = True
                diag["note"] = "no water path between the harbours within the window: the chord is drawn" + (": " + "; ".join(log) if log else "")
                res["points"] = chord_pts
                diag["path_km"] = round(chord_km, 1)
            else:
                res["points"] = simplify(s["lonlat"], a, b)
                diag["path_km"] = round(polyline_km(res["points"]), 1)
                diag["sail_constraints"] = applied
                if snapped:
                    diag["harbour_snapped_km"] = snapped
            diag["window_cells"] = [win.w, win.h]
            diag["resolution_arcsec"] = round(win.cell * 3600, 1)
        diag["seconds"] = round(time.time() - t0, 1)
        res["diagnostics"] = diag
        out_legs.append(res)
        mv = diag.get("runs", {})
        print(f"leg {leg['n']:2d} {leg['from']} -> {leg['to']} [{leg['mode']}]"
              + (f" through {', '.join(res['through'])}" if res["through"] else "")
              + f": path {diag.get('path_km')} km, chord {diag['chord_km']} km"
              + (f", roads moved {mv['no_roads'].get('moved_max_km')} km, reconstructions moved {mv['no_reconstructions'].get('moved_max_km')} km" if mv else "")
              + (" UNROUTABLE" if diag.get("unroutable") or diag.get("sail_unroutable") else "")
              + f", {diag['seconds']} s", file=sys.stderr)

    # the branches (Wave 10, Phase 5): every other body that went its own way
    out_branches = []
    for br in legs_doc.get("branches", []):
        if args.legs and not set(br["legs"]) & set(args.legs):
            continue
        out_branches.append(run_branch(inf, br, by_id))

    # the markers: one per stage, region markers on the line
    stages_all = common.route_of(ctx.places["places"])
    regions_by_id = {p["id"]: p for p in stages_all}
    legs_by_n = {l["n"]: l for l in legs_doc["legs"]}
    markers = {}
    for l in out_legs:
        leg = legs_by_n[l["n"]]
        a, b = by_id[l["from"]], by_id[l["to"]]
        if leg["through"]:
            placed = place_markers(inf, leg, l, a, b, regions_by_id)
            for rid, idx, note in placed:
                markers[rid] = (l["n"], idx, note)
        l.pop("entries", None)
    stage_marks = []
    complete = not args.legs
    cum_total = 0.0
    prev_point = None
    for p in stages_all:
        m = {"sequence": p["route_sequence"], "id": p["id"], "kind": common.stage_kind(p)}
        if m["kind"] == "point":
            m["point"] = [round(p["lon"], 4), round(p["lat"], 4)]
            starts = [l for l in out_legs if l["from"] == p["id"]]
            ends = [l for l in out_legs if l["to"] == p["id"]]
            if starts:
                m["leg"], m["vertex"] = starts[0]["n"], 0
            elif ends:
                m["leg"], m["vertex"] = ends[0]["n"], len(ends[0]["points"]) - 1
        else:
            if p["id"] in markers:
                n, idx, note = markers[p["id"]]
                leg_pts = next(l for l in out_legs if l["n"] == n)["points"]
                m["leg"], m["vertex"], m["point"] = n, idx, [round(c, 4) for c in leg_pts[idx]]
                if note:
                    m["note"] = note
            else:
                m["point"] = [round(p["lon"], 4), round(p["lat"], 4)]
                m["note"] = "not placed (partial run)"
        stage_marks.append(m)
    # kilometres along the line between consecutive markers, over the drawn points
    if complete:
        route_cum = {}   # (leg n, vertex) -> km from the start of the march
        total = 0.0
        for l in out_legs:
            cum = cumulative_km(l["points"])
            for i, c in enumerate(cum):
                route_cum[(l["n"], i)] = total + c
            total += cum[-1]
        prev = None
        for m in stage_marks:
            at = route_cum.get((m.get("leg"), m.get("vertex")))
            m["km_along"] = round(at, 1) if at is not None else None
            m["km_from_previous"] = round(at - prev, 1) if at is not None and prev is not None else (0.0 if prev is None else None)
            if at is not None:
                prev = at
        km_at = {m["sequence"]: m["km_along"] for m in stage_marks}
        # the parasang diagnostic, per figure, between the markers its span names
        flagged = 0
        for l in out_legs:
            leg = legs_by_n[l["n"]]
            d = l["diagnostics"]
            # figures that share a span are one count over it (two figures of fifteen
            # parasangs over the same stretch are thirty, not two rates); a group in which
            # a figure has stages but no parasangs is partial and gets no rate
            groups = {}
            for f in leg["figures"]:
                groups.setdefault(tuple(f["span"]), []).append(f)
            figs = []
            any_flag = False
            for span, fs in groups.items():
                s0, s1 = span
                if km_at.get(s0) is None or km_at.get(s1) is None:
                    continue
                span_km = km_at[s1] - km_at[s0]
                st = sum(f["stathmoi"] or 0 for f in fs) or None
                pa = sum(f["parasangs"] or 0 for f in fs) or None
                partial = any(f["stathmoi"] and not f["parasangs"] for f in fs) and pa is not None
                fd = {"span": list(span), "span_km": round(span_km, 1), "stathmoi": st, "parasangs": pa, "refs": sorted({f["ref"] for f in fs}),
                      "figures": len(fs)}
                if partial:
                    fd["parasangs_partial"] = True
                if pa and not partial:
                    fd["km_per_parasang"] = round(span_km / pa, 2)
                    fd["parasang_flag"] = not (PARASANG_RANGE[0] <= fd["km_per_parasang"] <= PARASANG_RANGE[1])
                    any_flag |= fd["parasang_flag"]
                if st:
                    fd["km_per_stathmos"] = round(span_km / st, 1)
                figs.append(fd)
            d["figures"] = figs
            # the leg's own headline: its parasangs over its own markers, where the figures sum to the leg
            if leg["parasangs"] and figs:
                lo = min(x["span"][0] for x in figs)
                hi = max(x["span"][1] for x in figs)
                if km_at.get(lo) is not None and km_at.get(hi) is not None:
                    d["span"] = [lo, hi]
                    d["span_km"] = round(km_at[hi] - km_at[lo], 1)
                    d["km_per_parasang"] = round(d["span_km"] / leg["parasangs"], 2)
                    d["parasang_flag"] = not (PARASANG_RANGE[0] <= d["km_per_parasang"] <= PARASANG_RANGE[1])
            if any_flag:
                flagged += 1
            if leg["stathmoi"] and figs:
                lo = min(x["span"][0] for x in figs)
                hi = max(x["span"][1] for x in figs)
                if km_at.get(lo) is not None and km_at.get(hi) is not None:
                    d["km_per_stathmos"] = round((km_at[hi] - km_at[lo]) / leg["stathmoi"], 1)
    # confidence
    counts = {"attested": 0, "inferred": 0, "uncertain": 0}
    for l in out_legs:
        leg = legs_by_n[l["n"]]
        d = l["diagnostics"]
        a, b = by_id[leg["from"]], by_id[leg["to"]]
        why = []
        lows = [p["id"] for p in (a, b) if p["coord_confidence"] in UNCERTAIN_CONFIDENCE]
        if lows:
            why.append("the position of " + " and ".join(by_id[x]["name"] for x in lows) + " is reconstructed (low confidence)")
        bad = [f for f in d.get("figures", []) if f.get("km_per_parasang") is not None and not (PARASANG_DISAGREE[0] <= f["km_per_parasang"] <= PARASANG_DISAGREE[1])]
        for f in bad:
            why.append(f"{f['km_per_parasang']} km a parasang over stages {f['span'][0]}-{f['span'][1]} disagrees with the text's {f['parasangs']} parasangs")
        if d.get("unroutable") or d.get("sail_unroutable"):
            why.append("no path was found and the chord is drawn")
        if leg.get("voyage"):
            v = leg["voyage"]
            why.append(f"the text does not name the landing; {source_label(v['source'])}'s reading (p. {v['page']}), {v['identification']}, is drawn")
        if why:
            l["confidence"] = "uncertain"
            l["why_uncertain"] = "; ".join(why)
        elif leg.get("attested") is not None:
            l["confidence"] = "attested"
            l["attested_by"] = leg["clues"][leg["attested"]]
        else:
            l["confidence"] = "inferred"
        counts[l["confidence"]] += 1
        # the sentence the sidebar shows
        if l["confidence"] == "attested":
            l["sentence"] = f"The text gives the way: {l['attested_by']['text']} ({l['attested_by']['ref']})."
        elif l["confidence"] == "uncertain":
            l["sentence"] = "Inferred from the terrain" + (" and the reconstructions" if d.get("reconstruction_waypoints_used") else "") + "; uncertain because " + l["why_uncertain"] + "."
        else:
            l["sentence"] = "Inferred from the terrain" + (" and the reconstructions" if d.get("reconstruction_waypoints_used") else "") + "; the least-cost path meets no contradiction in the text."
    # the branches' confidence and sentence, on the legs' rules; a branch whose way the
    # text does not give at all says so and is uncertain whatever the search found
    branches_by_id = {b["id"]: b for b in legs_doc.get("branches", [])}
    b_counts = {"attested": 0, "inferred": 0, "uncertain": 0}
    for ob in out_branches:
        br = branches_by_id[ob["id"]]
        d = ob["diagnostics"]
        why = []
        lows = [x for x in (br["from"], *br.get("via", []), br["to"]) if by_id[x]["coord_confidence"] in UNCERTAIN_CONFIDENCE]
        if lows:
            why.append("the position of " + " and ".join(by_id[x]["name"] for x in lows) + " is reconstructed (low confidence)")
        if d.get("unroutable") or d.get("sail_unroutable"):
            why.append("no path was found and the chord is drawn")
        if br.get("why_uncertain"):
            why.append(br["why_uncertain"])
        how = "by sea" if br["mode"] == "sail" else "by land"
        if why:
            ob["confidence"] = "uncertain"
            ob["why_uncertain"] = "; ".join(why)
            ob["sentence"] = (f"{br['summary']} ({br['refs'][0]}, {br['refs'][-1]}); uncertain because {ob['why_uncertain']}." if common.is_sortie(br)
                              else f"{cap(br['name'])} went {how}; uncertain because {ob['why_uncertain']}.")
        elif br.get("attested") is not None:
            ob["confidence"] = "attested"
            ob["attested_by"] = br["clues"][br["attested"]]
            ob["sentence"] = f"{cap(br['name'])} went {how}; the text gives the way: {ob['attested_by']['text']} ({ob['attested_by']['ref']})."
        else:
            ob["confidence"] = "inferred"
            way = (f"the shortest water path, by ship as the text says ({br['sail']['ref']})" if br["mode"] == "sail"
                   else "inferred from the terrain" + (" and the reconstructions" if d.get("reconstruction_waypoints_used") else ""))
            ob["sentence"] = f"{cap(br['name'])} went {how}: {way}."
        b_counts[ob["confidence"]] += 1
    # the legs a branch spans are divided, and their sentence names the other bodies
    for l in out_legs:
        others = [ob for ob in out_branches if l["n"] in ob["legs"]]
        if others:
            l["divided"] = [ob["id"] for ob in others]
            l["sentence"] += " The army was divided here: " + "; ".join(
                f"{ob['name']} went {'by sea' if ob['mode'] == 'sail' else 'by land'} (the thin line)" for ob in others) + "."
    land = [l for l in out_legs if l["mode"] == "march" and "runs" in l["diagnostics"]]
    moved_roads = sum(1 for l in land if l["diagnostics"]["moved_by_roads"])
    with_recon = [l for l in land if l["diagnostics"].get("moved_by_reconstructions") is not None]
    moved_recon = sum(1 for l in with_recon if l["diagnostics"]["moved_by_reconstructions"])
    flagged = sum(1 for l in out_legs if any(f.get("parasang_flag") for f in l["diagnostics"].get("figures", [])))
    n_fig = sum(1 for l in out_legs for f in l["diagnostics"].get("figures", []) if "km_per_parasang" in f)
    n_flag = sum(1 for l in out_legs for f in l["diagnostics"].get("figures", []) if f.get("parasang_flag"))
    unroutable = [l["n"] for l in out_legs if l["diagnostics"].get("unroutable") or l["diagnostics"].get("sail_unroutable")]
    snapped = {l["from"] if k == "from" else l["to"]: v for l in out_legs for k, v in l["diagnostics"].get("endpoint_snapped_km", {}).items()}
    elapsed = time.time() - t_start
    doc = {
        "meta": {
            "title": "The line of march inferred from the text, the terrain and the reconstructions, leg by leg",
            "made_by": "scripts/infer_route.py",
            "run": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "seconds": round(elapsed),
            "method": ("a least-cost path over the DEM per leg between consecutive point stages: Dijkstra on the window's directed graph of 16 (or 8) neighbours, "
                       "the edge cost being walking time by Tobler's hiking function on the signed slope in the direction of travel, "
                       "water impassable from the vector-derived mask, HydroRIVERS reaches as linear barriers priced by discharge, "
                       "Itiner-e roads and the researchers' cited waypoints (data/reconstructions.json) as multiplicative attractors each run with and without, "
                       "the regions the leg passes (data/legs.json through) chained by dynamic programming over their extents with the best entry cell chosen jointly, "
                       "the constraints of data/legs.json (bank, corridor, via, avoid) applied as masks, penalties and chaining; a march never on water, "
                       "an unroutable leg drawn as its chord; sea legs only where the text says so or no land path exists, the shortest water path, "
                       "kept near the coast where the text implies coasting; a marker on the line for every region stage; parasangs a diagnostic, never a target; "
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
                "reconstructions": {"buffer_km": RECON_KM, "factor_per_source": RECON_FACTOR, "floor": RECON_FLOOR,
                                    "note": "a waypoint attracts, never forces: the text constrains, the scholars attract, the terrain decides; run with and without"},
                "regions": {"rule": "the path must enter every region of the leg's through, in order; extents from data/legs.json; chained by dynamic programming with a virtual source joined to every reachable cell of the previous region at its cost",
                            "waypoint_order": "via points and regions ordered by their projection onto the leg's chord"},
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
                "reconstructions": "data/reconstructions.json: " + ("; ".join(s["citation"] for s in recon["sources"]) if recon else "none"),
                "legs": "data/legs.json (scripts/seed_legs.py): Xenophon's stages, parasangs, clues and the regions passed, cited",
                "stages": "data/places.json, coordinates unchanged",
                "areas": "data/areas.json: the region polygons used as extents",
            },
            "not_modelled": ["marsh", "desert going and water", "season and snow", "the baggage train and the pace of an army", "anything a commentary says beyond its cited waypoints"],
            "confidence": {
                "attested": "the text names the road, pass, valley or crossing (data/legs.json attested) and the path follows it",
                "inferred": "the least-cost path meets no contradiction",
                "uncertain": "an endpoint is a low-confidence point, or a figure's implied kilometres per parasang disagree with the text, or no path was found",
                "drawing": "every march leg is drawn solid whatever its confidence (Wave 9); the uncertainty is said in words in the sidebar and on the provenance page",
            },
            "stages_rule": "stages[] has one marker per stage: a point stage its coordinate; a region stage the midpoint of the path's run inside its extent after the previous marker (the entry point when the run is the whole leg), a vertex of its leg's points; an excursion the point of the line nearest its label; an unknown extent midway between its neighbours; km_from_previous along the drawn line",
            "versions": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
                         "tifffile": tifffile.__version__, "shapely": shapely.__version__, "pillow": PIL.__version__},
            "counts": {"legs": len(out_legs), "stages": len(stage_marks),
                       "stages_by_kind": {k: sum(1 for m in stage_marks if m["kind"] == k) for k in ("point", "region")},
                       "by_confidence": counts, "by_mode": {m: sum(1 for l in out_legs if l["mode"] == m) for m in ("march", "sail")},
                       "with_voyage": sum(1 for l in out_legs if l.get("landing_vertex") is not None),
                       "branches": len(out_branches), "sorties": sum(1 for b in out_branches if common.is_sortie(b)), "branches_by_mode": {m: sum(1 for b in out_branches if b["mode"] == m) for m in ("march", "sail")},
                       "branches_by_confidence": b_counts, "divided_legs": sum(1 for l in out_legs if l.get("divided")),
                       "land_legs_compared": len(land), "moved_by_roads": moved_roads,
                       "land_legs_with_waypoints": len(with_recon), "moved_by_reconstructions": moved_recon,
                       "waypoints_considered": sum(len(l["diagnostics"].get("reconstruction_waypoints", [])) for l in out_legs),
                       "waypoints_in_a_window": sum(l["diagnostics"].get("reconstruction_waypoints_used", 0) for l in out_legs),
                       "legs_with_a_waypoint_in_window": sum(1 for l in out_legs if l["diagnostics"].get("reconstruction_waypoints_used")),
                       "parasang_figures": n_fig, "parasang_figures_flagged": n_flag, "legs_with_a_flag": flagged,
                       "unroutable": unroutable, "endpoints_snapped_km": snapped,
                       "path_km_total": round(sum(l["diagnostics"].get("path_km") or 0 for l in out_legs), 1),
                       "chord_km_total": round(sum(l["diagnostics"]["chord_km"] for l in out_legs), 1)},
        },
        "stages": stage_marks,
        "legs": out_legs,
        "branches": out_branches,
    }
    # the sea rule's check: no march path touches a water cell, the segments that join a
    # snapped endpoint to its land cell excepted. A failure, not a listing.
    t = inf.terrain
    failures, grazes = [], []
    checks = []
    for l in out_legs:
        if l["mode"] == "sail" or l["diagnostics"].get("unroutable") or l["diagnostics"].get("zero_length"):
            continue
        a, b, pts = by_id[l["from"]], by_id[l["to"]], l["points"]
        if l.get("landing_vertex") is not None:
            v = legs_by_n[l["n"]]["voyage"]
            a, pts = {"lon": v["lon"], "lat": v["lat"]}, pts[l["landing_vertex"]:]
        checks.append((f"leg {l['n']} {l['from']} -> {l['to']}", l, a, b, pts))
    for ob in out_branches:
        if ob["mode"] == "march" and not ob["diagnostics"].get("unroutable"):
            checks.append((f"branch {ob['id']} {ob['from']} -> {ob['to']}", ob, by_id[ob["from"]], by_id[ob["to"]], ob["points"]))
    for name, l, a, b, pts in checks:
        snap = l["diagnostics"].get("endpoint_snapped_km", {})
        def skip(x, y):
            return (("from" in snap and haversine_km(x, y, a["lon"], a["lat"]) <= snap["from"] + 0.5)
                    or ("to" in snap and haversine_km(x, y, b["lon"], b["lat"]) <= snap["to"] + 0.5))
        crossings = grazes_leg = 0
        for p, q in zip(pts, pts[1:]):
            iso, longest = water_runs(t, p, q, skip)
            grazes_leg += iso
            if longest >= 2:
                crossings += 1
        if grazes_leg:
            grazes.append({"leg": l.get("n", l.get("id")), "grazed_corners": grazes_leg})
        if crossings:
            failures.append(f"{name}: {crossings} segment(s) cross water")
    doc["meta"]["water_check"] = {"rule": f"every {int(WATER_STEP_KM * 1000)} m along every march path sampled against the mask, the joins to a snapped endpoint excepted; "
                                          "two consecutive samples on water are a crossing and fail the run; a single sample is the corner of a water cell grazed by a diagonal step between two land cells, counted here",
                                  "failures": failures, "grazed_corners": grazes}
    if failures:
        for f in failures:
            print("WATER:", f, file=sys.stderr)
    json_text = json.dumps(doc, ensure_ascii=False, indent=1)
    import pathlib
    pathlib.Path(args.out).write_text(json_text + "\n", encoding="utf-8")
    c = doc["meta"]["counts"]
    print(f"wrote {args.out}: {c['legs']} legs, {c['by_confidence']}, roads moved {c['moved_by_roads']} of {c['land_legs_compared']}, "
          f"reconstructions moved {c['moved_by_reconstructions']} of {c['land_legs_with_waypoints']}, {c['parasang_figures_flagged']} of {c['parasang_figures']} parasang figures flagged, "
          f"unroutable {c['unroutable']}, {c['branches']} branches {c['branches_by_confidence']}, {elapsed / 60:.1f} min", file=sys.stderr)
    if failures:
        raise SystemExit(f"{len(failures)} march path(s) touch water; the sea rule forbids it")
    return 0


if __name__ == "__main__":
    sys.exit(main())
