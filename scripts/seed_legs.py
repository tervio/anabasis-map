#!/usr/bin/env python3
"""Seed data/legs.json (Waves 8-9): the legs of the march between consecutive point
stages, with what Xenophon says about each, read from the text and cited, and the
regions each leg passes through with the extent the path must enter.

    python3 scripts/seed_legs.py            # write data/legs.json
    python3 scripts/seed_legs.py --report   # print the figures and the clues, write nothing

Standard library only; reads data/places.json, data/anabasis_dakyns.json and
data/areas.json.

A stage is a point or a region (common.stage_kind): a people, region or district is a
region, its coordinates are its label's position and never an endpoint of the search.
One leg runs between consecutive point stages (73 today), and the region stages
between them are its `through`, in march order, each with an `extent` the path must
enter: the data/areas.json polygon where one exists and the text does not contradict
it, else an argued disc, corridor or polygon with its sources (the REGIONS table), else
`unknown`, which constrains nothing. A region the text gives as a sortie from a point
and back is `excursion: true` and constrains nothing either.

The seeder does two things by machine and the rest from the curated tables LEGS and
REGIONS below, so that a re-run reproduces every hand decision:

  - Every sentence that carries a stage or parasang figure is found through the
    `find` phrase the table gives for it (a verbatim fragment of Dakyns), the numbers
    are parsed from the sentence as Dakyns spells them ("three stages--twenty
    parasangs--", "two-and-twenty", "a single stage, of eight parasangs", "seven
    stages at the rate of five parasangs a day"), and the citation is the section mark
    in force where the sentence stands, computed from the text, never typed in.
  - Every clue, halt, sail citation, detachment's voyage, extent and note with a
    `find` phrase is cited the same way.

A clue is a short paraphrase of something the text says about the leg, with its
citation. Constraints are derived from clues and name the clue they rest on: `bank`
(a named river and the side the army kept it on), `corridor` (a river or the coast the
march followed, and how far from it), `via` (a place the path must pass), `avoid` (a
polygon or an area id); `until` or `after` names a region of `through` and limits the
constraint to the part of the leg before or after that region is entered. Nothing from
the commentaries goes into clues; a commentator's view goes into `notes` with its
citation. Every figure carries a `span`, the two stage numbers it is measured between
(a region's marker counts as a stage): by default the stage before the one named and
that stage, wider where Xenophon counts across several of the dataset's stages.

The sea rule (Wave 9): `mode` is `march` or `sail`. A leg is `sail` only where the text
says the body whose line we draw went by ship (`sail.why: cited`, with the citation) or
where no land path joins its ends (`must have been`). The line is the main body's,
Xenophon's own where the army split. A leg whose body went first by ship and then on
foot is a march with a `voyage` to the landing, cited, the landing argued with its
source where the text does not name it (leg 55, Xenophon's division).

Divided marches (Wave 10, Phase 5): every other large body that went its own way
between two point stages is a branch, `branches[]` at the top of the file, seeded from
the BRANCHES table with its unit, leader, size, mode, clues, constraints and notes,
cited like a leg; the four cases the owner approved (docs/DECISIONS.md, D1 to D4).

Hand edits to data/legs.json survive only until the script is re-run: lasting
decisions go into LEGS and REGIONS. What Wave 9 dropped from Wave 8 is in DROPPED and
written to the file's meta.
"""

import argparse
import datetime
import json
import re
import sys

import common

OUT = common.DATA_DIR / "legs.json"

MODES = {"march": "the body whose line is drawn marched between the two stages; the path never touches water",
         "sail": "that body went by ship (sail.why cited, with the passage) or no land path joins the stages (sail.why 'must have been'); the path is over water"}
