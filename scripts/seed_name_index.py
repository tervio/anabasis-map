#!/usr/bin/env python3
"""Seed data/name_index.json: the surface forms of place names as Dakyns' text has
them, mapped to place ids, so that scripts/build_text.py can link every occurrence.

    python3 scripts/seed_name_index.py            # write data/name_index.json
    python3 scripts/seed_name_index.py --print    # show what would be written

Standard library, offline. The index is meant to be hand-curated afterwards: this
script seeds it and, like scripts/fetch_pleiades.py, keeps its own lasting hand
decisions in tables (EXTRA, NOT_FORMS, IGNORE) so a re-run reproduces them.

How forms are found. Each place's `name` and `alt_names` give the exact forms (with
the generic words stripped: "River Maeander" is "Maeander"). Then every capitalised
word in the text that begins with a place's stem is taken as a form of that place
when no other place claims it exactly, which is how "Trapezuntines", "Athenian" and
"Carduchians" get in. Forms claimed by more than one place go under `ambiguous`,
where the text page resolves them per occurrence by book. `ignore` is the list of
capitalised words that are not places and need not be reported.
"""

import argparse
import collections
import json
import pathlib
import re
import sys

import common

OUT = common.NAME_INDEX

STRIP = re.compile(r"^(River|Mount|The|Plain of the|Plain of|Country of the|Territory of the|"
                   r"Sources of the|Land of the|Villages of|Tower of|Gates of|Delta of|Battlefield)\s+")
STRIP_TAIL = re.compile(r"\s+(Harbour|Sea)$")

# Forms the stems do not reach, or that belong to a place under another word.
EXTRA = {
    "euxine": ["Euxine Sea", "Black Sea", "Pontus"],
    "kings_ditch": [],
    "cunaxa": [],
    "pylae": ["the Gates"],
    "syrian_gates": ["gates of Cilicia and Syria"],
    "wall_of_media": ["wall of Media"],
    "villages_of_parysatis": ["villages of Parysatis"],
    "delta_of_thrace": ["Delta of Thrace", "Delta"],
    "melinophagi": ["millet-eating"],
    "lotus_eaters": ["Lotus-eaters"],
    "acherusian_chersonese": ["Acherusian Chersonese"],
    "caystru_pedion": ["Caystru-pedion"],
    "ceramon_agora": ["Ceramon-agora"],
    "bithynian_thrace": ["Asiatic Thrace", "Bithynians", "Bithynian", "Bithynia"],
    "greater_phrygia": ["Great Phrygia", "Phrygia", "Phrygian", "Phrygians"],
    "castolus": ["plain of the Castolus", "Castolus"],
    "carduchia": ["Carduchians", "Carduchian", "Kurds"],
    "lacedaemon": ["Lacedaemon", "Lacedaemonian", "Lacedaemonians", "Laconian", "Laconians", "Sparta", "Spartan", "Spartans", "Spartiate"],
    "athens": ["Athens", "Athenian", "Athenians"],
    "thebes": ["Thebes", "Theban", "Thebans"],
    "thebe_plain": ["plain of Thebe", "Thebe"],
    "caicus_plain": ["plain of the Caicus", "Caicus"],
    "larisa": ["Larissa"],
    "larisa_thessaly": [],
    "cerasus": ["Cerasus", "Cerasuntines", "Cerasuntine"],
    "temnos": ["Temenite"],
    "acarnania": ["Arcarnanian", "Acarnanian"],
    "elis": ["Elis", "Eleian", "Eleians", "Elean"],
    "miletus": ["Miletus", "Milesian", "Milesians"],
    "chalcedon": ["Chalcedonia", "Chalcedon"],
    "calpe": ["Calpe Haven", "Calpe"],
    "harmene": ["Harmene"],
    "hellespont": ["Hellespont", "Hellespontine"],
    "persia": ["Persia", "Persian", "Persians"],
    "media": ["Media", "Mede", "Medes", "Median"],
    "thessaly": ["Thessalian", "Thessalians"],
    "samos": ["Samian", "Samians"],
    "thracian_villages_byzantium": ["Thracian villages"],
    "asidates_tower": ["tower of Asidates"],
}
# Text words a stem would catch that are not that place (or not a place at all).
NOT_FORMS = {
    "media": {"Medea", "Medias", "Medosades", "Medocus"},
    "apollonia_mysia": {"Apollonides"},
    "asidates_tower": {"Asidates"},                 # the man, not his tower
    "chalus_river": {"Chaldaean", "Chaldaeans", "Chalybian", "Chalybians"},
    "cunaxa": {"Battlefield"},
    "euxine": {"Black"},
    "heraclea_pontica": {"Heracleides", "Heracles"},
    "parthenium": {"Parthenius"},                   # the river, 6.2.1
    "villages_of_parysatis": {"Parysatis"},         # the queen
    "athens": {"Athenaia"},
    "euphrates_sources": {"Euphrates"},
    "cilician_gates": {"Cilicia", "Cilician", "Cilicians"},
    "dardas_river": {"Dardanian", "Dardanus"},
    "syrian_gates": {"Cilicia and Syria"},
    "thebes": {"Thebe"},
    "thebe_plain": {"Thebes", "Theban", "Thebans"},
    "elis": {"Elisa"},
    "ionia": {"Ionian"},   # 'Ionian' does not occur; kept for safety
    "opis": set(),
    "samos": {"Samolas"},
    "chios": {"Chian"},    # handled by the stem anyway; explicit for clarity
    "asine": {"Asinaean"},  # a person's ethnic, linked below via EXTRA if wanted
    "dana": {"Danaë"},
    "issus": {"Issi"},
    "persia": {"Persis"},
    "arabia": {"Arabian"},
    "crete": {"Cretan", "Cretans"},
    "troad": {"Troas"},
    "colchis": set(),
    "lydia": {"Lydians"},
}
# Capitalised words in the text that are not places: reported nowhere. Seeded empty
# on purpose; the report (docs/NAME_REPORT.md) is what a human reads to fill it.
IGNORE = []

