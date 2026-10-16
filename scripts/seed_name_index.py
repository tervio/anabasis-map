#!/usr/bin/env python3
"""Seed data/name_index.json: the surface forms of place names as Dakyns' text has
them, mapped to place ids, so that scripts/build_text.py can link every occurrence.

    python3 scripts/seed_name_index.py            # write data/name_index.json
    python3 scripts/seed_name_index.py --print    # show what would be written

Standard library, offline. The index is meant to be hand-curated afterwards: this
script seeds it and, like scripts/fetch_pleiades.py, keeps its own lasting hand
decisions in tables (EXTRA, NOT_FORMS, IGNORE, OPEN) so a re-run reproduces them.

How forms are found. Each place's `name` and `alt_names` give the exact forms (with
the generic words stripped: "River Maeander" is "Maeander"). Then every capitalised
word in the text that begins with a place's stem is taken as a form of that place
when no other place claims it exactly, which is how "Trapezuntines", "Athenian" and
"Carduchians" get in. Forms claimed by more than one place go under `ambiguous`,
where the text page resolves them per occurrence by book. `ignore` is the list of
capitalised words that are not places and need not be reported; `open` maps the words
that may name a place the index cannot link (a place the dataset lacks, a name too
broad to map, a reading in doubt) to the note saying why the question is open, and
docs/NAME_REPORT.md lists them with their notes.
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
# Capitalised words in the text that are not places: reported nowhere. Filled from a
# reading of docs/NAME_REPORT.md (Wave 10, Phase 7); a word goes here only when no
# occurrence of it names a place.
IGNORE = [
    # people, gods and heroes, festivals and dances, Greek transliterations, misprinted
    # personal names, and words capitalised at the start of a sentence or a heading
    "ARTEMIS", "Abrocomas", "Abrozelmes", "Aeetes", "Aeneas", "Aeschines", "Agasias",
    "Agasis", "Agesilaus", "Agias", "Amazons", "Amphicrates", "Amphidemus", "Anaxibius",
    "Anixibius", "Antileon", "Apollo", "Apollonides", "Arbaces", "Archagoras",
    "Arexion", "Argo", "Ariaeus", "Aristarchus", "Aristeas", "Aristippus", "Ariston",
    "Aristonymous", "Aristonymus", "Artagerses", "Artaozus", "Artapates", "Artapes",
    "Artaxerxes", "Artemis", "Artuchas", "Arystas", "Asiatics", "Asidates", "Athenaia",
    "Attic", "Ay", "Basias", "Belesys", "Bion", "Boiscus", "Boreas", "Callimachus",
    "Carpaea", "Cephisodorus", "Cephisophon", "Cerberus", "Charminus", "Cheirisophus",
    "Cleagoras", "Cleander", "Cleanetus", "Cleanor", "Clearchus", "Clearchuses",
    "Clearetus", "Cleonymus", "Coeratadas", "Consequently", "Corylas", "Ctesias",
    "Curiously", "Cyniscus", "Cyreian", "Cyrus", "Damaratus", "Daphnagoras", "Darius",
    "Democrates", "Dercylidas", "Dexippus", "Dracontius", "ENJOYS", "Early",
    "Episthenes", "Epyaxa", "Eteonicus", "Eucleides", "Eurylochus", "Eurymachus",
    "Gaulites", "Glus", "Gnesippus", "Gobryas", "Gongylus", "Gorgias", "Gorgion",
    "Haunted", "Hecatonymus", "Hegesander", "Heracleides", "Heracles", "Heracliedes",
    "Hieronymous", "Hieronymus", "Howbeit", "I", "Inhospitable", "Itabelius", "Lycaea",
    "Lycius", "Lycon", "Maesades", "Maybe", "Medea", "Medocus", "Medosades",
    "Megabyzus", "Megaphernes", "Meilichios", "Menon", "Midas", "Miltocythes",
    "Mithridates", "Mysus", "Nausicleides", "Nicander", "Nicarchus", "Nicomachus", "O",
    "Odysseus", "Oh", "Orontas", "Overwhelmed", "PRODUCE", "Pardon", "Pasion",
    "Pategyas", "Persian-speaking", "Phalinus", "Pharnabazus", "Philesius",
    "Philoxenus", "Phrasias", "Phryniscus", "Pigres", "Polus", "Polycrates",
    "Polynicus", "Polystratus", "Procles", "Proxenus", "Pyrrhias", "Pyrrhic",
    "Pythagoras", "REPAIR", "RESIDUE", "Rely", "Rhathines", "Righteously", "Salmudesia",
    "Samolas", "Saviour", "Secondly", "Seuthes", "Silanus", "Sitalcas", "Slices",
    "Smicres", "Socrates", "Sophaenetus", "Sosis", "Soteridas", "Spithridates",
    "Stratocles", "Subsequently", "Syenesis", "Syennesis", "Tamos", "Teres", "Tharypas",
    "Theogenes", "Theopompus", "Thereat", "Thibron", "Thorax", "Timasion",
    "Timesitheus", "Tiribazus", "Tissaphernes", "Tolmides", "Twins", "Xanthicles",
    "Xenias", "Xenonphon", "Xenophon", "Xerxes", "Yes", "Zelarchus", "Zeus"
]

# Capitalised words that may name a place but are not linked, each with the note on
# why the question is open (Wave 10, Phase 7). The report lists them under "Open
# questions" with their counts; nothing here is linked.
OPEN = {
    "Hellas": ("Greece as a whole, the army's home and goal, named throughout; the dataset maps Greek cities and regions but no country-scale Hellas, and whether a broad label belongs on the map is the owner's call (one occurrence is a woman's name, the wife of Gongylus)"),
    "Hellenes": ("the army's own name for itself; follows the Hellas question: a form of Hellas if it is added, ignored if not"),
    "Hellene": ("follows the Hellas question: a form of Hellas if it is added, ignored if not"),
    "Hellenic": ("follows the Hellas question: a form of Hellas if it is added, ignored if not"),
    "Helleens": ("a Gutenberg misprint of Hellenes; follows the Hellas question: a form of Hellas if it is added, ignored if not"),
    "Greek": ("Dakyns' English for the Hellenes, and for their language; follows the Hellas question: a form of Hellas if it is added, ignored if not"),
    "Asia": ("the continent across the straits from Thrace, and Asia Minor; not in the dataset, and like Hellas a question of whether a continent-scale label belongs on the map"),
    "Europe": ("the European shore over against Asia; follows the Asia question: a form of Asia if it is added, ignored if not"),
    "Abydos": ("a place Xenophon names that the dataset lacks: the city on the Hellespont over against which Cyrus' third army gathered in the Chersonese; referenced, never visited"),
    "Atarneus": ("a place Xenophon names that the dataset lacks, and on the march: the army passed by it between Certonus and the plain of the Caicus (seed_legs.py notes the gap on that leg); Pleiades 550469"),
    "Carcasus": ("a place Xenophon names that the dataset lacks, and on the march: the river Xenophon's party crossed retreating from the tower of Asidates; cited as a clue in data/legs.json; Pleiades 550624, Karkasos"),
    "Ophrynium": ("a place Xenophon names that the dataset lacks, and on Xenophon's own way: where he sacrificed to Zeus Meilichios on leaving Lampsacus for the Troad; Pleiades 550787, Ophryneion"),
    "Parium": ("a place Xenophon names that the dataset lacks: Anaxibius' harbour on the Propontis, from which Xenophon crossed to rejoin the army in Thrace; Pleiades 511354"),
    "Parians": ("the people of Parium (Greek Parianoi, not Parioi of Paros), envoys to Medocus; follows the Parium question"),
    "Cyzicus": ("a place Xenophon names that the dataset lacks: the city on the Propontis where Aristarchus met Anaxibius; referenced, never visited"),
    "Bisanthe": ("a place Xenophon names that the dataset lacks: one of the three Propontis forts Seuthes promised Xenophon; referenced, never visited"),
    "Ganos": ("a place Xenophon names that the dataset lacks: one of the three Propontis forts Seuthes promised Xenophon; referenced, never visited"),
    "Neontichos": ("a place Xenophon names that the dataset lacks: one of the three Propontis forts Seuthes promised Xenophon; referenced, never visited"),
    "Halys": ("a place Xenophon names that the dataset lacks: a river of the land route Hecatonymus describes as impassable without boats, and passed at its mouth on the voyage to Heraclea"),
    "Iris": ("a place Xenophon names that the dataset lacks: a river of the land route in Hecatonymus' speech, and passed at its mouth on the voyage to Heraclea"),
    "Thermodon": ("a place Xenophon names that the dataset lacks: the first river of the land route in Hecatonymus' speech, passed at its mouth on the voyage; one occurrence is in Dakyns' note to 7.5 that the parser left in the body"),
    "Parthenius": ("a place Xenophon names that the dataset lacks: a river of Paphlagonia in Hecatonymus' speech and on the voyage to Heraclea; not the Mysian Parthenium (NOT_FORMS keeps them apart)"),
    "Lycus": ("a place Xenophon names that the dataset lacks: the river through the plain of Heraclea, where the army lay"),
    "Mariandynians": ("a place Xenophon names that the dataset lacks: the people in whose land Heraclea lies; a label the dataset could carry like the other peoples"),
    "Jason": ("'Jason's beach', a place on the Pontic coast, but only in the coasting passage of Book VI, chapter 2, that Dakyns' note marks as suspected by commentators; not linked"),
    "Pholoe": ("a place Xenophon names that the dataset lacks: the mountain from which the game for Xenophon's festival at Scillus came; part of his account of Scillus, never on the march"),
    "Selinus": ("a place Xenophon names that the dataset lacks: two rivers of that name, one through Xenophon's estate at Scillus, one past the temple of Artemis at Ephesus; minor, and the owner may prefer them as detail of Scillus and Ephesus"),
    "Soli": ("a place Xenophon names that the dataset lacks: the Cilician coastal city whose people stayed in Tarsus when the rest fled"),
    "Tralles": ("a place Xenophon names that the dataset lacks: the city where Cyrus held the deserters' families"),
    "Euodean": ("the ethnic of 'Hieronymus, an Euodean'; Dakyns' note says Euodea may be a town or district of Elis, or the text corrupt, so nothing can be mapped until the reading is settled"),
    "Lycium": ("the Lyceum at Athens, where Cleagoras' painting hung; a site within Athens, below the map's scale, and only a form of Athens if the owner wants it linked"),
    "Argive": ("the ethnic of a soldier's or a person's city, a place the dataset lacks; the dataset gives such cities a person_origin entry elsewhere (Temnos, Phlius, Methydrium), so adding it with a Pleiades point is the owner's call (Argos)"),
    "Aspendians": ("the ethnic of a soldier's or a person's city, a place the dataset lacks; the dataset gives such cities a person_origin entry elsewhere (Temnos, Phlius, Methydrium), so adding it with a Pleiades point is the owner's call (Aspendus, in Pamphylia: Epyaxa's guard)"),
    "Locrian": ("the ethnic of a soldier's or a person's city, a place the dataset lacks; the dataset gives such cities a person_origin entry elsewhere (Temnos, Phlius, Methydrium), so adding it with a Pleiades point is the owner's call (Locris)"),
    "Macistian": ("the ethnic of a soldier's or a person's city, a place the dataset lacks; the dataset gives such cities a person_origin entry elsewhere (Temnos, Phlius, Methydrium), so adding it with a Pleiades point is the owner's call (Macistus in Triphylia, per Dakyns' note)"),
    "Oetean": ("the ethnic of a soldier's or a person's city, a place the dataset lacks; the dataset gives such cities a person_origin entry elsewhere (Temnos, Phlius, Methydrium), so adding it with a Pleiades point is the owner's call (Oeta)"),
    "Pellene": ("the ethnic of a soldier's or a person's city, a place the dataset lacks; the dataset gives such cities a person_origin entry elsewhere (Temnos, Phlius, Methydrium), so adding it with a Pleiades point is the owner's call (Pellene in Achaea, named directly)"),
    "Phocaean": ("the ethnic of a soldier's or a person's city, a place the dataset lacks; the dataset gives such cities a person_origin entry elsewhere (Temnos, Phlius, Methydrium), so adding it with a Pleiades point is the owner's call (Phocaea: Cyrus' concubine; the Milesian woman beside her gives Miletus its mention)"),
    "Thurii": ("the ethnic of a soldier's or a person's city, a place the dataset lacks; the dataset gives such cities a person_origin entry elsewhere (Temnos, Phlius, Methydrium), so adding it with a Pleiades point is the owner's call (Thurii, in Italy, named directly)"),
    "Mardian": ("a contingent of mercenaries with the Armenians and Chaldaeans; the dataset gives a contingent its land elsewhere (Hyrcania), so a Mardian entry is the owner's call"),
    "Chaldaean": ("follows the Chaldaeans question"),
    "Chaldaeans": ("mercenaries beside the Armenians and Mardians, and a free tribe ranked with the Carduchians and Taochians; commentators often identify them with the Chalybes, but the text uses both names, so they are not linked to the Chalybes on a commentator's say-so"),
}

# Ethnics of people the text names by their city are still that city's name: link them.
for pid, extra in (("chios", ["Chian"]), ("asine", ["Asinaean"]), ("crete", ["Cretan", "Cretans"]),
                   ("arabia", ["Arabian", "Arabians"]), ("lydia", ["Lydians"]), ("issus", ["Issi"])):
    EXTRA.setdefault(pid, []).extend(extra)
    NOT_FORMS.get(pid, set()).difference_update(extra)

# Gutenberg misprints and Dakyns' own variants that name a place in the dataset, and
# 'Western Armenia' and 'European Thracians' as one form each, so that 'Western' and
# 'European' are not words of their own (Wave 10, Phase 7).
for pid, extra in (("achaea", ["Archaeans"]), ("asine", ["Asniaean"]), ("colchis", ["Colchis"]), ("lacedaemon", ["Lacedeamonians"]), ("orchomenus_arcadia", ["Ochomenian"]), ("persia", ["Pesians"]), ("salmydessus", ["Salmudesian", "Salmydesian"]), ("thapsacus", ["Thapascus"]), ("armenia", ["Western Armenia"]), ("thrace", ["European Thracians"])):
    EXTRA.setdefault(pid, []).extend(extra)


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
                "open: capitalised words that may name a place but are not linked, with the note on why the "
                "question is open; docs/NAME_REPORT.md lists them under Open questions.",
            ],
            "counts": {"forms": len(forms), "ambiguous": len(ambiguous), "ignore": len(IGNORE), "open": len(OPEN)},
        },
        "forms": dict(sorted(forms.items())),
        "ambiguous": dict(sorted(ambiguous.items())),
        "ignore": sorted(IGNORE),
        "open": dict(sorted(OPEN.items())),
    }
    text = json.dumps(doc, ensure_ascii=False, indent=1) + "\n"
    if args.print:
        print(text)
        return 0
    OUT.write_text(text, encoding="utf-8")
    in_text = sum(1 for f in forms if " " in f or caps.get(f))
    print(f"wrote {OUT.relative_to(common.ROOT)}  {len(forms)} forms ({in_text} occur in the text), "
          f"{len(ambiguous)} ambiguous, {len(IGNORE)} ignored, {len(OPEN)} open")
    return 0


if __name__ == "__main__":
    sys.exit(main())