CONSTRAINT_KINDS = {
    "bank": "the river named (a river place id of data/geo.json's named rivers) stayed on the given side of the marchers",
    "corridor": "the march followed the river named, or the coast, within max_km of it",
    "via": "the path passes the place id or [lon, lat] given",
    "avoid": "the path keeps out of the polygon or the area id given, or out of a disc of radius_km around the place id given (around)",
    "inland": "the march kept away from the coast: no cell nearer the sea than min_km, except within ends_km of either end",
}
EXTENT_KINDS = {
    "polygon": "the region's polygon in data/areas.json, where one exists and the text does not contradict it",
    "argued": "an extent argued from the text and the reconstructions where no polygon exists or the text contradicts it: a disc of stated radius around the label, a corridor along a river or the coast between two points, or a polygon drawn from the text; confidence argued, with its sources",
    "unknown": "no extent can be argued; the region constrains nothing and the marker is placed midway between its neighbours",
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
# Keyed by the stage id a leg or a region ends at. Fields:
#   mode        march | sail (default march); a sail leg gives sail=(why, find phrase)
#   voyage      (find phrase, landing dict): the body went by ship to a landing first and
#               marched on from it; the landing argued with its source (lat, lon, source,
#               page, identification, coord_method, note)
#   figures     [(find phrase, {overrides})]: each a sentence with a stage or parasang
#               figure; parsed, cited; overrides fix what the parser cannot read and may
#               give a span as two stage ids or numbers
#   span        [first, last] stage numbers every figure of the entry spans, when wider
#               than the pair of stages it belongs to
#   halt        (find phrase, days): days spent at the stage, cited
#   clues       [(paraphrase, find phrase)] cited from the text
#   constraints [dict with kind, ... and `clue` (index into this entry's clues); until or
#               after names a region of the leg]
#   attested    index of the clue naming the road, valley, pass or crossing the path
#               follows, or None
#   notes       [text]: everything that is not Xenophon, with its citation
# An entry keyed by a region stage is merged into the leg that passes through it.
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
        clues=[("crossed the Maeander, one stage of eight parasangs through Phrygia to Colossae", "eight parasangs, to Colossae, an inhabited city")]),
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
        notes=[]),
    "cappadocia": dict(
        clues=[("Cyrus sent Menon's division by the shorter road into Cilicia with Epyaxa; the rest marched on through Cappadocia", "With the rest of the troops he continued his march through Cappadocia")],
        notes=[]),
    "dana": dict(
        figures=[("With the rest of the troops he continued his march through Cappadocia four stages--twenty-five parasangs--to Dana", {})],
        span=[11, 13],
        halt=("Here they halted three days, within which interval Cyrus put to death", 3),
        clues=[("through Cappadocia, four stages, twenty-five parasangs, to Dana", "through Cappadocia four stages--twenty-five parasangs--to Dana")]),
    "cilician_gates": dict(
        halt=("Accordingly they halted a day in the plain", 1),
        clues=[("the entrance into Cilicia by an exceedingly steep cart-road, impracticable against resistance", "Now the entrance was by an exceedingly steep cart-road"),
               ("Syennesis reported on the summit of the pass; a day's halt in the plain; the pass found abandoned", "but next day came a messenger informing them that Syennesis had left the pass")],
        attested=0,
        notes=["The halt is the day in the plain below the pass, before the ascent."]),
    "cilicia": dict(
        clues=[("descended from the pass into the Cilician plain, well watered and shut in by mountains from sea to sea", "From that point he descended gradually into a large and beautiful plain country")],
        notes=[]),
    "tarsus": dict(
        figures=[("Descending through this plain country, he advanced four stages--twenty-five parasangs--to Tarsus", {})],
        span=[14, 16],
        halt=("At Tarsus Cyrus and his army halted for twenty days", 20),
        clues=[("down through the plain, four stages, twenty-five parasangs, to Tarsus; the Cydnus through the city", "four stages--twenty-five parasangs--to Tarsus")],
        notes=["Menon's division came to Tarsus by another road: branch D1, menon-into-cilicia."]),
    "psarus_river": dict(
        figures=[("From this point he marched two stages--ten parasangs--to the river Psarus", {})],
        clues=[("two stages, ten parasangs, to the Psarus, three plethra broad (Dakyns: two hundred feet)", "two stages--ten parasangs--to the river Psarus")]),
    "pyramus_river": dict(
        figures=[("and from the Psarus he marched a single stage--five parasangs--to the river Pyramus", {})],
        clues=[("one stage, five parasangs, from the Psarus to the Pyramus, about two hundred yards broad", "and from the Psarus he marched a single stage--five parasangs--to the river Pyramus")],
        notes=["The Gutenberg file drops the words from 'the river Pyramus' to 'fifteen parasangs' (the eye skipped from one 'five parasangs--to' to the next); the printed edition (Macmillan 1890, vol. I, p. 91) has them, and they are restored by the ERRATA of scripts/fetch_text.py (the owner's rule that Gutenberg quirks do not show). The Greek, Rennell (p. 48) and Ainsworth (pp. 52-53) agree: one stage of five parasangs from the Psarus (Sarus) to the Pyramus, two of fifteen on to Issus. The figure stands where the owner's answer to b4 of docs/CORRECTIONS.md (option A) put it."]),
    "issus": dict(
        figures=[("and from the Pyramus two stages--fifteen parasangs--to Issi", {})],
        halt=("Here they halted three days, and here Cyrus was joined by his fleet", 3),
        clues=[("two stages, fifteen parasangs, from the Pyramus to Issus, the last city of Cilicia, on the sea, large and prosperous; the fleet joins", "and from the Pyramus two stages--fifteen parasangs--to Issi")],
        notes=["The figure is Dakyns' own: the printed edition (1890, vol. I, p. 91) has it, and the Gutenberg file had dropped it with the Pyramus (see there; b4 of docs/CORRECTIONS.md)."]),
    "syrian_gates": dict(
        figures=[("From Issi, he marched a single stage--five parasangs--to the gates of Cilicia and Syria", {})],
        clues=[("one stage, five parasangs, to the Gates of Cilicia and Syria: two walls, the inner held by Syennesis, the outer by the king's garrison", "a single stage--five parasangs--to the gates of Cilicia and Syria"),
               ("the pass too narrow to force, the walls running down to the sea and precipitous rocks above; the fleet brought up to land hoplites inside and outside the Gates", "To force a passage here would be impossible, so narrow was the pass itself")],
        constraints=[dict(kind="corridor", coast=True, max_km=12, clue=1)],
        attested=1),
    "carsus_river": dict(
        clues=[("the Carsus, a hundred feet broad, flows through the gap between the two fortresses", "Through the gap between the two fortresses flows a river named the Carsus")],
        notes=["The Carsus is the stream at the Gates themselves, so since the owner's answer to b5c of docs/CORRECTIONS.md the two stages share the Gates' point and this leg is zero-length."]),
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
        clues=[("three stages, fifteen parasangs, to the Euphrates, nearly half a mile broad, at Thapsacus", "river Euphrates, which is nearly half a mile broad")]),
    "euphrates": dict(
        clues=[("the Euphrates forded at Thapsacus, no man wet above the chest; the boats had been burnt by Abrocomas", "As they forded, never a man was wetted above the chest")],
        attested=0,
        notes=["Thapsacus and the crossing are the same point in the dataset: a zero-length leg that records the ford."]),
    "syria": dict(
        clues=[("from the crossing, through Syria along the Euphrates", "From this place he continued his march through Syria nine stages")],
        notes=[]),
    "araxes_river_syria": dict(
        figures=[("From this place he continued his march through Syria nine stages--fifty parasangs--and they reached the river Araxes", {})],
        span=[26, 28],
        halt=("in which they halted three days, and provisioned the army", 3),
        clues=[("nine stages, fifty parasangs, through Syria to the Araxes; villages full of corn and wine", "nine stages--fifty parasangs--and they reached the river Araxes")],
        constraints=[dict(kind="corridor", river="euphrates", max_km=25, clue=0)],
        notes=["Xenophon does not say the Euphrates was kept in sight on this stretch; the corridor follows from the next leg, where he does, and from the Araxes (Khabur) being a tributary reached at its mouth."]),
    "arabia": dict(
        clues=[("through Arabia with the Euphrates on the right, over a level plain like the sea, full of wormwood", "Thence he marched on through Arabia, keeping the Euphrates on the right")],
        constraints=[dict(kind="bank", river="euphrates", side="right", clue=0), dict(kind="corridor", river="euphrates", max_km=20, clue=0)],
        attested=0,
        notes=[]),
    "mascas_river": dict(
        figures=[("Thence he marched on through Arabia, keeping the Euphrates on the right, five desert stages--thirty-five parasangs", {})],
        span=[28, 30],
        clues=[("five desert stages, thirty-five parasangs, with the Euphrates on the right, to the Mascas, a hundred feet broad", "five desert stages--thirty-five parasangs"),
               ("the Mascas flows round Corsote in a circle", "almost literally environed by the stream, which flows round it in a circle")],
        constraints=[dict(kind="bank", river="euphrates", side="right", clue=0), dict(kind="corridor", river="euphrates", max_km=20, clue=0)],
        attested=0),
    "corsote": dict(
        halt=("Here they halted three days and provisioned themselves", 3),
        clues=[("Corsote, a big deserted city ringed by the Mascas", "Here stood a big deserted city called Corsote")],
        notes=["The Mascas and Corsote are the same point in the dataset: a zero-length leg."]),
    "pylae": dict(
        figures=[("Hence they continued their march thirteen desert stages--ninety parasangs--with the Euphrates still on their right, until they reached the Gates", {})],
        clues=[("thirteen desert stages, ninety parasangs, with the Euphrates still on the right, to the Gates", "thirteen desert stages--ninety parasangs--with the Euphrates still on their right"),
               ("neither grass nor tree; the baggage animals starve; some stages very long, pushing on to water or fodder", "Some of the stages were very long, whenever they had to push on to find water or fodder"),
               ("Charmande across the Euphrates, where the soldiers bought provisions, crossing on skin rafts", "was a large and flourishing city named Charmande")],
        constraints=[dict(kind="bank", river="euphrates", side="right", clue=0), dict(kind="corridor", river="euphrates", max_km=20, clue=0)],
        attested=0,
        notes=[B("Paradeisopoulos, GRBS 54 (2014) 220-254, makes the 125 parasangs from the Araxes to Pylae cover about 379 km, some 3 km a parasang, and reads the parasang here as an hour's march; the diagnostic in data/route.json tests the figure against the inferred path.")]),
    "babylonia": dict(
        figures=[("From this place Cyrus marched through Babylonia three stages--twelve parasangs", {})],
        span=[32, 34],
        clues=[("through Babylonia three stages, twelve parasangs; the midnight review on the third stage", "From this place Cyrus marched through Babylonia three stages--twelve parasangs")],
        constraints=[dict(kind="bank", river="euphrates", side="right", clue=0)],
        notes=[]),
    "kings_ditch": dict(
        figures=[("From this place Cyrus advanced one stage--three parasangs--with the whole body of his troops", {})],
        span=[32, 34],
clues=[("one stage, three parasangs, in order of battle; in the middle of the day's march the trench, thirty feet broad and eighteen deep, running twelve parasangs inland to the wall of Media", "a deep sunk trench was reached, thirty feet broad, and eighteen feet deep"),
               ("the trench left a narrow passage of twenty feet by the Euphrates, through which the army passed", "Between the Euphrates and the trench was a narrow passage")],
        constraints=[dict(kind="bank", river="euphrates", side="right", clue=1)],
        attested=1,
        notes=["The trench was met in the middle of the day's march, so only half of this stage of three parasangs lies before it and the rest on the next leg; the figure is recorded whole, the model counting whole stages, and the km per parasang over its span is the lower for it (docs/EPISODE_LOCATIONS.md, observation 5)."]),
    "cunaxa": dict(
        figures=[("On the third day he was conducting the march, seated in his carriage", {"stathmoi": 2})],
        halt=("for more than twenty days they waited, during which time there came visitors to Ariaeus", 20),
        clues=[("Cyrus marched carelessly after the trench; on the third day the king's army appeared about full market time, near the day's halting-place", "On the third day he was conducting the march, seated in his carriage"),
               ("the Hellenes on the right wing close to the Euphrates", "Clearchus, though he could see the compact body at the centre")],
        constraints=[dict(kind="bank", river="euphrates", side="right", clue=1)],
        notes=["The second half of the trench day's stage lies on this leg, uncounted, before the two more days of marching read from 'on the third day'. The battlefield is not named by Xenophon; Cunaxa is Plutarch's name (places.json meta). The halt of more than twenty days (2.4.1) was spent in villages reached after the truce (2.3.14), not on the field; it is recorded here because the next stage of the dataset is the wall of Media."]),
    "wall_of_media": dict(
        figures=[("Three stages they had accomplished ere they reached the wall of Media, as it is called, and passed within it", {})],
        clues=[("after the battle, back to the previous halting-place; then a day's march keeping the sun on the right, to villages of Babylonia", "keeping the sun on their right, and calculating that with the westering rays they would have reached villages"),
               ("marching with Tissaphernes' guides under truce, over trenches and conduits bridged with palm trunks", "encountered trenches and conduits so full of water"),
               ("three days in the villages, where Tissaphernes comes with the king's brother-in-law", "In these villages they remained three days"),
               ("three stages to the wall of Media, twenty feet broad, a hundred high, said to be twenty parasangs long, and through it", "Three stages they had accomplished ere they reached the wall of Media")],
        attested=3,
        notes=["Xenophon gives three stages for the march from the villages of the truce to the wall; the days of wandering between the battle and those villages (2.2.8 to 2.3.14) carry no count."]),
    "tigris": dict(
        figures=[("From this point they marched two stages--eight parasangs--and crossed two canals, the first by a regular bridge, the other spanned by a bridge of seven boats", {})],
        clues=[("two stages, eight parasangs, across two canals, one by a bridge and one by a bridge of seven boats, fed from the Tigris", "crossed two canals, the first by a regular bridge, the other spanned by a bridge of seven boats"),
               ("the Tigris crossed by the bridge of thirty-seven vessels at Sittace", "proceeded to cross the bridge, which consisted of thirty-seven vessels")],
        attested=1),
    "sittace": dict(
        clues=[("Sittace, large and populous, fifteen furlongs from the Tigris; the camp by the city near a large park; the warning about the bridge", "a large and thickly populated city named Sittace, at a distance of fifteen furlongs from the river")],
        notes=["In the text the army camped by Sittace before crossing the Tigris and crossed next morning; the dataset puts the crossing one stage before the city, so this leg is the short step from the bridge to the city."]),
    "physcus_river": dict(
        figures=[("From the river Tigris they advanced four stages--twenty parasangs--to the river Physcus", {})],
        span=[37, 39],
        clues=[("from the Tigris four stages, twenty parasangs, to the Physcus, a hundred feet broad and bridged; Opis beside it", "four stages--twenty parasangs--to the river Physcus")]),
    "opis": dict(
        clues=[("Opis, a large city by the Physcus, where the king's bastard brother's army met them", "Here lay a large and populous city named Opis")],
        notes=["The Physcus crossing and Opis are 10 km apart in the dataset; the text puts the city at the river. The clue's citation is the section mark in force where Dakyns names Opis (2.4.21; 2.4.25 in the Greek)."]),
    "media": dict(
        clues=[("through Media, six desert stages, thirty parasangs, to the villages of Parysatis", "From this place they marched through Media six desert stages--thirty parasangs--to the villages of Parysatis")],
        notes=[]),
    "villages_of_parysatis": dict(
        figures=[("From this place they marched through Media six desert stages--thirty parasangs--to the villages of Parysatis", {})],
        span=[40, 42],
        clues=[("six desert stages, thirty parasangs, through Media to the villages of Parysatis, given up to plunder", "six desert stages--thirty parasangs--to the villages of Parysatis")]),
    "caenae": dict(
        clues=[("four desert stages, twenty parasangs, keeping the Tigris on the left", "four desert stages--twenty parasangs--keeping the Tigris on the left"),
               ("on the first of these stages Caenae lay across the river, sending loaves, cheese and wine over on skin rafts", "it was a well-to-do place named Caenae")],
        constraints=[dict(kind="bank", river="tigris", side="left", clue=0), dict(kind="corridor", river="tigris", max_km=15, clue=0)],
        attested=0,
        notes=["Caenae lay opposite the first of the four stages, so the four stages and twenty parasangs are one figure on the leg to the Zapatas, spanning [42, 44], and this leg has no count of its own (the owner's answer to P10 of docs/MENTION_AUDIT.md). Caenae stands at al-Sinn (Pleiades 894088) and the villages at Ainsworth's distance below it since the owner's answer to b1' (2026-11-05); Pleiades' point for al-Sinn falls on the army's side of the drawn river, inside a meander, though the text puts the city across it."]),
    "zapatas_river": dict(
        figures=[("From this place they advanced four desert stages--twenty parasangs--keeping the Tigris on the left", {"stathmoi": 4, "parasangs": 20})],
        span=[42, 44],
        halt=("which is four hundred feet broad, and here they halted three days", 3),
        clues=[("the last of the four desert stages with the Tigris on the left, to the Zapatas, four hundred feet broad", "After this they reached the river Zapatas")],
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
               ("the march continued through the plain; four stages, then hills on the fifth, the spur of the mountain range", "In this way they advanced four stages, but ere the fifth was completed"),
               ("three days in the hill villages for the wounded, with plentiful provisions", "Here they halted three days for the sake of the wounded chiefly"),
               ("the descent to the plain; the mountain spur above it held by the enemy and taken from the peak", "It was a narrow mountain spur (9) overhanging the descent into the plain"),
               ("the plain of the Tigris with villages; the river too deep to sound; the roads: east to Susa and Ecbatana, west across the river to Lydia, north through the mountains to the Carduchians", "the road east led to Susa and Ecbatana, where the king is said to spend summer and spring"),
               ("the valley crossed in the last watch of the night, the mountains reached at daybreak, the pass taken unseen", "enough of the night remained to allow them to cross the valley under cover of darkness")],
        constraints=[dict(kind="corridor", river="tigris", max_km=30, clue=4, until="carduchia")],
        notes=["Xenophon counts five stages from Mespila (3.4.10, 3.4.21); the fifth stage after the halt, cut short at the hills, the four marches after the halt in the palace villages and the day back to the unburnt villages are not counted, so the km per stage the diagnostic gives over the five overstates a day's march (docs/EPISODE_LOCATIONS.md, observation 3)."]),
    "centrites_river": dict(
        figures=[("seeing that the last seven days spent in traversing the country of the Carduchians had been one long continuous battle", {})],
        halt=("Thus for this day and night they halted, sunk in perplexity", 1),
        clues=[("seven days through the Carduchian country, one continuous battle, costing more than all the king and Tissaphernes had done", "seeing that the last seven days spent in traversing the country of the Carduchians"),
               ("the villages above the plain of the Centrites, the river six or seven furlongs from the mountains", "for the river was but six or seven furlongs distant from the mountains of the Carduchians"),
               ("the march to the ford, four furlongs along the bank with the river on the left, the enemy's horse keeping pace on the far side", "It was about four furlongs' march to the crossing"),
               ("the first attempt to cross failed, the water more than breast-deep over great slippery stones", "the water proved to be more than breast-deep")],
        attested=2,
        notes=["The seven days are the whole crossing of the Carduchian country, from the Tigris (4.1.1) to the Centrites (4.3.1); measured in the diagnostics from the Carduchi marker to the river."]),
    "armenia": dict(
        span=["centrites_river", "teleboas_river"],
        figures=[("The passage effected, they fell into line about mid-day, and marched through Armenian territory, one long plain with smooth rolling hillocks, not less than five parasangs in distance", {"stathmoi": 1})],
        clues=[("from the ford, a half-day's march of not less than five parasangs over a plain of rolling hillocks to a large village with the satrap's palace; no villages near the river because of the wars with the Carduchi", "marched through Armenian territory, one long plain with smooth rolling hillocks")],
        notes=[]),
    "teleboas_river": dict(
        span=["centrites_river", "teleboas_river"],
        figures=[("From this village they marched two stages--ten parasangs--until they had surmounted the sources of the river Tigris", {}),
                 ("and from this point they marched three stages--fifteen parasangs--to the river Teleboas", {})],
        clues=[("two stages, ten parasangs, past the sources of the Tigris; three stages, fifteen parasangs, to the Teleboas, a fine stream with many villages; Western Armenia, Tiribazus' district", "three stages--fifteen parasangs--to the river Teleboas")],
        notes=["The three figures from the ford to the Teleboas (the half-day of five parasangs, then two stages of ten and three of fifteen) are measured together over the whole leg, since the village with the palace that divides them is not a stage of the dataset. Which Tigris source and which stream the Teleboas is are disputed (docs/DECISIONS.md)."]),
    "euphrates_sources": dict(
        figures=[("From this place they marched three stages--fifteen parasangs--through plain country, Tiribazus the while keeping close behind", {}),
                 ("From this point they marched three desert stages--fifteen parasangs--to the river Euphrates, and crossed it in water up to the waist", {})],
        clues=[("three stages, fifteen parasangs, through plain country with Tiribazus following, to a palace with villages; heavy snow", "three stages--fifteen parasangs--through plain country, Tiribazus the while keeping close behind"),
               ("Tiribazus' camp beyond the hills rushed and taken by the light infantry", "with a loud shout rushed upon the enemy's entrenchment"),
               ("the high pass crossed in deep snow with several guides, the same day Tiribazus had meant to attack", "crossing the high pass the same day on which Tiribazus was to have attacked them"),
               ("three desert stages, fifteen parasangs, to the Euphrates, crossed waist-deep, its sources said to be near", "three desert stages--fifteen parasangs--to the river Euphrates")],
        attested=2),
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
        notes=[]),
    "taochi": dict(
        figures=[("After this they marched into the country of the Taochians five stages--thirty parasangs--and provisions failed", {})],
        clues=[("five stages, thirty parasangs, into the Taochi; provisions fail; the stronghold on the crag ringed by a river stormed", "into the country of the Taochians five stages--thirty parasangs")],
        notes=[]),
    "chalybes": dict(
        figures=[("From this place they marched through the Chalybes (1) seven stages, fifty parasangs", {})],
        clues=[("seven stages, fifty parasangs, through the Chalybes, the bravest people met, fighting at close quarters and following the column", "through the Chalybes (1) seven stages, fifty parasangs")],
        notes=[]),
    "harpasus_river": dict(
        clues=[("the Harpasus, four hundred feet broad", "After this the Hellenes reached the river Harpasus")],
        notes=["No stage count between the Chalybes and the Harpasus. The Harpasus is read as the Çoruh by convention (docs/DECISIONS.md).",
               "Diodorus 14.29-31 (Perseus, data/raw/perseus_diodorus_11-17_grc4.xml.gz), not Xenophon, so a note and never a figure (docs/GREEK_CHECK.md, G11): Diodorus 14.29.1 adds a halt of fifteen days in the captured settlements, which Xenophon does not have."]),
    "scythini": dict(
        figures=[("Hence they marched through the Scythenians four stages--twenty parasangs--through a long level country to more villages", {})],
        halt=("through a long level country to more villages, among which they halted three days", 3),
        clues=[("four stages, twenty parasangs, through the Scythini over a long level country to villages; three days' halt", "through the Scythenians four stages--twenty parasangs")],
        notes=[]),
    "gymnias": dict(
        figures=[("Passing on from thence in four stages of twenty parasangs, they reached a large and prosperous well-populated city, which went by the name of Gymnias", {})],
        clues=[("four stages, twenty parasangs, to Gymnias, a large and prosperous city", "in four stages of twenty parasangs, they reached a large and prosperous well-populated city")]),
    "theches": dict(
        figures=[("On the fifth day they reached the mountain, the name of which was Theches", {})],
        clues=[("the governor's guide promises the sea within five days, leading them through a hostile district he urges them to burn", "This guide told them that within five days he would lead them to a place from which they would see the sea"),
               ("on the fifth day, the mountain Theches: the sea sighted, the cairn raised; the guide points out a village and the road towards the Macrones", "On the fifth day they reached the mountain, the name of which was Theches")],
        notes=["Gymnias to Theches is the most disputed stretch of the march: where Theches is nobody knows, and candidates run along the Pontic range (docs/DECISIONS.md). The path drawn is one least-cost path between two indicative points, no more.",
               "Diodorus 14.29-31 (Perseus, data/raw/perseus_diodorus_11-17_grc4.xml.gz), not Xenophon, so a note and never a figure (docs/GREEK_CHECK.md, G11): Diodorus 14.29.3 has fifteen days from Gymnias to the mountain (Chenion), against Xenophon's five."]),
    "macrones": dict(
        figures=[("From this point the Hellenes marched through the country of the Macrones three stages--ten parasangs, and on the first day they reached the river", {"span": ["theches", "colchis"]})],
        clues=[("three stages, ten parasangs, through the Macrones; on the first day the frontier river, rugged country on the right and another river on the left to be crossed; the Macrones make a road through the trees", "through the country of the Macrones three stages--ten parasangs")],
        attested=0,
        notes=["The three stages are the same as the Macrones' three days of escort to the Colchian border (4.8.8), as Ainsworth (p. 190), Rennell (p. 249: seventeen parasangs for five marches from the Macrones to Trapezus) and Paradeisopoulos (2014, Table 3, p. 245: ten parasangs, three days, 4.8.1-8) all read them; so the figure spans Theches to the Colchian border and the escort is not counted again (docs/EPISODE_LOCATIONS.md, observation 2)."]),
    "colchis": dict(
        clues=[("the Macrones conduct them three days to the Colchian border; the Colchians drawn up on a great accessible mountain chain, carried in columns", "for three days conducted them on their march, until they had brought them safely to the confines of the Colchians")],
        notes=[]),
    "trapezus": dict(
        figures=[("From this place they marched on two stages--seven parasangs--and reached the sea at Trapezus", {})],
        halt=("Here they halted about thirty days in the villages of the Colchians", 30),
        clues=[("two stages, seven parasangs, from the villages over the mountain to the sea at Trapezus", "two stages--seven parasangs--and reached the sea at Trapezus")]),
    "drilae": dict(
        clues=[("half the army led by Trapezuntine guides up into the mountains against the Drilae, the most warlike people of the Pontus; their stronghold burnt; the descent to Trapezus precipitous and narrow", "Xenophon took some guides from the Trapezuntines and led half the army out against the Drilae")],
        notes=["A raid and return: the army came back to Trapezus (5.2.27) and left from there; the Drilae are an excursion and constrain nothing."]),
    "cerasus": dict(
        figures=[("Continuing their march that day and the next, on the third they reached Cerasus", {"stathmoi": 3, "span": ["trapezus", "cerasus"]})],
        halt=("Here they halted ten days, and there was a review and numbering of the troops", 10),
        clues=[("the sick, those over forty, the women and children and the baggage sent by ship from Trapezus; the rest marched by the road the coast cities had been made to build", "On board the vessels they embarked the sick, and those above forty years of age"),
               ("three days' march to Cerasus, a colony of Sinope on the sea in Colchian territory", "Continuing their march that day and the next, on the third they reached Cerasus")],
        constraints=[dict(kind="corridor", coast=True, max_km=15, clue=0)],
        attested=0,
        notes=["The three days are counted from Trapezus, where the ships also left; the Drilae were a sortie from the city and back."]),
    "mossynoeci": dict(
        clues=[("from Cerasus the same part of the army by sea as before, the rest by land, to the frontier of the Mossynoeci", "From Cerasus they continued the march, the same portion of the troops being conveyed by sea as before"),
               ("the Mossynoeci's strongholds taken with the help of the western Mossynoeci, by land and by their boats", "There were three men in each, two of whom disembarked and fell into rank")],
        constraints=[dict(kind="corridor", coast=True, max_km=15, clue=0)],
        notes=[]),
    "tibareni": dict(
        figures=[("Through this country, friendly or hostile as the chance might be, the Hellenes marched, eight stages in all, and reached the Chalybes", {})],
        span=[67, 68],
        clues=[("eight stages through the Mossynoeci to the (Pontic) Chalybes, few and subject to the Mossynoeci, then to the Tibareni, whose country is flatter and whose forts lie on the shore", "eight stages in all, and reached the Chalybes")],
        constraints=[dict(kind="corridor", coast=True, max_km=15, clue=0)],
        notes=["The eight stages are those through the Mossynoecian country (5.5.1), entered after a march from Cerasus to its frontier that the text does not count (5.4.1), so the figure spans the Mossynoeci's marker to the Tibareni's (the owner's answer to P11 of docs/MENTION_AUDIT.md); the ships still carried the sick (5.4.1)."]),
    "cotyora": dict(
        figures=[("and marching through what was now recognised as a friendly country, in two days reached Cotyora", {})],
        halt=("Here they halted forty-five days, during which they first of all sacrificed to the gods", 45),
        clues=[("two days through friendly country to Cotyora, a colony of Sinope in the land of the Tibareni", "in two days reached Cotyora")],
        constraints=[dict(kind="corridor", coast=True, max_km=15, clue=0)],
        notes=["Diodorus 14.29-31 (Perseus, data/raw/perseus_diodorus_11-17_grc4.xml.gz), not Xenophon, so a note and never a figure (docs/GREEK_CHECK.md, G11): Diodorus 14.30.7 has three days through Tibarene (Xenophon two) and fifty at Cotyora (forty-five)."]),
    "sinope": dict(
        mode="sail", sail=("cited", "voyaged a day and a night with a fair breeze, keeping Paphlagonia on their left"),
        figures=[("went on board ship, and voyaged a day and a night with a fair breeze, keeping Paphlagonia on their left", {"stathmoi": 1})],
        clues=[("by ship a day and a night with a fair wind, keeping Paphlagonia on the left, to Sinope", "voyaged a day and a night with a fair breeze, keeping Paphlagonia on their left"),
               ("Hecatonymus' argument for going by sea: the pass, the plain and its cavalry, the Thermodon, Iris, Halys and Parthenius uncrossable without boats", "Whereas if you go by sea, you can coast along from here to Sinope")],
        constraints=[dict(kind="corridor", coast=True, max_km=30, clue=0)],
        attested=0),
    "harmene": dict(
        mode="sail", sail=("cited", "they came to moorings in the harbour of Harmene, near Sinope"),
        halt=("At Harmene the army halted five days", 5),
        clues=[("moored in the harbour of Harmene near Sinope; Cheirisophus rejoins with one warship", "they came to moorings in the harbour of Harmene, near Sinope")],
        notes=["Harmene is Sinope's harbour: the ships came to Harmene, and the two stages are 2 km apart."]),
    "heraclea_pontica": dict(
        mode="sail", sail=("cited", "two days' voyage along the coast"),
        figures=[("The next day they weighed anchor and set sail from Harmene with a fair breeze, two days' voyage along the coast", {})],
        clues=[("from Harmene with a fair wind, two days' voyage along the coast, past Jason's beach and the mouths of the Thermodon, Iris, Halys and Parthenius, to Heraclea", "two days' voyage along the coast")],
        constraints=[dict(kind="corridor", coast=True, max_km=30, clue=0)],
        attested=0),
    "acherusian_chersonese": dict(
        mode="sail", sail=("cited", "So they came to anchorage off the Acherusian Chersonese"),
        clues=[("the ships anchored off the Acherusian Chersonese, where Heracles went down for Cerberus", "So they came to anchorage off the Acherusian Chersonese")],
        notes=["The anchorage is Heraclea's own headland, 1 km from the city in the dataset."]),
    "bithynian_thrace": dict(
        clues=[("the army splits at Heraclea: the Arcadians and Achaeans sail first; Cheirisophus marches by land; Xenophon takes ship to the border of Thrace and the Heracleotid and marches inland", "Cheirisophus setting off straight from Heraclea, commenced a land march through the country"),
               ("Asiatic Thrace runs from the mouth of the Euxine to Heraclea, on the right as you sail in; a long day's voyage for a trireme from Byzantium to Heraclea, with no friendly city between", "a region extending from the mouth of the Euxine all the way to Heraclea")],
        notes=["The line is Xenophon's own division's (the owner's rule, 2026-10-16): by ship to the confines of Thrace and the Heracleotid, then through the heart of the country. The Arcadians' voyage and Cheirisophus' march along the seaboard are branches D4."]),
    "calpe": dict(
        voyage=("Xenophon, lastly, took vessels, and disembarking on the confines of Thrace and the Heracleotid",
                dict(lat=41.11787, lon=31.29989, what="the landing on the confines of Thrace and the Heracleotid",
                     identification="the river of Alaplı, the ancient Elaeus", source="ainsworth1844", page="217",
                     coord_method={"method": "gazetteer", "detail": "Pleiades 844914 Elaios (river), the representative point; the ancient name Ainsworth gives, looked up"},
                     note="The text does not name the landing. Ainsworth 1844 p. 217 reads the confines as very probably the river of Alaplı, the ancient Elaeus, and takes Xenophon over the hills to the plain of Prusa ad Hypium (Düzce) and down to Calpe; Rennell 1816 p. 264 supposes the Sangarius (Sakarya) mouth. Ainsworth's is drawn: Xenophon puts the start of Asiatic Thrace close to Heraclea (6.4.1), Ainsworth knew the ground, and his long inland road fits Xenophon's arriving after Cheirisophus. Pleiades puts the river at Alaplı itself as the Kales (844962), 12 km east of its Elaios.")),
        clues=[("Xenophon's division takes ship at Heraclea, lands on the confines of Thrace and the Heracleotid and pushes through the heart of the country", "Xenophon, lastly, took vessels, and disembarking on the confines of Thrace and the Heracleotid"),
               ("Xenophon advances through the heart of the country, his cavalry in front, and hears from old men on the road that the Arcadians are besieged on a knoll", "Xenophon advanced through the heart of the country; and his cavalry pushing on in front"),
               ("a long step back to Heraclea, a long leap across to Chrysopolis; the shortest road is to Calpe Haven", "it is a long step back to Heraclea and a long leap across to Chrysopolis"),
               ("Xenophon's men come on the Arcadians' track along the road to Calpe and reach the haven", "they came across the track of the Arcadians and Achaeans along the road to Calpe")],
        constraints=[dict(kind="inland", min_km=15, ends_km=15, clue=1)],
        notes=["The inland constraint reads 'the heart of the country' as at least 15 km from the sea, the first and last 15 km from the landing and Calpe excepted; Ainsworth's plain of Prusa ad Hypium lies about 20 km inland."]),
    "chrysopolis": dict(
        figures=[("and on the sixth day reached Chrysopolis in Chalcedonia", {})],
        halt=("Here they halted seven days while they disposed of their booty by sale", 7),
        clues=[("homeward through Bithynia, at first by the main road, then a sharp turn and a day and night in the opposite direction for booty; on the sixth day Chrysopolis in Chalcedonia", "commenced their homeward march through the territory of the Bithynians"),
               ("the gully with its bridge crossed before the battle with Pharnabazus' cavalry near Calpe", "if they defiled along (1) the bridge which spanned the gully")],
        attested=0),
    "byzantium": dict(
        mode="sail", sail=("cited", "After this the whole body of troops crossed to Byzantium"),
        clues=[("the whole army ferried across the strait to Byzantium by Anaxibius", "After this the whole body of troops crossed to Byzantium")],
        attested=0),
    "thracian_villages_byzantium": dict(
        clues=[("the five generals left push on to villages of the Thracians facing Byzantium and camp there", "they pushed on to some villages of the Thracians facing Byzantium, and there encamped"),
               ("the question whether to go through the Sacred Mountain or round through the middle of Thrace", "would they have to march through the Sacred mountain (1), or round about through the middle of Thrace")]),
    "perinthus": dict(
        clues=[("the Hellenes go on to Perinthus and camp under its walls; Aristarchus forbids the shipmasters to carry them across to Asia", "and the Hellenes proceeded to Perinthus")]),
    "selymbria": dict(
        clues=[("having reduced the district of Salmydessus, they turned round and went back", "Having reduced this district, they turned round and went back again"),
               ("the army quartered on the flat country above Selybria, three miles from the sea", "They got into quarters on the flat country above Selybria at about three miles")],
        notes=["The return from Salmydessus: the text names no stage between the shoal and the quarters above Selybria. Xenophon's earlier stay at Selybria, where Medosades came to him (7.2.28), was his own, not the army's."]),
    "thynians": dict(
        clues=[("from Perinthus by night to Seuthes' camp, through the deserted watch-fires", "As they approached, they came upon some deserted watch-fires"),
               ("the night march with Seuthes' guides over the mountains in deep snow by an untrodden road to the villages beyond; the Thynians' lowland", "As soon as he had reached deep snow, he looked to see whether there were footprints"),
               ("the army encamped in the lowland of the Thynians, who fled to the hills", "he encamped with the Hellenes in the lowland country of the Thynians")],
        attested=1,
        notes=[]),
    "delta_of_thrace": dict(
        clues=[("crossing over towards the Thracians above Byzantium, they reached the Delta, in Teres' Odrysian country", "Crossing over in the direction of the Thracians above Byzantium, they reached the Delta, as it is called")],
        notes=["Dakyns' note at 7.1.33 says the Delta's locality is not known; the dataset's point is indicative."]),
    "melinophagi": dict(
        clues=[("with the Pontus on the right, through the millet-eating Thracians to Salmydessus", "Keeping the Pontus on their right, they passed through the millet-eating (3) Thracians")],
        constraints=[dict(kind="corridor", coast=True, max_km=25, clue=0, after="melinophagi")],
        attested=0,
        notes=["The figure-less march from the Delta to Salmydessus; the Melinophagi stage is a representative point between them."]),
    "salmydessus": dict(
        clues=[("Salmydessus, where ships bound for the Euxine (Black Sea) run aground on the shoal that runs far out to sea", "This is a point at which many trading vessels bound for the Black Sea run aground")],
        constraints=[dict(kind="corridor", coast=True, max_km=25, clue=0)],
        attested=0),
    "lampsacus": dict(
        mode="sail", sail=("cited", "From this place they sailed across to Lampsacus"),
        clues=[("the Hellenes in villages on the road to the sea, Medosades' villages, after Seuthes moved his camp away", "the Hellenes took up their quarters in some villages, selecting those in which they could best supply their commissariat, on the road to the sea"),
               ("from there they sailed across to Lampsacus", "From this place they sailed across to Lampsacus")],
        notes=["The voyage leaves the Propontis shore below Selybria, where the text has the army quartered (7.5.15, 7.7.1); Wave 8 had it leave Salmydessus on the Euxine (Black Sea) because the dataset's order was wrong, which Wave 9 corrected (docs/DECISIONS.md)."]),
    "ophrynium": dict(
        clues=[("Xenophon goes on from Lampsacus to Ophrynium the next day and sacrifices there", "The next day Xenophon went on to Ophrynium and sacrificed")],
        notes=["The text names Xenophon only, but the march through the Troad sets out \"from that place\" (7.8.1), so the army is taken to have been with him (case D66 of docs/DECISIONS.md; Ophrynium became a stage on the owner's answer to C3 of docs/MISSING_PLACES.md). The text gives no way from Lampsacus; the Hellespont shore past Abydos and Dardanus is the obvious one."]),
    "troad": dict(
        clues=[("from Ophrynium through the Troad", "From this place they marched through the Troad")],
        attested=0,
        notes=[]),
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
        notes=["Certonus is read as Carene or Cytonium in other texts (docs/SOURCES.md). Atarneus, which the text has the army pass, is a place in the dataset (route_nearby) but sets no constraint: \"by\" does not say how near, and Dakyns' note says Hug omits the words as a gloss. It lies 37.5 km from the dataset's Certonus and 11.9 km from Ainsworth's (the alternative)."]),
    "caicus_plain": dict(
        clues=[("into the plain of the Caicus", "coming into the plain of the Caicus, and so reached Pergamus")],
        attested=0),
    "pergamum": dict(
        clues=[("and so to Pergamum in Mysia", "and so reached Pergamus in Mysia")],
        attested=0),
}