# Ethnics of people the text names by their city are still that city's name: link them.
for pid, extra in (("chios", ["Chian"]), ("asine", ["Asinaean"]), ("crete", ["Cretan", "Cretans"]),
                   ("arabia", ["Arabian", "Arabians"]), ("lydia", ["Lydians"]), ("issus", ["Issi"])):
    EXTRA.setdefault(pid, []).extend(extra)
    NOT_FORMS.get(pid, set()).difference_update(extra)


def exact_forms(place):
    out = []
    for raw in [place["name"]] + place.get("alt_names", []):
        raw = re.sub(r"\s*\(.*?\)", "", raw).strip()
        for v in (raw, STRIP.sub("", raw), STRIP_TAIL.sub("", STRIP.sub("", raw))):
            v = v.strip()
            if v and v not in out:
                out.append(v)
    return out


def stem(form):
    """'Trapezus' -> 'Trapez', 'Arcadia' -> 'Arcadi', 'Athens' -> 'Athen'."""
    s = re.sub(r"(us|um|ae|is|on|os|es|a|i|e|s)$", "", form)
    return s if len(s) >= 4 else form


def text_words(text_doc):
    """Capitalised words in the paragraphs, with counts and the set of lower-cased
    words (a word that also occurs in lower case is not a proper noun)."""
    caps, lower = collections.Counter(), set()
    for b in text_doc["books"]:
        for c in b["chapters"]:
            for p in c["paragraphs"]:
                for w in re.findall(r"[A-Za-z]+(?:-[A-Za-z]+)*", p["text"]):
                    if w[0].isupper():
                        caps[w] += 1
                    else:
                        lower.add(w.lower())
    return caps, lower


def build_index(places, text_doc):
    caps, lower = text_words(text_doc)
    claims = collections.defaultdict(list)   # form -> [ids]
    # exact forms first: a place's own name always wins over another place's stem
    for p in places:
        for f in exact_forms(p) + EXTRA.get(p["id"], []):
            if f in NOT_FORMS.get(p["id"], set()):
                continue   # "Gates of Cilicia" must not claim "Cilicia"
            if p["id"] not in claims[f]:
                claims[f].append(p["id"])
    exact = {f for f in claims}
    # then the text's capitalised words that begin with a stem
    for p in places:
        stems = {stem(f) for f in exact_forms(p) if " " not in f}
        for w in caps:
            if w in exact or w in NOT_FORMS.get(p["id"], set()):
                continue
            if any(w.startswith(s) and len(w) - len(s) <= 8 for s in stems) and w.lower() not in lower:
                if p["id"] not in claims[w]:
                    claims[w].append(p["id"])
    forms = {f: ids[0] for f, ids in claims.items() if len(ids) == 1}
    ambiguous = {f: ids for f, ids in claims.items() if len(ids) > 1}
    return forms, ambiguous, caps, lower


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--print", action="store_true", help="show the index instead of writing it")
    args = ap.parse_args()
    places = common.named(common.load_places()["places"])   # context objects are never in the text
    text_doc = common.load_text()
    forms, ambiguous, caps, lower = build_index(places, text_doc)
    doc = {
        "meta": {
            "seeded_by": "scripts/seed_name_index.py",
            "notes": [
                "forms: a surface form in Dakyns' text -> place id. Matched case-sensitively at word "
                "boundaries, longest form first.",
                "ambiguous: a form claimed by several places; resolved per occurrence by book (the one "
                "place among them with a mention in that book), else left unlinked and reported.",
                "ignore: capitalised words in the text that are not places, kept out of docs/NAME_REPORT.md.",
            ],
            "counts": {"forms": len(forms), "ambiguous": len(ambiguous), "ignore": len(IGNORE)},
        },
        "forms": dict(sorted(forms.items())),
        "ambiguous": dict(sorted(ambiguous.items())),
        "ignore": sorted(IGNORE),
    }
    text = json.dumps(doc, ensure_ascii=False, indent=1) + "\n"
    if args.print:
        print(text)
        return 0
    OUT.write_text(text, encoding="utf-8")
    in_text = sum(1 for f in forms if " " in f or caps.get(f))
    print(f"wrote {OUT.relative_to(common.ROOT)}  {len(forms)} forms ({in_text} occur in the text), "
          f"{len(ambiguous)} ambiguous, {len(IGNORE)} ignored")
    return 0


if __name__ == "__main__":
    sys.exit(main())
