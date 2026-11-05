#!/usr/bin/env python3
"""Parse the Project Gutenberg text of Dakyns' Anabasis into data/anabasis_dakyns.json.

The raw file, data/raw/pg1170.txt, is committed; this script reads it and touches the
network only with --download, when the raw file is missing or you ask for a fresh copy.
The structured output is what scripts/build_text.py renders and what Wave 2's citations
are checked against, so its shape is fixed by docs/ROADMAP.md:

    {"meta": {...}, "books": [{"n": 1, "preamble": [...], "chapters": [{"n": 1, "paragraphs": [
        {"section": 1, "marks": [[1, 0], [5, 812]], "text": "...", "notes": [{"n": 1, "text": "..."}]}
    ]}]}]}

What the parser sees in the Gutenberg file:

  * "BOOK I" .. "BOOK VII" at column 0; a roman numeral alone on a line for a chapter.
  * Books II-VII open with an indented paragraph in parentheses, Dakyns' recap of the
    story so far. It is kept as the book's `preamble`, not as a chapter paragraph.
  * Paragraphs are blocks of unindented wrapped lines separated by blank lines.
  * The section numbers of the standard reference system are printed in the right
    margin, on a line near the one where the section begins: the same line, or often
    one or more lines after it (the number of 1.4.11 stands two lines below "Thence
    he marched on three stages"; that of 2.5.39 seven lines below Cleanor's answer).
    Only 274 of the some 1,470 sections carry a number. Each is kept in `marks` as
    [section, offset], the offset being the character position in `text` of the
    words the section begins with, which is where the build puts the number and the
    anchor. `SECTION_STARTS` below says where each of the 196 that do not begin at
    the start of their printed line begins, by its opening words; it was read against
    Brownson's Loeb translation, which prints the standard sections (Perseus,
    canonical-greekLit `tlg0032.tlg006.perseus-eng2.xml`, commit 7042732, read
    2026-10-16), and the parser fails on a phrase it cannot place between the
    neighbouring marks. `section` repeats the first mark when the paragraph begins
    with it, and is null otherwise.
  * Dakyns' footnotes are blocks that start " (n) " and continue with indented lines,
    placed after the paragraph that refers to them with an inline "(n)". They are
    attached to that paragraph and keep his per-chapter numbering. Unindented blocks
    between one note and the next (the Aeschylus lines of note 4 to VII.5) belong to
    the note before them. An inline marker with no note in the file (one: "(3)" after
    Cleanor in II.5, a note the Gutenberg text lost) is dropped; no note is invented.
  * Text in braces is the Gutenberg preparer's transliteration of Greek words; the
    text page prints it in italics, without the braces.
  * `ERRATA` corrects the Gutenberg transcription's evident slips (a misspelt word or
    name that Dakyns spells right elsewhere, or words the transcription dropped, which
    the printed edition of 1890 has), each a phrase that must occur exactly once in the
    file. Dakyns' own spellings and inconsistencies are kept.

    python3 scripts/fetch_text.py               # parse the committed raw file
    python3 scripts/fetch_text.py --download    # fetch the raw file first, then parse
"""

import argparse
import hashlib
import json
import pathlib
import re
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "pg1170.txt"
OUT = ROOT / "data" / "anabasis_dakyns.json"

EBOOK = 1170
URL = f"https://www.gutenberg.org/cache/epub/{EBOOK}/pg{EBOOK}.txt"
FETCHED = "2026-09-30"   # the date the committed raw file was downloaded

RE_START = re.compile(r"^\*\*\* START OF THE PROJECT GUTENBERG EBOOK")
RE_END = re.compile(r"^\*\*\* END OF THE PROJECT GUTENBERG EBOOK")
RE_BOOK = re.compile(r"^BOOK ([IVX]+)\s*$")
RE_CHAPTER = re.compile(r"^\s*([IVX]+)\.?\s*$")
RE_NOTE = re.compile(r"^ \((\d+)\) (.*)$")
RE_MARGIN = re.compile(r"^(.*\S) {2,}(\d+)\s*$")
RE_MARKER = re.compile(r"\(\d+\)")

ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50}