# ---- the regions the march passed through -------------------------------------------
# Keyed by the region stage's id. `extent` is what the path must enter (common.
# EXTENT_KINDS); `finds` are verbatim phrases of Dakyns the extent rests on, cited by
# the seeder; `sources` is everything else citable; `why_not_polygon` says why a
# data/areas.json polygon is not used where one exists. A `corridor` runs along the
# named river or the coast within max_km of it, between two points given as stage ids
# or [lon, lat]; a `disc` is centred on the label; a `polygon` is a closed ring.
REGIONS = {
    "lycaonia": dict(
        extent=dict(kind="argued", shape="disc", radius_km=40, confidence="argued",
                    sources=["Xenophon: Iconium is the last city of Phrygia and the five stages beyond it are through Lycaonia, so the region begins east of Konya and is crossed on the way to Cappadocia and Dana (Tyana)",
                             "the Anatolia map's LYCAONIA label lies 80 km from the dataset's label (data/areas.json meta.fits.anatolia); no open-licence map bounds the region"]),
        finds=["Thence he marched through Lycaonia five stages--thirty parasangs", "to Iconium, the last city of Phrygia"],
        note="No polygon exists; the extent is a disc of 40 km about the label on the Konya plateau, which the direct road from Iconium to Dana crosses."),
    "cappadocia": dict(
        extent=dict(kind="argued", shape="polygon", confidence="argued",
                    ring=[[34.0, 37.5], [35.4, 37.5], [35.4, 38.7], [34.0, 38.7], [34.0, 37.5]],
                    sources=["Xenophon: four stages through Cappadocia to Dana, a populous city, so Dana lies in the Cappadocia the army crossed",
                             "Dana is Tyana at Kemerhisar (data/places.json, Rennell 1816, Ainsworth 1844; data/reconstructions.json)"],
                    why_not_polygon="the satrapy map's labelled piece (Jacobs' Cappadocia) stops 90 km north of Dana, which the text puts inside Cappadocia; the map's unnamed piece along the Taurus is where Dana lies"),
        finds=["With the rest of the troops he continued his march through Cappadocia four stages--twenty-five parasangs--to Dana"],
        note="The polygon in data/areas.json is not used: it excludes Dana, which the text puts in Cappadocia. The extent is the plain of Tyana between the Lycaonian steppe and the Taurus, a rectangle 34.0-35.4 E, 37.5-38.7 N drawn from the text and the identification of Dana."),
    "cilicia": dict(
        extent=dict(kind="polygon", confidence="conventional"),
        note="The satrapy map's Cilicia (data/areas.json), from the Taurus to the Amanus; the Gates and Tarsus both lie inside it."),
    "syria": dict(
        extent=dict(kind="argued", shape="corridor", river="euphrates", max_km=25, between=["euphrates", "araxes_river_syria"], confidence="argued",
                    sources=["Xenophon: nine stages through Syria from the crossing at Thapsacus to the Araxes (Khabur), so his Syria runs along the Euphrates to the Khabur mouth"],
                    why_not_polygon="the satrapy map's Eber-Nari stops 40 km west of Thapsacus and 180 km west of the Araxes; the Syria the army marched through is the Euphrates valley east of it"),
        finds=["From this place he continued his march through Syria nine stages--fifty parasangs--and they reached the river Araxes"],
        note="The polygon in data/areas.json is not used: the march 'through Syria' from Thapsacus to the Araxes lies outside Eber-Nari. The extent is the Euphrates corridor between the two, within 25 km of the river."),
    "arabia": dict(
        extent=dict(kind="argued", shape="corridor", river="euphrates", max_km=20, between=["araxes_river_syria", "mascas_river"], confidence="argued",
                    sources=["Xenophon: through Arabia with the Euphrates on the right, five desert stages from the Araxes to the Mascas; his Arabia is the steppe along the left bank"]),
        finds=["Thence he marched on through Arabia, keeping the Euphrates on the right"],
        note="No polygon exists (the satrapy map's Arabia is 500 km away). The extent is the Euphrates corridor from the Araxes to the Mascas, within 20 km of the river, the bank the army kept."),
    "babylonia": dict(        extent=dict(kind="argued", shape="corridor", river="euphrates", max_km=20, between=["pylae", "kings_ditch"], confidence="argued",
                    sources=["Xenophon: from the Gates Cyrus marched through Babylonia three stages, twelve parasangs, and the trench was met on the next day's march: his Babylonia begins at Pylae"],
                    why_not_polygon="the satrapy map's Babylon (data/areas.json) begins 38 km from Pylae in a straight line and 10 km beyond the King's Ditch; the text has the army in Babylonia from the Gates on"),
        finds=["From this place Cyrus marched through Babylonia three stages--twelve parasangs"],
        note="The polygon in data/areas.json is not used: it begins 10 km beyond the King's Ditch, and the text has the army in Babylonia from the Gates on. The extent is the Euphrates corridor from Pylae to the Ditch, within 20 km of the river."),
    "media": dict(
        extent=dict(kind="argued", shape="corridor", river="tigris", max_km=20, between=["opis", "villages_of_parysatis"], confidence="argued",
                    sources=["Xenophon: six desert stages through Media from Opis, on the Tigris, to the villages of Parysatis, and on from them with the Tigris on the left, Caenae across the river: the Media the army saw is the left bank of the Tigris"],
                    why_not_polygon="Jacobs' satrapy of Media (data/areas.json) lies east of the Zagros foothills, 150 km from the river; the army never left the Tigris"),
        finds=["From this place they marched through Media six desert stages--thirty parasangs--to the villages of Parysatis", "four desert stages--twenty parasangs--keeping the Tigris on the left"],
        note="The polygon in data/areas.json is not used: the army marched through Media along the Tigris, which the polygon does not reach. The extent is the left-bank corridor from Opis to the villages of Parysatis, within 20 km of the river."),
    "carduchia": dict(
        extent=dict(kind="polygon", confidence="argued"),
        note="The argued polygon of data/areas.json (Wave 5): the mountains between the Tigris and the Centrites, which is its north side."),
    "armenia": dict(
        extent=dict(kind="argued", shape="polygon", confidence="argued",
                    ring=[[40.8, 37.6], [43.5, 37.6], [43.5, 39.0], [40.8, 39.0], [40.8, 37.6]],
                    sources=["Xenophon: the Centrites is the frontier between Armenia and the Carduchi, and the march from its ford over the plain to the satrap's village, past the sources of the Tigris to the Teleboas, is in Western Armenia, Tiribazus' district",
                             "the satrapy map's Armenia (data/areas.json) is the country north of this rectangle; the two together are Jacobs' western Armenia down to the Centrites"],
                    why_not_polygon="the satrapy map's labelled piece starts 15 km north of the Teleboas and 110 km north of the Centrites; the text has the army in Armenia from the ford"),
        finds=["the frontier river between Armenia and the country of the Carduchians", "marched through Armenian territory, one long plain with smooth rolling hillocks", "The district was named Western Armenia"],
        note="The polygon in data/areas.json is not used: it begins north of the Teleboas, where the text has the army in Armenia from the Centrites ford. The extent is the country from the Centrites north to the Teleboas and the Murat, a rectangle 40.8-43.5 E, 37.6-39.0 N."),
    "phasiani": dict(
        extent=dict(kind="argued", shape="disc", radius_km=25, confidence="argued",
                    sources=["Xenophon: two stages beyond the Phasis to the pass held by Chalybes, Taochi and Phasiani; the Phasiani are the people of the upper Aras (Phasis) valley, where the label stands"]),
        finds=["another couple of stages, ten parasangs; but at the pass leading down into the plain"],
        note="No polygon exists. A disc of 25 km about the label in the Pasinler plain, two stages beyond the Phasis crossing."),
    "taochi": dict(
        extent=dict(kind="argued", shape="disc", radius_km=30, confidence="argued",
                    sources=["Xenophon: five stages, thirty parasangs, into the Taochi, whose strongholds are on crags; the label stands in the Tortum-Yusufeli gorges north of the Aras"]),
        finds=["After this they marched into the country of the Taochians five stages--thirty parasangs"],
        note="No polygon exists. A disc of 30 km about the label: five stages of march, so the region is at least that wide."),
    "chalybes": dict(
        extent=dict(kind="argued", shape="disc", radius_km=30, confidence="argued",
                    sources=["Xenophon: seven stages, fifty parasangs, through the Chalybes before the Harpasus; the label stands in the Bayburt-Gümüşhane uplands, west of the dataset's Harpasus"]),
        finds=["From this place they marched through the Chalybes (1) seven stages, fifty parasangs"],
        note="No polygon exists. A disc of 30 km about the label. The dataset places the Chalybes west of the Harpasus it then reaches, so the path loops west and back; the parasang diagnostic records what that costs."),
    "scythini": dict(
        extent=dict(kind="argued", shape="disc", radius_km=25, confidence="argued",
                    sources=["Xenophon: four stages, twenty parasangs, through the Scythini over level country to villages, then four more to Gymnias; the label stands 7 km from the dataset's Gymnias"]),
        finds=["Hence they marched through the Scythenians four stages--twenty parasangs--through a long level country to more villages"],
        note="No polygon exists. A disc of 25 km about the label, which the path to Gymnias crosses in any case."),
    "macrones": dict(
        extent=dict(kind="argued", shape="disc", radius_km=20, confidence="argued",
                    sources=["Xenophon: three stages, ten parasangs, through the Macrones from Theches, the frontier river on the first day; the label stands in the hinterland of Trapezus between Theches and the coast"]),
        finds=["From this point the Hellenes marched through the country of the Macrones three stages--ten parasangs"],
        note="No polygon exists. A disc of 20 km about the label, on the way down from Theches."),
    "colchis": dict(
        extent=dict(kind="argued", shape="disc", radius_km=20, confidence="argued",
                    sources=["Xenophon: the Macrones conduct the army three days to the Colchian border; the Colchians hold the mountain above Trapezus and their villages are where the army halts; the label stands above the coast between the Macrones and Trapezus"]),
        finds=["until they had brought them safely to the confines of the Colchians", "two stages--seven parasangs--and reached the sea at Trapezus"],
        note="No polygon exists (the satrapy map's Colchis is the Rioni vassal, 200 km away). A disc of 20 km about the label, the last two stages before the sea."),
    "drilae": dict(
        excursion=True,
        extent=dict(kind="argued", shape="disc", radius_km=25, confidence="argued",
                    sources=["Xenophon: half the army led by Trapezuntine guides into the mountains against the Drilae, whose stronghold was taken and burnt, and back to Trapezus; a sortie of a few days from the city"]),
        finds=["Xenophon took some guides from the Trapezuntines"],
        note="A sortie from Trapezus and back (5.2), not a stage of the march: the Drilae constrain nothing, and their marker is the point of the line nearest their label. The disc of 25 km about the label says how far the raid went."),
    "mossynoeci": dict(
        extent=dict(kind="argued", shape="corridor", coast=True, max_km=15, between=["cerasus", [37.95, 41.0]], confidence="argued",
                    sources=["Xenophon: from Cerasus the march reaches the Mossynoeci's frontier, crosses their country in eight stages to the Pontic Chalybes and the Tibareni, and Cotyora lies in the Tibareni's land; so the Mossynoeci hold the coast from near Cerasus to short of Cotyora",
                             "the label stands at Pleiades' point (Barrington Directory: from Yasun Burnu to Giresun), between Cerasus and Cotyora, since the owner's answer to b2a of docs/CORRECTIONS.md; the extent follows the text's order"]),
        finds=["When they had reached the frontiers of the Mossynoecians", "eight stages in all, and reached the Chalybes"],
        note="No polygon exists. The coast corridor from Cerasus to a point 15 km short of Cotyora (37.95 E), within 15 km of the sea; the label stands inland of it, between Cerasus and Cotyora."),
    "tibareni": dict(
        extent=dict(kind="argued", shape="corridor", coast=True, max_km=15, between=[[37.95, 41.0], "cotyora"], confidence="argued",
                    sources=["Xenophon: the Tibareni's country is flatter, their forts lie on the shore, and two days through it bring the army to Cotyora, a colony of Sinope in the land of the Tibareni",
                             "the label stands at Pleiades' point, 28 km west of Cotyora, since the owner's answer to b2b of docs/CORRECTIONS.md: still beyond the leg's end, but the text puts Cotyora in their country, and the extent follows the text"]),
        finds=["in two days reached Cotyora"],
        note="No polygon exists. The coast about Cotyora, from 15 km east of it, within 15 km of the sea; the label, 28 km west of Cotyora, stands beyond the leg's end and is not the extent."),
    "bithynian_thrace": dict(
        extent=dict(kind="argued", shape="corridor", coast=True, max_km=30, between=["acherusian_chersonese", "calpe"], confidence="argued",
                    sources=["Xenophon: Asiatic Thrace runs from the mouth of the Euxine to Heraclea, on the right as you sail in, and Cheirisophus marched through it along the seaboard to Calpe"]),
        finds=["a region extending from the mouth of the Euxine all the way to Heraclea"],
        note="No polygon exists (the Hellespontine satrapy is not the people). The coast corridor from Heraclea to Calpe, within 30 km of the sea, which is the Thrace the text describes."),
    "thynians": dict(
        extent=dict(kind="argued", shape="disc", radius_km=30, confidence="argued",
                    sources=["Xenophon: the Thynians hold the country inland of Perinthus where Seuthes campaigns, a night's march over the mountains in snow from his camp; the label stands in that inland country"]),
        finds=["The inhabitants of the country are Thynians", "he encamped with the Hellenes in the lowland country of the Thynians"],
        note="No polygon exists. A disc of 30 km about the label in inland Thrace, north of Perinthus and Selymbria, where the night march with Seuthes ended."),
    "delta_of_thrace": dict(
        extent=dict(kind="unknown", note="Dakyns' note at 7.1.33 says the exact locality of the Delta is not known; the dataset's point is indicative, and no extent can be argued, so the region constrains nothing"),
        note="Unknown: the Delta constrains nothing; its marker is placed midway along the line between the Thynian and the Melinophagi markers."),
    "melinophagi": dict(
        extent=dict(kind="argued", shape="corridor", coast=True, max_km=15, between=[[28.25, 41.5], "salmydessus"], confidence="argued",
                    sources=["Xenophon: with the Pontus on the right, through the millet-eating Thracians to Salmydessus; so they hold the Euxine (Black Sea) coast south of Salmydessus, where the label stands"]),
        finds=["Keeping the Pontus on their right, they passed through the millet-eating (3) Thracians"],
        note="No polygon exists. The Euxine (Black Sea) coast from the latitude of the Delta's indicative point north to Salmydessus, within 15 km of the sea."),
    "troad": dict(
        extent=dict(kind="polygon", confidence="conventional"),
        note="The Greek map's Troad (data/areas.json), the coastal face west of Dardania; Ophrynium lies inside it and Mount Ida on the polygon's edge, so the leg between them starts in it."),
}

