#!/usr/bin/env python3
"""Seed data/legs.json (Wave 8): the 96 legs between the 97 stages of the march, with
what Xenophon says about each, read from the text and cited.

    python3 scripts/seed_legs.py            # write data/legs.json
    python3 scripts/seed_legs.py --report   # print the figures and the clues, write nothing

Standard library only; reads data/places.json and data/anabasis_dakyns.json.

One leg per consecutive pair of stages (route_sequence n to n+1). The seeder does two
things by machine and the rest from the curated table LEGS below, so that a re-run
reproduces every hand decision:

  - Every sentence that carries a stage or parasang figure is found through the
    `find` phrase the table gives for it (a verbatim fragment of Dakyns), the numbers
    are parsed from the sentence as Dakyns spells them ("three stages--twenty
    parasangs--", "two-and-twenty", "a single stage, of eight parasangs", "seven
    stages at the rate of five parasangs a day"), and the citation is the section mark
    in force where the sentence stands, computed from the text, never typed in.
  - Every clue, halt and note with a `find` phrase is cited the same way.

A clue is a short paraphrase of something the text says about the leg, with its
citation. Constraints are derived from clues and name the clue they rest on: `bank`
(a named river and the side the army kept it on), `corridor` (a river or the coast the
march followed, and how far from it), `via` (a place the path must pass), `avoid` (a
polygon or an area id). Nothing from the commentaries goes into clues; a commentator's
view goes into `notes` with its citation. A figure that spans several legs of the
dataset (Xenophon counts from the Cilician Gates to Tarsus, the dataset has a Cilicia
stage between) is recorded once, on the leg that ends where the figure ends, with
`covers` naming the first and last stage it spans; the diagnostics in
scripts/infer_route.py measure it over the whole span.

Hand edits to data/legs.json survive only until the script is re-run: lasting
decisions go into LEGS.
"""

import argparse
import datetime
import json
import re
import sys

import common

OUT = common.DATA_DIR / "legs.json"

MODES = {"march": "the army marched between the two stages",
         "sail": "the army went by ship; the path is over water",
         "mixed": "part of the army sailed and part marched; both paths are drawn"}
CONSTRAINT_KINDS = {
    "bank": "the river named (a river place id of data/geo.json's named rivers) stayed on the given side of the marchers",
    "corridor": "the march followed the river named, or the coast, within max_km of it",
    "via": "the path passes the place id or [lon, lat] given",
    "avoid": "the path keeps out of the polygon or the area id given",
}

NUMBERS = {"a": 1, "an": 1, "one": 1, "single": 1, "couple": 2, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
           "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
           "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20, "thirty": 30, "forty": 40,
           "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
ORDINALS = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "seventh": 7, "eighth": 8}


def number(word):
    """'twenty-five' -> 25, 'two-and-twenty' -> 22, 'thirty' -> 30, '7' -> 7."""
    w = word.lower().strip()
    if w.isdigit():
        return int(w)
    if "-and-" in w:
        a, b = w.split("-and-")
        return NUMBERS[a] + NUMBERS[b]
    if "-" in w:
        a, b = w.split("-", 1)
        return NUMBERS[a] + NUMBERS[b]
    return NUMBERS[w]


RE_STAGES = re.compile(r"\b([a-z]+(?:-and-[a-z]+|-[a-z]+)?) (?:of )?(?:desert |long )?stages?\b", re.I)
RE_PARASANGS = re.compile(r"\b([a-z]+(?:-and-[a-z]+|-[a-z]+)?) parass?angs?\b", re.I)
RE_RATE = re.compile(r"at the rate of ([a-z]+) parasangs a day", re.I)
RE_DAYS = re.compile(r"\b([a-z]+(?:-[a-z]+)?) days\b", re.I)
RE_NTH_DAY = re.compile(r"\b(?:on |by )?the ([a-z]+) (?:day|they reached)", re.I)


def parse_figure(sentence):
    """(stathmoi, parasangs, how) from a sentence of Dakyns, or (None, None, note)."""
    s = sentence.replace("--", " -- ")
    stathmoi = parasangs = None
    m = RE_RATE.search(s)
    if m:
        st = RE_STAGES.search(s)
        stathmoi = number(st.group(1))
        parasangs = stathmoi * number(m.group(1))
        return stathmoi, parasangs, f"{stathmoi} stages at {number(m.group(1))} parasangs a day"
    m = RE_STAGES.search(s)
    if m and m.group(1).lower() in NUMBERS or (m and ("-" in m.group(1))):
        try:
            stathmoi = number(m.group(1))
        except KeyError:
            stathmoi = None
    m = RE_PARASANGS.search(s)
    if m:
        try:
            parasangs = number(m.group(1))
        except KeyError:
            parasangs = None
    if stathmoi is None:
        m = RE_DAYS.search(s)
        if m:
            try:
                stathmoi = number(m.group(1))
            except KeyError:
                pass
    if stathmoi is None:
        m = RE_NTH_DAY.search(s)
        if m and m.group(1).lower() in ORDINALS:
            stathmoi = ORDINALS[m.group(1).lower()]
    return stathmoi, parasangs, "parsed"


class Text:
    """Find a phrase in the text and cite the section mark in force there."""

    def __init__(self, ctx):
        self.ctx = ctx
        self.errors = []
        self.paras = []   # (book, chapter, para id, marks, text)
        for b in ctx.text["books"]:
            for c in b["chapters"]:
                anchors = ctx.text_index.anchors[(b["n"], c["n"])]
                for (pid, marks), p in zip(anchors, c["paragraphs"]):
                    self.paras.append((b["n"], c["n"], pid, marks, p["text"]))

    def locate(self, phrase, book=None):
        hits = [(b, c, pid, marks, text, text.index(phrase)) for b, c, pid, marks, text in self.paras
                if phrase in text and (book is None or b == book)]
        if not hits:
            self.errors.append(f"phrase not found in the text: {phrase!r}")
            return "0.0.0", phrase
        if len(hits) > 1:
            self.errors.append(f"phrase found {len(hits)} times, give a longer one: {phrase!r}")
        b, c, pid, marks, text, off = hits[0]
        # the section mark in force: the last mark of the chapter at or before this point
        cite = None
        for b2, c2, pid2, marks2, text2 in self.paras:
            if (b2, c2) != (b, c):
                continue
            for section, mid, moff in marks2:
                if pid2 == pid and moff > off:
                    break
                cite = mid
            if pid2 == pid:
                break
        if cite is None:
            cite = f"{b}.{c}.1"
        # the sentence from the phrase on, for the figure parser (a sentence of Dakyns
        # can carry two figures; the phrase picks which)
        end = text.find(". ", off)
        sentence = text[off:(end + 1) if end >= 0 else len(text)].strip()
        return cite, sentence


# ---- the curated table ----------------------------------------------------------------
# Keyed by the leg's `to` stage id. Fields:
#   mode        march | sail | mixed (default march)
#   figures     [(find phrase, {overrides})]: each a sentence with a stage or parasang
#               figure; parsed, cited; overrides fix what the parser cannot read
#   covers      [first stage number, last stage number] the figures span, when wider
#               than this leg; also used for a figure that reaches only this far
#   halt        (find phrase, days): days spent at the `to` stage, cited
#   clues       [(paraphrase, find phrase)] cited from the text
#   constraints [dict with kind, ... and `clue` (index into clues)]
#   attested    index of the clue naming the road, valley, pass or crossing the path
#               follows, or None
#   notes       [text]: everything that is not Xenophon, with its citation
B = lambda text: text   # a note that cites a commentary, kept as plain text

