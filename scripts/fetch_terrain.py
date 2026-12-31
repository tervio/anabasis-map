#!/usr/bin/env python3
"""Make the relief under the map (Wave 7): data/terrain.json, the greyscale relief
image beside it, and the water mask it was cut with.

    python3 scripts/fetch_terrain.py                  # DEM resolution if it fits the budget, else 30"
    python3 scripts/fetch_terrain.py --resolution 30  # force 30 arc-seconds
    python3 scripts/fetch_terrain.py --cache DIR      # keep the Natural Earth download

Inputs: data/raw/etopo2022_15s_box.tif (ETOPO 2022, NOAA NCEI, public domain, 15
arc-seconds, cut to the map box), the Natural Earth 10m land polygons from the GitHub
mirror scripts/fetch_geo.py uses (the only network call), data/geo.json with
data/paleo.json for the lakes and the reconstructed Gulf head. Needs numpy, tifffile,
Pillow and shapely (requirements.txt); no GDAL.

The water mask comes from vectors, never from elevation (the Caspian is below sea
level, the Dead Sea far below, the delta near zero): land is the Natural Earth land
polygons, minus the water of c. 400 BC, plus the lakes geo.json draws. The ancient
water is derived, not digitised: within each paleo coast replace_box the box is split
by the reconstructed coastline (as scripts/common.py joins it to the modern coast) and
the side the modern sea is on is water. Every water cell of the image is one flat
value, every land cell a hillshade with a slope shade blended in, so that the pages
can blend the one greyscale image onto the theme's land colour with CSS
(mix-blend-mode) and the water keeps the theme's colour in both themes.

Outputs, all committed, none hand-edited:
  data/terrain.json      bbox, pixel size, source, method, blend, sizes, the budget
  data/relief.webp       the image the interactive map inlines
  data/relief.jpg        the same image as JPEG, for the SVG (viewers beyond browsers)
  data/terrain_mask.png  the water mask at the DEM's resolution, 1-bit, unfiltered
                         rows so that the standard-library build can read it
The build inlines the images as data URIs; running it twice gives no diff because the
bytes are made here, once.
"""

import argparse
import base64
import datetime
import io
import json
import math
import pathlib
import struct
import sys
import urllib.request
import zlib

import numpy as np
import tifffile
from PIL import Image, ImageDraw
from shapely.geometry import LineString, MultiLineString, Polygon, box, shape
from shapely.ops import polygonize, unary_union

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common  # noqa: E402

ROOT = common.ROOT
DEM = ROOT / "data" / "raw" / "etopo2022_15s_box.tif"
OUT_JSON = common.TERRAIN
RELIEF_WEBP = ROOT / "data" / "relief.webp"
RELIEF_JPG = ROOT / "data" / "relief.jpg"
MASK = ROOT / "data" / "terrain_mask.png"

NE_TAG = "v5.1.2"
NE_LAND = f"https://raw.githubusercontent.com/nvkelso/natural-earth-vector/{NE_TAG}/geojson/ne_10m_land.geojson"

# Hillshade: light from the north-west, 45 degrees up, the usual cartographic
# convention; the vertical exaggeration makes the relief legible at the scale of a
# whole march, where real slopes are a few degrees across a screen pixel.
AZIMUTH_DEG = 315.0
ALTITUDE_DEG = 45.0
Z_FACTOR = 2.0
# The greyscale: FLAT is the value of flat ground and of every water cell, neutral
# under the blend modes the pages use (overlay, soft-light, hard-light: 50% grey
# leaves the base colour unchanged). Lit slopes go above it, shaded ones below, and
# steep ground is darkened a little whichever way it faces.
FLAT = 128
SHADE_GAIN = 150.0        # grey levels per unit of (hillshade - flat hillshade)
SLOPE_SHADE = 45.0        # grey levels taken off at a slope of SLOPE_FULL degrees or more
SLOPE_FULL = 35.0