# ---- the divided marches (Wave 10, Phase 5) ---------------------------------------------
# One entry per body that went its own way while the line drawn is another's: the cases
# the owner approved on 2026-10-16 (docs/DECISIONS.md, "Divided marches", D1 to D4).
# Fields as in LEGS, plus id, case, name (short, for sentences and labels), unit, who,
# size, mode, start and end (point stages);
# through names the region stages the branch passes (their extents are the legs'); a
# sail branch gives sail=(why, find); attested as in LEGS; why_uncertain where the text
# gives no way at all, which makes the branch uncertain whatever the search finds.
BRANCHES = [
    dict(id="menon-into-cilicia", case="D1", name="Menon's division", unit="Menon's division, escorting the Cilician queen", who="Menon the Thessalian",
         size="1,000 hoplites and 500 peltasts when they joined at Colossae (1.2.6); two companies, a hundred hoplites, lost on the way (1.2.21)",
         mode="march", start="iconium", end="tarsus", through=["lycaonia"],
         clues=[("after the five stages through Lycaonia, Cyrus sends the Cilician queen home by the quickest route with Menon and his soldiers as escort", "At this point Cyrus sent back the Cilician queen into her own country by the quickest route"),
                ("Syennesis leaves the pass, Menon's army being already in Cilicia on his side of the mountains", "doubtless, after perceiving that Menon's army was already in Cilicia"),
                ("Epyaxa reaches Tarsus five days before Cyrus", "Epyaxa, Syennesis's queen, had reached Tarsus five days in advance of Cyrus"),
                ("two companies of Menon's division lost crossing the mountains into the plain", "During their passage over the mountains into the plain, two companies")],
         constraints=[dict(kind="avoid", around="cilician_gates", radius_km=15, clue=1)],
         why_uncertain="the text names no road or pass for Menon's way; the line is the least-cost way from Iconium through Lycaonia to Tarsus that keeps 15 km from the pass Cyrus took",
         notes=["Menon was in Cilicia before Cyrus crossed, so not by the pass Cyrus waited below, which the dataset puts at the Gülek pass (Ainsworth 1844 p. 44): the branch keeps 15 km from it. Rennell 1816 pp. 44-46 reads it the other way, giving the Gülek pass to Menon and Cyrus a pass near Tyana."]),
    dict(id="sea-party-to-cerasus", case="D2", name="the sea party", unit="the sick, the men over forty, the boys and women and the spare baggage", who="Philesius and Sophaenetus, the two eldest generals",
         size="not given", mode="sail", start="trapezus", end="cerasus",
         sail=("cited", "On board the vessels they embarked the sick, and those above forty years of age"),
         clues=[("the sick, those over forty, the women and children and the spare baggage go on board under the two eldest generals; the rest march by the road", "On board the vessels they embarked the sick, and those above forty years of age"),
                ("from Cerasus the same part of the army goes on by sea, so the sea party was at Cerasus", "the same portion of the troops being conveyed by sea as before")],
         constraints=[dict(kind="corridor", coast=True, max_km=15, clue=0)],
         notes=["The landing is not narrated; the sea party is at Cerasus when the march goes on (5.4.1). Drawn as the shortest water path kept near the coast."]),
    dict(id="sea-party-to-cotyora", case="D3", name="the sea party", unit="the same part of the army as from Trapezus: the sick, the men over forty, the boys and women and the baggage", who="not named; by implication Philesius and Sophaenetus (5.3.1)",
         size="not given", mode="sail", start="cerasus", end="cotyora",
         sail=("cited", "the same portion of the troops being conveyed by sea as before"),
         clues=[("from Cerasus the same part of the army as before goes by sea, the rest by land", "the same portion of the troops being conveyed by sea as before")],
         constraints=[dict(kind="corridor", coast=True, max_km=15, clue=0)],
         notes=["When the ships reached Cotyora is not said; the sick were quartered there when the Sinopean envoys came. Drawn as the shortest water path kept near the coast."]),
    dict(id="arcadians-to-calpe", case="D4", name="the Arcadians and Achaeans", unit="the Arcadians and Achaeans", who="ten generals of their own choosing; Callimachus the Parrhasian and Lycon the Achaean led the secession",
         size="over 4,500 men, all heavy infantry (6.2.16)", mode="sail", start="acherusian_chersonese", end="calpe",
         sail=("cited", "The Arcadians, who had bargained with the Heracleots and got some vessels from them"),
         clues=[("the Arcadians and Achaeans, with vessels bargained from the Heracleots, sail first, meaning to fall on the Bithynians unawares", "The Arcadians, who had bargained with the Heracleots and got some vessels from them"),
                ("they land at Calpe Haven by night and strike the villages thirty furlongs from the sea", "disembarking under cover of night at Calpe Haven"),
                ("the army in three divisions: the Arcadians and Achaeans over 4,500 heavy infantry", "First, the Arcadians and Achaeans, over four thousand five hundred men")],
         constraints=[dict(kind="corridor", coast=True, max_km=15, clue=0)],
         notes=["Their raid inland from Calpe and the siege on the knoll are a sortie out of Calpe and back (D21), not part of the branch, which ends at the landing."]),
    dict(id="cheirisophus-to-calpe", case="D4", name="Cheirisophus' division", unit="Cheirisophus' division: his heavy infantry and Clearchus' Thracian peltasts", who="Cheirisophus, who left it to Neon the Asinaean",
         size="1,400 heavy infantry and 700 peltasts (6.2.16)", mode="march", start="acherusian_chersonese", end="calpe", through=["bithynian_thrace"],
         clues=[("Cheirisophus sets off straight from Heraclea by land through the country; once in Thrace he keeps to the seaboard, his health failing", "Cheirisophus setting off straight from Heraclea, commenced a land march through the country"),
                ("Cheirisophus marches along the seaboard and reaches Calpe Haven without check", "As to Cheirisophus, that general prosecuted his march along the seaboard")],
         constraints=[dict(kind="corridor", coast=True, max_km=25, clue=1)],
         attested=1,
         notes=["The text does not say whether his first stretch through the Heracleotid kept to the coast; the corridor is applied to the whole way."]),
    dict(id="raid-on-asidates", case="D29", name="the raid on Asidates", unit="Xenophon with the officers who had been his staunchest friends; the next night the whole army", who="Xenophon",
         size="the first party not counted in the text, six hundred who wished to join it being turned away (7.8.8); then the whole army", mode="march", start="pergamum", via=["asidates_tower", "parthenium"], end="pergamum",
         summary="Two outings from Pergamum drawn as one thin line: by night to the tower of Asidates, which was not taken, and back; then with the whole army to the villages under Parthenium, where Asidates was captured, and back to Pergamum",
         clues=[("by night from Pergamum, with Hellas' cousin and Daphnagoras as guides, to Asidates' tower; the arrival about midnight", "About midnight they arrived"),
                ("the retreat in a hollow square, the Carcasus barely crossed, nearly half the party wounded", "barely crossed the river Carcasus"),
                ("the next day the whole army is led out under cover of night, as if into Lydia", "led out the whole army under cover of night"),
                ("Asidates moves to villages under Parthenium, where Xenophon's party takes him", "took up quarters in some villages lying under the town of Parthenium"),
                ("back to Pergamum, where Thibron takes over the army", "After that they returned again to Pergamus")],
         notes=["The two outings are merged: the way from the tower to Parthenium stands for the return to Pergamum and the second setting out, of which the text gives no road.",
                "Until 2026-12-31 the dataset had the tower, Halisarna, Parthenium and Apollonia as stages 95 to 98. The army was never at Halisarna, from which Procles came to help, or at Apollonia, which sent troops against it; the march ends at Pergamum (7.8.20)."]),
]