# The Gutenberg transcription's slips, as (the file's words, the words read). Each
# must occur exactly once in the body; the replacement is made on the raw line, before
# parsing. A name counts as misspelt where Dakyns spells it otherwise everywhere else.
ERRATA = [
    ("Agasis the Stymphalian", "Agasias the Stymphalian"),
    ("Arcadians and Archaeans", "Arcadians and Achaeans"),
    ("goods and chattles", "goods and chattels"),
    ("invasion of Greeze", "invasion of Greece"),
    ("site for manouvering", "site for manoeuvring"),
    ("both parites", "both parties"),
    ("any salutory course", "any salutary course"),
    ("In thir apprehension", "In their apprehension"),
    ("Thracian trumpeteer", "Thracian trumpeter"),
    ("avoid tramelling", "avoid trammelling"),
    ("fifteen parassangs", "fifteen parasangs"),
    ("a decree pased", "a decree passed"),
    ("about fourty-four miles", "about forty-four miles"),
    ("Hieronymous the Eleian", "Hieronymus the Eleian"),
    ("seeing the Hellene's conquering", "seeing the Hellenes conquering"),
    ("twelve parasang's distance", "twelve parasangs' distance"),
    ("Stymphalion, attended", "Stymphalian, attended"),
    ("After enojoying", "After enjoying"),
    ("circumstanecs", "circumstances"),
    ("Ochomenian", "Orchomenian"),
    ("Syenesis", "Syennesis"),
    ("Anixibius", "Anaxibius"),
    ("Asniaean", "Asinaean"),
    ("Heracliedes", "Heracleides"),
    ("Byzantim", "Byzantium"),
    ("Xenonphon", "Xenophon"),
    ("Helleens", "Hellenes"),
    ("Pesians", "Persians"),
    ("Lacedeamonians", "Lacedaemonians"),
    ("Heredotus", "Herodotus"),
    ("mysef", "myself"),
    ("proxmity", "proximity"),
    ("men of Thapascus", "men of Thapsacus"),
    # Words the transcription dropped, restored from the printed edition: Dakyns, The
    # Works of Xenophon, vol. I (Macmillan 1890), data/raw/dakyns_1890_vol1_ocr.txt.gz.
    # Each is an eye-skip between two like phrases; the page is the print's.
    ("five parasangs--to Issi, the last city",           # 1.4.1, p. 91
     "five parasangs--to the river Pyramus, which is about two hundred yards broad, "
     "and from the Pyramus two stages--fifteen parasangs--to Issi, the last city"),
    ("with some heavy infantry, and Nicomachus the Oetean",   # IV.6 (4.6.20), p. 199
     "with some heavy infantry, and Aristeas the Chian with some light troops, "
     "and Nicomachus the Oetean"),
    ("made it his business to see if any city",           # 7.1.33, p. 279
     "made it his business to go the round of Hellas to see if any city"),
]

