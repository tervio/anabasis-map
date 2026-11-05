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
    the note before them. A note the Gutenberg file lost is restored from the printed
    edition by `LOST_NOTES` (one: "(3)" after Cleanor in II.5, "Of Orchomenus in
    Arcadia.", p. 138 of the print); an inline marker with no note in the file or in
    that table is dropped, and no note is invented.
  * Text in braces is the Gutenberg preparer's transliteration of Greek words; the
    text page prints it in italics, without the braces.
  * `ERRATA` corrects the Gutenberg transcription's evident slips (a misspelt word or
    name that Dakyns spells right elsewhere, or words the transcription dropped, which
    the printed edition of 1890 has), each a phrase that must occur exactly once in the
    file. Dakyns' own spellings and inconsistencies are kept. Wave 12's task I collated
    the whole text, preambles and footnotes, with the OCR of that print
    (data/raw/dakyns_1890_vol1_ocr.txt.gz) and added every omission and misreading the
    print shows clearly; docs/COLLATION.md lists them and what was left alone (words
    the file adds, the preparer's cuts in the notes, spelling conventions, OCR noise).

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
    # Words the eye skipped, restored from the print (Wave 12, task I; docs/COLLATION.md):
    ("campaign, along with", "campaign, along with the"),   # 1.1.9, p. 81
    ("that Cyrus received", "that Cyrus had received"),   # 1.2.10, p. 84
    ("a penalty on", "a penalty on me for"),   # 1.3.5, p. 89
    ("no profit whatsoever", "no profit whatsoever either"),   # 1.3.11, p. 89
    ("may vouchsafe to", "may vouchsafe to give"),   # 1.3.15, p. 90
    ("is stocked with", "is stocked with large"),   # 1.4.8, p. 93
    ("crossing, we shall", "crossing, we shall all"),   # 1.4.11, p. 94
    ("present serving the", "present serving with the"),   # 1.5.12, p. 98
    ("welcome him as", "welcome him on arrival as"),   # 1.6.1, p. 99
    ('plot against me?"--"I must needs',   # 1.6.6, p. 100
     'plot against me?"--"No injury," Orontas replied. And Cyrus asked once more: '
     '"You plead guilty to having sinned against me?"--"I must needs'),
    ("held the right", "held the right of the"),   # 1.8.1, p. 105
    ("lord the king. Now, I counsel",   # 2.3.17, p. 127
     "lord the king. On hearing my proposals, he promised me to deliberate, and he "
     "bade me come, to ask you for what cause you marched against him. Now, I counsel"),
    ("the bridge in spite of all, and there was no",   # 2.4.21, p. 132
     "the bridge in spite of all; but nothing happened, and there was no"),
    ("the vanguard came to a standstill, just so often",   # 2.4.21, p. 132
     "he marched and from time to time he halted. But every time the vanguard came to "
     "a standstill, just so often"),
    ("Clearchus accordingly resolved to bring",   # 2.5.1, p. 133
     "Clearchus accordingly resolved to seek an interview with Tissaphernes, and if "
     "possible to bring"),
    ("as to the intended attack upon the king. Then,",   # 3.1.7, p. 147
     "as to the intended attack upon the king. However, when they reached Cilicia, it "
     "was pretty plain to all that the expedition was really against the king. Then,"),
    ("of brigades or", "of brigades or of"),   # 3.1.34, p. 151
    ("soldiers and speak", "soldiers and to speak"),   # 3.1.34, p. 151
    ("confusion that ensues. Or, supposing",   # 3.4.16, p. 166
     "confusion that ensues; and once thrown into disorder that arm is practically "
     "useless. Or, supposing"),
    ("a passage by", "a passage by a"),   # 3.4.21, p. 167
    ("Tissaphernes overtook them,",   # 3.4.26, p. 168
     "Tissaphernes with his force overtook them,"),
    ("peltasts to the", "the peltasts to the"),   # 3.4.34, p. 169
    ("is much better", "is much better then"),   # 4.6.11, p. 198
    ("who are addicted", "who are most addicted"),   # 4.6.11, p. 198
    ("summons to his neighbour, Aristonymous,",   # 4.7.6, p. 201
     "summons to his next neighbour, Aristonymus,"),
    ("receive them opposite", "receive them immediately opposite"),   # 4.8.1, p. 204
    ("claiming to be", "claiming to be the"),   # 5.2.12, p. 215
    ("of the citadel", "of the gates leading to the citadel"),   # 5.2.19, p. 216
    ("will you in", "will you in your"),   # 5.4.1, p. 220
    ("seers at last", "seers at last all"),   # 5.5.2, p. 225
    ("face with rivers,", "face with the rivers,"),   # 5.6.9, p. 229
    ("front and another", "front and another host"),   # 5.6.9, p. 229
    ("force split into", "force split into little"),   # 5.6.30, p. 234
    ("perishing unjustly without", "perishing unjustly without even"),   # 5.7.24, p. 239
    ("process. But with", "process. But with regard to"),   # 6.1.29, p. 249
    ("But Cleander, goaded", "But Cleander, goaded on"),   # 6.6.9, p. 268
    ("army betake itself", "army should betake itself"),   # 7.1.13, p. 276
    ("the inmates of", "the inmates of the"),   # 7.4.12, p. 296
    ("you did, you", "you did, you would"),   # 7.5.1, p. 298
    ("Instead of setting", "Instead of setting to"),   # 7.6.10, p. 302
    ("the barbarian; who, lastly,",   # 7.6.31, p. 305
     "the barbarian; who, lastly, to save you from becoming the foes of your own "
     "countrymen,"),
    ("to-day you are", "to-day you are a"),   # 7.7.5, p. 308
    ("delivered the army", "delivered over the army"),   # 7.7.5, p. 308
    # Words the transcription misread or changed where the print is legible (task I):
    ("brought slanderous accusations", "brought slanderous accusation"),   # 1.1.1, p. 79
    ("join him in", "join him on"),   # 1.1.9, p. 81
    ("while the Megarion", "while the Megarian"),   # 1.2.1, p. 82
    ("Sosis the Syracusian", "Sosis the Syracusan"),   # 1.2.6, p. 83
    ("troops of horses", "troops of horse"),   # 1.2.15, p. 85
    ("the pass on", "the pass in"),   # 1.3.15, p. 90
    ("for they only take short", "for they take only short"),   # 1.5.3, p. 96
    ("two Attic choeneces", "two Attic choenices"),   # 1.5.3, p. 96
    ("satisfied the expectations", "satisfied the expectation"),   # 1.7.4, p. 102
    ("Cyrus, and cuirasses", "Cyrus, and cuisses"),   # 1.8.1, p. 105
    ("above the plain.", "over the plain."),   # 1.8.1, p. 105
    ("necessary rider along", "necessary order along"),   # 1.8.21, p. 108
    ("that Artapes, the trustiest among his",   # 1.8.27, p. 109
     "that Artapates, the trustiest esquire among his"),
    ("wand-wearers, when he saw", "wand-bearers, when he saw"),   # 1.8.27, p. 109
    ("may live along", "may live long"),   # 1.9.5, p. 110
    ("bestow them upon", "bestow them on"),   # 1.9.19, p. 112
    ("receive in turn", "receive in return"),   # 2.1.9, p. 119
    ("you honour of", "you honour in"),   # 2.1.13, p. 120
    ("agreeable to us", "agreeable to our"),   # 2.2.3, p. 122
    ("which are also among the trustiest", "which also are among the trustiest"),   # 2.3.17, p. 127
    ("good thing on", "good thing in"),   # 2.3.17, p. 127
    ("we known nothing", "we know nothing"),   # 2.5.6, p. 134
    ("such service we will render you", "such service will we render you"),   # 2.5.11, p. 135
    ("with kindliest expression,", "with kindliest expressions,"),   # 2.5.24, p. 137
    ("party gathering provisions.", "party getting provisions."),   # 2.5.32, p. 138
    ("to swear to us that you have the same",   # 2.5.39, p. 138
     "to swear to us you would have the same"),
    ("A good solder!", "A good soldier!"),   # 2.6.5, p. 140
    ("his solders by", "his soldiers by"),   # 2.6.23, p. 143
    ("my friendship with", "any friendship with"),   # 3.1.1, p. 146
    ("horse only equal ten thousand men",   # 3.2.16, p. 156
     "horse equal only the ten thousand men"),
    ("steadily at who", "steadily at whom"),   # 3.2.16, p. 156
    ("more vigilant ever", "more vigilant even"),   # 3.2.26, p. 158
    ("a result of", "the result of"),   # 3.4.16, p. 166
    ("up a squadron", "up a division"),   # 3.4.26, p. 168
    ("you go to", "you go at"),   # 3.4.39, p. 170
    ("the shouts of", "the shouts from"),   # 3.4.39, p. 170
    ("the answering shouts", "the answering shout"),   # 3.4.39, p. 170
    ("that this race", "that the race"),   # 3.4.39, p. 170
    ("the mountains must", "the mountains might"),   # 3.5.17, p. 174
    ("hurry. Under the", "hurry. Under these"),   # 4.1.13, p. 177
    ('"whereby," he said, "we were forced',   # 4.1.19, p. 177
     '"whereby," said he, "we were forced'),
    ("favourable in the", "favourable at the"),   # 4.3.6, p. 184
    ("out the libation,", "out the libations,"),   # 4.3.10, p. 185
    ("began kindling fire", "began kindling fires"),   # 4.4.12, p. 190
    ("late-comers near the", "late-comers near their"),   # 4.5.5, p. 192
    ("run upon the", "ran upon the"),   # 4.5.12, p. 193
    ("reposing in such", "reposing in the same"),   # 4.5.19, p. 194
    ("march forward, and", "march forwards, and"),   # 4.5.19, p. 194
    ("or sacks around", "or sacks round"),   # 4.5.33, p. 196
    ("commenced to march,", "commenced the march,"),   # 4.6.1, p. 196
    ("assailants are at", "assailants are on"),   # 4.6.11, p. 198
    ("watch-fires blazing throughout", "watch-fires blazing through"),   # 4.6.17, p. 199
    ("whereupon Cheirisophus halted", "whereupon Cheirisophus hailed"),   # 4.7.1, p. 200
    ("attempt to pass it by they roll", "attempt to pass by it they roll"),   # 4.7.1, p. 200
    ("Stymphalian, and Aristonymous", "Stymphalian, and Aristonymus"),   # 4.7.6, p. 201
    ("the meantime Aristonymous", "the meantime Aristonymus"),   # 4.7.6, p. 201
    ("and Xenophon, in", "and Xenophon, with"),   # 4.7.19, p. 203
    ("is with not", "is with no"),   # 4.8.5, p. 205
    ("good as market", "good a market"),   # 4.8.5, p. 205
    ("Aeschines, an Arcarnanian,", "Aeschines, an Acarnanian,"),   # 4.8.16, p. 207
    ("lay plots for", "lay plots against"),   # 5.1.4, p. 211
    ("should try to", "should try and"),   # 5.1.10, p. 212
    ("one occasion Cleanetus", "one occasion Cleaenetus"),   # 5.1.16, p. 213
    ("severally depend on.", "severally depend upon."),   # 5.2.19, p. 216
    ("which the solders", "which the soldiers"),   # 5.3.1, p. 217
    ("him Timesitheus the", "them Timesitheus the"),   # 5.4.1, p. 220
    ("with their barbarians", "with the barbarians"),   # 5.4.16, p. 222
    ("fain have laid", "fain have lain"),   # 5.4.30, p. 224
    ("charges Xenophon, on", "charges Xenophon, in"),   # 5.5.10, p. 226
    ("provide us with the best market", "afford us the best market"),   # 5.5.18, p. 226
    ("fighting will evolve", "fighting will devolve"),   # 5.6.4, p. 229
    ("assembly and have", "assembly and say"),   # 5.6.36, p. 235
    ("policy with regards", "policy with regard"),   # 5.7.6, p. 236
    ("you, and you,", "you, when you,"),   # 5.8.5, p. 242
    ("up on the day", "up in the day"),   # 5.8.21, p. 244
    ("the risk of perhaps", "the risk of losing perhaps"),   # 6.1.17, p. 248
    ("losing such reputation has he had", "such reputation as he had"),   # 6.1.17, p. 248
    ("straights, and, not", "straits, and, not"),   # 6.1.17, p. 248
    ("into a rage because", "in a rage because"),   # 6.1.29, p. 250
    ("nearly at the", "nearly at a"),   # 6.2.16, p. 254
    ("their road somewither,", "their road somewhither,"),   # 6.3.10, p. 256
    ("that had already", "that had lately"),   # 6.3.10, p. 256
    ("were exceedingly wise,", "were exceeding wise,"),   # 6.3.17, p. 257
    ("Byzantium and Heraclea.", "Byzantium and Heracleia."),   # 6.4.3, p. 258
    ("form a city.", "found a city."),   # 6.4.3, p. 259
    ("or subsistence, but", "of subsistence, but"),   # 6.4.3, p. 259
    ("but meanwhile, I can see for myself that",   # 6.4.13, p. 261
     "but meanwhile, as I can see for myself,"),
    ("fled for the", "fled for their"),   # 6.4.22, p. 262
    ("expedition into the", "excursion into the"),   # 6.6.2, p. 268
    ("this point Agasias", "that point Agasias"),   # 6.6.21, p. 270
    ("them that he", "him that he"),   # 7.1.1, p. 274
    ("you only chose,", "you only choose,"),   # 7.1.19, p. 277
    ("Byzantium, where we are now, was", "Byzantium, where we now are, was"),   # 7.1.27, p. 278
    ("well; but of", "well; but if"),   # 7.1.27, p. 278
    ("distribution, and began", "distribution, and proceeded"),   # 7.1.33, p. 279
    ("set out concocting", "set about concocting"),   # 7.2.3, p. 281
    ("from the necessities", "from the necessaries"),   # 7.2.15, p. 283
    ("afternoon he would", "afternoon he should"),   # 7.2.15, p. 283
    ("position thus being a mystery", "position being thus a mystery"),   # 7.2.15, p. 283
    ("getting to that", "getting to the"),   # 7.3.3, p. 287
    ("drink you shall", "drink you will"),   # 7.3.9, p. 288
    ("was given for", "was given to"),   # 7.3.9, p. 288
    ("whatever he askes", "whatever he asks"),   # 7.3.16, p. 289
    ("you have it", "you gave it"),   # 7.3.16, p. 289
    ("a good three-quarters", "a good three-quartern"),   # 7.3.21, p. 290
    ("side there were", "side there was"),   # 7.4.5, p. 295
    ("to die on", "to die in"),   # 7.4.5, p. 295
    ("old men abide", "old men bide"),   # 7.4.18, p. 297
    ("troops. He could", "troops. He would"),   # 7.6.1, p. 300
    ("greatest zeal on", "greatest zeal in"),   # 7.6.10, p. 302
    ("beg you, while", "beg you, whilst"),   # 7.6.31, p. 305
    ("friends, since this", "friends, since that"),   # 7.7.14, p. 309
    ("a king, then", "a king, than"),   # 7.7.28, p. 311
    ("see whose who", "see those who"),   # 7.7.43, p. 313
    ("this much has", "thus much has"),   # 7.7.51, p. 314
    ("in the Lycium.", "in the Lyceum."),   # 7.8.1, p. 315
    ("with their shouting", "with their shoutings"),   # 7.8.14, p. 317
    ("square and proceed", "square and proceeded"),   # 7.8.14, p. 317
    ("the Stymphalian, the", "of Stymphalus, the"),   # 7.8.14, p. 317
    # The same in Dakyns' footnotes (task I):
    ("and the Scholiast both think that", "and the Scholiast both suppose that"),   # 1.4.11, p. 93
    ("inspecting the innards of", "inspecting the inwards of"),   # 1.8.16, p. 106
    ("service of Darios,", "service of Darius,"),   # 1.8.27, p. 108
    ("a history on Persian", "a history of Persian"),   # 1.8.27, p. 108
    ("Prof. Jowlett's", "Prof. Jowett's"),   # 2.6.23, p. 142
    ('xvii. 541: "Even as she', 'xvii. 541: "Even so she'),   # 3.2.11, p. 154
    ("Larissa, on the side of", "Larissa, on the site of"),   # 3.4.3, p. 164
    ("In the passage above I have", "In the above passage I have"),   # 3.4.21, p. 167
    ("the story how they have found themselves able",   # 4.3.6, p. 184
     "the story how they had found themselves able"),
    ("to walk cross the river", "to walk across the river"),   # 4.3.6, p. 184
    ("were probably included", "were perhaps included"),   # 4.8.11, p. 206
    ("chap. vi.. 161,", "chap. vii. 161,"),   # 6.1.6, p. 246
    ("possibly at Declus", "possibly at Delcus"),   # 7.1.33, p. 279
    ("could be 'magidised'", "could be 'magadised'"),   # 7.3.33, p. 291
    ("rugged Salmudesian jaw", "rugged Salmydesian jaw"),   # 7.5.14, p. 299
    ("Arbacus, of Media", "Arbacas, of Media"),   # 7.8.20, p. 318
    # Three misreadings task I left out because seed_legs.py cites the words; applied with
    # the find phrases changed to the print's words (2026-11-05, the owner's answer):
    ("Cilician queen to", "Cilician queen into"),   # 1.2.15, p. 85
    ("provisioned themselves. Thence", "provisioned themselves. Hence"),   # 1.5.3, p. 96
    ("From that place", "From this place"),   # 7.8.1, p. 315
    # Words the transcription added that the print lacks, class (c) of docs/COLLATION.md,
    # removed on the owner's answer (2026-11-05); each read in the OCR, Dakyns' own idiom:
    ("return home against", "return against"),   # 1.3.15, p. 90
    ("undertook to the", "undertook the"),   # 1.7.1, p. 101
    ("were once more", "were more"),   # 1.7.4, p. 102
    ("asking him whether", "asking whether"),   # 1.8.10, p. 106
    ("doors. Not long after", "doors. Not long after,"),   # 2.5.32, p. 137
    ("that, at one and the same", "at one and the same"),   # 2.5.32, p. 137
    ("give us the", "give the"),   # 2.5.39, p. 139
    ("least to die", "least die"),   # 3.2.2, p. 153
    ("right that you", "right you"),   # 3.2.16, p. 155
    ("next day was", "next was"),   # 3.4.16, p. 166
    ("yet on the", "yet the"),   # 3.4.34, p. 169
    ("is a fearful", "is fearful"),   # 4.6.11, p. 198
    ('he, "that this', 'he, "this'),   # 4.8.1, p. 204
    ("removed from the Hellenic", "removed from Hellenic"),   # 5.4.30, p. 224
    ("and for me.", "and me."),   # 5.6.25, p. 233
    ("went on their", "went their"),   # 6.1.11, p. 247
    ("he had beheld", "he beheld"),   # 6.1.17, p. 248
    ("too late. Returning", "late. Returning"),   # 6.5.28, p. 267
    ("was the same man", "was the man"),   # 6.6.2, p. 268
    ("of it all,", "of all,"),   # 7.2.28, p. 285
    ("as seemed to him", "as seemed him"),   # 7.3.21, p. 290
    ("But the next day Seuthes", "But next day Seuthes"),   # 7.4.1, p. 294
    ("them to pluck", "them pluck"),   # 7.4.12, p. 296
    ("of the Maesades,", "of Maesades,"),   # 7.5.1, p. 298
    ("you have won this", "you won this"),   # 7.7.5, p. 308
    ("whole army under the", "whole army under"),   # 7.8.20, p. 318
]

