#!/usr/bin/env python3
"""Make data/raw/hydrorivers_v10_box.geojson.gz, the river reaches of the map box, from the
HydroRIVERS v1.0 shapefile of its publisher.

    python3 scripts/fetch_rivers.py                # download (68 MB), clip, write
    python3 scripts/fetch_rivers.py --zip FILE     # from a copy of the zip already at hand
    python3 scripts/fetch_rivers.py --check        # compare with the file on disk, write nothing

The extract is not in the repository: the HydroSHEDS licence lets the data be passed on inside
a derived work (the lines of data/geo.json, the pages) but not "as a stand-alone product". It is
git-ignored; only fetch_geo.py and infer_route.py read it, and the build never does. If the
download fails, any copy of HydroRIVERS_v10_eu_shp.zip will do (--zip), and without one
fetch_geo.py keeps the river lines already in data/geo.json. No other river data can stand in
unedited, because the NAMED_RIVERS table of fetch_geo.py picks its rivers by HydroRIVERS' reach ids.

Needs shapely, for the clipping.
"""

import argparse
import gzip
import io
import json
import pathlib
import struct
import sys
import tempfile
import urllib.error
import urllib.request
import zipfile

from shapely.geometry import LineString, MultiLineString, box

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "raw" / "hydrorivers_v10_box.geojson.gz"
URL = "https://data.hydrosheds.org/file/HydroRIVERS/HydroRIVERS_v10_eu_shp.zip"
BBOX = [19.0, 29.0, 49.0, 46.0]
MAX_ORD_FLOW = 6        # a mean discharge of at least 1 m3/s
FIELDS = ["HYRIV_ID", "NEXT_DOWN", "MAIN_RIV", "LENGTH_KM", "DIST_DN_KM", "UPLAND_SKM", "ENDORHEIC", "DIS_AV_CMS", "ORD_STRA", "ORD_FLOW"]


def download():
    f = tempfile.TemporaryFile()
    # the server refuses urllib's default name
    req = urllib.request.Request(URL, headers={"User-Agent": "fetch_rivers.py/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        while True:
            block = r.read(1 << 20)
            if not block:
                break
            f.write(block)
    f.seek(0)
    return f


def table(raw):
    """The rows of a .dbf kept by discharge order: {row number: properties}."""
    n, head, size = struct.unpack("<IHH", raw[4:12])
    cols, at, pos = {}, 32, 1
    while raw[at] != 0x0D:
        name = raw[at:at + 11].split(b"\0")[0].decode("ascii")
        length, dec = raw[at + 16], raw[at + 17]
        cols[name] = (pos, length, dec)
        pos += length
        at += 32
    def get(row, name):
        p, length, dec = cols[name]
        v = float(row[p:p + length])
        return v if dec else int(v)
    out = {}
    for i in range(n):
        row = raw[head + i * size:head + (i + 1) * size]
        if get(row, "ORD_FLOW") <= MAX_ORD_FLOW:
            out[i] = {k: get(row, k) for k in FIELDS}
    return out


def reaches(shp, shx, rows):
    """The kept reaches that meet the box, clipped to it, as GeoJSON features."""
    clip, (x0, y0, x1, y1) = box(*BBOX), BBOX
    for i, props in rows.items():
        at = struct.unpack(">i", shx[100 + 8 * i:104 + 8 * i])[0] * 2 + 8
        bx0, by0, bx1, by1, parts, n = struct.unpack("<4d2i", shp[at + 4:at + 44])
        if bx0 > x1 or bx1 < x0 or by0 > y1 or by1 < y0:
            continue
        starts = list(struct.unpack(f"<{parts}i", shp[at + 44:at + 44 + 4 * parts])) + [n]
        p = at + 44 + 4 * parts
        xy = struct.unpack(f"<{2 * n}d", shp[p:p + 16 * n])
        pts = list(zip(xy[::2], xy[1::2]))
        lines = [pts[a:b] for a, b in zip(starts, starts[1:])]
        g = LineString(lines[0]) if parts == 1 else MultiLineString(lines)
        if not (x0 <= bx0 and bx1 <= x1 and y0 <= by0 and by1 <= y1):
            g = g.intersection(clip)
        kept = [l for l in getattr(g, "geoms", [g]) if l.geom_type == "LineString" and not l.is_empty]
        if not kept:
            continue
        lines = [[[round(x, 3), round(y, 3)] for x, y in l.coords] for l in kept]
        geom = {"type": "LineString", "coordinates": lines[0]} if len(lines) == 1 else {"type": "MultiLineString", "coordinates": lines}
        yield {"type": "Feature", "properties": props, "geometry": geom}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--zip", metavar="FILE", help="a copy of HydroRIVERS_v10_eu_shp.zip, instead of the download")
    ap.add_argument("--check", action="store_true", help="compare with the file on disk, write nothing")
    args = ap.parse_args()
    try:
        source = open(args.zip, "rb") if args.zip else download()
    except (urllib.error.URLError, OSError) as e:
        raise SystemExit(f"HydroRIVERS could not be read ({e}). Get HydroRIVERS_v10_eu_shp.zip from https://www.hydrosheds.org/products/hydrorivers "
                         "and pass it with --zip FILE. The build does not need it.")
    with source, zipfile.ZipFile(source) as z:
        part = {n.rsplit(".", 1)[-1]: n for n in z.namelist() if n.split("/")[-1].startswith("HydroRIVERS_v10_eu.")}
        shp, shx, dbf = (z.read(part[k]) for k in ("shp", "shx", "dbf"))
    feats = list(reaches(shp, shx, table(dbf)))
    print(f"{len(feats)} reaches in the box")
    if args.check:
        with gzip.open(OUT, "rt", encoding="utf-8") as f:
            old = {f["properties"]["HYRIV_ID"]: f for f in json.load(f)["features"]}
        new = {f["properties"]["HYRIV_ID"]: f for f in feats}
        props = [i for i in new if i in old and new[i]["properties"] != old[i]["properties"]]
        geoms = [i for i in new if i in old and new[i]["geometry"] != old[i]["geometry"]]
        print(f"on disk {len(old)}; only new {len(new.keys() - old.keys())}, only on disk {len(old.keys() - new.keys())}, "
              f"properties differ {len(props)}, geometry differs {len(geoms)}")
        for i in (geoms + props + sorted(new.keys() ^ old.keys()))[:6]:
            print(i, json.dumps((new.get(i) or {}).get("geometry"))[:260], "|", json.dumps((old.get(i) or {}).get("geometry"))[:260], (new.get(i) or old[i])["properties"])
        return 0
    text = '{"type": "FeatureCollection", "name": "HydroRIVERS_v10_eu", "features": [\n' + ",\n".join(json.dumps(f) for f in feats) + "\n]}\n"
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0) as f:
        f.write(text.encode("utf-8"))
    OUT.write_bytes(buf.getvalue())
    print(f"wrote {OUT.relative_to(ROOT)}  {len(buf.getvalue()) // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