# Where each section begins whose number the Gutenberg file prints on a line that
# does not begin with it: "book.chapter.section" -> the section's opening words in
# Dakyns (after ERRATA). Read against Brownson's Loeb translation (see the docstring).
# A section often begins mid-sentence in Dakyns, who joins and splits Xenophon's
# sentences; the number then goes before the clause that begins it.
SECTION_STARTS = {
    "1.1.5": "Moreover Cyrus's behaviour towards",
    "1.1.9": "A third army was",
    "1.2.6": "Crossing it, he marched",
    "1.2.15": "He ordered the Hellenes",
    "1.2.26": "and when the rest",
    "1.3.5": "But since you are",
    "1.3.11": "In my opinion, then,",
    "1.3.15": "he was followed by Clearchus",
    "1.3.20": "This resolution was carried,",
    "1.4.3": "There was a third",
    "1.4.11": "Thence he marched on",
    "1.4.16": "The men heard and",
    "1.5.3": "No one was lucky",
    "1.5.8": "As they seemed to",
    "1.5.12": "The same day Clearchus",
    "1.6.6": "He said that Cyrus",
    "1.6.10": "\"To this opinion,\" he",
    "1.7.4": "But I would like",
    "1.7.9": "Now the advice and",
    "1.7.15": "The trench was carried",
    "1.8.10": "And all along their",
    "1.8.16": "While he was still",
    "1.8.21": "Cyrus, seeing the Hellenes conquering",
    "1.8.27": "As Cyrus delivered the",
    "1.9.5": "In this courtly training",
    "1.9.13": "nor is it to",
    "1.9.19": "Or if he saw",
    "1.10.3": "The Milesian, who was",
    "1.10.8": "Thus it was that",
    "2.1.13": "Phalinus laughed when he",
    "2.1.20": "And Clearchus answered: \"So,",
    "2.2.3": "After this, when the",
    "2.2.10": "As soon as the",
    "2.2.16": "Clearchus hesitated to advance",
    "2.3.3": "Having carefully arranged the",
    "2.3.10": "So these led the way",
    "2.3.23": "But now that Cyrus",
    "2.4.7": "For my part, I",
    "2.4.13": "From this point they",
    "2.4.21": "Clearchus listened to the",
    "2.5.6": "I have come to",
    "2.5.11": "\"I coveted the friendship",
    "2.5.17": "I ask you, does",
    "2.5.24": "Throughout this speech he",
    "2.5.32": "Not long after that,",
    "2.5.39": "To this the Hellenes",
    "2.6.5": "Having got this money,",
    "2.6.11": "Accordingly, in any strait,",
    "2.6.17": "After enjoying that teacher's",
    "2.6.23": "Natural affection he clearly",
    "2.6.29": "When his fellow-generals were",
    "3.1.7": "and when he had returned home",
    "3.1.13": "The full meaning, however,",
    "3.1.21": "\"Now, however, that they",
    "3.1.27": "\"O most marvellous of",
    "3.1.34": "Thereupon Hieronymus the Eleian,",
    "3.1.42": "You know, I need",
    "3.2.2": "\"Fellow-soldiers, the present posture",
    "3.2.8": "\"Cleanor has spoken of",
    "3.2.11": "In the next place,",
    "3.2.16": "Nay, it is very",
    "3.2.22": "\"Or again, perhaps you",
    "3.2.26": "\"It seems to me",
    "3.2.31": "And you should pass",
    "3.2.37": "\"If any one has",
    "3.3.3": "The generals held council,",
    "3.3.10": "On the other hand,",
    "3.3.18": "Suppose, then, we investigate",
    "3.4.3": "When the Hellenes were",
    "3.4.10": "From this place they marched one stage of",
    "3.4.16": "and for the rest",
    "3.4.21": "The generals accordingly, having",
    "3.4.26": "wounding many, until they got the better",
    "3.4.39": "That Xenophon hesitated to",
    "3.4.47": "But Soteridas the Sicyonian",
    "3.5.4": "Cheirisophus and his men",
    "3.5.12": "and the wood and earth will prevent",
    "4.1.6": "At this stage of",
    "4.1.13": "for the pace of",
    "4.1.19": "As soon as they",
    "4.1.27": "Two or three heavy infantry soldiers",
    "4.2.6": "As a matter of",
    "4.2.13": "But now it struck",
    "4.2.20": "and as soon as",
    "4.2.28": "They were, moreover, excellent",
    "4.3.6": "but on their making the attempt",
    "4.3.10": "and while Xenophon was",
    "4.3.17": "and as they moved along the bank",
    "4.4.5": "This officer rode up",
    "4.4.12": "and it was not",
    "4.4.19": "When the generals heard",
    "4.5.5": "They spent the whole night in kindling fire",
    "4.5.12": "On the heels of",
    "4.5.19": "Xenophon and his party,",
    "4.5.26": "There were stores within",
    "4.6.2": "the headman guiding them through the snow",
    "4.6.11": "Well then, that part",
    "4.6.17": "\"And I,\" replied Xenophon,",
    "4.6.25": "Meanwhile the light division",
    "4.7.6": "and the distance to be traversed",
    "4.7.13": "And here a terrible",
    "4.7.24": "so he mounted his horse",
    "4.8.5": "\"No objection at all,\"",
    "4.8.11": "Again, if we advance",
    "4.8.27": "There was a mile",
    "5.1.4": "\"I have a friend,",
    "5.1.10": "And here is another",
    "5.1.16": "They also got a",
    "5.2.5": "But, finding that they",
    "5.2.12": "While they were thus employed",
    "5.2.19": "So outside the citadel",
    "5.2.27": "Thus they got off,",
    "5.3.3": "Here they halted ten",
    "5.3.7": "In the days of",
    "5.3.13": "Beside the temple stands",
    "5.4.10": "They replied: \"We can",
    "5.4.16": "Some of the Hellenes",
    "5.4.23": "on account of the enemy's active light troops",
    "5.4.30": "The Hellenes breakfasted and",
    "5.5.2": "Thence they came to",
    "5.5.10": "Now the Cotyorites are",
    "5.5.18": "Whereas some other folk,",
    "5.5.24": "Thereupon the ambassadors showed",
    "5.6.4": "\"If I bestow upon",
    "5.6.9": "\"But now, supposing you",
    "5.6.15": "but meanwhile a thought shaped itself",
    "5.6.20": "'Soldiers, we now see",
    "5.6.25": "No sooner had he",
    "5.6.30": "Now, for my part,",
    "5.6.36": "Thus the two who",
    "5.7.6": "I presume, sirs, you",
    "5.7.17": "\"These things took place",
    "5.7.24": "Just then some one",
    "5.7.30": "While those who stoned",
    "5.8.5": "When the man met",
    "5.8.13": "but when they refused",
    "5.8.21": "But I appeal to",
    "6.1.6": "and the Paphlagonians screamed out",
    "6.1.11": "After him the Mantineans",
    "6.1.23": "He also recalled to",
    "6.1.29": "But with your own",
    "6.1.33": "But,\" continued Cheirisophus, \"since",
    "6.2.4": "The soldiers held a",
    "6.2.10": "The language they held",
    "6.2.16": "In this way the",
    "6.3.5": "For a good while",
    "6.3.17": "Suppose the beleaguered Arcadians",
    "6.3.23": "At first the marvel",
    "6.4.3": "Now the haven of",
    "6.4.9": "It was on the",
    "6.4.13": "Thereupon the generals sacrificed,",
    "6.4.22": "But the soldiers, on",
    "6.5.7": "It was now about",
    "6.5.14": "Xenophon, with some ardour, retorted",
    "6.5.22": "After that the officers",
    "6.5.28": "Timasion with his cavalry",
    "6.6.2": "When the army stayed",
    "6.6.9": "But Cleander, goaded by",
    "6.6.15": "For my own part,",
    "6.6.28": "That was all I",
    "6.6.35": "After this the deputation",
    "7.1.6": "Xenophon answered:",
    "7.1.13": "Then Anaxibius summoned the",
    "7.1.19": "The Byzantines no sooner",
    "7.1.27": "We Athenians entered into",
    "7.1.33": "But while the soldiers",
    "7.1.39": "Cleander came, and this",
    "7.2.3": "But, as time dragged on",
    "7.2.15": "In this way he",
    "7.2.21": "The latter was in",
    "7.2.28": "\"Well! what did I",
    "7.2.34": "In answer to my",
    "7.3.3": "When they were met",
    "7.3.9": "And Seuthes answered: \"For",
    "7.3.16": "When they were at",
    "7.3.28": "Gnesippus, an Athenian, got",
    "7.3.33": "Seuthes himself got up",
    "7.3.40": "It was about midnight",
    "7.3.46": "Thereupon Seuthes went off,",
    "7.4.5": "Seuthes sent off some",
    "7.4.12": "After this, not many",
    "7.5.8": "Up to this date",
    "7.5.14": "Here was a rich",
    "7.6.3": "On hearing this Seuthes",
    "7.6.10": "so that, standing here",
    "7.6.16": "But you will tell",
    "7.6.24": "Try and recall the",
    "7.6.37": "And so it is,",
    "7.6.42": "When Heracleides heard these",
    "7.7.5": "We,\" he continued, \"before",
    "7.7.14": "\"if so,\" he added",
    "7.7.28": "To me it seems that to lose",
    "7.7.43": "However, if you have",
    "7.7.51": "The other answered: \"On",
    "7.8.8": "Thence they made their",
    "7.8.14": "The wall was eight",
}