# Encoding and the budget (docs/ROADMAP.md, Wave 7): the interactive map stays under
# 8 MB on disk and the SVG under 6 MB. The vectors, text and script of each page take
# a share, so the base64 of each image may take at most IMAGE_BUDGET; if the DEM's own
# resolution does not fit, the image is made at 30 arc-seconds and terrain.json says so.
WEBP_QUALITY = 80
JPEG_QUALITY = 78
PAGE_BUDGET = {"html": 8 * 1024 * 1024, "svg": 6 * 1024 * 1024}
IMAGE_BUDGET = {"html": 4.5 * 1024 * 1024, "svg": 4.5 * 1024 * 1024}   # base64 bytes
RESOLUTIONS = {15: 1, 30: 2}   # arc-seconds -> block size over the 15" DEM


def fetch(url, cache):
    if cache:
        cached = cache / url.rsplit("/", 1)[1]
        if cached.exists():
            return cached.read_bytes()
    print("fetching", url, file=sys.stderr)
    req = urllib.request.Request(url, headers={"User-Agent": "anabasis-map fetch_terrain.py"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = resp.read()
    if cache:
        cache.mkdir(parents=True, exist_ok=True)
        cached.write_bytes(data)
    return data


# ---- the DEM ---------------------------------------------------------------------

def read_dem():
    """(elevation int16 array, bbox, cell size in degrees) from the GeoTIFF tags."""
    with tifffile.TiffFile(DEM) as t:
        page = t.pages[0]
        tie = page.tags["ModelTiepointTag"].value
        scale = page.tags["ModelPixelScaleTag"].value
        nodata = page.tags.get("GDAL_NODATA")
        arr = page.asarray()
    h, w = arr.shape
    x0, y1 = float(tie[3]), float(tie[4])
    dx, dy = float(scale[0]), float(scale[1])
    bbox = [round(x0, 6), round(y1 - h * dy, 6), round(x0 + w * dx, 6), round(y1, 6)]
    nd = int(nodata.value) if nodata is not None else None
    if nd is not None and (arr == nd).any():
        raise SystemExit(f"{DEM.name} has nodata cells; fill them before shading")
    return arr, bbox, dx


# ---- the water mask, from vectors ------------------------------------------------

def rasterize(polys, width, height, bbox, image=None, value=255):
    """Fill polygons into a PIL 'L' image in cell space. Exteriors are filled with
    value and holes with 255 - value; polygons are drawn largest first, so that an
    island inside a hole (drawn later, being smaller) comes out right."""
    x0, y0, x1, y1 = bbox
    sx, sy = width / (x1 - x0), height / (y1 - y0)
    img = image or Image.new("L", (width, height), 0)
    draw = ImageDraw.Draw(img)
    for poly in sorted(polys, key=lambda p: -p.area):
        ext = [((x - x0) * sx, (y1 - y) * sy) for x, y in poly.exterior.coords]
        if len(ext) >= 3:
            draw.polygon(ext, fill=value)
        for ring in poly.interiors:
            hole = [((x - x0) * sx, (y1 - y) * sy) for x, y in ring.coords]
            if len(hole) >= 3:
                draw.polygon(hole, fill=255 - value)
    return img


def polygons(geom):
    if geom.geom_type == "Polygon":
        return [geom]
    if hasattr(geom, "geoms"):
        return [p for g in geom.geoms for p in polygons(g)]
    return []


def ancient_water(ctx, bbox):
    """Within each coast replace_box of data/paleo.json: the faces of the box cut by
    the coast the build draws there (the reconstruction joined to the modern coast),
    classified by where the modern sea is. Returns (water polygons, report)."""
    water, report = [], []
    for layer, spec in ((l, s) for p in ctx.paleos for l, s in p["layers"].items()):
        if common.PALEO_LAYERS.get(layer) != "coasts":
            continue
        bx = common._box_intersection(spec["replace_box"], bbox)
        clip = box(*bx)
        lines = [LineString(c).intersection(clip) for c in ctx.geo["coasts"]]
        lines = [l for l in lines if not l.is_empty]
        faces = list(polygonize(unary_union([clip.boundary] + lines)))
        modern_land = unary_union([shape(f["geometry"]) for f in ctx.ne_land]).intersection(clip)
        modern_sea = clip.difference(modern_land)
        rows = []
        for f in faces:
            sea_part = f.intersection(modern_sea).area
            rows.append({"area_deg2": round(f.area, 4), "modern_sea_share": round(sea_part / f.area, 3) if f.area else 0,
                         "modern_sea_area": sea_part, "centroid": [round(f.centroid.x, 3), round(f.centroid.y, 3)]})
        # the water side: the face holding the bulk of the modern sea, and any other
        # face that is mostly modern sea (a second bay cut off by a dangling line)
        biggest = max(range(len(faces)), key=lambda i: rows[i]["modern_sea_area"]) if faces else None
        for i, f in enumerate(faces):
            is_water = i == biggest or rows[i]["modern_sea_share"] > 0.5
            rows[i]["water"] = is_water
            del rows[i]["modern_sea_area"]
            if is_water:
                water.extend(polygons(f))
        report.append({"layer": layer, "replace_box": spec["replace_box"], "coast_lines": len(lines),
                       "faces": rows, "rule": "the face holding most of the modern sea is water, as is any face more than half modern sea; the rest is land"})
    return water, report


def build_mask(ctx, bbox, width, height):
    """1 = land. Natural Earth land, with the ancient water of each reconstructed coast cut out
    and the lakes the basemap draws (the fine level where it exists) cut out."""
    land_polys = []
    clip = box(*bbox)
    for f in ctx.ne_land:
        g = shape(f["geometry"]).intersection(clip)
        land_polys.extend(polygons(g))
    img = rasterize(land_polys, width, height, bbox)
    water, report = ancient_water(ctx, bbox)
    # inside each coast replace_box the split decides everything: land faces become
    # land even where the modern map has water (the Shatt al-Arab, Bubiyan)
    for r in report:
        bx = common._box_intersection(r["replace_box"], bbox)
        img = rasterize([box(*bx)], width, height, bbox, image=img, value=255)
    img = rasterize(water, width, height, bbox, image=img, value=0)
    lakes_src = ctx.geo["fine"]["lakes"] if ctx.geo.get("fine") else ctx.geo["lakes"]
    lakes = [Polygon(l["pts"]) for l in lakes_src if len(l["pts"]) >= 3]
    lakes = [p if p.is_valid else p.buffer(0) for p in lakes]
    img = rasterize([q for p in lakes for q in polygons(p)], width, height, bbox, image=img, value=0)
    mask = np.asarray(img, dtype=np.uint8) > 127
    return mask, report, len(land_polys), len(lakes)


def write_mask_png(path, mask):
    """A 1-bit greyscale PNG, every row unfiltered, so scripts/common.py can read it
    with zlib alone. 1 = land = white."""
    h, w = mask.shape
    packed = np.packbits(mask.astype(np.uint8), axis=1)
    raw = b"".join(b"\x00" + row.tobytes() for row in packed)
    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body) & 0xFFFFFFFF)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 1, 0, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    path.write_bytes(png)
    return len(png)