# What Wave 9 dropped or changed from the Wave 8 file, written to meta.changes_from_wave8
# so the record is in the data and not only in git.
DROPPED = [
    "The 23 region stages are no longer leg endpoints: 96 legs between 97 stages become 73 legs between the 74 point stages, each with `through` listing the regions between its ends and the extent the path must enter (REGIONS). The 23 Wave 8 notes saying 'the stage is X's representative centroid; the path to it and back is the stage sequence's' are dropped with the problem they described.",
    "mode `mixed` is gone: the six legs that had it (Trapezus to Cotyora in four legs, Heraclea to Calpe in two) are `march` with the detachment's voyage in `also_by_sea`, cited; the three legs Drilae-Cerasus, Cerasus-Mossynoeci-Tibareni-Cotyora collapse into Trapezus-Cerasus and Cerasus-Cotyora.",
    "The Thracian order corrected in data/places.json: Selymbria follows Salmydessus (7.5.15), so the leg Selymbria-Thynians and the sea leg Salmydessus-Lampsacus through the Bosporus are gone; the voyage to Lampsacus leaves Selymbria (7.8.1) and a march Salmydessus-Selymbria is added. The Wave 8 notes recording the dataset's wrong order are dropped.",
    "`covers` becomes `span` on every figure, measured between stage markers; the three-day figure to Cerasus now spans Trapezus-Cerasus, the Drilae being a sortie.",
    "The Tigris corridor of the Carduchi leg applies `until` the Carduchian mountains are entered, not to the whole leg Mespila-Centrites; the Pontic coast corridor of the Melinophagi applies `after` their coast is reached, not to the inland march from Perinthus to the Thynians.",
    "Every sail leg says why (`sail.why`, cited); the Wave 8 sail legs are kept except Salmydessus-Lampsacus.",
]


