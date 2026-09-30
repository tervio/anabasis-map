#!/usr/bin/env python3
"""Seed `alternatives` on places whose location is disputed: sourced alternative
points that the maps light up on hover, with an explanation.

The only alternatives this script knows are Pleiades' own representative points, taken
from data/provenance.json wherever a settlement-like place matched Pleiades but the two
points lie 15 km or more apart. Regions, peoples, plains and rivers are left out: their
points are centroids or whole-river points, not rival locations of a site. Hand-added
alternatives (any whose `source` does not begin with "Pleiades") are kept on re-run;
Pleiades-derived ones are replaced. Coordinates in places.json are never changed.

    python3 scripts/seed_alternatives.py
"""

import json
import sys

import common

MIN_KM = 15
NOT_SITES = {"river", "river headwaters", "river/city", "region", "district", "plain",
             "mountain range", "sea", "strait", "peninsula", "region/city", "legendary place",
             "people/territory"}


def seeded(place, entry):
    pl = entry.get("pleiades")
    if not pl or place.get("context") or place["coord_confidence"] == "region":
        return []
    if place["feature_type"] in NOT_SITES or pl["distance_km"] < MIN_KM:
        return []
    return [{
        "lat": pl["lat"], "lon": pl["lon"],
        "source": f"Pleiades {pl['id']}", "uri": pl["uri"],
        "note": (f"Pleiades puts {pl['title']} here, {pl['distance_km']:.0f} km from the point the map uses "
                 f"({pl['precision'] or 'unknown'} precision). The map's point is "
                 f"{'reconstructed from the text' if place['coord_confidence'] == 'low' else 'the usual identification'}; "
                 f"which is right is not settled."),
    }]


def main():
    doc = common.load_places()
    prov = common.load_provenance()["places"]
    n = 0
    for p in doc["places"]:
        hand = [a for a in p.get("alternatives", []) if not a.get("source", "").startswith("Pleiades")]
        alts = hand + seeded(p, prov[p["id"]])
        if alts:
            p["alternatives"] = alts
            n += 1
        else:
            p.pop("alternatives", None)
    common.PLACES.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{n} places with alternatives: " + ", ".join(p["id"] for p in doc["places"] if p.get("alternatives")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
