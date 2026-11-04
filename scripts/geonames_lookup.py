"""Look a name up in the committed GeoNames extract (data/raw/geonames_box.tsv.gz).

For coordinating a commentator's identification (coord_method "gazetteer" in
data/reconstructions.json). Matches the name, the ASCII name and every alternate name,
case- and accent-folded; a pattern is a regular expression over the folded form. Give
--near LAT LON to rank by distance and --within KM to cut. GeoNames repeats village
names across Turkey and Iraq: read the province (admin1) and the distance from the
place the author describes before taking a match (the traps met so far are in
docs/SOURCE_REVIEW.md). Standard library only.

    python3 scripts/geonames_lookup.py "hinis" --near 39.4 41.7 --within 80
    python3 scripts/geonames_lookup.py "^tel+ ?k[ou]n[ou]s" --class P S T
"""
import argparse
import csv
import gzip
import math
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "raw" / "geonames_box.tsv.gz"


def fold(s):
    s = unicodedata.normalize("NFKD", s.replace("ı", "i").replace("ʿ", "").replace("ʾ", ""))
    return "".join(ch for ch in s if not unicodedata.combining(ch)).lower()


def km(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = (math.sin((p2 - p1) / 2) ** 2
         + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2)
    return 6371.0 * 2 * math.asin(math.sqrt(a))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pattern", help="regular expression over the folded names")
    ap.add_argument("--near", nargs=2, type=float, metavar=("LAT", "LON"))
    ap.add_argument("--within", type=float, metavar="KM")
    ap.add_argument("--class", dest="classes", nargs="+", metavar="C",
                    help="feature classes to keep (P S T H)")
    ap.add_argument("--limit", type=int, default=25)
    a = ap.parse_args()
    rx = re.compile(a.pattern)
    hits = []
    with gzip.open(SRC, "rt", encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE, escapechar="\\"):
            if a.classes and r["feature_class"] not in a.classes:
                continue
            names = [r["name"], r["asciiname"]] + [n for n in r["alternatenames"].split(",") if n]
            matched = [n for n in names if rx.search(fold(n))]
            if not matched:
                continue
            lat, lon = float(r["lat"]), float(r["lon"])
            d = km(a.near[0], a.near[1], lat, lon) if a.near else None
            if a.within is not None and d is not None and d > a.within:
                continue
            hits.append((d if d is not None else 0.0, r, matched[0]))
    hits.sort(key=lambda h: (h[0], int(h[1]["geonameid"])))
    for d, r, m in hits[:a.limit]:
        dist = f"{d:7.1f} km  " if a.near else ""
        print(f"{dist}GeoNames {r['geonameid']} {r['name']} ({m}) "
              f"{r['feature_class']}.{r['feature_code']} {r['country']}-{r['admin1']} "
              f"{float(r['lat']):.4f}, {float(r['lon']):.4f}")
    if len(hits) > a.limit:
        print(f"... {len(hits) - a.limit} more", file=sys.stderr)


if __name__ == "__main__":
    main()