def _cite_list(text, finds):
    refs = []
    for f in finds:
        cite, _ = text.locate(f)
        refs.append(cite)
    return refs


def constraint(c, spec, where, places):
    """A constraint of the table, checked: its kind, the clue it rests on, the place an
    avoid disc is drawn around."""
    c = dict(c)
    if c["kind"] not in CONSTRAINT_KINDS:
        raise SystemExit(f"{where}: unknown constraint kind {c['kind']}")
    if not 0 <= c["clue"] < len(spec.get("clues", [])):
        raise SystemExit(f"{where}: constraint cites clue {c['clue']} which does not exist")
    if c.get("around") and c["around"] not in {p["id"] for p in places}:
        raise SystemExit(f"{where}: avoid around {c['around']}, which is not a place")
    return c


def build_branches(ctx, text, legs):
    """branches[] from BRANCHES: each cited like a leg, its regions' extents taken from
    the legs it spans, the legs it spans listed."""
    places = ctx.places["places"]
    seq_of = {p["id"]: p["route_sequence"] for p in common.route_of(places)}
    through_of = {t["id"]: t for l in legs for t in l["through"]}
    out, ids = [], set()
    for spec in BRANCHES:
        bid = spec["id"]
        if bid in ids:
            raise SystemExit(f"branch {bid}: duplicate id")
        ids.add(bid)
        a, b = spec["start"], spec["end"]
        if a not in seq_of or b not in seq_of or (a != b if spec.get("via") else seq_of[a] >= seq_of[b]):
            raise SystemExit(f"branch {bid}: {a} and {b} must be stages in march order, or one stage for a sortie (via)")
        br = {"id": bid, "case": spec["case"], "name": spec["name"], "unit": spec["unit"], "who": spec["who"], "size": spec["size"], "mode": spec["mode"],
              "from": a, "to": b, "from_seq": seq_of[a], "to_seq": seq_of[b],
              "legs": [l["n"] for l in legs if l["from_seq"] >= seq_of[a] and l["to_seq"] <= seq_of[b]],
              "through": [], "clues": [], "constraints": [], "attested": None, "refs": [], "notes": list(spec.get("notes", []))}
        if spec.get("via"):
            unknown = [v for v in spec["via"] if v not in {p["id"] for p in places}]
            if unknown:
                raise SystemExit(f"branch {bid}: via names no place: {unknown}")
            br["via"], br["summary"] = list(spec["via"]), spec["summary"]
        refs = []
        for rid in spec.get("through", []):
            if rid not in through_of or not seq_of[a] < seq_of[rid] < seq_of[b]:
                raise SystemExit(f"branch {bid}: {rid} is not a region stage between its ends")
            br["through"].append(dict(through_of[rid]))
        for paraphrase, find in spec["clues"]:
            cite, _ = text.locate(find)
            br["clues"].append({"text": paraphrase, "ref": cite})
            refs.append(cite)
        for c in spec.get("constraints", []):
            c = constraint(c, spec, bid, places)
            c["ref"] = br["clues"][c["clue"]]["ref"]
            br["constraints"].append(c)
        if spec["mode"] == "sail":
            why, find = spec["sail"]
            cite, _ = text.locate(find)
            br["sail"] = {"why": why, "ref": cite}
            refs.append(cite)
        if spec.get("attested") is not None:
            if not 0 <= spec["attested"] < len(br["clues"]):
                raise SystemExit(f"branch {bid}: attested cites clue {spec['attested']} which does not exist")
            br["attested"] = spec["attested"]
        if spec.get("why_uncertain"):
            br["why_uncertain"] = spec["why_uncertain"]
        seen = set()
        br["refs"] = [r for r in refs if not (r in seen or seen.add(r))]
        out.append(br)
    return out