# ---- the relief ------------------------------------------------------------------

def hillshade(dem, bbox, cell_deg):
    """Greyscale around FLAT: hillshade from the north-west with a slope shade."""
    h, w = dem.shape
    lat = bbox[3] - (np.arange(h) + 0.5) * cell_deg
    m_per_deg = 111_320.0
    dy = cell_deg * m_per_deg
    dx = (cell_deg * m_per_deg * np.cos(np.radians(lat))).astype(np.float32)[:, None]
    z = dem.astype(np.float32) * Z_FACTOR
    gy, gx = np.gradient(z, axis=0), np.gradient(z, axis=1)
    gx /= dx
    gy /= -dy            # rows run north to south
    slope = np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)       # from north, clockwise, as the azimuth
    zen = np.radians(90.0 - ALTITUDE_DEG)
    az = np.radians(AZIMUTH_DEG)
    hs = np.cos(zen) * np.cos(slope) + np.sin(zen) * np.sin(slope) * np.cos(az - aspect)
    flat = math.cos(zen)
    true_slope = np.degrees(np.arctan(np.tan(slope) / Z_FACTOR))
    v = FLAT + SHADE_GAIN * (hs - flat) - SLOPE_SHADE * np.minimum(true_slope / SLOPE_FULL, 1.0)
    return np.clip(np.rint(v), 0, 255).astype(np.uint8)


