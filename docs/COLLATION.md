# The Gutenberg text collated with the printed Dakyns

Wave 12, task I (`docs/ROADMAP.md`, "Wave 12: research for the first revision, in the
cloud"). The owner's rule is that the Gutenberg transcription's quirks do not show in
the outputs. This document collates the whole *Anabasis* as the parser gives it
(`data/anabasis_dakyns.json`: `data/raw/pg1170.txt` with the `ERRATA` of
`scripts/fetch_text.py` applied), every book, the six preambles and Dakyns' footnotes,
against the OCR of the printed edition the transcription was made from, classifies every
difference, and puts each omission and misreading the print shows clearly into `ERRATA`.
Compiled 2026-11-05 in a cloud session.

Contents: [Summary](#summary) · [Method](#method) · [Counts](#counts) ·
[The volume's own errata](#the-volumes-own-errata) · [The body: (a)](#a-words-the-print-has-and-gutenberg-lacks) ·
[(b)](#b-words-gutenberg-misreads-where-the-print-is-legible) · [(c)](#c-words-gutenberg-has-and-the-print-lacks) ·
[The footnotes](#the-footnotes) · [(d) and (e)](#d-conventions-and-e-ocr-noise) ·
[The lost footnote](#the-lost-footnote-3-after-cleanor) · [What changed](#what-changed) ·
[Sources looked at](#sources-looked-at) · [Blockers and questions for the local session](#blockers-and-questions-for-the-local-session)

## Summary

- **The transcription is less faithful than the three known eye-skips suggested.** In
  the body of the text the print has 44 passages with words Gutenberg lacks (a) and 128
  where Gutenberg reads otherwise (b). Seven of the (a) are eye-skips of a clause or a
  sentence between two like phrases (1.6.6 Orontas' answer, 2.3.17, 2.4.21 twice, 2.5.1,
  3.1.7, 3.4.16, 7.6.31); the rest are single words dropped ("had", "the", "all",
  "either", "even") and, in (b), words changed: prepositions ("on" for "in"), number
  ("horses" for "horse"), tense ("run" for "ran"), word order ("only take" for "take
  only"), synonyms ("provide" for "afford", "began" for "proceeded", "squadron" for
  "division"), plain typos ("solders", "somewither", "askes") and names ("Aristonymous",
  "Artapes", "Arcarnanian", "Cleanetus", "Syracusian").
- **161 of the 172 are applied** (162 `ERRATA` lines; one transposition spans two raw
  lines), with 16 more inside Dakyns' footnotes: 178 new entries, `ERRATA` now 214.
- **The Gutenberg preparer worked from this print with its own errata applied.** The
  volume prints a list of Errata in its front matter; all twelve Anabasis entries are in
  the Gutenberg text, and eight of the collation's (a) and (b) are exactly those entries
  (the print's "two" for "officers", "Myriandrus", "Demaratus", "now", "Spartan", "three
  stages of ten parasangs", "Maryandynians", "Selymbria"). They are Dakyns' own
  corrections, so the Gutenberg reading stands and nothing is applied there.
- **Three print readings are left out because they would break a `find` phrase** of
  `scripts/seed_legs.py` (1.2.15 "into her own country", 1.5.3 "Hence", 7.8.1 "From this
  place"); they are listed for the local session.
- **25 places where Gutenberg has a word the print lacks (c)** are reported, not applied,
  as the spec asks; each is an addition of the typist's ("return home", "were once more",
  "The next day was a day"), and the ready-made `ERRATA` lines are given below if the
  owner wants them.
- **Dakyns' footnotes in Gutenberg are an abridgement.** The print has over 300 notes
  (315 counted by their marks) where Gutenberg has 158; the preparer dropped whole notes and cut the rest, taking out
  the page cross-references to the 1890 volume, the Greek, the sterling values, the
  textual readings and many bibliographic references: 182 cuts, about 4,000 words. Inside
  the text the preparer kept, 16 slips are corrected; the cuts are listed and not
  restored, a decision for the owner.
- **The lost footnote is found:** "(3)" after "Cleanor the Orchomenian" (2.5.37) is "Of
  Orchomenus in Arcadia.", p. 138. It is restored by a new `LOST_NOTES` table in the
  parser; the text now has 158 footnotes and no orphan marker.
- The build and `scripts/seed_legs.py --report` pass; six spellings the print restores
  needed the name index's tables (Heracleia, Syracusan, Lyceum, Aristonymus, Artapates,
  Cleaenetus); the build ran twice with no diff.

**For the owner:** approve the 178 errata and the restored note; decide the 25 (c)
(the lines are ready), the three left out for `find` phrases, the Selymbria note
(nb16), and whether any of the preparer's cuts in the notes should come back.

## Method

**The two texts.** The Gutenberg side is `data/anabasis_dakyns.json` as the parser
wrote it from `data/raw/pg1170.txt` (SHA-256 `48785a24…`) before this task, with the 36
`ERRATA` then in force. The print is `data/raw/dakyns_1890_vol1_ocr.txt.gz` (the OCR of
the Cornell scan of *The Works of Xenophon*, vol. I, Macmillan 1890; SHA-256 of the text
`08430085…`), lines 10,348 to 21,378, pp. 79–318. No other text was needed.

**Pages, heads and notes of the print.** The OCR was cut into pages at the running heads:
a line after two blank lines that is mostly capitals, carries `ANABASIS`, a brace of the
side date, `§` or `BOOK`, together with any head fragments standing alone right after
it. The pages were numbered from 79, an even page carrying `ANABASIS—BK.` and an odd one
the chapter title, the number read off the head where the OCR has it (with its usual
confusions: `i`/`l` for 1, `o` for 0, `S` for 5, `g` for 9) and parity checked; the two
folding maps are unnumbered and not counted. The result runs from p. 79 to p. 318 with no
gap and checks against the pages already cited in `ERRATA` (pp. 91, 199, 279). On each
page the footnotes were split off at the first block, after the first, that opens with a
footnote mark (`1`, `^`, `'`, `*` and the like followed by two spaces; a bare `"` is a
speech, not a mark). A footnote the splitter missed lands in the body stream, where the
alignment shows it as an insertion; those were read and put back with the notes.

**Normalising and aligning.** Both sides were tokenised on white space and dashes; each
token compared by a key of its lower-case letters and digits only, so that quotation
marks, `--` against `—`, punctuation, ligatures and hyphenation do not count; the print's
end-of-line hyphens were joined first, Gutenberg's inline note markers `(n)` and its
transliterations in braces dropped. Each book was aligned as one token sequence with
Python's `difflib.SequenceMatcher` (no junk heuristic): the body and preamble of each
book against the print's body, the notes of each book against the print's notes. That
gave 807 differences (487 in the body, 320 in the notes).

**Classifying.** Each difference was put in one class:
(a) words the print has and Gutenberg lacks; (b) a word Gutenberg misreads where the print
is legible (a changed word, number, order or name, and a replacement that drops one word
and adds another); (c) words Gutenberg has and the print lacks; (d) spelling or
punctuation conventions that change no sense; (e) OCR noise; and, for completeness, (n)
the print's layout read as text (chapter numerals, side dates, the map plates, footnotes
printed into the body stream). A first pass set aside as (e) every one-for-one
replacement whose print word is near the Gutenberg word and occurs nowhere in the
Gutenberg text (`hopHtes`, `Oleander`); that bin was then read by eye and the real words
and names in it (cuisses, Syracusan, Acarnanian, Heracleia, Lyceum, hailed…) moved out.
Every other difference was read in both texts by eye. Where the print's word could be an
OCR confusion of the Gutenberg word (`dashed` for `clashed`, `hira` for `him`, `Dames`
for `Dernes`), it is (e) and Gutenberg stands. Finally every (a) and (b) was checked
against the volume's list of Errata (below).

**Sections and pages.** A section is the mark in force at the place, the convention of
`common.TextIndex` and of every citation in the dataset (the mark printed at or before
the place in its chapter); since the Gutenberg file prints only 274 of the 1,470 section
numbers, it is the section *at or before*, not always the standard section the words
belong to. The page is the print's.

**Errata.** Each erratum is the Gutenberg file's words as they stand on one line of
`data/raw/pg1170.txt` (unique in the file at its turn) and the print's words, with the
section and page in a comment; where a difference spans a line break, the erratum takes
the side of the break that holds the change (two lines in one case, b83). Dakyns' own
spellings and inconsistencies are kept: where the print itself is inconsistent (Heraclea
and Heracleia, Damaratus in 7.8.17), the erratum restores the print's spelling at that
place only. The scripts used are not committed (they are scaffolding, like E's).

## Counts

| class | body and preambles | footnotes | applied |
| --- | --- | --- | --- |
| (a) words the print has, Gutenberg lacks | 44 | 182 cuts (the preparer's abridgement) | 43 in the body (one is the volume's own erratum); none of the cuts |
| (b) misreadings where the print is legible | 128 | 17 | 118 in the body (7 are the volume's errata, 3 would break `find` phrases); 16 in the notes |
| (c) words Gutenberg has, the print lacks | 25 | 3 | none (reported; ready lines below) |
| (d) conventions that change no sense | 48 | 24 | none |
| (e) OCR noise | 157 | 90 | none |
| (n) the print's layout read as text | 69 | 4 | none |
| **all** | **471** | **320** | **177 differences, 178 lines** |

(A transposition or a replacement that the aligner splits into two neighbouring
operations is counted once; the 487 body operations are 471 differences.)

## The volume's own errata

The front matter of the volume, after the list of maps and before the Introductory
Remarks (OCR lines 463–491), prints a list of Errata. Its Anabasis entries are:

| page | the list says | in Gutenberg | in this collation |
| --- | --- | --- | --- |
| 81 | for "two" read "officers" | officers | b3, not applied |
| 92 | for "Myriandrus" read "Myriandus" | Myriandus | b9, not applied |
| 105 | in a note, for "justicatives" read "justificatives" | justificatives | (e) |
| 117 | for "Demaratus" read "Damaratus" | Damaratus | b21, not applied |
| 131 | for "now" read "had" | had | b27, not applied |
| 151 | in the headline, "Oct. 22 — Night" | (no headlines) | not in the text |
| 193 | for "dashed" read "clashed" | clashed | (e): the OCR's `dashed` |
| 197 | the footnote should read "Probably a tributary of the Araxes = modern Pasin-Su." | so | (n): the uncorrected note printed into the body stream |
| 202 | for "Spartan" read "Laconian" | Laconian | b63, not applied |
| 204 | for "three stages of ten parasangs" read "three stages—ten parasangs" | stages--ten | a26, not applied |
| 251 | for "Maryandynians" read "Mariandynians" | Mariandynians | b86, not applied |
| 285 | for "Selymbria" read "Selybria" | Selybria | b107, not applied |

Every one of them is in the Gutenberg file, which means the preparer typed from a copy
of this printing and applied its errata: what remains different is the transcription's.
It also settles which spelling of these names is Dakyns' (Myriandus, Mariandynians,
Damaratus at 2.1.3, Selybria at 7.2.28): the dataset's forms are his. The same list
explains one footnote difference: the print's note at p. 300 still says "Selymbria"
(nb16), and the list does not mention it.

## (a) Words the print has and Gutenberg lacks

The body and the preambles: 44, of which 43 applied. The table gives the erratum as it
stands in `ERRATA` (the Gutenberg file's words, then the print's).

| # | section | page | Gutenberg | print (1890) | verdict |
| --- | --- | --- | --- | --- | --- |
| a1 | 1.1.9 | 81 | campaign, along with | campaign, along with the | applied |
| a2 | 1.2.10 | 84 | that Cyrus received | that Cyrus had received | applied |
| a3 | 1.3.5 | 89 | a penalty on | a penalty on me for | applied |
| a4 | 1.3.11 | 89 | no profit whatsoever | no profit whatsoever either | applied |
| a5 | 1.3.15 | 90 | may vouchsafe to | may vouchsafe to give | applied |
| a6 | 1.4.8 | 93 | is stocked with | is stocked with large | applied |
| a7 | 1.4.11 | 94 | crossing, we shall | crossing, we shall all | applied |
| a8 | 1.5.12 | 98 | present serving the | present serving with the | applied |
| a9 | 1.6.1 | 99 | welcome him as | welcome him on arrival as | applied |
| a10 | 1.6.6 | 100 | plot against me?"--"I must needs | plot against me?"--"No injury," Orontas replied. And Cyrus asked once more: "You plead guilty to having sinned against me?"--"I must needs | applied |
| a11 | 1.8.1 | 105 | held the right | held the right of the | applied |
| a12 | 2.3.17 | 127 | lord the king. Now, I counsel | lord the king. On hearing my proposals, he promised me to deliberate, and he bade me come, to ask you for what cause you marched against him. Now, I counsel | applied |
| a13 | 2.4.21 | 132 | the bridge in spite of all, and there was no | the bridge in spite of all; but nothing happened, and there was no | applied |
| a14 | 2.4.21 | 132 | the vanguard came to a standstill, just so often | he marched and from time to time he halted. But every time the vanguard came to a standstill, just so often | applied |
| a15 | 2.5.1 | 133 | Clearchus accordingly resolved to bring | Clearchus accordingly resolved to seek an interview with Tissaphernes, and if possible to bring | applied |
| a16 | 3.1.7 | 147 | as to the intended attack upon the king. Then, | as to the intended attack upon the king. However, when they reached Cilicia, it was pretty plain to all that the expedition was really against the king. Then, | applied |
| a17 | 3.1.34 | 151 | of brigades or | of brigades or of | applied |
| a18 | 3.1.34 | 151 | soldiers and speak | soldiers and to speak | applied |
| a19 | 3.4.16 | 166 | confusion that ensues. Or, supposing | confusion that ensues; and once thrown into disorder that arm is practically useless. Or, supposing | applied |
| a20 | 3.4.21 | 167 | a passage by | a passage by a | applied |
| a21 | 3.4.26 | 168 | Tissaphernes overtook them, | Tissaphernes with his force overtook them, | applied |
| a22 | 3.4.34 | 169 | peltasts to the | the peltasts to the | applied |
| a23 | 4.6.11 | 198 | is much better | is much better then | applied |
| a24 | 4.6.11 | 198 | who are addicted | who are most addicted | applied |
| a25 | 4.7.6 | 201 | summons to his neighbour, Aristonymous, | summons to his next neighbour, Aristonymus, | applied |
| a26 | 4.8.1 | 204 | Macrones three stages--ten parasangs | Macrones three stages of ten parasangs | not applied: the volume's own errata correct the print (p. 204) to the Gutenberg reading |
| a27 | 4.8.1 | 204 | receive them opposite | receive them immediately opposite | applied |
| a28 | 5.2.12 | 215 | claiming to be | claiming to be the | applied |
| a29 | 5.2.19 | 216 | of the citadel | of the gates leading to the citadel | applied |
| a30 | 5.4.1 | 220 | will you in | will you in your | applied |
| a31 | 5.5.2 | 225 | seers at last | seers at last all | applied |
| a32 | 5.6.9 | 229 | face with rivers, | face with the rivers, | applied |
| a33 | 5.6.9 | 229 | front and another | front and another host | applied |
| a34 | 5.6.30 | 234 | force split into | force split into little | applied |
| a35 | 5.7.24 | 239 | perishing unjustly without | perishing unjustly without even | applied |
| a36 | 6.1.29 | 249 | process. But with | process. But with regard to | applied |
| a37 | 6.6.9 | 268 | But Cleander, goaded | But Cleander, goaded on | applied |
| a38 | 7.1.13 | 276 | army betake itself | army should betake itself | applied |
| a39 | 7.4.12 | 296 | the inmates of | the inmates of the | applied |
| a40 | 7.5.1 | 298 | you did, you | you did, you would | applied |
| a41 | 7.6.10 | 302 | Instead of setting | Instead of setting to | applied |
| a42 | 7.6.31 | 305 | the barbarian; who, lastly, | the barbarian; who, lastly, to save you from becoming the foes of your own countrymen, | applied |
| a43 | 7.7.5 | 308 | to-day you are | to-day you are a | applied |
| a44 | 7.7.5 | 308 | delivered the army | delivered over the army | applied |

## (b) Words Gutenberg misreads where the print is legible

128, of which 118 applied: 7 are the volume's own errata and 3 would break a `find`
phrase. Most are slips no reader would notice (a preposition, a number); some change the
sense (b14 Cyrus' guard wore cuisses, thigh-pieces, as the Greek has, not cuirasses;
b16 "despatch any necessary order", not "rider"; b98 Xenophon told *him*, Anaxibius;
b112 "if you gave it to Medocus"), and some are names (b17 Artapates, as Gutenberg
itself spells him at 1.6.11; b61, b62 and a25 Aristonymus, as at 4.1.27 and 4.6.20;
b67 Acarnanian; b70 Cleaenetus; b5 Syracusan; b91 Heracleia; b124 Lyceum).

| # | section | page | Gutenberg | print (1890) | verdict |
| --- | --- | --- | --- | --- | --- |
| b1 | 1.1.1 | 79 | brought slanderous accusations | brought slanderous accusation | applied |
| b2 | 1.1.9 | 81 | join him in | join him on | applied |
| b3 | 1.1.9 | 81 | by the officers | by the two | not applied: the volume's own errata correct the print (p. 81) to the Gutenberg reading |
| b4 | 1.2.1 | 82 | while the Megarion | while the Megarian | applied; the OCR reads "Easion" for Pasion; only Megarion is the slip |
| b5 | 1.2.6 | 83 | Sosis the Syracusian | Sosis the Syracusan | applied |
| b6 | 1.2.15 | 85 | troops of horses | troops of horse | applied |
| b7 | 1.2.15 | 85 | Cilician queen to | Cilician queen into | not applied: would break a `find` phrase of scripts/seed_legs.py (LEGS, Tarsus figures: "At this point Cyrus sent back the Cilician queen to her own country by the quickest route"); for the local session |
| b8 | 1.3.15 | 90 | the pass on | the pass in | applied |
| b9 | 1.4.3 | 92 | parasangs--to Myriandus, | parasangs--to Myriandrus, | not applied: the volume's own errata correct the print (p. 92) to the Gutenberg reading |
| b10 | 1.5.3 | 96 | for they only take short | for they take only short | applied |
| b11 | 1.5.3 | 96 | provisioned themselves. Thence | provisioned themselves. Hence | not applied: would break a `find` phrase of scripts/seed_legs.py (LEGS, Pylae figures: "Thence they continued their march thirteen desert stages--ninety parasangs..."); for the local session |
| b12 | 1.5.3 | 96 | two Attic choeneces | two Attic choenices | applied |
| b13 | 1.7.4 | 102 | satisfied the expectations | satisfied the expectation | applied |
| b14 | 1.8.1 | 105 | Cyrus, and cuirasses | Cyrus, and cuisses | applied; the Greek has thigh-pieces (paramerídia) |
| b15 | 1.8.1 | 105 | above the plain. | over the plain. | applied |
| b16 | 1.8.21 | 108 | necessary rider along | necessary order along | applied |
| b17 | 1.8.27 | 109 | that Artapes, the trustiest among his | that Artapates, the trustiest esquire among his | applied |
| b18 | 1.8.27 | 109 | wand-wearers, when he saw | wand-bearers, when he saw | applied |
| b19 | 1.9.5 | 110 | may live along | may live long | applied |
| b20 | 1.9.19 | 112 | bestow them upon | bestow them on | applied |
| b21 | 2.1.1 | 117 | descendant of Damaratus | descendant of Demaratus | not applied: the volume's own errata correct the print (p. 117) to the Gutenberg reading |
| b22 | 2.1.9 | 119 | receive in turn | receive in return | applied |
| b23 | 2.1.13 | 120 | you honour of | you honour in | applied |
| b24 | 2.2.3 | 122 | agreeable to us | agreeable to our | applied |
| b25 | 2.3.17 | 127 | which are also among the trustiest | which also are among the trustiest | applied |
| b26 | 2.3.17 | 127 | good thing on | good thing in | applied |
| b27 | 2.4.13 | 131 | The Asiatics had | The Asiatics now | not applied: the volume's own errata correct the print (p. 131) to the Gutenberg reading |
| b28 | 2.5.6 | 134 | we known nothing | we know nothing | applied |
| b29 | 2.5.11 | 135 | such service we will render you | such service will we render you | applied |
| b30 | 2.5.24 | 137 | with kindliest expression, | with kindliest expressions, | applied |
| b31 | 2.5.32 | 138 | party gathering provisions. | party getting provisions. | applied |
| b32 | 2.5.39 | 138 | to swear to us that you have the same | to swear to us you would have the same | applied |
| b33 | 2.6.5 | 140 | A good solder! | A good soldier! | applied |
| b34 | 2.6.23 | 143 | his solders by | his soldiers by | applied |
| b35 | 3.1.1 | 146 | my friendship with | any friendship with | applied |
| b36 | 3.2.16 | 156 | horse only equal ten thousand men | horse equal only the ten thousand men | applied |
| b37 | 3.2.16 | 156 | steadily at who | steadily at whom | applied |
| b38 | 3.2.26 | 158 | more vigilant ever | more vigilant even | applied |
| b39 | 3.4.16 | 166 | a result of | the result of | applied |
| b40 | 3.4.26 | 168 | up a squadron | up a division | applied |
| b41 | 3.4.39 | 170 | you go to | you go at | applied |
| b42 | 3.4.39 | 170 | the shouts of | the shouts from | applied |
| b43 | 3.4.39 | 170 | the answering shouts | the answering shout | applied |
| b44 | 3.4.39 | 170 | that this race | that the race | applied |
| b45 | 3.5.17 | 174 | the mountains must | the mountains might | applied |
| b46 | 4.1.13 | 177 | hurry. Under the | hurry. Under these | applied |
| b47 | 4.1.19 | 177 | "whereby," he said, "we were forced | "whereby," said he, "we were forced | applied |
| b48 | 4.3.6 | 184 | favourable in the | favourable at the | applied |
| b49 | 4.3.10 | 185 | out the libation, | out the libations, | applied |
| b50 | 4.4.12 | 190 | began kindling fire | began kindling fires | applied |
| b51 | 4.5.5 | 192 | late-comers near the | late-comers near their | applied |
| b52 | 4.5.12 | 193 | run upon the | ran upon the | applied |
| b53 | 4.5.19 | 194 | reposing in such | reposing in the same | applied |
| b54 | 4.5.19 | 194 | march forward, and | march forwards, and | applied |
| b55 | 4.5.33 | 196 | or sacks around | or sacks round | applied |
| b56 | 4.6.1 | 196 | commenced to march, | commenced the march, | applied |
| b57 | 4.6.11 | 198 | assailants are at | assailants are on | applied |
| b58 | 4.6.17 | 199 | watch-fires blazing throughout | watch-fires blazing through | applied |
| b59 | 4.7.1 | 200 | whereupon Cheirisophus halted | whereupon Cheirisophus hailed | applied; "halted him with the words" makes no sense; the OCR is clean |
| b60 | 4.7.1 | 200 | attempt to pass it by they roll | attempt to pass by it they roll | applied |
| b61 | 4.7.6 | 201 | Stymphalian, and Aristonymous | Stymphalian, and Aristonymus | applied |
| b62 | 4.7.6 | 201 | the meantime Aristonymous | the meantime Aristonymus | applied |
| b63 | 4.7.13 | 202 | as the Laconian | as the Spartan | not applied: the volume's own errata correct the print (p. 202) to the Gutenberg reading |
| b64 | 4.7.19 | 203 | and Xenophon, in | and Xenophon, with | applied |
| b65 | 4.8.5 | 205 | is with not | is with no | applied |
| b66 | 4.8.5 | 205 | good as market | good a market | applied |
| b67 | 4.8.16 | 207 | Aeschines, an Arcarnanian, | Aeschines, an Acarnanian, | applied |
| b68 | 5.1.4 | 211 | lay plots for | lay plots against | applied |
| b69 | 5.1.10 | 212 | should try to | should try and | applied |
| b70 | 5.1.16 | 213 | one occasion Cleanetus | one occasion Cleaenetus | applied |
| b71 | 5.2.19 | 216 | severally depend on. | severally depend upon. | applied |
| b72 | 5.3.1 | 217 | which the solders | which the soldiers | applied |
| b73 | 5.4.1 | 220 | him Timesitheus the | them Timesitheus the | applied |
| b74 | 5.4.16 | 222 | with their barbarians | with the barbarians | applied |
| b75 | 5.4.30 | 224 | fain have laid | fain have lain | applied |
| b76 | 5.5.10 | 226 | charges Xenophon, on | charges Xenophon, in | applied |
| b77 | 5.5.18 | 226 | provide us with the best market | afford us the best market | applied |
| b78 | 5.6.4 | 229 | fighting will evolve | fighting will devolve | applied |
| b79 | 5.6.36 | 235 | assembly and have | assembly and say | applied |
| b80 | 5.7.6 | 236 | policy with regards | policy with regard | applied |
| b81 | 5.8.5 | 242 | you, and you, | you, when you, | applied |
| b82 | 5.8.21 | 244 | up on the day | up in the day | applied |
| b83 | 6.1.17 | 248 | the risk of perhaps / losing such reputation has he had | the risk of losing perhaps / such reputation as he had | applied |
| b84 | 6.1.17 | 248 | straights, and, not | straits, and, not | applied |
| b85 | 6.1.29 | 250 | into a rage because | in a rage because | applied |
| b86 | 6.2.1 | 251 | of the Mariandynians. | of the Maryandynians. | not applied: the volume's own errata correct the print (p. 251) to the Gutenberg reading |
| b87 | 6.2.16 | 254 | nearly at the | nearly at a | applied |
| b88 | 6.3.10 | 256 | their road somewither, | their road somewhither, | applied |
| b89 | 6.3.10 | 256 | that had already | that had lately | applied |
| b90 | 6.3.17 | 257 | were exceedingly wise, | were exceeding wise, | applied |
| b91 | 6.4.3 | 258 | Byzantium and Heraclea. | Byzantium and Heracleia. | applied |
| b92 | 6.4.3 | 259 | form a city. | found a city. | applied |
| b93 | 6.4.3 | 259 | or subsistence, but | of subsistence, but | applied |
| b94 | 6.4.13 | 261 | but meanwhile, I can see for myself that | but meanwhile, as I can see for myself, | applied |
| b95 | 6.4.22 | 262 | fled for the | fled for their | applied |
| b96 | 6.6.2 | 268 | expedition into the | excursion into the | applied |
| b97 | 6.6.21 | 270 | this point Agasias | that point Agasias | applied |
| b98 | 7.1.1 | 274 | them that he | him that he | applied |
| b99 | 7.1.19 | 277 | you only chose, | you only choose, | applied |
| b100 | 7.1.27 | 278 | Byzantium, where we are now, was | Byzantium, where we now are, was | applied |
| b101 | 7.1.27 | 278 | well; but of | well; but if | applied |
| b102 | 7.1.33 | 279 | distribution, and began | distribution, and proceeded | applied |
| b103 | 7.2.3 | 281 | set out concocting | set about concocting | applied |
| b104 | 7.2.15 | 283 | from the necessities | from the necessaries | applied |
| b105 | 7.2.15 | 283 | afternoon he would | afternoon he should | applied |
| b106 | 7.2.15 | 283 | position thus being a mystery | position being thus a mystery | applied |
| b107 | 7.2.28 | 285 | me in Selybria?" | me in Selymbria?" | not applied: the volume's own errata correct the print (p. 285) to the Gutenberg reading |
| b108 | 7.3.3 | 287 | getting to that | getting to the | applied |
| b109 | 7.3.9 | 288 | drink you shall | drink you will | applied |
| b110 | 7.3.9 | 288 | was given for | was given to | applied |
| b111 | 7.3.16 | 289 | whatever he askes | whatever he asks | applied |
| b112 | 7.3.16 | 289 | you have it | you gave it | applied |
| b113 | 7.3.21 | 290 | a good three-quarters | a good three-quartern | applied |
| b114 | 7.4.5 | 295 | side there were | side there was | applied |
| b115 | 7.4.5 | 295 | to die on | to die in | applied |
| b116 | 7.4.18 | 297 | old men abide | old men bide | applied |
| b117 | 7.6.1 | 300 | troops. He could | troops. He would | applied |
| b118 | 7.6.10 | 302 | greatest zeal on | greatest zeal in | applied |
| b119 | 7.6.31 | 305 | beg you, while | beg you, whilst | applied |
| b120 | 7.7.14 | 309 | friends, since this | friends, since that | applied |
| b121 | 7.7.28 | 311 | a king, then | a king, than | applied |
| b122 | 7.7.43 | 313 | see whose who | see those who | applied |
| b123 | 7.7.51 | 314 | this much has | thus much has | applied |
| b124 | 7.8.1 | 315 | in the Lycium. | in the Lyceum. | applied |
| b125 | 7.8.1 | 315 | From that place | From this place | not applied: would break a `find` phrase of scripts/seed_legs.py (LEGS, the Troad: "From that place they marched through the Troad"); for the local session |
| b126 | 7.8.14 | 317 | with their shouting | with their shoutings | applied |
| b127 | 7.8.14 | 317 | square and proceed | square and proceeded | applied |
| b128 | 7.8.14 | 317 | the Stymphalian, the | of Stymphalus, the | applied |

## (c) Words Gutenberg has and the print lacks

25, reported and not applied, as the spec asks. Each print reading is clear in the OCR and
reads as English; none is an OCR gap (the words around are intact). The Gutenberg word is
in every case a word the typist supplied ("return home", "were once more elated than
ever", "The next day was a day of inaction", "undertook to the disposition"), so the
collation recommends applying them; the lines are ready, checked one by one against the
raw file with the 214 errata in force (each occurs once on one line), and none of them
touches a `find` phrase of `scripts/seed_legs.py`:

```python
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
```

| # | section | page | Gutenberg | print (1890) | verdict |
| --- | --- | --- | --- | --- | --- |
| c1 | 1.3.15 | 90 | am to return **home** against the will | am to return **^** against the will | reported, not applied: the print reads without it |
| c2 | 1.7.1 | 101 | he himself undertook **to** the disposition of | he himself undertook **^** the disposition of | reported, not applied: the print reads without it |
| c3 | 1.7.4 | 102 | these words, were **once** more elated than | these words, were **^** more elated than | reported, not applied: the print reads without it |
| c4 | 1.8.10 | 106 | meet him, asking **him** whether he had | meet him, asking **^** whether he had | reported, not applied: the print reads without it |
| c5 | 2.5.32 | 137 | Not long after **that,** at one and | Not long after, **^** at one and | reported, not applied: the print reads without it |
| c6 | 2.5.39 | 139 | try to give **us** the best advice | try to give **^** the best advice | reported, not applied: the print reads without it |
| c7 | 3.2.2 | 153 | not, at least **to** die gloriously, and | not, at least **^** die gloriously, and | reported, not applied: the print reads without it |
| c8 | 3.2.16 | 155 | meet and right **that** you should be | meet and right **^** you should be | reported, not applied: the print reads without it |
| c9 | 3.4.16 | 166 | skirmishing. The next **day** was a day | skirmishing. The next **^** was a day | reported, not applied: the print reads without it |
| c10 | 3.4.34 | 169 | all, nor yet **on** the third day; | all, nor yet **^** the third day | reported, not applied: the print reads without it |
| c11 | 4.6.11 | 198 | though there is **a** fearful risk for | though there is **^** fearful risk for | reported, not applied: the print reads without it |
| c12 | 4.8.1 | 204 | think," said he, **"that** this must be | think," said he, **^** this must be | reported, not applied: the print reads without it |
| c13 | 5.4.30 | 224 | furthest removed from **the** Hellenic customs, doing | furthest removed from **^** Hellenic customs, doing | reported, not applied: the print reads without it |
| c14 | 5.6.25 | 233 | for yourselves and **for** me. And in | for yourselves and **^** me. And in | reported, not applied: the print reads without it |
| c15 | 6.1.11 | 247 | the ambassadors went **on** their way, and | the ambassadors went **^** their way, and | reported, not applied: the print reads without it |
| c16 | 6.1.17 | 248 | vision which he **had** beheld when he | vision* which he **^** beheld when he | reported, not applied: the print reads without it |
| c17 | 6.5.28 | 267 | for it was **too** late. Returning to | for it was **^** late. Returning to | reported, not applied: the print reads without it |
| c18 | 6.6.2 | 268 | (this was the **same** man who had | (this was the **^** man who had | reported, not applied: the print reads without it |
| c19 | 7.2.28 | 285 | in spite of **it** all, at the | in spite of **^** all, at the | reported, not applied: the print reads without it |
| c20 | 7.3.21 | 290 | another as seemed **to** him good; and | another as seemed **^** him good and | reported, not applied: the print reads without it |
| c21 | 7.4.1 | 294 | quarters there. But **the** next day Seuthes | there. IV. -But **^** next day Seuthes | reported, not applied: the print reads without it |
| c22 | 7.4.12 | 296 | do, bidding them **to** pluck up heart, | do, bidding them **^** pluck up heart, | reported, not applied: the print reads without it |
| c23 | 7.5.1 | 298 | the territory of **the** Maesades, but in | the territory of **^** Maesades, but in | reported, not applied: the print reads without it |
| c24 | 7.7.5 | 308 | God's help you **have** won this country, | God's help you **^** won this country, | reported, not applied: the print reads without it |
| c25 | 7.8.20 | 318 | whole army under **the** cover of night, | whole army under **^** cover of night, | reported, not applied: the print reads without it |

## The footnotes

**The preparer abridged them.** The print has over 300 footnotes in the Anabasis (315
counted by their marks at the foot of the page); Gutenberg has 158 (157 before this
task). Aligned book by book, the notes give 182 places where the print has words that
Gutenberg lacks, about 4,000 words in all. They are not slips: whole notes are missing
(textual notes, references to Grote, Pretor or the *Cyropaedia*, alternative renderings
beginning "Or,"), and in the notes Gutenberg keeps, the cuts fall on the same kinds of
matter each time: cross-references to pages of the 1890 volume ("see above, p. 91"),
Greek words and quotations (which the preparer elsewhere transliterates in braces, and
here mostly leaves out or replaces, as "the larger *one* of the hoplite" for the print's
ἀσπίς), the sterling equivalents of Persian and Greek money, textual readings ("Reading
… with Hug"), and bibliographic detail ("(ad in.)", "ap. Didot", "(Butcher and Lang, p.
292)"). Gutenberg's notes are therefore a selection by its preparer, and the owner's rule
for the transcription's quirks would, taken literally, restore all of them. The collation
does not: the page cross-references point into a book the outputs do not reproduce; the
Greek is unreadable in the OCR (`f^vos &v.` for ξένος ὤν) and would have to be read from
the scan; and restoring 150-odd notes renumbers nothing but changes what the text page
is (it would also be the first Greek on it). The cuts are listed below, each with what
kind of matter it is (a heuristic label), for the owner to decide; none is applied.

Inside the notes Gutenberg keeps, the same kinds of slips as in the body: 17 (b), 16
applied (nb16 left as Gutenberg has it, see the volume's errata), and 3 (c).

| # | section, note | page | Gutenberg | print (1890) | verdict |
| --- | --- | --- | --- | --- | --- |
| nb1 | 1.4.11 n1 | 93 | and the Scholiast both think that | and the Scholiast both suppose that | applied |
| nb2 | 1.8.16 n3 | 106 | inspecting the innards of | inspecting the inwards of | applied |
| nb3 | 1.8.27 n5 | 108 | service of Darios, | service of Darius, | applied |
| nb4 | 1.8.27 n5 | 108 | a history on Persian | a history of Persian | applied |
| nb5 | 2.6.23 n3 | 142 | Prof. Jowlett's | Prof. Jowett's | applied |
| nb6 | 3.2.11 n2 | 154 | xvii. 541: "Even as she | xvii. 541: "Even so she | applied |
| nb7 | 3.4.3 n1 | 164 | Larissa, on the side of | Larissa, on the site of | applied |
| nb8 | 3.4.21 n7 | 167 | In the passage above I have | In the above passage I have | applied |
| nb9 | 4.3.6 n2 | 184 | the story how they have found themselves able | the story how they had found themselves able | applied |
| nb10 | 4.3.6 n2 | 184 | to walk cross the river | to walk across the river | applied |
| nb11 | 4.8.11 n3 | 206 | were probably included | were perhaps included | applied |
| nb12 | 6.1.6 n2 | 246 | chap. vi.. 161, | chap. vii. 161, | applied |
| nb13 | 7.1.33 n2 | 279 | possibly at Declus | possibly at Delcus | applied |
| nb14 | 7.3.33 n5 | 291 | could be 'magidised' | could be 'magadised' | applied |
| nb15 | 7.5.14 n4 | 299 | rugged Salmudesian jaw | rugged Salmydesian jaw | applied |
| nb16 | 7.5.14 n5 | 300 | Selybria is about forty-four miles | Selymbria is about forty-four miles | not applied: the volume's errata correct the print's Selymbria to Selybria at p. 285; the note on p. 300 was not listed, and the Gutenberg reading follows Dakyns' correction (the owner's call) |
| nb17 | 7.8.20 n7 | 318 | Arbacus, of Media | Arbacas, of Media | applied |

| # | section, note | page | Gutenberg | print (1890) | verdict |
| --- | --- | --- | --- | --- | --- |
| nc1 | 3.1.1 n1 | 146 | He has been mentioned **before,** of course, more than once before | He has been mentioned, of course, more than once before | reported, not applied: the print reads without it |
| nc2 | 4.8.11 n2 | 206 | "we will gobble them **up** raw." | "we will gobble them raw." | reported, not applied: the print reads without it |
| nc3 | 7.5.1 n1 | 298 | See above **re previous Teres.** | See above, **p. 285** | the preparer's substitute for a page cross-reference: reported, not applied |

The preparer's cuts (the print's words as the OCR gives them, so the Greek and the
pound signs are garbled; "near note" is the Gutenberg note the cut stands beside or
inside, by the section mark in force):

<details>
<summary>182 cuts, about 4,000 words: 78 with page cross-references, 53 with Greek, 26
other references, 14 textual readings, 9 sterling values, 9 of plain note text, 23 a
word or phrase</summary>

| # | near note | page | kind | the print's words (OCR, first 14) | words |
| --- | --- | --- | --- | --- | --- |
| cut1 | 1.1.9 n2 | 79 | page cross-reference, sterling value | For the incidents in the life of Cyrus referred to, see above, Hellenica, pp. … | 23 |
| cut2 | 1.1.9 n3 | 80 | page cross-reference, sterling value, Greek | ;l 2 ;2j, but see below, pp. 91, 104. 1 | 10 |
| cut3 | 1.1.9 n3 | 81 | Greek | fvos &v. | 2 |
| cut4 | 1.1.9 n3 | 81 | word or phrase | (ad in.), | 2 |
| cut5 | 1.1.9 n4 | 81 | page cross-reference | See below, p. 143. | 4 |
| cut6 | 1.2.1 n1 | 82 | Greek | (ttXtt)) | 1 |
| cut7 | 1.2.1 n1 | 82 | Greek | d&lt;Tirls | 1 |
| cut8 | 1.2.1 n1 | 82 | page cross-reference | (see above, p. 8, note 4). | 6 |
| cut9 | 1.2.6 n2 | 82 | reference | See Hell. IV. iv. 16. | 5 |
| cut10 | 1.2.6 n3 | 82 | page cross-reference | Cf. Grote, Hisi. of Greece, vol. i. p. 19 note (ist ed.) | 12 |
| cut11 | 1.2.6 n5 | 83 | page cross-reference | For these tribes see below, p. 246. | 7 |
| cut12 | 1.2.6 n5 | 83 | reference | pleasure-ground in LXX. of the garden of Eden, hence our Paradise." For the position … | 35 |
| cut13 | 1.2.10 n7 | 83 | page cross-reference | See Thirlwall, Hist, of Greece, ch. xxxiii. p. 289, and below, p. 206, note … | 20 |
| cut14 | 1.2.10 n7 | 84 | Greek | ZeCs AvKaios, | 2 |
| cut15 | 1.2.10 n8 | 84 | reference | See Plutarch [Caesar). | 3 |
| cut16 | 1.3.5 n1 | 85 | word or phrase | Or, "Tyana." | 2 |
| cut17 | 1.4.11 n1 | 89 | page cross-reference, sterling value, textual reading | Cyrop, I, vi. 14. Cf. below, VII. vi. 41, p. 306, note i Cyrop. … | 119 |
| cut18 | 1.4.11 n1 | 93 | reference | Prof. Jowett, Plat. ii. 473. | 5 |
| cut19 | 1.5.8 n1 | 93 | sterling value, Greek | Plato, vol. i. 353, note f. Or, "late ruler." ;20 6 3 one mina … | 30 |
| cut20 | 1.7.15 n1 | 96 | page cross-reference, textual reading | See Herod. VI. Ivii 3 and Arnold's note to T/iuc. iv. 6. (pvKamiTdai, i.e. … | 127 |
| cut21 | 1.7.15 n1 | 103 | page cross-reference | (see below, p. 130, note i, and p. 165, note i). | 11 |
| cut22 | 1.8.1 n1 | 104 | page cross-reference, sterling value | The daric would now be worth about ;i 2 2 (see above, p. 91, … | 94 |
| cut23 | 1.8.16 n3 | 105 | page cross-reference | 2 Or, "Tissaphernes was in command, it was said" (see below, p. 107, note … | 26 |
| cut24 | 1.8.16 n4 | 106 | reference | See Goodwin and White, ad loc. also Sturz, Lex. Xen. sub verio, rb, Iepd. … | 36 |
| cut25 | 1.8.27 n5 | 107 | page cross-reference | Cobet omits it. Hug encloses the words in brackets. See also Mure's Jlist. of … | 52 |
| cut26 | 1.8.27 n5 | 108 | word or phrase | op. cit. iv. xvi. 2 | 5 |
| cut27 | 1.8.27 n5 | 108 | word or phrase | Miiller, ap. Didot, | 3 |
| cut28 | 1.9.1 n1 | 109 | Greek, reference | Cf. Xen. Oecon. iv. i6. | 5 |
| cut29 | 1.9.5 n2 | 109 | reference | Cf. Cyrof. I. ii. 8. The Persian boys are taught &lt;jii>&lt;f>po(!ivt\. See Mr. Jowett's … | 77 |
| cut30 | 1.9.5 n2 | 111 | page cross-reference | 1 The Greek ward is 5iKaio(ri5!'7;= justice or social uprightness (in N. T. "righteousness.") … | 137 |
| cut31 | 2.1.13 n2 | 117 | page cross-reference | see below, p. 317 also Hell. III. i. 6. For Glus see above, p. … | 21 |
| cut32 | 2.1.13 n3 | 118 | page cross-reference | See above, p. 104, note 2. Or, "such fair answer as shall accord with … | 16 |
| cut33 | 2.2.3 n1 | 119 | reference | See Bacon, Advancement of Learning, I. vii. 30. See Charles D. Morris On the … | 34 |
| cut34 | 2.3.10 n1 | 126 | page cross-reference | crowii. Or, more lit., "got together his full armament;" "re-collected his army." K Or, … | 82 |
| cut35 | 2.5.6 n1 | 133 | page cross-reference | See above, p. 93, note i. 2 | 7 |
| cut36 | 2.5.11 n2 | 133 | page cross-reference, textual reading | (Kaival). See Grote, Hist of Greece, vol. ix. p. 93 (ist ed.) See map. … | 152 |
| cut37 | 2.6.17 n1 | 136 | page cross-reference, sterling value, textual reading | Cf. Cyrop. III. iii. 37, raiixietrOai to deal economically or piecemeal by. 1 For … | 147 |
| cut38 | 2.6.17 n2 | 141 | reference | about 405. See Prof. Jebb, Attic Orators, vol. i., Introduction, p. cxxiii. and foil. | 14 |
| cut39 | 2.6.17 n2 | 142 | page cross-reference | (see above, p. 109, note i), | 6 |
| cut40 | 3.1.1 n1 | 145 | word or phrase | 1 Lit. at least 10,000 stades. h | 7 |
| cut41 | 3.2.11 n1 | 146 | page cross-reference | (Grote, Hist, of Greece, vol. ix. p. 104). "H;/ 5i tis c rtj CTpan-lq. … | 175 |
| cut42 | 3.2.11 n2 | 154 | page cross-reference | (Butcher and Lang, p. 292) | 5 |
| cut43 | 3.2.11 n3 | 154 | page cross-reference | also Aristoph. Birds, 720 (Prof. Kennedy, p. 70) Bird an oracle of fate, bird … | 58 |
| cut44 | 3.2.11 n4 | 155 | note text | 2 Herodotus (vii. 185) makes the whole number of Xerxes' army 2,641,610 fighting men, … | 21 |
| cut45 | 3.2.22 n5 | 156 | page cross-reference | For the humour of this passage cf. Cyrop, IV. iii. 15. 1 Mysians, Pisidians, … | 32 |
| cut46 | 3.2.22 n5 | 157 | page cross-reference | (Butcher and Lang, p. 137), | 5 |
| cut47 | 3.2.26 n6 | 158 | page cross-reference | p. 132 | 2 |
| cut48 | 3.2.26 n6 | 158 | page cross-reference | p. 230 | 2 |
| cut49 | 3.2.26 n6 | 158 | page cross-reference | p. 235 | 2 |
| cut50 | 3.2.26 n6 | 158 | page cross-reference | pp. 258, 261, 268. | 4 |
| cut51 | 3.3.3 n1 | 158 | page cross-reference, textual reading | Reading roit vOv ofeoi dicXii/jous iroKiTivovras hBaSe KOfjucra/xhovs ■jr\ov(riovi bpav. 1 See below, p. … | 92 |
| cut52 | 3.3.18 n2 | 161 | page cross-reference | p. 138? Zab. Lit. very nimble and active." M | 9 |
| cut53 | 3.4.3 n1 | 162 | page cross-reference | See the Cyrop. for many similar remarks aside. 1 The Greek word is Triiravrai, … | 56 |
| cut54 | 3.4.3 n1 | 164 | reference | See Goodwin and White ad loc. | 6 |
| cut55 | 3.4.3 n2 | 164 | page cross-reference | in Thessaly, Hell. VL iv. 34 in the Troad, Hell. IIL i. 13 and … | 43 |
| cut56 | 3.4.10 n4 | 164 | word or phrase | Diod. ii. 3. | 3 |
| cut57 | 3.4.10 n4 | 165 | page cross-reference | j( above, pp. 103, 130) | 5 |
| cut58 | 3.4.16 n5 | 165 | textual reading, Greek, reference | Reading ifipoPTirovs Troiet or with Hug, povT KariirKrie, with thunder aJfrighted. 3 | 12 |
| cut59 | 3.4.16 n5 | 165 | Greek | idiBai, | 1 |
| cut60 | 3.4.21 n7 | 166 | page cross-reference | See Mr. Pretor ad loc. Vide Thuc. v. 68 and Arpold's note ad loc. … | 22 |
| cut61 | 3.4.21 n7 | 167 | word or phrase | above | 1 |
| cut62 | 3.4.21 n7 | 167 | Greek | X6xoi | 1 |
| cut63 | 3.4.21 n7 | 167 | word or phrase | Xoxcfyoi | 1 |
| cut64 | 3.4.26 n8 | 167 | Greek | iiirh /laa-rtyav, | 2 |
| cut65 | 3.4.34 n9 | 167 | page cross-reference | The Greek is yvii-vfiroiv, including javelin men {iKovTiHTai), bowmen (TObrai), and slingers (ffeSocT-ai). These … | 47 |
| cut66 | 3.4.39 n10 | 170 | page cross-reference, Greek | p. i66 | 2 |
| cut67 | 3.4.47 n11 | 170 | textual reading, Greek, reference | oi (irlXeKToi. Cf. Xen. Nell. V. iii. 23 el passim. Reading tois d SiriffOey … | 23 |
| cut68 | 3.4.47 n11 | 171 | Greek | /jXls eirdfj.ems, translate | 3 |
| cut69 | 3.5.12 n1 | 173 | textual reading, Greek, reference | Reading either S/xoiot &lt;rav Savfidciv with Sauppe or, S/ioioi rjcrav BaviiAovnv with Hug. | 13 |
| cut70 | 3.5.12 n1 | 173 | Greek | KapSovxoi. | 1 |
| cut71 | 4.2.1 n1 | 175 | reference | Lit. "the heights" (commanding the passes). Lit. "sparing them a little.'' 1 Or, "so … | 41 |
| cut72 | 4.3.1 n1 | 182 | Greek | Or, "brave men," 6,v5plus[.v dyaflois. | 5 |
| cut73 | 4.3.6 n2 | 183 | reference | Or, with a store of provisions, recounting to each other many incidents in the … | 37 |
| cut74 | 4.3.6 n2 | 184 | word or phrase | Si.a§a.ly(i.v (i) | 2 |
| cut75 | 4.3.6 n2 | 184 | Greek | (SiapaLvti.v) | 1 |
| cut76 | 4.3.6 n2 | 184 | Greek | (Siaalveiv) | 1 |
| cut77 | 4.3.6 n2 | 184 | Greek | (Siaalveiv) | 1 |
| cut78 | 4.3.17 n3 | 184 | page cross-reference | See above, p. 147. Lit. for not even. Took up position. 3 Cf. Pol. … | 21 |
| cut79 | 4.3.17 n4 | 186 | reference | The Greek words dj'7/\dXafo»', cvviSKiiKvov, of the men and women respectively "shouted Alala," and … | 27 |
| cut80 | 4.3.17 n5 | 186 | Greek | {eraipai, hetaerae). | 2 |
| cut81 | 4.4.12 n1 | 186 | page cross-reference | See Mr. Pretor ad he. 1 Lochagues and enomotarchs. See above note 2, p. … | 20 |
| cut82 | 4.4.12 n1 | 189 | Greek | lli&fLov | 1 |
| cut83 | 4.4.12 n2 | 190 | Greek | lefisi/lTrji', | 1 |
| cut84 | 4.4.12 n2 | 190 | Greek | 1-rilJ,vlTriv | 1 |
| cut85 | 4.4.12 n2 | 190 | Greek | Tri/ievlTriv, | 1 |
| cut86 | 4.5.1 n1 | 190 | Greek | 2 Qr, "bill." A/, | 4 |
| cut87 | 4.5.12 n2 | 191 | note text | Or, they got through the night by keeping up a fire of wood. Or, … | 25 |
| cut88 | 4.5.12 n2 | 193 | word or phrase | dre vytaivovres | 2 |
| cut89 | 4.6.2 n1 | 193 | note text | O Or, he must prove his inventiveness and give some profitable information to the … | 41 |
| cut90 | 4.7.13 n2 | 202 | page cross-reference | See below, p. 224 see Mr. Prater ad loc, and Dr. Kiepert's Man. of … | 35 |
| cut91 | 4.7.19 n3 | 202 | word or phrase | Or, remained in their townships, but whenever | 7 |
| cut92 | 4.7.19 n4 | 203 | reference | See Mr. Pretor ad loc. | 5 |
| cut93 | 4.8.11 n1 | 203 | page cross-reference | See map. See above for this formation, p. 187. Or, "to advance in a … | 18 |
| cut94 | 4.8.11 n2 | 206 | Greek | wfxhv epdjOoLs Hpiafjiov | 3 |
| cut95 | 4.8.16 n4 | 206 | page cross-reference | See above, p. 83, note 7 and below, p. 253, note 3. | 12 |
| cut96 | 4.8.22 n5 | 207 | word or phrase | 2 Or, and there was widespread despondency. | 7 |
| cut97 | 4.8.22 n6 | 208 | page cross-reference | See above, p. 154. 3 | 5 |
| cut98 | 4.8.22 n6 | 208 | Greek | CSye/Miv) | 1 |
| cut99 | 4.8.27 n7 | 208 | word or phrase | For | 1 |
| cut100 | 4.8.27 n7 | 208 | page cross-reference | position of the Spartans in the Laconian constitution, see MuUer's Dorians, bk. iii. ch. … | 29 |
| cut101 | 5.1.16 n1 | 210 | Greek, reference | See Od. xiii. ii6. Lit. "navarch.'' | 6 |
| cut102 | 5.2.27 n1 | 212 | page cross-reference | For the position of the perioeci in the Laconian constitution, see above, p. 13, … | 42 |
| cut103 | 5.2.27 n1 | 215 | page cross-reference | "Eleleu," see above, pp. 67, 107. 2 Or, "within, followed by | 11 |
| cut104 | 5.3.3 n3 | 218 | word or phrase | Helknica. Or, after his banishment." | 5 |
| cut105 | 5.3.7 n4 | 218 | Greek | (S«X\o5s), | 1 |
| cut106 | 5.4.23 n3 | 220 | page cross-reference, textual reading | See above, p. 8, note 2. 2 Reading roiTOH with Hug. 1 Cf. Thuc. … | 36 |
| cut107 | 5.5.2 n1 | 224 | page cross-reference | See above, p. 202, note i. Or, these the generals wished to attack, so … | 27 |
| cut108 | 5.5.18 n2 | 225 | note text | 2 Or, some show of kindness, without taint of evil. Q | 11 |
| cut109 | 5.5.18 n2 | 227 | page cross-reference | See above, &lt;?//fi«zVa, p. 1 1 note i Thuc. viii. 5. | 11 |
| cut110 | 5.5.18 n2 | 227 | word or phrase | (see L. and S., j. v.), | 6 |
| cut111 | 5.6.4 n1 | 227 | note text | 59. Or, to make inquiries concerning the remaining portion of the march, and learn … | 57 |
| cut112 | 5.6.20 n2 | 229 | page cross-reference | 2 Lit. for when once these are so occupied not all Lit. proxenos see … | 71 |
| cut113 | 5.6.20 n2 | 232 | page cross-reference | (see above, p. 104), | 4 |
| cut114 | 5.6.25 n4 | 233 | Greek | ixaareijeLV | 1 |
| cut115 | 5.6.25 n4 | 233 | page cross-reference | III. i. 43, p. 152, | 5 |
| cut116 | 5.6.25 n4 | 233 | page cross-reference | VII. iii. II, p. 288, | 5 |
| cut117 | 5.6.25 n4 | 233 | reference | Cf. Oec. v. 13 Conv. iv. 27 Ages, i. 24 (where the parallel passage. … | 24 |
| cut118 | 5.6.36 n5 | 233 | reference | e.g. Aesck. Ag. 1099, Trpoijras d'oHrtvas fiaffTeo/jv "but prophets none are we in scent … | 72 |
| cut119 | 5.6.36 n5 | 235 | word or phrase | (Aiijr?;?) | 1 |
| cut120 | 5.7.6 n1 | 236 | Greek | Or, "rises in the west and sets in the east?" i)Tav Boppas irvrf KoKol … | 18 |
| cut121 | 5.7.30 n2 | 237 | note text | Or, "lay off the coast or was sailing past," etc. 1 Lit. "strike! strike! … | 58 |
| cut122 | 5.8.5 n1 | 240 | page cross-reference | above, p. 30, note i. Or, "when | 7 |
| cut123 | 5.8.5 n1 | 240 | page cross-reference, sterling value, textual reading, Greek | inquiry took place," lit. they (the generals) giving an account." About ;8i 5s. See … | 58 |
| cut124 | 5.8.5 n1 | 241 | Greek | {Sm TrXtfyOiv) | 2 |
| cut125 | 5.8.5 n1 | 241 | Greek | (5i' aiaxpovpylas), | 2 |
| cut126 | 5.8.5 n1 | 241 | word or phrase | J?Aet, | 1 |
| cut127 | 5.8.5 n1 | 241 | reference | 5 Or, most typical of asses. Mr. Pretor aptly compares Luc, Pseudx)tog, 3, Piscat. … | 85 |
| cut128 | 6.1.6 n1 | 245 | page cross-reference | See above, pp. 226, 227. Or, "such as had the best title to be … | 15 |
| cut129 | 6.1.6 n2 | 246 | page cross-reference | see above, p. 83. | 4 |
| cut130 | 6.1.11 n3 | 246 | note text | 3 Lit. "the Persian," as we say "the Schottische, or "the Polonaise." | 12 |
| cut131 | 6.1.11 n5 | 247 | page cross-reference | 67, pp. 272 and foil. 2 See above, pp. 113, 114. | 11 |
| cut132 | 6.1.23 n6 | 247 | page cross-reference | Lit. three thousand medimni." The medimnus about i J bushel. Or, "with something to … | 39 |
| cut133 | 6.1.23 n7 | 249 | Greek | oiwv6s, | 1 |
| cut134 | 6.2.1 n1 | 249 | page cross-reference | See above, p. 154, note i. Cf above, I/elL II. ii. p. 48. Or, … | 31 |
| cut135 | 6.2.1 n2 | 251 | Greek | i) TrovriK'ri, | 2 |
| cut136 | 6.2.16 n4 | 251 | page cross-reference, textual reading | Lit. "three thousand medimni." See above, p. 247, note 4. 1 Three thousand cyzicenes … | 83 |
| cut137 | 6.2.16 n5 | 253 | page cross-reference | See above, p. 83, note 7 p. 206, note 4. | 10 |
| cut138 | 6.2.16 n5 | 254 | Greek | KdXirrii Xijui};/ | 2 |
| cut139 | 6.2.16 n6 | 254 | reference | See the Dicf. of Geog. j. v. | 7 |
| cut140 | 6.3.5 n1 | 254 | word or phrase | who was already retiring. 1 Lit. | 6 |
| cut141 | 6.4.3 n1 | 255 | page cross-reference | 2 Captains" Xoxayol so the MSS. read but the emendation of Pantazides is almost … | 179 |
| cut142 | 6.4.9 n2 | 260 | Greek | /.e. in the cortege. | 4 |
| cut143 | 6.4.9 n2 | 260 | word or phrase | KOLvrj or | 2 |
| cut144 | 6.4.9 n2 | 260 | Greek | houK'oa.oz, | 1 |
| cut145 | 6.4.9 n3 | 260 | Greek | tfidp/j.a.Kov, | 1 |
| cut146 | 6.5.22 n1 | 260 | textual reading, reference | I.e. "his courage is at the flood." Some MSS. give fifty," but thirty is … | 97 |
| cut147 | 6.6.15 n1 | 266 | note text | Or, forwards by his nighest name. Or, as we say, with a loud hurrah." | 14 |
| cut148 | 6.6.15 n1 | 267 | textual reading, reference | Hug, SiffTrep !iw6 linrioiv SiiaKd/ievoi, or, if Siirirep ol iirb {twv) lirwkav Siu/cd/u.eyoi translate, … | 42 |
| cut149 | 6.6.15 n1 | 270 | Greek | triifoKrSe. | 1 |
| cut150 | 6.6.15 n1 | 270 | Greek | (Xieade, | 1 |
| cut151 | 6.6.35 n2 | 273 | page cross-reference | Or, "the victims are not on my side." 2 For the spelling of this … | 21 |
| cut152 | 6.6.35 n2 | 273 | word or phrase | as there explained, | 3 |
| cut153 | 7.1.13 n1 | 274 | note text | 1 Or, more lit., "Anaxibius pressed him to wait and cross over .with the … | 25 |
| cut154 | 7.1.33 n2 | 276 | page cross-reference | Or, "closed and barred the gates." See Thuc. ii. 4. 240,000. Or, "we choose … | 45 |
| cut155 | 7.2.3 n1 | 281 | Greek | ol Sk /cat [didSvres rh HirKa Kard, ToifS xt6pous], | 9 |
| cut156 | 7.2.3 n1 | 281 | Greek | SiaStSij/res, | 1 |
| cut157 | 7.2.21 n2 | 282 | page cross-reference | Lit. When the Hellenes had reached Perinthus, Neon, etc. The interview with Medosades took … | 29 |
| cut158 | 7.2.34 n3 | 284 | reference | 1 Or, "who far above all other tribes have the reputation of being most … | 22 |
| cut159 | 7.2.34 n3 | 285 | Greek | rri iii/qi yvvcuKds Svre o-vyycvrj Kal (jivKira, | 7 |
| cut160 | 7.2.34 n5 | 286 | page cross-reference | See above, p. 232, note i. Lit, "a dimoiria, or double share." Lit. a … | 19 |
| cut161 | 7.3.16 n1 | 286 | page cross-reference | See above, p. 276, note i. Lit. "thirty stades." See above, p. 232, note … | 25 |
| cut162 | 7.3.28 n3 | 289 | page cross-reference | See below, p. 298, note 2. U | 7 |
| cut163 | 7.3.28 n4 | 290 | sterling value, Greek | (i/iidXi;). £no. | 2 |
| cut164 | 7.3.28 n4 | 291 | Greek | s. v. KwrauKeSiXav. | 3 |
| cut165 | 7.3.33 n5 | 291 | Greek | Aia ri t) Sia iraffwv (TVfupavla q.SeTai fiAvr] ixayaSlovai yap raiT'qv, SXK-qv Si oiSejilav, … | 16 |
| cut166 | 7.3.33 n6 | 292 | reference | 1 Lit. "When he was come forth." 2 Or, reading rriv rois 'linroii with … | 26 |
| cut167 | 7.3.46 n7 | 293 | word or phrase | irplyxaie, | 1 |
| cut168 | 7.3.46 n7 | 293 | page cross-reference | Cf. Cyr. II. iv. 3 Hell. 1 See above, p. 170, note i. | 13 |
| cut169 | 7.4.18 n3 | 297 | page cross-reference | (see above, pp. 150, 260, 278), | 6 |
| cut170 | 7.4.18 n3 | 297 | Greek | EioSia | 1 |
| cut171 | 7.5.8 n2 | 298 | page cross-reference | p. 286, note 4. | 4 |
| cut172 | 7.5.14 n3 | 298 | page cross-reference | p. 289, note 2. | 4 |
| cut173 | 7.5.14 n4 | 299 | Greek | xSp6/e>'os va&raun, /iriTpvili veS>v." | 4 |
| cut174 | 7.6.24 n1 | 300 | page cross-reference, textual reading | See above, p. 285. 1 Or, "they will only be too glad to concur … | 69 |
| cut175 | 7.7.51 n1 | 306 | page cross-reference | 1 Cf. Cyrop. I. vi. 19 and see above, p. 89, note 2. 1 … | 76 |
| cut176 | 7.8.1 n1 | 315 | word or phrase | ri ivivvia, | 2 |
| cut177 | 7.8.1 n1 | 315 | Greek | to, ivTolxM | 2 |
| cut178 | 7.8.8 n3 | 315 | sterling value | About fifty guineas. | 3 |
| cut179 | 7.8.8 n4 | 316 | word or phrase | 'Kvrwvlov, | 1 |
| cut180 | 7.8.8 n4 | 316 | Greek | bSeliaavTes Trap 'Aravia, | 3 |
| cut181 | 7.8.20 n7 | 318 | page cross-reference | 1 See above, p. 75, note l also Hell. III. i. 6. | 12 |
| cut182 | 7.8.20 n7 | 318 | page cross-reference | See above, Anab, II. ii. 6, p. 122, note I, compared vrith Atiab. V. … | 16 |

</details>

## (d) Conventions and (e) OCR noise

**(d), 48 in the body and 24 in the notes, none applied.** Spellings and forms that
change no sense: judgment / judgement (4), learnt / learned, burthen / burden, stept /
stepped, befel / befell, Cyrus's / Cyrus' (3.pre), fellow-soldiers / fellow soldiers,
some one / someone, half-companies / half companies, and in the notes 3½ / 3 1/2, the
degree sign / "degrees", Yasoûn and Limân with their accents, Krüger / Kruger, "Anc." /
"Anct." (three times: Gutenberg's own abbreviation, kept), "c.f." / "Cf.", and
Maundevile / Maundeville (the print may have the single l; the OCR is not sure enough
to call it).

**(e), 157 in the body and 90 in the notes, none applied.** The OCR's own errors:
`hopHtes`, `spHtting`, `tlie`, `ofiScers`, `j` and `;i` for a semicolon, `Oleander` for
Cleander (ten times), `Ooeratadas`, `Easion` for Pasion, `dashed` for clashed (the
volume's errata confirm Gutenberg there), `Dames` for Dernes, `Phamabazus`, `i2S.ss` for
125.55. Three are uncertain and left alone: 2.6 n3 "p. 265" (OCR `263`), 7.2 n3 "Thuc.
ib." (OCR `ii.`), 7.8 n6 "Scirites" (OCR `Sciriies`).

**(n), 69 in the body and 4 in the notes.** The chapter numerals ("II. —"), the side
dates in braces, the two map plates and their captions, and footnotes the page splitter
put in the body stream (each read and accounted with the notes).

## The lost footnote (3) after Cleanor

The print has it. On p. 138, "These were Cleanor the Orchomenian,¹ and Sophaenetus the
Stymphalian" (2.5.37, by Brownson's sections) carries a mark, and the foot of the page
reads: "¹ Of Orchomenus in Arcadia." It is restored by a new table in the parser,
`LOST_NOTES` in `scripts/fetch_text.py` (book, chapter, the note's number in Gutenberg's
per-chapter numbering, its text), whose function attaches it to the one paragraph that
prints the marker and fails if the chapter already has that note or the marker is not
printed exactly once; the docstring says so. Chapter II.5 now has notes (1)–(3), the text
158 footnotes, and `meta.notes` says "Restored from the printed edition, a note the
Gutenberg text lost: (3) in 2.5. Every inline marker has its note." The text page shows
it at `anabasis.html#fn-2.5-3`.

## What changed

- `scripts/fetch_text.py`: 178 `ERRATA` entries in three groups (words the eye skipped,
  misreadings, the same in the notes), each with its section and page; `LOST_NOTES` and
  `restore_lost_notes()`; two `SECTION_STARTS` phrases the restored words touch ("6.1.29":
  "But with regard to your own", "6.6.9": "But Cleander, goaded on by"); the docstring
  and `meta.notes`. Re-run: 421 paragraphs, 274 section marks, 158 footnotes, 88,788
  words (88,637 before).
- `scripts/seed_name_index.py`, by its rules: `EXTRA` gains Heracleia (Heraclea
  Pontica, 6.4.3) and Syracusan (Syracuse, 1.2.9) and loses the typo Arcarnanian;
  `IGNORE` swaps Aristonymous, Artapes and Cleanetus for Cleaenetus (Aristonymus and
  Artapates were there already); `OPEN` keys the Lyceum note on "Lyceum" instead of
  "Lycium". Re-run: 956 occurrences linked (955 before), 0 capitalised words unmatched;
  "Megarion" and "Syracusian" leave the index with the words.
- `data/anabasis_dakyns.json` and `data/name_index.json` by those scripts;
  `dist/anabasis.html`, `dist/index.html` (158 footnotes) and `docs/NAME_REPORT.md` by the
  build. The map, the SVG and the provenance page do not change.
- `scripts/seed_legs.py --report` finds every phrase, and a scratch re-seed of
  `data/legs.json` is identical to the committed file: no figure, clue or citation moves.
  `python3 scripts/build.py` passes; run twice, no diff.

## Sources looked at

| source | what it holds | licence | verdict |
| --- | --- | --- | --- |
| H. G. Dakyns, *The Works of Xenophon*, vol. I (Macmillan 1890), OCR of the Cornell scan, `data/raw/dakyns_1890_vol1_ocr.txt.gz` | the Anabasis, pp. 79–318, with Dakyns' footnotes and preambles, and the volume's list of Errata in the front matter | public domain | **chosen**: the collation's witness. The OCR is good enough to read every English word with confidence except the usual confusions (cl/d, rn/m, li/h, i/l in numerals); Greek and the pound sign are not readable |
| Project Gutenberg eBook #1170, `data/raw/pg1170.txt` | the transcription, typed from a copy of the 1890 volume with its errata applied, footnotes abridged | public domain | **chosen** (already): the text the parser reads; this task corrects it |
| Brownson's Loeb translation, `data/raw/tlg0032.tlg006.perseus-eng2.xml` | the standard sections | as in Wave 10 | **chosen** (already): only to place the restored note at 2.5.37 |
| Marchant's Greek, `data/raw/tlg0032.tlg006.perseus-grc2.xml` | the Greek | as in task E | consulted for two readings (b14 cuisses for παραμηρίδια; the Laconian dagger of 4.7.16, which Dakyns' errata also restore) |

No new file is added under `data/raw/`, so there is no row for `data/raw/README.md`.

## Blockers and questions for the local session

1. **Three errata left out for `find` phrases** (b7, b11, b125). Each needs the
   `find` phrase of `scripts/seed_legs.py` changed with it and `data/legs.json`
   re-seeded:
   `("Cilician queen to", "Cilician queen into")` (1.2.15, p. 85; the phrase "At this point
   Cyrus sent back the Cilician queen to her own country by the quickest route"),
   `("provisioned themselves. Thence", "provisioned themselves. Hence")` (1.5.3, p. 96;
   "Thence they continued their march thirteen desert stages--ninety parasangs--with the
   Euphrates still on their right, until they reached the Gates"),
   `("From that place", "From this place")` (7.8.1, p. 315; "From that place they marched
   through the Troad").
2. **The 25 (c)**: approve or decline as a batch; the lines are above.
3. **The notes**: whether any of the preparer's 182 cuts should be restored (and if the
   Greek, from the scan rather than the OCR).
4. **nb16**: "Selybria is about forty-four miles" (7.5, p. 300). The print says Selymbria
   there and its errata correct only p. 285; Gutenberg has Selybria, as Dakyns' errata
   would have it. Left as Gutenberg has it.
5. **Documents this task may not edit, which now say the note is lost**: `CLAUDE.md`
   ("Known weak points": the Gutenberg text has one footnote marker without a footnote …
   do not "fix" it by inventing a note), `docs/DATA.md` (the `text` field: "the one whose
   note the Gutenberg text lost is dropped") and `docs/SOURCES.md` (line 31). The note is
   now restored from the print, not invented; these three want the new wording, and
   `docs/DATA.md` may want `LOST_NOTES` beside `ERRATA`. `docs/MISSING_PLACES.md` C30
   names the "Lycium", now "Lyceum" in the text. The `data/raw/README.md` row of the
   OCR file says it is read "for the words the transcription dropped"; it could add
   "and collated in full in docs/COLLATION.md".
6. **The record**: `docs/STATUS.md`, `docs/DECISIONS.md` and `docs/CHANGES.md` are left
   for the local session to fold this in on merge, as the rules ask.
