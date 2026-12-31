#!/usr/bin/env python3
"""Seed data/paleo_rivers.json: the Tigris between Samarra and Baghdad and the Euphrates by
Babylon in the beds they had about 400 BC, from Olof Pedersén's ANE Waters (Zenodo,
doi:10.5281/zenodo.6384045, CC BY 4.0).

    python3 scripts/seed_paleo_rivers.py           # write data/paleo_rivers.json
    python3 scripts/seed_paleo_rivers.py --check   # report, write nothing

Offline and standard library only: data/raw/ane_waters_pedersen_ancient.geojson is the
"Ancient Waters" folder of the published file. A course replaces a stretch of a river
Xenophon names, from the point of its modern line nearest the course's beginning to the
point nearest its end (common.substitute_paleo does it), so that the river stays one line.
Run it again after fetch_geo.py: the Euphrates below Babylon is taken from data/geo.json.
Re-running overwrites the file; lasting decisions go into the texts here.
"""

import argparse
import json
import pathlib
import sys

import common

RAW = common.DATA_DIR / "raw" / "ane_waters_pedersen_ancient.geojson"
OUT = common.PALEO_RIVERS
SOURCE = ("Olof Pedersén (Uppsala University), ANE Waters, placemarks for Google Earth, version 10, Zenodo, "
          "doi:10.5281/zenodo.6384045, CC BY 4.0; its ancient waters are, in its author's words, incomplete and provisional")
SHORT = "Pedersén, ANE Waters (CC BY 4.0)"
JOTHERI = "J. Jotheri, Holocene avulsion history of the Euphrates and Tigris rivers in the Mesopotamian floodplain (Durham thesis, 2016)"
TIGRIS_END_LAT = 33.30      # below Baghdad the source's Tigris is alone and is not followed
HILLA = "Shatt al Hillah"


def rounded(pts):
    out = []
    for x, y in pts:
        q = [round(x, 3), round(y, 3)]
        if not out or out[-1] != q:
            out.append(q)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="report, write nothing")
    args = ap.parse_args()
    lines = {f["properties"]["Name"]: f["geometry"]["coordinates"]
             for f in json.loads(RAW.read_text(encoding="utf-8"))["features"]}
    geo = common.load_geo()
    babylon = next(p for p in common.load_places()["places"] if p["id"] == "babylon")

    tigris = rounded([p for p in lines["Tigris 1"] if p[1] >= TIGRIS_END_LAT])

    # the Arahtu past Babylon, to its vertex nearest the Hilla branch, and that branch from there down
    hilla = next(r["pts"] for r in geo["fine"]["rivers"] if r["name"] == HILLA)
    arahtu = lines["Arahtu"]
    below = [i for i, p in enumerate(arahtu) if p[1] < babylon["lat"] - 0.005]
    at = min(below, key=lambda i: common._nearest_on(arahtu[i], [hilla])[0])
    meet = min(range(len(hilla)), key=lambda i: common.haversine_km(*hilla[i], *arahtu[at]))
    euphrates = rounded(arahtu[:at + 1] + hilla[meet + 1:])

    regions = [
        {"id": "tigris-samarra", "title": "The Tigris between Samarra and Baghdad", "layers": {"courses": {"lines": [{
            "name": "Tigris, the bed before the thirteenth century", "river": "tigris", "feature": "Tigris 1",
            "source": SHORT, "confidence": "medium", "pts": tigris,
            "note": "Until the thirteenth century AD the Tigris left its present bed near Balad and ran west of it to "
                    f"Baghdad; the modern bed follows a canal, the Qawraj, that broke through after 1258 ({JOTHERI}, "
                    "ch. 4.1). The line is schematic, seven points over 80 km; the thesis maps the same bed with its "
                    "meanders, within about 6 km of it. Below Baghdad the source's course has no second witness and "
                    "the modern bed is kept."}]}}},
        {"id": "euphrates-babylon", "title": "The Euphrates by Babylon", "layers": {"courses": {"lines": [{
            "name": "Euphrates, the Arahtu", "river": "euphrates", "feature": "Arahtu", "absorbs": [HILLA],
            "source": SHORT, "confidence": "medium", "pts": euphrates,
            "note": "In the first half of the first millennium BC the main Euphrates was the Arahtu, which left the "
                    f"present river above Sippar and ran through Babylon ({JOTHERI}, ch. 3.1.2, after Cole and Gasche "
                    "1998). The modern river, the Hindiya, runs 15 km further west; a branch or canal there, the "
                    "Pallukkatu, is of the same millennium but was not the main stream. Below Babylon the ancient course "
                    "is not known: the line follows the modern Hilla branch to where it rejoins the river, which is a "
                    "stand-in and of low confidence."}]}}},
    ]
    doc = {"meta": {
        "title": "The Tigris above Baghdad and the Euphrates by Babylon about 400 BC, drawn in place of the modern beds",
        "source": SOURCE, "source_file": str(RAW.relative_to(common.ROOT)),
        "licence": "CC BY 4.0 (the source); this file is a selection of it and carries the same licence",
        "seeded_by": "scripts/seed_paleo_rivers.py", "seeded": "2026-12-31",
        "coordinate_system": "WGS84 decimal degrees, [lon, lat], 3 decimals",
        "processing": "the source's lines, rounded; the Tigris cut at Baghdad; the Euphrates carried on below Babylon along the Hilla branch of Natural Earth; each spliced into the river's modern line at its nearest points",
        "join_tolerance_deg": 0.03,
        "legend": "Tigris above Baghdad and Euphrates by Babylon after Pedersén",
        "not_drawn": [
            {"feature": "Tigris 1 below Baghdad, Tigris 2, River1, River2", "why": "courses across the plain with no second witness for 400 BC; the head of the Gulf follows another source"},
            {"feature": "Pallukkatu, Nar šarri, Nar Kiš, Nar Kuta, Nar Banitu and the other canals", "why": "canals and branches, not a river Xenophon names"},
            {"feature": "Iturungal", "why": "a third-millennium canal"}]},
        "regions": regions}
    for r in regions:
        for l in r["layers"]["courses"]["lines"]:
            print(f"{r['id']}: {len(l['pts'])} vertices, {l['pts'][0]} to {l['pts'][-1]}")
    print(f"the Arahtu meets the Hilla branch at {arahtu[at]}, {common._nearest_on(arahtu[at], [hilla])[0]:.1f} km apart")
    if not args.check:
        OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {OUT.relative_to(common.ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
