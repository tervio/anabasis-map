"""Fetch the GeoNames extract the reconstructions are coordinated from.

GeoNames (geonames.org, CC BY 4.0) was admitted by the owner on 2026-11-04 as a third
gazetteer beside Natural Earth populated places and Pleiades, for the modern villages,
hills, passes and ruins the commentators name and the other two lack (Hinis, Pasinler,
Aydintepe, Tel Kunus). The extract is committed so that the gazetteer lookups, like the
build, need no network: data/raw/geonames_box.tsv.gz, a snapshot of the day it was
fetched (GeoNames changes daily; the date is in data/raw/README.md).

What is kept: every record inside the map box (data/geo.json meta.bbox) from the
countries the march and the places Xenophon names lie in (COUNTRIES), of the feature
codes in KEEP (populated places of every kind, ruins and ancient sites, castles, forts,
bridges, monasteries, the relief and water features a commentator locates a stage by),
with the columns in COLUMNS. Sorted by geonameid and gzipped with a zero timestamp, so
a re-run on the same dumps gives the same bytes.

Network: download.geonames.org. Standard library only. Run:
    python3 scripts/fetch_geonames.py [--dumps DIR]
where DIR holds (or receives) the per-country zips; default a temporary directory.
"""
import argparse
import csv
import gzip
import io
import json
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "raw" / "geonames_box.tsv.gz"
URL = "https://download.geonames.org/export/dump/{}.zip"

COUNTRIES = ["TR", "IQ", "SY", "AM", "GE", "AZ", "IR", "GR", "BG", "CY", "LB", "MK",
             "AL", "JO", "IL", "PS"]

KEEP = {
    "P": None,  # every populated place: PPL, PPLX, PPLQ (abandoned), PPLH (historical), PPLW, PPLA*, PPLC, PPLL
    "S": {"ANS", "RUIN", "CSTL", "FT", "HSTS", "BDG", "MSTY"},
    "T": {"MT", "MTS", "HLL", "HLLS", "PK", "PASS", "PLN", "PLAT", "VAL", "CAPE", "PT",
          "MND", "RDGE", "GAP", "ISL", "PEN", "HDLD"},
    "H": {"STM", "STMM", "CNFL", "SPNT", "BAY", "LK", "LGN", "FRD"},
}

# GeoNames dump columns (readme.txt): 0 geonameid, 1 name, 2 asciiname, 3 alternatenames,
# 4 latitude, 5 longitude, 6 feature class, 7 feature code, 8 country code, 10 admin1,
# 14 population. Kept in this order:
COLUMNS = ["geonameid", "name", "asciiname", "alternatenames", "lat", "lon",
           "feature_class", "feature_code", "country", "admin1", "population"]
SRC = [0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 14]


def keep(fclass, fcode):
    if fclass not in KEEP:
        return False
    codes = KEEP[fclass]
    return codes is None or fcode in codes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dumps", help="directory for the per-country zips")
    args = ap.parse_args()
    bbox = json.loads((ROOT / "data" / "geo.json").read_text())["meta"]["bbox"]
    x0, y0, x1, y1 = bbox
    dumps = Path(args.dumps) if args.dumps else Path(tempfile.mkdtemp())
    dumps.mkdir(parents=True, exist_ok=True)
    rows = []
    for c in COUNTRIES:
        z = dumps / f"{c}.zip"
        if not z.exists():
            print(f"fetching {URL.format(c)}", file=sys.stderr)
            urllib.request.urlretrieve(URL.format(c), z)
        with zipfile.ZipFile(z) as zf, zf.open(f"{c}.txt") as fh:
            for line in io.TextIOWrapper(fh, encoding="utf-8"):
                f = line.rstrip("\n").split("\t")
                lat, lon = float(f[4]), float(f[5])
                if not (x0 <= lon <= x1 and y0 <= lat <= y1):
                    continue
                if not keep(f[6], f[7]):
                    continue
                rows.append([f[i] for i in SRC])
    rows.sort(key=lambda r: int(r[0]))
    buf = io.StringIO()
    w = csv.writer(buf, delimiter="\t", lineterminator="\n", quoting=csv.QUOTE_NONE,
                   escapechar="\\")
    w.writerow(COLUMNS)
    w.writerows(rows)
    with open(OUT, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0,
                                                filename="") as gz:
        gz.write(buf.getvalue().encode("utf-8"))
    by_class = {}
    for r in rows:
        by_class[r[6]] = by_class.get(r[6], 0) + 1
    print(f"{OUT.relative_to(ROOT)}: {len(rows)} records {by_class}, "
          f"{OUT.stat().st_size} bytes", file=sys.stderr)


if __name__ == "__main__":
    main()