# Footnotes the Gutenberg file lost, restored from the printed edition (Macmillan 1890,
# data/raw/dakyns_1890_vol1_ocr.txt.gz): (book, chapter, the note's number in the file's
# per-chapter numbering, its text). Each must answer an inline marker the file prints
# and no note of the file carries.
LOST_NOTES = [
    (2, 5, 3, "Of Orchomenus in Arcadia."),   # after "Cleanor the Orchomenian", 2.5.37, p. 138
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
    "2.5.32": "Not long after,",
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
    "6.1.29": "But with regard to your own",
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
    "6.6.9": "But Cleander, goaded on by",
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


def restore_lost_notes(books):
    """Attach each note of `LOST_NOTES` to the paragraph that prints its marker, in
    number order among the paragraph's notes. Returns what was restored."""
    restored = []
    for bn, cn, n, text in LOST_NOTES:
        chapter = books[bn - 1]["chapters"][cn - 1]
        if any(x["n"] == n for p in chapter["paragraphs"] for x in p["notes"]):
            raise SystemExit(f"LOST_NOTES: {bn}.{cn} already has a note ({n})")
        homes = [p for p in chapter["paragraphs"] if f"({n})" in p["text"]]
        if len(homes) != 1:
            raise SystemExit(f"LOST_NOTES: marker ({n}) printed {len(homes)} times in {bn}.{cn}")
        homes[0]["notes"].append({"n": n, "text": text})
        homes[0]["notes"].sort(key=lambda x: x["n"])
        restored.append(f"({n}) in {bn}.{cn}")
    return restored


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
    restored = restore_lost_notes(books)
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
                "the first. "
                + ("Restored from the printed edition, a note the Gutenberg text lost: "
                   + "; ".join(restored) + ". " if restored else "")
                + ("Dropped, as a marker whose note the Gutenberg text lost: "
                   + "; ".join(dropped) + "." if dropped else
                   "Every inline marker has its note."),
                "Words in braces are the Gutenberg preparer's transliterations of Greek.",
                f"The Gutenberg transcription's evident slips are corrected ({len(ERRATA)}, "
                "`ERRATA` in scripts/fetch_text.py), the words it dropped or misread restored "
                "from the printed edition (Macmillan 1890), collated in full in "
                "docs/COLLATION.md; Dakyns' own spellings are kept.",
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
