#!/usr/bin/env python3
"""Seed `alternatives` on places whose location is disputed: sourced alternative
points that the maps light up on hover, with an explanation.

The only alternatives this script knows are Pleiades' own representative points, taken
from data/provenance.json wherever a settlement-like place matched Pleiades but the two
points lie 15 km or more apart. Regions, peoples, plains and rivers are left out: their
points are centroids or whole-river points, not rival locations of a site. The `HAND`
table adds the alternatives a readable source gives with a citable coordinate (Wave 10,
Phase 8, docs/CORRECTIONS.md part a), under the rule of data/reconstructions.json: an
author's figures from a gazetteer point, never a guess. They come first. Other
hand-added alternatives (any whose `source` does not begin with "Pleiades") are kept on
re-run; Pleiades-derived ones are replaced. Coordinates in places.json are never changed.

    python3 scripts/seed_alternatives.py
"""

import json
import sys

import common

MIN_KM = 15

# place id -> alternatives from the readable sources in data/raw/, each 15 km or more
# from the map's point (the owner's answers to a1, a2 and a5 of docs/CORRECTIONS.md)
HAND = {
    "theches": [{
        "lat": 40.4664, "lon": 40.1616,
        "source": "Paradeisopoulos 2013, GRBS 53, p. 667", "uri": "https://grbs.library.duke.edu/",
        "note": ("Paradeisopoulos puts Theches about 8 km north of Hart (Aydintepe), at the end of a fifteen-day "
                 "march from Gyumri by Ispir (p. 667 and n. 90). Hart is Pleiades 857085 Charton (Barrington "
                 "Directory: Hart); the point is 8 km due north of it, 16 km from the map's point. Which is right "
                 "is not settled."),
    }],
    "certonus": [{
        "lat": 39.1790, "lon": 26.8423,
        "source": "Ainsworth 1844, p. 230", "uri": "https://pleiades.stoa.org/places/550621",
        "note": ("Ainsworth reads Certonus as the Karene of Herodotus and Pliny, the ruins in Kelles liman "
                 "(p. 230); the point is Pleiades 550621 Karene? (Barrington Directory: Assar Kaya/Tasagil), 36 km "
                 "from the map's point, and 12 km from Atarneus, by which the text has the army pass. Which is "
                 "right is not settled."),
    }],
    "phasis_river_armenia": [{
        "lat": 40.0146, "lon": 41.9483,
        "source": "Rennell 1816, pp. 225, 232", "uri": "https://archive.org/details/10216448bsb",
        "note": ("Rennell would have the Phasis (the Aras) crossed 'in the quarter of Koban-kupri', the bridge "
                 "over the Aras 8 geographical miles north-west of where he puts the guide's desertion, 36 east of "
                 "Erzurum (pp. 225, 232); the point is from his figures, 2 km from the drawn Aras and 31 km from "
                 "the map's point. He says himself that the crossing cannot be placed."),
    }],
}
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
        table = HAND.get(p["id"], [])
        known = {(a["lat"], a["lon"], a["source"]) for a in table}
        hand = [a for a in p.get("alternatives", [])
                if not a.get("source", "").startswith("Pleiades") and (a["lat"], a["lon"], a["source"]) not in known]
        alts = table + hand + seeded(p, prov[p["id"]])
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