def build(ctx, text):
    places = ctx.places["places"]
    stages = common.route_of(places)
    seq_of = {p["id"]: p["route_sequence"] for p in stages}
    legs = []
    for n, (a, b, regions) in enumerate(common.legs_between(places), start=1):
        if b["id"] not in LEGS:
            raise SystemExit(f"LEGS has no entry for the leg to {b['id']}")
        leg = {"n": n, "from": a["id"], "to": b["id"], "from_seq": a["route_sequence"], "to_seq": b["route_sequence"],
               "mode": LEGS[b["id"]].get("mode", "march"), "through": [],
               "stathmoi": None, "parasangs": None, "figures": [], "refs": [], "halt_days": 0, "halts_within": [],
               "clues": [], "constraints": [], "attested": None, "notes": []}
        if a["id"] == b["id"] or (a["lat"], a["lon"]) == (b["lat"], b["lon"]):
            leg["zero_length"] = True
        refs = []
        total_st = total_pa = 0
        have_st = have_pa = False
        partial = False
        parts = [(r, LEGS.get(r["id"], {})) for r in regions] + [(b, LEGS[b["id"]])]
        for stage, spec in parts:
            base = len(leg["clues"])
            for find, over in spec.get("figures", []):
                cite, sentence = text.locate(find)
                st, pa, how = parse_figure(sentence)
                if "stathmoi" in over:
                    st = over["stathmoi"]
                if "parasangs" in over:
                    pa = over["parasangs"]
                span = over.get("span") or spec.get("span") or [stage["route_sequence"] - 1, stage["route_sequence"]]
                span = [seq_of[x] if isinstance(x, str) else x for x in span]
                if not (1 <= span[0] < span[1] <= b["route_sequence"] and span[1] > a["route_sequence"]):
                    raise SystemExit(f"{b['id']}: figure span {span} does not fit the leg {a['route_sequence']}-{b['route_sequence']}")
                fig = {"stathmoi": st, "parasangs": pa, "ref": cite, "read": find, "span": span}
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
            if spec.get("halt"):
                find, days = spec["halt"]
                cite, _ = text.locate(find)
                if stage is b:
                    leg["halt_days"] = days
                    leg["halt_ref"] = cite
                else:
                    leg["halts_within"].append({"stage": stage["id"], "days": days, "ref": cite})
                refs.append(cite)
            for paraphrase, find in spec.get("clues", []):
                cite, _ = text.locate(find)
                leg["clues"].append({"text": paraphrase, "ref": cite})
                refs.append(cite)
            for c in spec.get("constraints", []):
                c = constraint(c, spec, b["id"], places)
                c["clue"] += base
                c["ref"] = leg["clues"][c["clue"]]["ref"]
                for k in ("until", "after"):
                    if k in c and c[k] not in {r["id"] for r in regions}:
                        raise SystemExit(f"{b['id']}: constraint {k}={c[k]} names no region of this leg")
                leg["constraints"].append(c)
            if spec.get("attested") is not None and leg["attested"] is None:
                if not 0 <= spec["attested"] < len(spec.get("clues", [])):
                    raise SystemExit(f"{b['id']}: attested cites clue {spec['attested']} which does not exist")
                leg["attested"] = base + spec["attested"]
            leg["notes"].extend(spec.get("notes", []))
            if stage is not b:
                rspec = REGIONS.get(stage["id"])
                if rspec is None:
                    raise SystemExit(f"REGIONS has no entry for {stage['id']}")
                ext = dict(rspec["extent"])
                if ext["kind"] == "polygon":
                    if not (ctx.areas and stage["id"] in ctx.areas["areas"]):
                        raise SystemExit(f"{stage['id']}: extent says polygon but data/areas.json has none")
                    ext["source"] = "data/areas.json"
                if rspec.get("finds"):
                    ext["refs"] = _cite_list(text, rspec["finds"])
                    refs.extend(ext["refs"])
                t = {"id": stage["id"], "seq": stage["route_sequence"], "extent": ext, "note": rspec["note"]}
                if rspec.get("excursion"):
                    t["excursion"] = True
                leg["through"].append(t)
        spec = LEGS[b["id"]]
        if leg["mode"] == "sail":
            why, find = spec["sail"]
            cite, _ = text.locate(find)
            leg["sail"] = {"why": why, "ref": cite}
            refs.append(cite)
        elif "sail" in spec:
            raise SystemExit(f"{b['id']}: sail given on a march leg")
        if spec.get("voyage"):
            if leg["mode"] != "march":
                raise SystemExit(f"{b['id']}: a voyage belongs to a march leg (by ship to a landing, then on foot)")
            find, landing = spec["voyage"]
            cite, _ = text.locate(find)
            leg["voyage"] = {"why": "cited", "ref": cite, **landing}
            refs.append(cite)
        if have_st:
            leg["stathmoi"] = total_st
        if have_pa:
            if partial:
                leg["parasangs_partial"] = total_pa
            else:
                leg["parasangs"] = total_pa
        if not leg["halts_within"]:
            del leg["halts_within"]
        seen = set()
        leg["refs"] = [r for r in refs if not (r in seen or seen.add(r))]
        legs.append(leg)
    point_ids = {b["id"] for _, b, _ in common.legs_between(places)}
    region_ids = {r["id"] for r in common.region_stages(places)}
    extra = set(LEGS) - point_ids - region_ids
    if extra:
        raise SystemExit(f"LEGS has entries for stages that are not a leg's end or a region: {sorted(extra)}")
    extra = set(REGIONS) - region_ids
    if extra:
        raise SystemExit(f"REGIONS has entries that are not region stages: {sorted(extra)}")
    return legs


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--report", action="store_true", help="print the figures and clues, write nothing")
    args = ap.parse_args()
    ctx = common.load_context()
    text = Text(ctx)
    legs = build(ctx, text)
    branches = build_branches(ctx, text, legs)
    if text.errors:
        for e in text.errors:
            print(e, file=sys.stderr)
        return 1
    n_fig = sum(len(l["figures"]) for l in legs)
    n_par = sum(1 for l in legs if l["parasangs"] is not None)
    n_st = sum(1 for l in legs if l["stathmoi"] is not None)
    through = [t for l in legs for t in l["through"]]
    by_kind = {k: sum(1 for t in through if t["extent"]["kind"] == k) for k in EXTENT_KINDS}
    by_shape = {k: sum(1 for t in through if t["extent"].get("shape") == k) for k in ("disc", "corridor", "polygon")}
    if args.report:
        for l in legs:
            thr = (" through " + ", ".join(f"{t['id']} [{t['extent']['kind']}{'/' + t['extent']['shape'] if t['extent'].get('shape') else ''}{', excursion' if t.get('excursion') else ''}]" for t in l["through"])) if l["through"] else ""
            print(f"{l['n']:2d} {l['from']}({l['from_seq']}) -> {l['to']}({l['to_seq']}) [{l['mode']}]{thr} stathmoi {l['stathmoi']} parasangs {l['parasangs']} halt {l['halt_days']}")
            for f in l["figures"]:
                print(f"      figure: {f['stathmoi']} stages, {f['parasangs']} parasangs span {f['span']} ({f['ref']}) <- {f['read'][:70]}")
            for c in l["clues"]:
                print(f"      clue ({c['ref']}): {c['text']}")
            for c in l["constraints"]:
                print(f"      constraint: {c}")
            if l.get("sail"):
                print(f"      sail: {l['sail']}")
            if l.get("voyage"):
                print(f"      voyage to: {l['voyage']['identification']} ({l['voyage']['ref']})")
        for br in branches:
            print(f"branch {br['case']} {br['id']}: {br['from']}({br['from_seq']}) -> {br['to']}({br['to_seq']}) [{br['mode']}] legs {br['legs']}")
            for c in br["clues"]:
                print(f"      clue ({c['ref']}): {c['text']}")
            for c in br["constraints"]:
                print(f"      constraint: {c}")
        print(f"{len(legs)} legs, {n_fig} figures, {n_st} with a stage count, {n_par} with parasangs, "
              f"{sum(1 for l in legs if l['mode'] == 'sail')} sail, {len(branches)} branches, "
              f"{sum(1 for l in legs if l.get('zero_length'))} zero-length; {len(through)} regions passed: {by_kind}, shapes {by_shape}")
        return 0
    doc = {
        "meta": {
            "title": "The legs of the march: what Xenophon says between each pair of point stages, and the regions each passes through",
            "seeded_by": "scripts/seed_legs.py",
            "seeded": datetime.date.today().isoformat(),
            "source": "data/anabasis_dakyns.json (H. G. Dakyns' translation, Project Gutenberg #1170); every ref is the section mark in force where the phrase stands, computed from the text",
            "rule": "a stage is a point or a region (common.stage_kind); one leg per consecutive pair of point stages, the region stages between them in `through` with the extent the path must enter; a figure's span is the pair of stage numbers it is measured between, a region's marker counting as a stage; stathmoi and parasangs are totals of the figures; where the parasang count covers only some of the leg's stages it is kept as parasangs_partial and parasangs stays empty; halt_days are the days spent at the leg's end and halts_within those spent at a region inside it; a clue is a short paraphrase of the text, never a quotation at length and never a commentator's view, which goes into notes with its citation; attested names the clue whose road, pass, valley or crossing the path follows; a constraint with until or after applies only before or after the named region is entered",
            "modes": MODES,
            "sea_rule": "a leg is sail only where the text says the body whose line is drawn went by ship (sail.why cited) or no land path joins the stages (must have been); a march leg whose body first went by ship has a voyage to its landing, cited, the landing argued with its source; a march path never touches water",
            "branches": "a body that went its own way between two point stages while the line drawn is another's (Xenophon's where he was with a unit, else the larger body): one entry per body, cited like a leg, sail only where the text says it went by ship; the owner's cases D1 to D4 (docs/DECISIONS.md); a sortie is a branch that leaves and returns to one stage, by the places in `via` (D29, the raid on Asidates)",
            "constraints": CONSTRAINT_KINDS,
            "extents": EXTENT_KINDS,
            "parasang": "a diagnostic, not a target: Herodotus' parasang is 30 stadia, about 5.3 km; Paradeisopoulos (GRBS 54, 2014) reads Xenophon's as also an hour's march of about 3 km on rough ground",
            "changes_from_wave8": DROPPED,
            "counts": {"legs": len(legs), "point_stages": len(common.point_stages(ctx.places["places"])), "region_stages": len(common.region_stages(ctx.places["places"])),
                       "regions_passed": len(through), "extents_by_kind": by_kind, "argued_extents_by_shape": by_shape,
                       "excursions": sum(1 for t in through if t.get("excursion")),
                       "figures": n_fig, "with_stathmoi": n_st, "with_parasangs": n_par,
                       "stathmoi_total": sum(l["stathmoi"] or 0 for l in legs), "parasangs_total": sum(l["parasangs"] or 0 for l in legs),
                       "modes": {m: sum(1 for l in legs if l["mode"] == m) for m in MODES},
                       "sail_why": {w: sum(1 for l in legs if l.get("sail", {}).get("why") == w) for w in ("cited", "must have been")},
                       "with_voyage": sum(1 for l in legs if l.get("voyage")),
                       "branches": len(branches), "branches_by_mode": {m: sum(1 for x in branches if x["mode"] == m) for m in MODES},
                       "zero_length": sum(1 for l in legs if l.get("zero_length")),
                       "clues": sum(len(l["clues"]) for l in legs), "constraints": sum(len(l["constraints"]) for l in legs),
                       "attested": sum(1 for l in legs if l["attested"] is not None)},
        },
        "legs": legs,
        "branches": branches,
    }
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    c = doc["meta"]["counts"]
    print(f"wrote {OUT.relative_to(common.ROOT)}: {c['legs']} legs between {c['point_stages']} point stages, {c['regions_passed']} regions passed "
          f"({c['extents_by_kind']}), {c['figures']} figures, {c['with_parasangs']} legs with parasangs ({c['parasangs_total']} in all), "
          f"{c['clues']} clues, {c['constraints']} constraints, modes {c['modes']}, {c['with_voyage']} with a voyage first, {c['branches']} branches, {c['zero_length']} zero-length")
    return 0


if __name__ == "__main__":
    sys.exit(main())