LEGS = {
    "maeander_river": dict(
        figures=[("marched on and on through Lydia three stages, making two-and-twenty parasangs", {})],
        clues=[("through Lydia, three stages, twenty-two parasangs, to the Maeander", "marched on and on through Lydia three stages"),
               ("the Maeander two hundred feet broad, bridged by seven boats", "spanned by a bridge consisting of seven boats")],
        attested=1),
    "colossae": dict(
        figures=[("Crossing it, he marched through Phrygia a single stage, of eight parasangs, to Colossae", {})],
        halt=("Here he remained seven days, and was joined by Menon", 7),
        clues=[("crossed the Maeander, one stage of eight parasangs through Phrygia to Colossae", "Crossing it, he marched through Phrygia a single stage")]),
    "celaenae": dict(
        figures=[("From this place he marched three stages, twenty parasangs in all, to Celaenae", {})],
        halt=("Here Cyrus remained for thirty days, during which Clearchus", 30),
        clues=[("three stages, twenty parasangs, to Celaenae", "three stages, twenty parasangs in all, to Celaenae"),
               ("the Maeander and the Marsyas rise at Celaenae", "the sources of which are within the palace buildings")]),
    "peltae": dict(
        figures=[("From this place he continued his march two stages--ten parasangs--to the populous city of Peltae", {})],
        halt=("to the populous city of Peltae, where he remained three days", 3),
        clues=[("two stages, ten parasangs, to Peltae", "two stages--ten parasangs--to the populous city of Peltae")]),
    "ceramon_agora": dict(
        figures=[("From this place the march was continued two stages--twelve parasangs--to Ceramon-agora", {})],
        clues=[("two stages, twelve parasangs, to Ceramon Agora, the last city towards Mysia", "two stages--twelve parasangs--to Ceramon-agora")]),
    "caystru_pedion": dict(
        figures=[("Thence a march of three stages--thirty parasangs--brought him to Caystru-pedion", {})],
        halt=("Here Cyrus halted five days", 5),
        clues=[("three stages, thirty parasangs, to the plain of the Cayster", "three stages--thirty parasangs--brought him to Caystru-pedion")]),
    "thymbrium": dict(
        figures=[("From this place he marched two stages--ten parasangs--to Thymbrium", {})],
        clues=[("two stages, ten parasangs, to Thymbrium; the spring of Midas by the road", "two stages--ten parasangs--to Thymbrium")]),
    "tyriaeum": dict(
        figures=[("From this place he marched two stages--ten parasangs--to Tyriaeum", {})],
        halt=("Here he halted three days;", 3),
        clues=[("two stages, ten parasangs, to Tyriaeum; the review in the plain", "two stages--ten parasangs--to Tyriaeum")]),
    "iconium": dict(
        figures=[("From this place he marched on three stages--twenty parasangs--to Iconium", {})],
        halt=("to Iconium, the last city of Phrygia, where he remained three days", 3),
        clues=[("three stages, twenty parasangs, to Iconium, the last city of Phrygia", "three stages--twenty parasangs--to Iconium")]),
    "lycaonia": dict(
        figures=[("Thence he marched through Lycaonia five stages--thirty parasangs", {})],
        clues=[("through Lycaonia, five stages, thirty parasangs; the country given up to plunder", "Thence he marched through Lycaonia five stages--thirty parasangs")],
        notes=["The stage is Lycaonia's representative centroid, not a point the text names; the five stages are the crossing of the region."]),
    "cappadocia": dict(
        clues=[("Cyrus sent Menon's division by the shorter road into Cilicia with Epyaxa; the rest marched on through Cappadocia", "With the rest of the troops he continued his march through Cappadocia")],
        notes=["The stage is Cappadocia's representative centroid. Xenophon's figure for the stretch, four stages and twenty-five parasangs, runs from Lycaonia to Dana and is recorded on the next leg with covers [11, 13]."]),
    "dana": dict(
        figures=[("With the rest of the troops he continued his march through Cappadocia four stages--twenty-five parasangs--to Dana", {})],
        covers=[11, 13],
        halt=("Here they halted three days, within which interval Cyrus put to death", 3),
        clues=[("through Cappadocia, four stages, twenty-five parasangs, to Dana", "through Cappadocia four stages--twenty-five parasangs--to Dana")]),
    "cilician_gates": dict(
        halt=("Accordingly they halted a day in the plain", 1),
        clues=[("the entrance into Cilicia by an exceedingly steep cart-road, impracticable against resistance", "Now the entrance was by an exceedingly steep cart-road"),
               ("Syennesis reported on the summit of the pass; a day's halt in the plain; the pass found abandoned", "but next day came a messenger informing them that Syenesis had left the pass")],
        attested=0,
        notes=["The halt is the day in the plain below the pass, before the ascent."]),
    "cilicia": dict(
        clues=[("descended from the pass into the Cilician plain, well watered and shut in by mountains from sea to sea", "From that point he descended gradually into a large and beautiful plain country")],
        notes=["The stage is Cilicia's representative centroid, which lies east of Tarsus; the path to it and back is the stage sequence's, not the text's. Xenophon's four stages and twenty-five parasangs run from the pass to Tarsus and are on the next leg with covers [14, 16]."]),
    "tarsus": dict(
        figures=[("Descending through this plain country, he advanced four stages--twenty-five parasangs--to Tarsus", {})],
        covers=[14, 16],
        halt=("At Tarsus Cyrus and his army halted for twenty days", 20),
        clues=[("down through the plain, four stages, twenty-five parasangs, to Tarsus; the Cydnus through the city", "four stages--twenty-five parasangs--to Tarsus"),
               ("two companies of Menon's division lost crossing the mountains into the plain", "During their passage over the mountains into the plain, two companies")]),
    "psarus_river": dict(
        figures=[("From this point he marched two stages--ten parasangs--to the river Psarus", {})],
        clues=[("two stages, ten parasangs, to the Psarus, two hundred feet broad", "two stages--ten parasangs--to the river Psarus")]),
    "pyramus_river": dict(
        clues=[("Dakyns' text goes straight from the Psarus to Issus; the Pyramus is not named in it", "and from the Psarus he marched a single stage--five parasangs--to Issi")],
        notes=["Dakyns omits the Pyramus (the dataset's mention says so): the Greek has one stage of five parasangs from the Sarus to the Pyramus and one of fifteen from the Pyramus to Issus. Only what Dakyns' text gives is recorded: his single stage of five parasangs from the Psarus to Issi is on the next leg with covers [17, 19]."]),
    "issus": dict(
        figures=[("and from the Psarus he marched a single stage--five parasangs--to Issi", {})],
        covers=[17, 19],
        halt=("Here they halted three days, and here Cyrus was joined by his fleet", 3),
        clues=[("from the Psarus one stage, five parasangs, to Issus, the last city of Cilicia; the fleet joins", "a single stage--five parasangs--to Issi, the last city in Cilicia")]),
    "syrian_gates": dict(
        figures=[("From Issi, he marched a single stage--five parasangs--to the gates of Cilicia and Syria", {})],
        clues=[("one stage, five parasangs, to the Gates of Cilicia and Syria: two walls, the inner held by Syennesis, the outer by the king's garrison", "a single stage--five parasangs--to the gates of Cilicia and Syria"),
               ("the pass too narrow to force, the walls running down to the sea and precipitous rocks above; the fleet brought up to land hoplites inside and outside the Gates", "To force a passage here would be impossible, so narrow was the pass itself")],
        constraints=[dict(kind="corridor", coast=True, max_km=12, clue=1)],
        attested=1),
    "carsus_river": dict(
        clues=[("the Carsus, a hundred feet broad, flows through the gap between the two fortresses", "Through the gap between the two fortresses flows a river named the Carsus")],
        notes=["The Carsus is the stream at the Gates themselves; the two stages are 5 km apart in the dataset."]),
    "myriandus": dict(
        figures=[("From this point Cyrus pursued his march, through Syria a single stage--five parasangs--to Myriandus", {})],
        halt=("Here they halted seven days, and here Xenias the Arcadian general", 7),
        clues=[("one stage, five parasangs, through Syria to Myriandus, a Phoenician port on the sea-coast", "a single stage--five parasangs--to Myriandus")],
        constraints=[dict(kind="corridor", coast=True, max_km=12, clue=0)],
        attested=0),
    "chalus_river": dict(
        figures=[("After this Cyrus marched onwards four stages--twenty parasangs--to the river Chalus", {})],
        clues=[("four stages, twenty parasangs, to the Chalus, a hundred feet broad, with its sacred fish; the villages belonged to Parysatis", "four stages--twenty parasangs--to the river Chalus")],
        notes=["The crossing of the Amanus between Myriandus and the Chalus is not described; the Belen (Syrian Gates proper) and the Bahçe passes are both read for it."]),
    "dardas_river": dict(
        figures=[("From this point he marched on five stages--thirty parasangs--to the sources of the river Dardas", {})],
        clues=[("five stages, thirty parasangs, to the sources of the Dardas, a hundred feet broad; the palace and park of Belesys cut down", "five stages--thirty parasangs--to the sources of the river Dardas")]),
    "thapsacus": dict(
        figures=[("Thence he marched on three stages--fifteen parasangs--to the river Euphrates", {})],
        halt=("Here they halted five days, and here Cyrus sent for the generals", 5),
        clues=[("three stages, fifteen parasangs, to the Euphrates, nearly half a mile broad, at Thapsacus", "three stages--fifteen parasangs--to the river Euphrates, which is nearly half a mile broad")]),
    "euphrates": dict(
        clues=[("the Euphrates forded at Thapsacus, no man wet above the chest; the boats had been burnt by Abrocomas", "As they forded, never a man was wetted above the chest")],
        attested=0,
        notes=["Thapsacus and the crossing are the same point in the dataset: a zero-length leg that records the ford."]),
    "syria": dict(
        clues=[("from the crossing, through Syria along the Euphrates", "From this place he continued his march through Syria nine stages")],
        notes=["The stage is Syria's representative centroid. Xenophon's nine stages and fifty parasangs run from the crossing to the Araxes and are on the next leg with covers [26, 28]."]),
    "araxes_river_syria": dict(
        figures=[("From this place he continued his march through Syria nine stages--fifty parasangs--and they reached the river Araxes", {})],
        covers=[26, 28],
        halt=("in which they halted three days, and provisioned the army", 3),
        clues=[("nine stages, fifty parasangs, through Syria to the Araxes; villages full of corn and wine", "nine stages--fifty parasangs--and they reached the river Araxes")],
        constraints=[dict(kind="corridor", river="euphrates", max_km=25, clue=0)],
        notes=["Xenophon does not say the Euphrates was kept in sight on this stretch; the corridor follows from the next leg, where he does, and from the Araxes (Khabur) being a tributary reached at its mouth."]),
    "arabia": dict(
        clues=[("through Arabia with the Euphrates on the right, over a level plain like the sea, full of wormwood", "Thence he marched on through Arabia, keeping the Euphrates on the right")],
        constraints=[dict(kind="bank", river="euphrates", side="right", clue=0), dict(kind="corridor", river="euphrates", max_km=20, clue=0)],
        attested=0,
        notes=["The stage is Arabia's representative centroid on the Euphrates. Xenophon's five desert stages and thirty-five parasangs run from the Araxes to the Mascas and Corsote and are on the next leg with covers [28, 30]."]),
    "mascas_river": dict(
        figures=[("Thence he marched on through Arabia, keeping the Euphrates on the right, five desert stages--thirty-five parasangs", {})],
        covers=[28, 30],
        clues=[("five desert stages, thirty-five parasangs, with the Euphrates on the right, to the Mascas, a hundred feet broad", "five desert stages--thirty-five parasangs"),
               ("the Mascas flows round Corsote in a circle", "almost literally environed by the stream, which flows round it in a circle")],
        constraints=[dict(kind="bank", river="euphrates", side="right", clue=0), dict(kind="corridor", river="euphrates", max_km=20, clue=0)],
        attested=0),
    "corsote": dict(
        halt=("Here they halted three days and provisioned themselves", 3),
        clues=[("Corsote, a big deserted city ringed by the Mascas", "Here stood a big deserted city called Corsote")],
        notes=["The Mascas and Corsote are the same point in the dataset: a zero-length leg."]),
    "pylae": dict(
        figures=[("Thence they continued their march thirteen desert stages--ninety parasangs--with the Euphrates still on their right, until they reached the Gates", {})],
        clues=[("thirteen desert stages, ninety parasangs, with the Euphrates still on the right, to the Gates", "thirteen desert stages--ninety parasangs--with the Euphrates still on their right"),
               ("neither grass nor tree; the baggage animals starve; some stages very long, pushing on to water or fodder", "Some of the stages were very long, whenever they had to push on to find water or fodder"),
               ("Charmande across the Euphrates, where the soldiers bought provisions, crossing on skin rafts", "was a large and flourishing city named Charmande")],
        constraints=[dict(kind="bank", river="euphrates", side="right", clue=0), dict(kind="corridor", river="euphrates", max_km=20, clue=0)],
        attested=0,
        notes=[B("Paradeisopoulos, GRBS 54 (2014) 220-254, makes the 125 parasangs from the Araxes to Pylae cover about 379 km, some 3 km a parasang, and reads the parasang here as an hour's march; the diagnostic in data/route.json tests the figure against the inferred path.")]),
    "babylonia": dict(
        figures=[("From this place Cyrus marched through Babylonia three stages--twelve parasangs", {})],
        clues=[("through Babylonia three stages, twelve parasangs; the midnight review on the third stage", "From this place Cyrus marched through Babylonia three stages--twelve parasangs")],
        constraints=[dict(kind="bank", river="euphrates", side="right", clue=0)],
        notes=["The stage is Babylonia's representative centroid, which lies south of the battlefield; the path to it and back north is the stage sequence's. The Euphrates stays on the right: the army fought with the river on its right wing (1.8)."]),
    "kings_ditch": dict(
        figures=[("From this place Cyrus advanced one stage--three parasangs--with the whole body of his troops", {})],
        clues=[("one stage, three parasangs, in order of battle; in the middle of the day's march the trench, thirty feet broad and eighteen deep, running twelve parasangs inland to the wall of Media", "a deep sunk trench was reached, thirty feet broad, and eighteen feet deep"),
               ("the trench left a narrow passage of twenty feet by the Euphrates, through which the army passed", "The trench was carried inland through the plain, twelve parasang's distance")],
        constraints=[dict(kind="bank", river="euphrates", side="right", clue=1)],
        attested=1),
    "cunaxa": dict(
        figures=[("On the third day he was conducting the march, seated in his carriage", {"stathmoi": 2})],
        halt=("for more than twenty days they waited, during which time there came visitors to Ariaeus", 20),
        clues=[("Cyrus marched carelessly after the trench; on the third day the king's army appeared about full market time, near the day's halting-place", "On the third day he was conducting the march, seated in his carriage"),
               ("the Hellenes on the right wing close to the Euphrates", "Clearchus, though he could see the compact body at the centre")],
        constraints=[dict(kind="bank", river="euphrates", side="right", clue=1)],
        notes=["Two more days of marching after the day of the trench, read from 'on the third day'. The battlefield is not named by Xenophon; Cunaxa is Plutarch's name (places.json meta). The halt of more than twenty days (2.4.1) was spent in villages reached after the truce (2.3.14), not on the field; it is recorded here because the next stage of the dataset is the wall of Media."]),
    "wall_of_media": dict(
        figures=[("Three stages they had accomplished ere they reached the wall of Media, as it is called, and passed within it", {})],
        clues=[("after the battle, back to the previous halting-place; then a day's march keeping the sun on the right, to villages of Babylonia", "keeping the sun on their right, and calculating that with the westering rays they would have reached villages"),
               ("marching with Tissaphernes' guides under truce, over trenches and conduits bridged with palms; three days in villages", "Over and over again they encountered trenches and conduits so full of water"),
               ("three stages to the wall of Media, twenty feet broad, a hundred high, said to be twenty parasangs long, and through it", "Three stages they had accomplished ere they reached the wall of Media")],
        attested=2,
        notes=["Xenophon gives three stages for the march from the villages of the truce to the wall; the days of wandering between the battle and those villages (2.2.8 to 2.3.14) carry no count."]),
    "tigris": dict(
        figures=[("From this point they marched two stages--eight parasangs--and crossed two canals, the first by a regular bridge, the other spanned by a bridge of seven boats", {})],
        clues=[("two stages, eight parasangs, across two canals, one by a bridge and one by a bridge of seven boats, fed from the Tigris", "crossed two canals, the first by a regular bridge, the other spanned by a bridge of seven boats"),
               ("the Tigris crossed by the bridge of thirty-seven vessels at Sittace", "proceeded to cross the bridge, which consisted of thirty-seven vessels")],
        attested=1),
    "sittace": dict(
        clues=[("Sittace, large and populous, fifteen furlongs from the Tigris; the camp in a park by the river; the warning about the bridge", "a large and thickly populated city named Sittace, at a distance of fifteen furlongs from the river")],
        notes=["In the text the army camped by Sittace before crossing the Tigris and crossed next morning; the dataset puts the crossing one stage before the city, so this leg is the short step from the bridge to the city."]),
    "physcus_river": dict(
        figures=[("From the river Tigris they advanced four stages--twenty parasangs--to the river Physcus", {})],
        covers=[37, 39],
        clues=[("from the Tigris four stages, twenty parasangs, to the Physcus, a hundred feet broad and bridged; Opis beside it", "four stages--twenty parasangs--to the river Physcus")]),
    "opis": dict(
        clues=[("Opis, a large city by the Physcus, where the king's bastard brother's army met them", "At this point there was a large and thickly populated city named Sittace")],
        notes=["The Physcus crossing and Opis are 10 km apart in the dataset; the text puts the city at the river. The clue's citation is the paragraph in which Dakyns names Opis (2.4.25)."]),
    "media": dict(
        clues=[("through Media, six desert stages, thirty parasangs, to the villages of Parysatis", "From this place they marched through Media six desert stages--thirty parasangs--to the villages of Parysatis")],
        notes=["The stage is Media's representative centroid, 260 km east of the Tigris in the Zagros; the text's 'through Media' is the region's edge along the river. The path out to the centroid and back is the stage sequence's, not the text's, and the figure is on the next leg with covers [40, 42]."]),
    "villages_of_parysatis": dict(
        figures=[("From this place they marched through Media six desert stages--thirty parasangs--to the villages of Parysatis", {})],
        covers=[40, 42],
        clues=[("six desert stages, thirty parasangs, through Media to the villages of Parysatis, given up to plunder", "six desert stages--thirty parasangs--to the villages of Parysatis")]),
    "caenae": dict(
        figures=[("From this place they advanced four desert stages--twenty parasangs--keeping the Tigris on the left", {"stathmoi": 1, "parasangs": None})],
        clues=[("four desert stages, twenty parasangs, keeping the Tigris on the left", "four desert stages--twenty parasangs--keeping the Tigris on the left"),
               ("on the first of these stages Caenae lay across the river, sending loaves, cheese and wine over on skin rafts", "it was a well-to-do place named Caenae")],
        constraints=[dict(kind="bank", river="tigris", side="left", clue=0), dict(kind="corridor", river="tigris", max_km=15, clue=0)],
        attested=0,
        notes=["Caenae lay opposite the first of the four stages, so one stage is counted here and the remaining three on the leg to the Zapatas, with the twenty parasangs over all four (covers [42, 44] on that leg). The dataset's Caenae point is on the army's side of the river."]),
    "zapatas_river": dict(
        figures=[("After this they reached the river Zapatas (1), which is four hundred feet broad, and here they halted three days", {"stathmoi": 3, "parasangs": 20})],
        covers=[42, 44],
        halt=("which is four hundred feet broad, and here they halted three days", 3),
        clues=[("the remaining three of the four desert stages with the Tigris on the left, to the Zapatas, four hundred feet broad", "After this they reached the river Zapatas")],
        constraints=[dict(kind="bank", river="tigris", side="left", clue=0), dict(kind="corridor", river="tigris", max_km=15, clue=0)],
        attested=0),
    "larisa": dict(
        figures=[("but the Hellenes, continuing their march in safety for the rest of that day, reached the river Tigris", {"stathmoi": 2})],
        clues=[("crossed the Zapatas in square; Mithridates' attack; the villages reached late in the afternoon", "After this, they breakfasted and crossed the river Zapatas"),
               ("a day's rest; the ravine crossed early; then on to the Tigris and the deserted city of Larissa", "but the Hellenes, continuing their march in safety for the rest of that day, reached the river Tigris")],
        constraints=[dict(kind="corridor", river="tigris", max_km=20, clue=1)],
        notes=["Two marching days are read from the text (the villages of 3.3.11, then the Tigris after the ravine of 3.4.1), with a day of rest between."]),
    "mespila": dict(
        figures=[("From this place they marched one stage of six parasangs to a great deserted fortress", {})],
        clues=[("one stage, six parasangs, to the deserted fortress of Mespila", "From this place they marched one stage of six parasangs")],
        constraints=[dict(kind="corridor", river="tigris", max_km=20, clue=0)]),
    "carduchia": dict(
        figures=[("From this place they marched one stage--four parasangs", {}),
                 ("In this way they advanced four stages, but ere the fifth was completed", {"parasangs": None})],
        clues=[("one stage, four parasangs; Tissaphernes appears and skirmishes", "From this place they marched one stage--four parasangs"),
               ("the march continued through the plain of the Tigris; four stages, then hills on the fifth, the spur of the mountain range", "In this way they advanced four stages, but ere the fifth was completed"),
               ("three days in the hill villages for the wounded; the descent to the plain; the mountain spur above the plain taken by the peak", "It was a narrow mountain spur (9) overhanging the descent into the plain"),
               ("the plain of the Tigris with villages; the river too deep to sound; the roads: east to Susa and Ecbatana, west across the river to Lydia, north through the mountains to the Carduchians", "the road east led to Susa and Ecbatana, where the king is said to spend summer and spring"),
               ("the valley crossed in the last watch of the night, the mountains reached at daybreak, the pass taken unseen", "enough of the night remained to allow them to cross the valley under cover of darkness")],
        constraints=[dict(kind="corridor", river="tigris", max_km=30, clue=1)],
        notes=["The stage is the Carduchi's representative centroid at Hakkari, 100 km east of where the army left the Tigris; the path through it is the stage sequence's. The text has about ten marching days from Mespila to the mountains, only the first with a parasang count; no total is recorded."]),
    "centrites_river": dict(
        figures=[("seeing that the last seven days spent in traversing the country of the Carduchians had been one long continuous battle", {})],
        halt=("Thus for this day and night they halted, sunk in perplexity", 1),
        clues=[("seven days through the Carduchian mountains, one continuous battle, by the single road the guides knew and the col taken by a night circuit", "seeing that the last seven days spent in traversing the country of the Carduchians"),
               ("the villages above the plain of the Centrites, the river six or seven furlongs from the mountains", "for the river was but six or seven furlongs distant from the mountains of the Carduchians"),
               ("the first attempt to cross failed, more than breast-deep over slippery stones; the ford found four furlongs upstream, crossed to the fork", "It was about four furlongs' march to the crossing")],
        attested=2,
        notes=["The seven days are the whole crossing of the Carduchian country, from the Tigris (4.1.5) to the Centrites (4.3.1); the dataset's Carduchi stage is the region's centroid, so the count is recorded here."]),
    "armenia": dict(
        figures=[("The passage effected, they fell into line about mid-day, and marched through Armenian territory, one long plain with smooth rolling hillocks, not less than five parasangs in distance", {"stathmoi": 1})],
        clues=[("from the ford, a half-day's march of not less than five parasangs over a plain of rolling hillocks to a large village with the satrap's palace; no villages near the river because of the wars with the Carduchi", "marched through Armenian territory, one long plain with smooth rolling hillocks")],
        notes=["The stage is Armenia's representative centroid near Erzurum, far north of the Teleboas, which is the next stage; the path out to it and back is the stage sequence's, not the text's. The half-day of five parasangs is counted as one stage."]),
    "teleboas_river": dict(
        figures=[("From this village they marched two stages--ten parasangs--until they had surmounted the sources of the river Tigris", {}),
                 ("and from this point they marched three stages--fifteen parasangs--to the river Teleboas", {})],
        clues=[("two stages, ten parasangs, past the sources of the Tigris; three stages, fifteen parasangs, to the Teleboas, a fine stream with many villages; Western Armenia, Tiribazus' district", "three stages--fifteen parasangs--to the river Teleboas")],
        notes=["Both figures run from the village with the palace, reached from the Centrites, to the Teleboas; the dataset's Armenia stage between them is a centroid, so the five stages are recorded here. Which Tigris source and which stream the Teleboas is are disputed (docs/DECISIONS.md)."]),
    "euphrates_sources": dict(
        figures=[("From this place they marched three stages--fifteen parasangs--through plain country, Tiribazus the while keeping close behind", {}),
                 ("From this point they marched three desert stages--fifteen parassangs--to the river Euphrates, and crossed it in water up to the waist", {})],
        clues=[("three stages, fifteen parasangs, through plain country with Tiribazus following, to a palace with villages; heavy snow", "three stages--fifteen parasangs--through plain country, Tiribazus the while keeping close behind"),
               ("Tiribazus' camp on the high pass taken; the pass crossed in deep snow with several guides on the day of the planned attack", "crossing the high pass the same day on which Tiribazus was to have attacked them"),
               ("three desert stages, fifteen parasangs, to the Euphrates, crossed waist-deep, its sources said to be near", "three desert stages--fifteen parassangs--to the river Euphrates")],
        attested=1,
        notes=["Dakyns prints 'parassangs' here; the number is fifteen."]),
    "armenian_snow_plain": dict(
        figures=[("From this place they marched through deep snow over a flat country three stages--fifteen parasangs (1)", {})],
        clues=[("three stages, fifteen parasangs, through deep snow over flat country; the north wind in their faces; six feet of snow; thirty men lost", "From this place they marched through deep snow over a flat country three stages")]),
    "armenian_villages": dict(
        figures=[("Leaving these quarters, they marched the whole of the next day over snow, and many of the men were afflicted", {"stathmoi": 1})],
        halt=("When a week had passed, on the eighth day Xenophon delivered over the guide", 7),
        clues=[("a whole day over the snow, hunger-faintness; Cheirisophus reaches a village at dusk; the rest strung out behind, the sick left in the snow", "Leaving these quarters, they marched the whole of the next day over snow"),
               ("the underground villages, entered by a well-like opening; the headman made guide", "The houses were underground structures with an aperture like the mouth of a well")]),
    "phasis_river_armenia": dict(
        figures=[("When they had reached the third stage Cheirisophus flew into a rage with him", {"stathmoi": 3, "parasangs": None}),
                 ("After this they marched seven stages at the rate of five parasangs a day, to the banks of the river Phasis", {})],
        clues=[("the headman guides them through the snow; at the third stage he is struck and deserts", "When they had reached the third stage Cheirisophus flew into a rage with him"),
               ("seven stages at five parasangs a day to the Phasis, a hundred feet broad", "seven stages at the rate of five parasangs a day")],
        notes=["Ten stages in all, of which only the last seven carry a parasang count (thirty-five); the diagnostic says the count is partial. Book IV's Phasis is read as the upper Aras by convention (docs/DECISIONS.md)."]),
    "phasiani": dict(
        figures=[("and thence they marched another couple of stages, ten parasangs; but at the pass leading down into the plain", {})],
        clues=[("two stages, ten parasangs; the pass down into the plain held by Chalybes, Taochi and Phasiani", "another couple of stages, ten parasangs; but at the pass leading down into the plain"),
               ("the mountain seized by night with captured guides; the pass taken at dawn; villages in the plain beyond", "the party under orders set off and occupied the mountain")],
        attested=1,
        notes=["The stage is the Phasiani's representative centroid."]),
    "taochi": dict(
        figures=[("After this they marched into the country of the Taochians five stages--thirty parasangs--and provisions failed", {})],
        clues=[("five stages, thirty parasangs, into the Taochi; provisions fail; the stronghold on the crag ringed by a river stormed", "into the country of the Taochians five stages--thirty parasangs")],
        notes=["The stage is the Taochi's representative centroid."]),
    "chalybes": dict(
        figures=[("From this place they marched through the Chalybes (1) seven stages, fifty parasangs", {})],
        clues=[("seven stages, fifty parasangs, through the Chalybes, the bravest people met, fighting at close quarters and following the column", "through the Chalybes (1) seven stages, fifty parasangs")],
        notes=["The stage is the Chalybes' representative centroid, which the dataset places west of the Harpasus that follows."]),
    "harpasus_river": dict(
        clues=[("the Harpasus, four hundred feet broad", "After this the Hellenes reached the river Harpasus")],
        notes=["No stage count between the Chalybes and the Harpasus. The Harpasus is read as the Coruh by convention (docs/DECISIONS.md)."]),
    "scythini": dict(
        figures=[("Hence they marched through the Scythenians four stages--twenty parasangs--through a long level country to more villages", {})],
        halt=("through a long level country to more villages, among which they halted three days", 3),
        clues=[("four stages, twenty parasangs, through the Scythini over a long level country to villages; three days' halt", "through the Scythenians four stages--twenty parasangs")],
        notes=["The stage is the Scythini's representative centroid."]),
    "gymnias": dict(
        figures=[("Passing on from thence in four stages of twenty parasangs, they reached a large and prosperous well-populated city, which went by the name of Gymnias", {})],
        clues=[("four stages, twenty parasangs, to Gymnias, a large and prosperous city", "in four stages of twenty parasangs, they reached a large and prosperous well-populated city")]),
    "theches": dict(
        figures=[("On the fifth day they reached the mountain, the name of which was Theches", {})],
        clues=[("the governor's guide promises the sea within five days, leading them through a hostile district he urges them to burn", "This guide told them that within five days he would lead them to a place from which they would see the sea"),
               ("on the fifth day, the mountain Theches: the sea sighted, the cairn raised; the guide points out a village and the road towards the Macrones", "On the fifth day they reached the mountain, the name of which was Theches")],
        notes=["Gymnias to Theches is the most disputed stretch of the march: where Theches is nobody knows, and candidates run along the Pontic range (docs/DECISIONS.md). The path drawn is one least-cost path between two indicative points, no more."]),
    "macrones": dict(
        figures=[("From this point the Hellenes marched through the country of the Macrones three stages--ten parasangs, and on the first day they reached the river", {})],
        clues=[("three stages, ten parasangs, through the Macrones; on the first day the frontier river, rugged country on the right and another river on the left to be crossed; the Macrones make a road through the trees", "through the country of the Macrones three stages--ten parasangs")],
        attested=0,
        notes=["The stage is the Macrones' representative centroid."]),
    "colchis": dict(
        figures=[("and for three days conducted them on their march, until they had brought them safely to the confines of the Colchians", {"stathmoi": 3})],
        clues=[("the Macrones conduct them three days to the Colchian border; the Colchians drawn up on a great accessible mountain chain, carried in columns", "for three days conducted them on their march, until they had brought them safely to the confines of the Colchians")],
        notes=["The stage is the Colchians' representative centroid; the three days overlap the Macrones' three stages, which Xenophon counts from Theches."]),
    "trapezus": dict(
        figures=[("From this place they marched on two stages--seven parasangs--and reached the sea at Trapezus", {})],
        halt=("Here they halted about thirty days in the villages of the Colchians", 30),
        clues=[("two stages, seven parasangs, from the villages over the mountain to the sea at Trapezus", "two stages--seven parasangs--and reached the sea at Trapezus")]),
    "drilae": dict(
        clues=[("half the army led by Trapezuntine guides up into the mountains against the Drilae, the most warlike people of the Pontus; their stronghold burnt; the descent to Trapezus precipitous and narrow", "Xenophon took some guides from the Trapezuntines and led half the army out against the Drilae")],
        notes=["A raid and return: the army came back to Trapezus (5.2.32) and left from there. The stage is the Drilae's representative centroid."]),
    "cerasus": dict(
        mode="mixed",
        figures=[("Continuing their march that day and the next, on the third they reached Cerasus", {"stathmoi": 3})],
        halt=("Here they halted ten days, and there was a review and numbering of the troops", 10),
        clues=[("the sick, those over forty, the women and children and the baggage sent by ship from Trapezus; the rest marched by the road the coast cities had been made to build", "On board the vessels they embarked the sick, and those above forty years of age"),
               ("three days' march to Cerasus, a colony of Sinope on the sea in Colchian territory", "Continuing their march that day and the next, on the third they reached Cerasus")],
        constraints=[dict(kind="corridor", coast=True, max_km=15, clue=0)],
        attested=0,
        notes=["The sea part of this leg left from Trapezus, not from the Drilae stage the dataset puts before Cerasus."]),
    "mossynoeci": dict(
        mode="mixed",
        clues=[("from Cerasus the same part of the army by sea as before, the rest by land, to the frontier of the Mossynoeci", "From Cerasus they continued the march, the same portion of the troops being conveyed by sea as before"),
               ("the Mossynoeci's strongholds taken with the help of the western Mossynoeci, by land and by their boats", "There were three men in each, two of whom disembarked and fell into rank")],
        constraints=[dict(kind="corridor", coast=True, max_km=15, clue=0)],
        notes=["The stage is the Mossynoeci's representative centroid."]),
    "tibareni": dict(
        mode="mixed",
        figures=[("Through this country, friendly or hostile as the chance might be, the Hellenes marched, eight stages in all, and reached the Chalybes", {})],
        covers=[66, 68],
        clues=[("eight stages through the Mossynoeci to the (Pontic) Chalybes, few and subject to the Mossynoeci, then to the Tibareni, whose country is flatter and whose forts lie on the shore", "eight stages in all, and reached the Chalybes")],
        constraints=[dict(kind="corridor", coast=True, max_km=15, clue=0)],
        notes=["The eight stages run from Cerasus through the Mossynoeci to the Tibareni; the ships still carried the sick (5.4.1). The stage is the Tibareni's representative centroid."]),
    "cotyora": dict(
        mode="mixed",
        figures=[("and marching through what was now recognised as a friendly country, in two days reached Cotyora", {})],
        halt=("Here they halted forty-five days, during which they first of all sacrificed to the gods", 45),
        clues=[("two days through friendly country to Cotyora, a colony of Sinope in the land of the Tibareni", "in two days reached Cotyora")],
        constraints=[dict(kind="corridor", coast=True, max_km=15, clue=0)]),
    "sinope": dict(
        mode="sail",
        figures=[("went on board ship, and voyaged a day and a night with a fair breeze, keeping Paphlagonia on their left", {"stathmoi": 1})],
        clues=[("by ship a day and a night with a fair wind, keeping Paphlagonia on the left, to Sinope", "voyaged a day and a night with a fair breeze, keeping Paphlagonia on their left"),
               ("Hecatonymus' argument for going by sea: the pass, the plain and its cavalry, the Thermodon, Iris, Halys and Parthenius uncrossable without boats", "Whereas if you go by sea, you can coast along from here to Sinope")],
        constraints=[dict(kind="corridor", coast=True, max_km=30, clue=0)],
        attested=0),
    "harmene": dict(
        mode="sail",
        halt=("At Harmene the army halted five days", 5),
        clues=[("moored in the harbour of Harmene near Sinope; Cheirisophus rejoins with one warship", "they came to moorings in the harbour of Harmene, near Sinope")],
        notes=["Harmene is Sinope's harbour: the ships came to Harmene, and the two stages are 2 km apart."]),
    "heraclea_pontica": dict(
        mode="sail",
        figures=[("The next day they weighed anchor and set sail from Harmene with a fair breeze, two days' voyage along the coast", {})],
        clues=[("from Harmene with a fair wind, two days' voyage along the coast, past Jason's beach and the mouths of the Thermodon, Iris, Halys and Parthenius, to Heraclea", "two days' voyage along the coast")],
        constraints=[dict(kind="corridor", coast=True, max_km=30, clue=0)],
        attested=0),
    "acherusian_chersonese": dict(
        mode="sail",
        clues=[("the ships anchored off the Acherusian Chersonese, where Heracles went down for Cerberus", "So they came to anchorage off the Acherusian Chersonese")],
        notes=["The anchorage is Heraclea's own headland, 1 km from the city in the dataset."]),
    "bithynian_thrace": dict(
        mode="mixed",
        clues=[("the army splits at Heraclea: the Arcadians and Achaeans sail first; Cheirisophus marches by land; Xenophon takes ship to the border of Thrace and the Heracleotid and marches inland", "Cheirisophus setting off straight from Heraclea, commenced a land march through the country"),
               ("Asiatic Thrace runs from the mouth of the Euxine to Heraclea, on the right as you sail in; a long day's voyage for a trireme from Byzantium to Heraclea, with no friendly city between", "a region extending from the mouth of the Euxine all the way to Heraclea")],
        constraints=[dict(kind="corridor", coast=True, max_km=30, clue=0)],
        notes=["The stage is Bithynian Thrace's representative centroid, inland of Calpe. The three divisions took three routes; the march path drawn is the land route and the sail path the sea route."]),
    "calpe": dict(
        mode="mixed",
        clues=[("the Arcadians land at Calpe Haven by night and strike the villages thirty furlongs from the sea; Cheirisophus marches along the seaboard to Calpe; Xenophon's division comes over the country and finds the Arcadians' track on the road to Calpe", "As to Cheirisophus, that general prosecuted his march along the seaboard, and without check reached Calpe Haven")],
        constraints=[dict(kind="corridor", coast=True, max_km=25, clue=0)],
        attested=0),
    "chrysopolis": dict(
        figures=[("and on the sixth day reached Chrysopolis in Chalcedonia", {})],
        halt=("Here they halted seven days while they disposed of their booty by sale", 7),
        clues=[("homeward through Bithynia, at first by the main road, then a sharp turn and a day and night in the opposite direction for booty; on the sixth day Chrysopolis in Chalcedonia", "commenced their homeward march through the territory of the Bithynians"),
               ("the gully with its bridge crossed before the battle with Pharnabazus' cavalry near Calpe", "if they defiled along (1) the bridge which spanned the gully")],
        attested=0),
    "byzantium": dict(
        mode="sail",
        clues=[("the whole army ferried across the strait to Byzantium by Anaxibius", "After this the whole body of troops crossed to Byzantium")],
        attested=0),
    "thracian_villages_byzantium": dict(
        clues=[("marched out of Byzantium, the gates shut behind them; the generals push on to Thracian villages facing Byzantium", "they pushed on to some villages of the Thracians facing Byzantium, and there encamped"),
               ("the question whether to go through the Sacred Mountain or round through the middle of Thrace", "would they have to march through the Sacred mountain (1), or round about through the middle of Thrace")]),
    "perinthus": dict(
        clues=[("the Hellenes go on to Perinthus and camp under its walls; Aristarchus shuts the gates and forbids the crossing to Asia", "and the Hellenes proceeded to Perinthus")]),
    "selymbria": dict(
        clues=[("Xenophon's visit to Seuthes at Selybria; later the army quartered on the flat country above Selybria, three miles from the sea", "They got into quarters on the flat country above Selybria at about three miles")],
        notes=["In the text the army reaches Selybria after Salmydessus (7.5.15), at the end of Seuthes' campaign; the dataset's sequence puts it before the Thynians. The leg is drawn in the dataset's order and noted."]),
    "thynians": dict(
        clues=[("from Perinthus by night to Seuthes' camp, through the deserted watch-fires", "As they approached, they came upon some deserted watch-fires"),
               ("the night march with Seuthes' guides over the mountains in deep snow by an untrodden road to the villages beyond; the Thynians' lowland", "As soon as he had reached deep snow, he looked to see whether there were footprints"),
               ("the army encamped in the lowland of the Thynians, who fled to the hills", "he encamped with the Hellenes in the lowland country of the Thynians")],
        attested=1,
        notes=["The stage is the Thynians' representative centroid."]),
    "delta_of_thrace": dict(
        clues=[("crossing over towards the Thracians above Byzantium, they reached the Delta, in Teres' Odrysian country", "Crossing over in the direction of the Thracians above Byzantium, they reached the Delta, as it is called")],
        notes=["Dakyns' note at 7.1.33 says the Delta's locality is not known; the dataset's point is indicative."]),
    "melinophagi": dict(
        clues=[("with the Pontus on the right, through the millet-eating Thracians to Salmydessus", "Keeping the Pontus on their right, they passed through the millet-eating (3) Thracians")],
        constraints=[dict(kind="corridor", coast=True, max_km=25, clue=0)],
        attested=0,
        notes=["The figure-less march from the Delta to Salmydessus; the Melinophagi stage is a representative point between them."]),
    "salmydessus": dict(
        clues=[("Salmydessus, where ships bound for the Black Sea run aground on the shoal that runs far out to sea", "This is a point at which many trading vessels bound for the Black Sea run aground")],
        constraints=[dict(kind="corridor", coast=True, max_km=25, clue=0)],
        attested=0),
    "lampsacus": dict(
        mode="sail",
        clues=[("the Hellenes in villages on the road to the sea near Selybria; then they sailed across to Lampsacus", "From this place they sailed across to Lampsacus")],
        notes=["The text's departure point is the Propontis shore by Selybria (7.7.1, 7.8.1); the dataset's sequence sails from Salmydessus on the Black Sea, so the sea path drawn runs through the Bosporus. The dataset's order is kept and noted."]),
    "troad": dict(
        clues=[("from Lampsacus through the Troad", "From that place they marched through the Troad")],
        attested=0,
        notes=["The stage is the Troad's representative centroid."]),
    "mount_ida": dict(
        clues=[("crossing Mount Ida", "and, crossing Mount Ida, arrived at Antandrus")],
        attested=0),
    "antandrus": dict(
        clues=[("over Ida to Antandrus", "arrived at Antandrus, and then pushed along the seaboard of Mysia")],
        attested=0),
    "thebe_plain": dict(
        clues=[("along the seaboard of Mysia to the plain of Thebe", "pushed along the seaboard of Mysia to the plain of Thebe")],
        constraints=[dict(kind="corridor", coast=True, max_km=12, clue=0)],
        attested=0),
    "adramyttium": dict(
        clues=[("through Adramyttium", "Thence they made their way through Adramytium and Certonus")],
        attested=0),
    "certonus": dict(
        clues=[("Certonus by Atarneus", "through Adramytium and Certonus (4) by Atarneus")],
        notes=["Certonus is read as Carene or Cytonium in other texts (docs/SOURCES.md); Atarneus, which the text names as passed, is not a place in the dataset."]),
    "caicus_plain": dict(
        clues=[("into the plain of the Caicus", "coming into the plain of the Caicus, and so reached Pergamus")],
        attested=0),
    "pergamum": dict(
        clues=[("and so to Pergamum in Mysia", "and so reached Pergamus in Mysia")],
        attested=0),
    "asidates_tower": dict(
        clues=[("by night from Pergamum, with Hellas' cousin and Daphnagoras as guides, to Asidates' tower; the arrival about midnight", "About midnight they arrived"),
               ("the retreat in a hollow square, the Carcasus barely crossed, half the party wounded", "barely crossed the river Carcasus")],
        notes=["A night raid by a few hundred men, not the army."]),
    "halisarna": dict(
        clues=[("Procles from Halisarna and Teuthrania comes to Asidates' rescue", "Procles, from Halisarna and Teuthrania, a descendant of Damaratus")],
        notes=["In the text Halisarna sends a rescue party to the tower; the army does not go there. The dataset's sequence has it as a stage and the leg is drawn as such."]),
    "parthenium": dict(
        clues=[("Asidates moves to villages under Parthenium, where Xenophon's party takes him", "took up quarters in some villages lying under the town of Parthenium")],
        attested=0),
    "apollonia_mysia": dict(
        clues=[("troops from Parthenium, Apollonia and the neighbouring places came to the tower", "and more from Parthenium, and more again from Apollonia")],
        notes=["In the text Apollonia sends troops to the tower; the army does not go there, and after the raid it returned to Pergamum (7.8.23). The dataset's sequence ends here and the leg is drawn as such."]),
}