def block_mean(a, n):
    h, w = a.shape
    return a[:h - h % n, :w - w % n].reshape(h // n, n, w // n, n).mean(axis=(1, 3))


def encode(img, fmt, quality):
    buf = io.BytesIO()
    if fmt == "webp":
        img.save(buf, "WEBP", quality=quality, method=6)
    else:
        img.save(buf, "JPEG", quality=quality, optimize=True, progressive=False, subsampling=0)
    return buf.getvalue()


def make_images(dem, mask, bbox, cell_deg, block):
    """The relief at the DEM's resolution (block 1) or coarsened by block mean."""
    if block > 1:
        d = block_mean(dem, block)
        m = block_mean(mask.astype(np.float32), block) >= 0.5
    else:
        d, m = dem, mask
    grey = hillshade(d, bbox, cell_deg * block)
    grey[~m] = FLAT
    img = Image.fromarray(grey, "L")
    return img, encode(img, "webp", WEBP_QUALITY), encode(img, "jpg", JPEG_QUALITY), int(m.sum()), int((~m).sum())


def b64_len(n):
    return 4 * ((n + 2) // 3)


# ---- main ------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--resolution", type=int, choices=sorted(RESOLUTIONS), help="arc-seconds; default: the DEM's own if it fits the budget, else 30")
    ap.add_argument("--cache", type=pathlib.Path, help="directory to keep the Natural Earth download in")
    args = ap.parse_args()

    ctx = common.load_context()
    dem, bbox, cell_deg = read_dem()
    if bbox != ctx.geo["meta"]["bbox"]:
        raise SystemExit(f"the DEM covers {bbox}, geo.json {ctx.geo['meta']['bbox']}")
    h, w = dem.shape
    print(f"DEM {w} x {h} cells of {cell_deg * 3600:.0f} arc-seconds, {dem.min()} to {dem.max()} m", file=sys.stderr)

    ctx.ne_land = json.loads(fetch(NE_LAND, args.cache))["features"]
    mask, report, n_land, n_lakes = build_mask(ctx, bbox, w, h)
    mask_bytes = write_mask_png(MASK, mask)
    print(f"mask: {int(mask.sum())} land cells, {int((~mask).sum())} water; {n_land} land polygons, {n_lakes} lakes; {mask_bytes // 1024} KB", file=sys.stderr)
    for r in report:
        for f in r["faces"]:
            print(f"  {r['layer']} box face at {f['centroid']}: {f['area_deg2']} deg2, modern sea {f['modern_sea_share']:.0%} -> {'water' if f['water'] else 'land'}", file=sys.stderr)

    # the places check the build repeats, here so the maker sees it first
    problems = common.validate_terrain({"meta": {"bbox": bbox}, "images": {"html": {}, "svg": {}}, "mask": {"width": w, "height": h}},
                                       ctx.geo, ctx.places, (w, h, [row.tobytes() for row in np.packbits(mask.astype(np.uint8), axis=1)]))
    for p in problems:
        if "lies on a water cell" in p:
            print("warning:", p, file=sys.stderr)

    tried = {}
    chosen = None
    for arcsec in sorted(RESOLUTIONS):
        if args.resolution and arcsec != args.resolution:
            continue
        block = RESOLUTIONS[arcsec]
        img, webp, jpg, land_px, water_px = make_images(dem, mask, bbox, cell_deg, block)
        tried[arcsec] = {"width": img.width, "height": img.height, "webp_bytes": len(webp), "jpeg_bytes": len(jpg),
                         "webp_base64": b64_len(len(webp)), "jpeg_base64": b64_len(len(jpg))}
        fits = tried[arcsec]["webp_base64"] <= IMAGE_BUDGET["html"] and tried[arcsec]["jpeg_base64"] <= IMAGE_BUDGET["svg"]
        tried[arcsec]["fits_budget"] = fits
        print(f"{arcsec}\": {img.width} x {img.height}: webp {len(webp) // 1024} KB, jpeg {len(jpg) // 1024} KB "
              f"(base64 {tried[arcsec]['webp_base64'] // 1024} / {tried[arcsec]['jpeg_base64'] // 1024} KB) -> {'fits' if fits else 'over budget'}", file=sys.stderr)
        if fits or args.resolution or arcsec == max(RESOLUTIONS):
            chosen = (arcsec, block, img, webp, jpg, land_px, water_px)
            break
    arcsec, block, img, webp, jpg, land_px, water_px = chosen
    RELIEF_WEBP.write_bytes(webp)
    RELIEF_JPG.write_bytes(jpg)

    why = ("the DEM's own resolution, which fits the budget" if arcsec == min(RESOLUTIONS) and tried[arcsec]["fits_budget"]
           else f"dropped to {arcsec} arc-seconds because the {min(RESOLUTIONS)}-arc-second image would not fit the budget" if arcsec != min(RESOLUTIONS) and not args.resolution
           else f"{arcsec} arc-seconds, forced on the command line")
    doc = {
        "meta": {
            "title": "The relief under the map and the water mask it was cut with",
            "made_by": "scripts/fetch_terrain.py",
            "made": datetime.date.today().isoformat(),
            "bbox": bbox,
            "coordinate_system": "WGS84, equirectangular in lon/lat: the image is one <image> placed by the page's projection, behind the water",
            "dem": {"file": "data/raw/etopo2022_15s_box.tif", "source": "ETOPO 2022 15 Arc-Second Global Relief Model, NOAA National Centers for Environmental Information, doi:10.25921/fd45-gt74; land heights from the Copernicus GLO-30 DEM",
                    "licence": "public domain (US government work)", "cells": [w, h], "cell_deg": cell_deg, "cell_arcsec": round(cell_deg * 3600, 3),
                    "min_m": int(dem.min()), "max_m": int(dem.max())},
            "land_source": {"what": "Natural Earth 10m land polygons", "url": NE_LAND, "licence": "public domain"},
            "method": {
                "mask": "water from vectors, never from elevation: Natural Earth land, minus the water of c. 400 BC (each paleo coast replace_box split by the coast the build draws there, the side the modern sea is on taken as water), minus the lakes the basemap draws (its fine level)",
                "relief": f"hillshade, azimuth {AZIMUTH_DEG}, altitude {ALTITUDE_DEG}, vertical exaggeration {Z_FACTOR}, in grey levels {FLAT} + {SHADE_GAIN} x (hillshade - flat hillshade), with {SLOPE_SHADE} levels taken off at a true slope of {SLOPE_FULL} degrees or more; every water cell {FLAT}",
                "resolution": why,
                "hypsometric_tint": "none: a tint would need a second colour channel or a second image, and one greyscale image serves both themes",
            },
            "blend": {
                "css": "mix-blend-mode",
                "rule": f"{FLAT} is neutral: the pages blend the image onto the theme's ground colour so that flat land and all water keep that colour; each theme sets the blend mode and the opacity in its tokens (--relief-blend, --relief-opacity)",
            },
            "budget": {"page_bytes": PAGE_BUDGET, "image_base64_bytes": IMAGE_BUDGET, "tried": tried},
        },
        "images": {
            "html": {"file": RELIEF_WEBP.name, "format": "webp", "quality": WEBP_QUALITY, "width": img.width, "height": img.height,
                     "bytes": len(webp), "base64_bytes": b64_len(len(webp)), "arcsec": arcsec},
            "svg": {"file": RELIEF_JPG.name, "format": "jpeg", "quality": JPEG_QUALITY, "width": img.width, "height": img.height,
                    "bytes": len(jpg), "base64_bytes": b64_len(len(jpg)), "arcsec": arcsec},
            "flat": FLAT,
            "land_cells": land_px, "water_cells": water_px,
        },
        "mask": {"file": MASK.name, "width": w, "height": h, "arcsec": round(cell_deg * 3600, 3), "bits": 1,
                 "encoding": "PNG, 1-bit greyscale, filter type 0 on every row, 1 = land",
                 "land_cells": int(mask.sum()), "water_cells": int((~mask).sum()), "bytes": mask_bytes,
                 "land_polygons": n_land, "lakes": n_lakes, "ancient_water": report},
        "credit": "Relief: ETOPO 2022 (NOAA NCEI); rivers: HydroRIVERS (Lehner and Grill 2013)",
    }
    OUT_JSON.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT_JSON.relative_to(ROOT)}, {RELIEF_WEBP.name} ({len(webp) // 1024} KB), {RELIEF_JPG.name} ({len(jpg) // 1024} KB), "
          f"{MASK.name} ({mask_bytes // 1024} KB) at {arcsec} arc-seconds", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