def roman(s):
    total = 0
    for i, ch in enumerate(s):
        v = ROMAN[ch]
        if i + 1 < len(s) and ROMAN[s[i + 1]] > v:
            total -= v
        else:
            total += v
    return total


def download(dest):
    print("fetching", URL, file=sys.stderr)
    req = urllib.request.Request(URL, headers={"User-Agent": "anabasis-map fetch_text.py"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = resp.read()
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)


def body_lines(text):
    """The lines between the Gutenberg start and end markers, from the first BOOK
    heading on, with ERRATA applied. The header, the dedication and the preparer's
    note are dropped."""
    lines = [l.rstrip("\r") for l in text.split("\n")]
    start = next(i for i, l in enumerate(lines) if RE_START.match(l))
    end = next(i for i, l in enumerate(lines) if RE_END.match(l))
    lines = lines[start + 1:end]
    first = next(i for i, l in enumerate(lines) if RE_BOOK.match(l))
    lines = lines[first:]
    for wrong, right in ERRATA:
        hits = [i for i, l in enumerate(lines) if wrong in l]
        if len(hits) != 1 or lines[hits[0]].count(wrong) != 1:
            raise SystemExit(f"ERRATA: {wrong!r} occurs {sum(l.count(wrong) for l in lines)} times, not once")
        lines[hits[0]] = lines[hits[0]].replace(wrong, right)
    return lines


def blocks(lines):
    """Blank-line separated blocks, each a list of non-blank lines."""
    out, cur = [], []
    for l in lines:
        if l.strip():
            cur.append(l)
        elif cur:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def paragraph(block):
    """A body paragraph: join the wrapped lines, pull the marginal numbers out."""
    marks, pieces, offset = [], [], 0
    for i, line in enumerate(block):
        m = RE_MARGIN.match(line)
        if m:
            line = m.group(1)
            marks.append([int(m.group(2)), offset])
        piece = line.strip()
        pieces.append(piece)
        offset += len(piece) + 1
    text = " ".join(pieces)
    section = marks[0][0] if marks and marks[0][1] == 0 else None
    return {"section": section, "marks": marks, "text": text, "notes": []}


def note(block):
    m = RE_NOTE.match(block[0])
    pieces = [m.group(2).strip()] + [l.strip() for l in block[1:]]
    return {"n": int(m.group(1)), "text": " ".join(pieces)}


def continuation(block):
    """An unindented block inside a note: verse (every line short) keeps its line
    breaks as " / ", prose is joined."""
    lines = [l.strip() for l in block]
    verse = len(lines) > 1 and all(len(l) < 60 for l in lines)
    return (" / " if verse else " ").join(lines)


def is_heading(block):
    return len(block) == 1 and (RE_BOOK.match(block[0]) or RE_CHAPTER.match(block[0]))


def note_continuations(bs):
    """Indices of the blocks that continue a note: unindented blocks that stand
    between one note and the next with nothing else between, and carry neither a
    section number nor a note marker (a body paragraph between two notes cites the
    second, as in VII.3)."""
    out = set()
    for i, b in enumerate(bs):
        if not RE_NOTE.match(b[0]):
            continue
        j = i + 1
        while j < len(bs) and not RE_NOTE.match(bs[j][0]) and not is_heading(bs[j]) \
                and not any(RE_MARGIN.match(l) or RE_MARKER.search(l) for l in bs[j]):
            j += 1
        if j > i + 1 and j < len(bs) and RE_NOTE.match(bs[j][0]):
            out.update(range(i + 1, j))
    return out


def parse(text):
    books, warnings = [], []
    book = chapter = None
    bs = blocks(body_lines(text))
    cont = note_continuations(bs)
    last_note = None
    for i, block in enumerate(bs):
        first = block[0]
        if i in cont:
            last_note["text"] += " " + continuation(block)
            continue
        m = RE_BOOK.match(first)
        if m and len(block) == 1:
            book = {"n": roman(m.group(1)), "preamble": [], "chapters": []}
            books.append(book)
            chapter = None
            continue
        m = RE_CHAPTER.match(first)
        if m and len(block) == 1 and book is not None:
            chapter = {"n": roman(m.group(1)), "paragraphs": []}
            book["chapters"].append(chapter)
            continue
        if RE_NOTE.match(first):
            n = note(block)
            paras = chapter["paragraphs"] if chapter else []
            marker = f"({n['n']})"
            home = next((p for p in reversed(paras) if marker in p["text"]), None)
            if home is None:
                warnings.append(f"book {book['n']} ch {chapter['n'] if chapter else '-'}: "
                                f"note ({n['n']}) has no paragraph citing it; attached to the last")
                home = paras[-1]
            home["notes"].append(n)
            last_note = n
            continue
        if chapter is None:
            # indented, in parentheses: Dakyns' recap at the head of books II-VII
            book["preamble"].append(" ".join(l.strip() for l in block))
            continue
        chapter["paragraphs"].append(paragraph(block))
    return books, warnings


def drop_orphan_markers(books):
    """Remove each inline "(n)" whose chapter has no note n (the Gutenberg text lost
    it), with the space before it; the marks after it shift. Returns what was dropped."""
    dropped = []
    for b in books:
        for c in b["chapters"]:
            have = {n["n"] for p in c["paragraphs"] for n in p["notes"]}
            for p in c["paragraphs"]:
                while True:
                    m = next((m for m in re.finditer(r" \((\d+)\)", p["text"])
                              if int(m.group(1)) not in have), None)
                    if m is None:
                        break
                    a, z = m.span()
                    before = p["text"][max(0, a - 40):a].split(" ", 1)[-1]
                    p["text"] = p["text"][:a] + p["text"][z:]
                    p["marks"] = [[s, o - (z - a) if o > a else o] for s, o in p["marks"]]
                    dropped.append(f'{m.group(0).strip()} after "{before}" ({b["n"]}.{c["n"]})')
    return dropped


def reanchor(books):
    """Move each mark named in SECTION_STARTS to the words its section begins with,
    found exactly once between the neighbouring marks (possibly in an earlier
    paragraph); the rest stay at the start of the line they were printed on.
    Returns the number moved."""
    used = set()
    for b in books:
        for c in b["chapters"]:
            paras = c["paragraphs"]
            starts, text = [], ""
            for p in paras:
                starts.append(len(text))
                text += p["text"] + "\n"
            printed = [(s, starts[i] + o) for i, p in enumerate(paras) for s, o in p["marks"]]
            placed, prev = [], -1
            for j, (s, pos) in enumerate(printed):
                key = f'{b["n"]}.{c["n"]}.{s}'
                if key in SECTION_STARTS:
                    used.add(key)
                    phrase = SECTION_STARTS[key]
                    hi = printed[j + 1][1] if j + 1 < len(printed) else len(text)
                    hits = [m.start() + prev + 1 for m in re.finditer(re.escape(phrase), text[prev + 1:hi])]
                    if len(hits) != 1:
                        raise SystemExit(f"SECTION_STARTS {key}: {phrase!r} found {len(hits)} times "
                                         "between the neighbouring marks")
                    pos = hits[0]
                if pos <= prev:
                    raise SystemExit(f"section {key} placed before the section ahead of it")
                placed.append((s, pos))
                prev = pos
            for i, p in enumerate(paras):
                end = starts[i] + len(p["text"])
                p["marks"] = [[s, pos - starts[i]] for s, pos in placed if starts[i] <= pos < end]
                p["section"] = p["marks"][0][0] if p["marks"] and p["marks"][0][1] == 0 else None
    stale = sorted(set(SECTION_STARTS) - used)
    if stale:
        raise SystemExit(f"SECTION_STARTS names marks the file does not print: {stale}")
    return len(used)


def check(books):
    """Structural problems: numbering out of order, marks not increasing."""
    problems = []
    if [b["n"] for b in books] != list(range(1, len(books) + 1)):
        problems.append(f"books numbered {[b['n'] for b in books]}")
    for b in books:
        ns = [c["n"] for c in b["chapters"]]
        if ns != list(range(1, len(ns) + 1)):
            problems.append(f"book {b['n']}: chapters numbered {ns}")
        for c in b["chapters"]:
            secs = [s for p in c["paragraphs"] for s, _ in p["marks"]]
            if secs != sorted(secs) or len(secs) != len(set(secs)):
                problems.append(f"book {b['n']} ch {c['n']}: sections out of order {secs}")
            if not secs or secs[0] != 1:
                problems.append(f"book {b['n']} ch {c['n']}: no section 1 mark")
            notes = [n["n"] for p in c["paragraphs"] for n in p["notes"]]
            if notes != list(range(1, len(notes) + 1)):
                problems.append(f"book {b['n']} ch {c['n']}: notes numbered {notes}")
    return problems


def counts(books):
    paras = [p for b in books for c in b["chapters"] for p in c["paragraphs"]]
    return {
        "books": len(books),
        "chapters": sum(len(b["chapters"]) for b in books),
        "paragraphs": len(paras),
        "section_marks": sum(len(p["marks"]) for p in paras),
        "footnotes": sum(len(p["notes"]) for p in paras),
        "words": sum(len(p["text"].split()) for p in paras),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--download", action="store_true", help="fetch the raw file from Project Gutenberg first")
    ap.add_argument("--raw", type=pathlib.Path, default=RAW)
    ap.add_argument("--out", type=pathlib.Path, default=OUT)
    args = ap.parse_args()

    if args.download or not args.raw.exists():
        download(args.raw)
    raw = args.raw.read_bytes()
    books, warnings = parse(raw.decode("utf-8"))
    dropped = drop_orphan_markers(books)
    moved = reanchor(books)
    for w in warnings:
        print("warning:", w, file=sys.stderr)
    problems = check(books)
    if problems:
        print(f"{len(problems)} problem(s):", file=sys.stderr)
        for p in problems:
            print("  -", p, file=sys.stderr)
        return 1

    doc = {
        "meta": {
            "title": "Anabasis",
            "author": "Xenophon",
            "translator": "H. G. Dakyns",
            "source": f"Project Gutenberg eBook #{EBOOK}, plain text",
            "source_url": URL,
            "fetched": FETCHED,
            "raw_file": str(args.raw.relative_to(ROOT)) if args.raw.is_relative_to(ROOT) else str(args.raw),
            "raw_sha256": hashlib.sha256(raw).hexdigest(),
            "license": "The translation is in the public domain. The Project Gutenberg header and "
                       "footer are stripped and the Project Gutenberg trademark is not used.",
            "notes": [
                "Section numbers are the standard sections whose numbers the Gutenberg text "
                "prints in its margin, kept in `marks` as [section, character offset in `text` "
                "of the words the section begins with]. The file prints a number beside a line "
                f"near that place; the {moved} that do not begin their line were placed by "
                "`SECTION_STARTS` in scripts/fetch_text.py, read against Brownson's Loeb "
                "translation (Perseus). `section` repeats the first mark only when the "
                "paragraph begins with it.",
                "Footnotes are Dakyns', numbered per chapter, attached to the paragraph that "
                "cites them with an inline (n); unindented blocks between two notes continue "
                "the first. Dropped, as a marker whose note the Gutenberg text lost: "
                + "; ".join(dropped) + ".",
                "Words in braces are the Gutenberg preparer's transliterations of Greek.",
                f"The Gutenberg transcription's evident slips are corrected ({len(ERRATA)}, "
                "`ERRATA` in scripts/fetch_text.py), the words it dropped restored from "
                "the printed edition (Macmillan 1890); Dakyns' own spellings are kept.",
                "Books II-VII open with Dakyns' recap of the story so far, kept as `preamble`.",
            ],
            "counts": counts(books),
        },
        "books": books,
    }
    args.out.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n")
    c = doc["meta"]["counts"]
    print(f"wrote {args.out.relative_to(ROOT) if args.out.is_relative_to(ROOT) else args.out}  "
          f"{c['books']} books, {c['chapters']} chapters, {c['paragraphs']} paragraphs, "
          f"{c['section_marks']} section marks, {c['footnotes']} footnotes, {c['words']} words")
    return 0


if __name__ == "__main__":
    sys.exit(main())