def build(ctx, text):
    stages = common.route_of(ctx.places["places"])
    by_seq = {p["route_sequence"]: p for p in stages}
    legs = []
    for a, b in zip(stages, stages[1:]):
        spec = LEGS.get(b["id"])
        if spec is None:
            raise SystemExit(f"LEGS has no entry for the leg to {b['id']}")
        leg = {"n": a["route_sequence"], "from": a["id"], "to": b["id"], "mode": spec.get("mode", "march"),
               "stathmoi": None, "parasangs": None, "figures": [], "refs": [], "halt_days": 0, "clues": [],
               "constraints": [], "attested": None, "notes": list(spec.get("notes", []))}
        if a["id"] == b["id"] or (a["lat"], a["lon"]) == (b["lat"], b["lon"]):
            leg["zero_length"] = True
        refs = []
        total_st = total_pa = 0
        have_st = have_pa = False
        partial = False
        for find, over in spec.get("figures", []):
            cite, sentence = text.locate(find)
            st, pa, how = parse_figure(sentence)
            if "stathmoi" in over:
                st = over["stathmoi"]
            if "parasangs" in over:
                pa = over["parasangs"]
            fig = {"stathmoi": st, "parasangs": pa, "ref": cite, "read": find}
            if how != "parsed":
                fig["how"] = how
            leg["figures"].append(fig)
            refs.append(cite)
            if st is not None:
                total_st += st
                have_st = True
            if pa is not None:
                total_pa += pa
                have_pa = True
            elif st is not None:
                partial = True
        if have_st:
            leg["stathmoi"] = total_st
        if have_pa:
            # a count that covers only some of the leg's stages is not a total: the
            # figures keep it, the leg's own field stays empty and says why
            if partial:
                leg["parasangs_partial"] = total_pa
            else:
                leg["parasangs"] = total_pa
        if spec.get("covers"):
            c0, c1 = spec["covers"]
            if c1 != b["route_sequence"] or not 1 <= c0 < c1:
                raise SystemExit(f"{b['id']}: covers {spec['covers']} must end at this stage ({b['route_sequence']})")
            leg["covers"] = [c0, c1]
        if spec.get("halt"):
            find, days = spec["halt"]
            cite, sentence = text.locate(find)
            leg["halt_days"] = days
            leg["halt_ref"] = cite
            refs.append(cite)
        for paraphrase, find in spec.get("clues", []):
            cite, _ = text.locate(find)
            leg["clues"].append({"text": paraphrase, "ref": cite})
            refs.append(cite)
        for c in spec.get("constraints", []):
            c = dict(c)
            if c["kind"] not in CONSTRAINT_KINDS:
                raise SystemExit(f"{b['id']}: unknown constraint kind {c['kind']}")
            if not 0 <= c["clue"] < len(leg["clues"]):
                raise SystemExit(f"{b['id']}: constraint cites clue {c['clue']} which does not exist")
            c["ref"] = leg["clues"][c["clue"]]["ref"]
            leg["constraints"].append(c)
        if spec.get("attested") is not None:
            leg["attested"] = spec["attested"]
            if not 0 <= spec["attested"] < len(leg["clues"]):
                raise SystemExit(f"{b['id']}: attested cites clue {spec['attested']} which does not exist")
        seen = set()
        leg["refs"] = [r for r in refs if not (r in seen or seen.add(r))]
        legs.append(leg)
    extra = set(LEGS) - {l["to"] for l in legs}
    if extra:
        raise SystemExit(f"LEGS has entries for stages that are not a leg's end: {sorted(extra)}")
    return legs, by_seq


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--report", action="store_true", help="print the figures and clues, write nothing")
    args = ap.parse_args()
    ctx = common.load_context()
    text = Text(ctx)
    legs, by_seq = build(ctx, text)
    if text.errors:
        for e in text.errors:
            print(e, file=sys.stderr)
        return 1
    n_fig = sum(len(l["figures"]) for l in legs)
    n_par = sum(1 for l in legs if l["parasangs"] is not None)
    n_st = sum(1 for l in legs if l["stathmoi"] is not None)
    if args.report:
        for l in legs:
            cov = f" covers {l['covers']}" if l.get("covers") else ""
            print(f"{l['n']:2d} {l['from']} -> {l['to']} [{l['mode']}] stathmoi {l['stathmoi']} parasangs {l['parasangs']}{cov} halt {l['halt_days']} refs {l['refs']}")
            for f in l["figures"]:
                print(f"      figure: {f['stathmoi']} stages, {f['parasangs']} parasangs ({f['ref']}) <- {f['read'][:70]}")
            for c in l["clues"]:
                print(f"      clue ({c['ref']}): {c['text']}")
            for c in l["constraints"]:
                print(f"      constraint: {c}")
        print(f"{len(legs)} legs, {n_fig} figures, {n_st} with a stage count, {n_par} with parasangs, "
              f"{sum(1 for l in legs if l['mode'] == 'sail')} sail, {sum(1 for l in legs if l['mode'] == 'mixed')} mixed, "
              f"{sum(1 for l in legs if l.get('zero_length'))} zero-length")
        return 0
    doc = {
        "meta": {
            "title": "The legs of the march: what Xenophon says between each pair of stages",
            "seeded_by": "scripts/seed_legs.py",
            "seeded": datetime.date.today().isoformat(),
            "source": "data/anabasis_dakyns.json (H. G. Dakyns' translation, Project Gutenberg #1170); every ref is the section mark in force where the phrase stands, computed from the text",
            "rule": "one leg per consecutive pair of route_sequence stages; a figure spanning several legs is recorded on the leg ending where it ends, with covers [first, last]; stathmoi and parasangs are totals of the figures; where the parasang count covers only some of the leg's stages it is kept as parasangs_partial and parasangs stays empty; halt_days are the days spent at the leg's end; a clue is a short paraphrase of the text, never a quotation at length and never a commentator's view, which goes into notes with its citation; attested names the clue whose road, pass, valley or crossing the path follows",
            "modes": MODES,
            "constraints": CONSTRAINT_KINDS,
            "parasang": "a diagnostic, not a target: Herodotus' parasang is 30 stadia, about 5.3 km; Paradeisopoulos (GRBS 54, 2014) reads Xenophon's as also an hour's march of about 3 km on rough ground",
            "counts": {"legs": len(legs), "figures": n_fig, "with_stathmoi": n_st, "with_parasangs": n_par,
                       "stathmoi_total": sum(l["stathmoi"] or 0 for l in legs), "parasangs_total": sum(l["parasangs"] or 0 for l in legs),
                       "modes": {m: sum(1 for l in legs if l["mode"] == m) for m in MODES},
                       "zero_length": sum(1 for l in legs if l.get("zero_length")),
                       "clues": sum(len(l["clues"]) for l in legs), "constraints": sum(len(l["constraints"]) for l in legs),
                       "attested": sum(1 for l in legs if l["attested"] is not None)},
        },
        "legs": legs,
    }
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    c = doc["meta"]["counts"]
    print(f"wrote {OUT.relative_to(common.ROOT)}: {c['legs']} legs, {c['figures']} figures, {c['with_parasangs']} legs with parasangs "
          f"({c['parasangs_total']} in all), {c['with_stathmoi']} with a stage count, {c['clues']} clues, {c['constraints']} constraints, "
          f"modes {c['modes']}, {c['zero_length']} zero-length")
    return 0


if __name__ == "__main__":
    sys.exit(main())
