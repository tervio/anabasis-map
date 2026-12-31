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
# from the map's point unless a comment says otherwise (the owner's answers to a1, a2 and a5 of docs/CORRECTIONS.md, and to Wave 12's
# proposals, 2026-11-05)
HAND = {
    "theches": [{
        "lat": 40.4664, "lon": 40.1616,
        "source": "Paradeisopoulos 2013, GRBS 53, p. 667", "uri": "https://grbs.library.duke.edu/",
        "note": ("Paradeisopoulos puts Theches about 8 km north of Hart (Aydintepe), at the end of a fifteen-day "
                 "march from Gyumri by İspir (p. 667 and n. 90). Hart is Pleiades 857085 Charton (Barrington "
                 "Directory: Hart); the point is 8 km due north of it, 16 km from the map's point. Which is right "
                 "is not settled."),
    },
    # the papers on Theches read on 2026-12-25 (docs/TRAVELLERS.md), the owner's answer of that day; Madur and
    # Polut are under 15 km from the map's point and are given all the same, by that answer
    {
        "lat": 40.652, "lon": 40.041,
        "source": "Brennan and Tuplin 2023, p. 138", "uri": "https://doi.org/10.1017/S0066154623000054",
        "note": ("Brennan and Tuplin give the ridge about the Madur peak (Madur Dağı) as one viable site: the sea "
                 "comes suddenly into view on reaching it. The point is their coordinate for the peak, 8 km from the"
                 " map's point. They hold that no site can be proved."),
    },
    {
        "lat": 40.673, "lon": 39.963,
        "source": "Brennan and Tuplin 2023, p. 139", "uri": "https://doi.org/10.1017/S0066154623000054",
        "note": ("Brennan and Tuplin give the north-west spur of Polut Dağı, 2,315 m, as another viable site, "
                 "neither demonstrated nor demonstrable (p. 142). The point is their coordinate, 14 km from the "
                 "map's point."),
    },
    {
        "lat": 40.685, "lon": 39.691,
        "source": "Brennan and Tuplin 2023, p. 134", "uri": "https://doi.org/10.1017/S0066154623000054",
        "note": ("İskobel, a plateau on an old caravan way south of Maçka, is held locally to be the place, and "
                 "Brennan and Tuplin count it among the viable sites. The point is their coordinate, 36 km from the "
                 "map's point."),
    },
    {
        "lat": 40.58739, "lon": 39.59956,
        "source": "Strecker 1870, pp. 13-14", "uri": "https://archive.org/details/bub_gb_RDBPAAAAYAAJ",
        "note": ("Strecker's Theches is the Kolat-Dagh, one of the highest summits of the range; Kiepert objects "
                 "that the army must then turn back south (pp. 18-19). The point is GeoNames 742765 Kolat Dağları, "
                 "42 km from the map's point. Mitford's site, the one most favoured today, is on the same range "
                 "(Brennan and Tuplin 2023, pp. 133-134, 147). Which is right is not settled."),
    },
    {
        "lat": 40.3188, "lon": 39.8271,
        "source": "Briot 1870, JRGS 40, pp. 465-468", "uri": "https://archive.org/details/in.ernet.dli.2015.70706",
        "note": ("Briot found a mound of stones on a summit about 6 km south of the Vavuk pass and took it for the "
                 "Greeks' cairn; Strecker (1883, p. 389) holds that the sea cannot be seen from there. The point is "
                 "the highest summit there, from his figures, 39 km from the map's point. Which is right is not "
                 "settled."),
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
                 "Erzurum (pp. 225, 232); the point is from his figures, 2 km from the drawn Aras and 9 km from "
                 "the map's point. He says himself that the crossing cannot be placed."),
    }],
    # Wave 12 (docs/SOURCES_FOUND.md F5a and F5b, docs/TRAVELLERS.md P1 and P5), the owner's answer of 2026-11-05
    "thapsacus": [{
        "lat": 35.8974, "lon": 38.7795,
        "source": "Ainsworth 1844, p. 69", "uri": "https://pleiades.stoa.org/places/668376",
        "note": ("Ainsworth's Thapsacus is the ford of the Anezeh at Suriyeh (Sura), forty-five miles below Balis; "
                 "the point is Pleiades 668376 Soura, 21 km from the map's point. Which is right is not settled."),
    }, {
        "lat": 35.3304, "lon": 40.13,
        "source": "Rennell 1816, pp. 58-60", "uri": "https://archive.org/details/10216448bsb",
        "note": ("Rennell's Thapsacus is El Dar (Deir ez-Zor), about two and a half marches above the Khabour; the "
                 "point is the Natural Earth town, 155 km from the map's point. Which is right is not settled."),
    }],
    "gymnias": [{
        "lat": 39.9204, "lon": 41.29,
        "source": "Ainsworth 1844, p. 186", "uri": "https://archive.org/details/travelsintrackt00ainsgoog",
        "note": ("Ainsworth's Gymnias is Erz-Rum (Erzurum), reached in four marches from the river of Kars; the "
                 "point is the Natural Earth town, 99 km from the map's point. Which is right is not settled."),
    }, {
        "lat": 39.9982, "lon": 42.035,
        "source": "Rennell 1816, pp. 236-237", "uri": "https://archive.org/details/10216448bsb",
        "note": ("Rennell's Gymnias is Comasour on the Aras, on the eastern border of Passin; the point is GeoNames "
                 "742749 Kırkgözeler (formerly Komasor), Horasan, 157 km from the map's point. Which is right is not "
                 "settled."),
    }, {
        "lat": 40.464, "lon": 39.484,
        "source": "Grote 1880, p. 118", "uri": "https://www.gutenberg.org/ebooks/51182",
        "note": ("Grote thinks Gymnias probably Gumisch-Khana (Gümüşhane), for the name, the situation and the silver "
                 "mines, as a possible line rather than a proven one; the point is the Natural Earth town, 66 km "
                 "from the map's point. Which is right is not settled."),
    }, {
        "lat": 40.7894, "lon": 43.8475,
        "source": "Paradeisopoulos 2013, GRBS 53, p. 665", "uri": "https://grbs.library.duke.edu/",
        "note": ("Paradeisopoulos' Gymnias is Gyumri, after Diodorus' fifteen days to Theches; the point is the "
                 "Natural Earth town, 312 km from the map's point. Which is right is not settled."),
    },
    {
        "lat": 40.26667, "lon": 39.9,
        "source": "Strecker 1870, p. 13", "uri": "https://archive.org/details/bub_gb_RDBPAAAAYAAJ",
        "note": ("Strecker looks for Gymnias near Sinnur (Sünür), west of Bayburt, and Kiepert agrees with that edge"
                 " of the plain (p. 21). The point is GeoNames 739224 Sünür, 27 km from the map's point. Which is "
                 "right is not settled."),
    }],
    "villages_of_parysatis": [{
        "lat": 35.244, "lon": 43.427,
        "source": "Grote 1880, pp. 68-69", "uri": "https://www.gutenberg.org/ebooks/51182",
        "note": ("Grote puts the villages probably on the Lesser Zab, which Xenophon must have crossed without naming "
                 "it; the point is its confluence with the Tigris in HydroRIVERS, 32 km up the river from the map's "
                 "point, which follows Ainsworth's distances. Which is right is not settled."),
    }],
    "teleboas_river": [{
        "lat": 38.394, "lon": 42.123,
        "source": "Layard 1853, p. 59", "uri": "https://www.gutenberg.org/ebooks/39897",
        "note": ("Layard's Teleboas is the river of Bitlis, reached somewhat below the town; the point is the Natural "
                 "Earth town, about 65 km from the map's point, the Karasu of Muş, which Ainsworth, Grote and "
                 "Paradeisopoulos read. Which is right is not settled."),
    }],
    "pylae": [{
        "lat": 33.5971, "lon": 42.8788,
        "source": "Grote 1880, pp. 36, 42", "uri": "https://www.gutenberg.org/ebooks/51182",
        "note": ("Grote's Pylae lie a few miles below Hit, four by his reckoning; the point is 6.4 km down the "
                 "HydroRIVERS Euphrates from Hit, about 50 km from the map's point. Which is right is not settled."),
    }],    "kings_ditch": [{
        "lat": 33.394, "lon": 43.588,
        "source": "R. D. Barnett, JHS 83 (1963) 7-8", "uri": "https://doi.org/10.2307/628451",
        "note": ("Barnett takes the wall and trench seen from the air at Umm Raus, on the left bank opposite Habbaniyah, "
                 "for the king's trench; the point is the river bank nearest Habbaniyah (GeoNames 448737), 25 km from the "
                 "map's point. His Pylae lie further upstream too. Which is right is not settled."),
    }],
    "cunaxa": [{
        "lat": 33.3112, "lon": 43.7732,
        "source": "Grote 1880, p. 42", "uri": "https://www.gutenberg.org/ebooks/51182",
        "note": ("Grote's battlefield lies a little below Felujah (Fallujah), three or four miles by his reckoning, "
                 "on Plutarch's 500 stadia from Babylon; the point is 5.6 km down the HydroRIVERS Euphrates from "
                 "Fallujah, about 44 km from the map's point. Which is right is not settled."),
    }],
    # the two left over from Wave 10 (docs/EPISODE_LOCATIONS.md, VII.17 and the Drilae), the owner's
    # answer of 2026-11-06; both are labels, so the alternative is a rival position for the label
    "delta_of_thrace": [{
        "lat": 41.2999, "lon": 28.6784,
        "source": "Dakyns 1890, note at 7.1.33", "uri": "https://pleiades.stoa.org/places/511231",
        "note": ("Dakyns' note puts the Delta somewhere between Byzantium and Salmydessus, possibly at Delcus "
                 "(Derkos), or takes it for the narrow part of Thrace between the Euxine, the Bosporus and "
                 "the Propontis; the point is Pleiades 511231 Delkos (Barrington Atlas 52 D2), 29 km from the map's "
                 "point. Rennell (p. 268) rejects D'Anville's point at Dercon, since the text calls the Delta a "
                 "country, and takes it for that whole neck of land, as Grote does. Which is right is not settled."),
    }],
    "drilae": [{
        "lat": 40.5695, "lon": 39.3295,
        "source": "Pleiades 857113 (Barrington Atlas 87 E4)", "uri": "https://pleiades.stoa.org/places/857113",
        "note": ("Pleiades puts the Drilai in the Gümüşhane basin, at the middle of the Barrington Atlas' label "
                 "for them: a position for the people's name, not a located site, 57 km south-west of the map's "
                 "label, which the dataset places from the text in the hinterland of Trapezus. Which is right is "
                 "not settled."),
    }],
    # the remaining travellers (docs/TRAVELLERS.md, T2), the owner's answer of 2026-12-25
    "ceramon_agora": [{
        "lat": 38.697, "lon": 29.436,
        "source": "Hamilton 1842, vol. II, pp. 203-204", "uri": "https://archive.org/details/researchesinasia02hami",
        "note": ("Hamilton's Ceramon Agora is two miles north-east of Ushak (Uşak), a place of trade where many roads "
                 "pass, and where his distances from Işıklı and Afyonkarahisar meet; Chesney follows him. The point is"
                 " from his figures, 28 km from the map's point, which is Ramsay's; Ramsay (p. 138) rejects Ushak. "
                 "Which is right is not settled."),
    }],
    "thymbrium": [{
        "lat": 38.1463, "lon": 31.6765,
        "source": "Ramsay 1890, pp. 42, 140", "uri": "https://archive.org/details/bub_gb_Y0sZAAAAYAAJ",
        "note": ("Ramsay thinks Thymbrium the older name of Hadrianopolis, near Doghan Hisar (Doğanhisar), on the "
                 "direct road to Iconium; the point is GeoNames 316475 Doğanhisar, 32 km from the map's point by "
                 "Akşehir, where Hamilton and Chesney look for it. Which is right is not settled."),
    }],
    "dardas_river": [{
        "lat": 36.3705, "lon": 37.5157,
        "source": "Chesney 1850, vol. II, p. 213", "uri": "https://archive.org/details/b30455121_0002",
        "note": ("Chesney's Daradax is probably the Nahr el-Dhahab, the palace of Belesys standing on its banks, "
                 "possibly by El Bab or Taidif; the point is GeoNames 174018 Al Bab, 63 km from the map's point. "
                 "Ainsworth (p. 66) takes the Dardas for a canal at Balis instead. Which is right is not settled."),
    }],
    "sittace": [{
        "lat": 33.458, "lon": 44.26,
        "source": "Chesney 1850, vol. II, p. 221", "uri": "https://archive.org/details/b30455121_0002",
        "note": ("Chesney counts twenty parasangs back from Opis along the old bed of the Tigris and puts Sittace "
                 "about ten miles north-west of Baghdad, near Sherfat el Beidha; the point is from his figures, 43 km "
                 "from the map's point. Which is right is not settled."),
    }],
    "cerasus": [{
        "lat": 41.05, "lon": 39.3167,
        "source": "Hamilton 1842, vol. I, pp. 250-251", "uri": "https://archive.org/details/researchesinasia01hami",
        "note": ("Hamilton puts Cerasus on the Kerasoun Dere Su, since Giresun is too far from Trapezus for three "
                 "days' march; he saw no ruins there. Ainsworth (p. 199) and Chesney (vol. II, p. 235) agree. The "
                 "point is the stream's mouth, GeoNames 743241, 79 km from the map's point, Giresun, which Arrian "
                 "(Periplus 16.3-4) supports. Which is right is not settled."),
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
