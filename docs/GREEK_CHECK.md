# The text checked against the Greek

Wave 12, side task E (`docs/ROADMAP.md`, "Wave 12: research for the first revision, in
the cloud"). Every figure of the route model and every place name of the dataset is
Dakyns' English; this document reads the Greek beside it, with Brownson's English as a
second witness, and then the ancient writers who give figures for the same road.
**Nothing in `data/`, `scripts/`, `src/` or `dist/` is changed**; the new files are the
Perseus texts this document cites, under `data/raw/`. Compiled 2026-11-04 in a cloud
session.

Contents: [Method](#method) · [Counts](#counts) · [1. The figures](#1-the-figures) ·
[2. The place names](#2-the-place-names) · [3. The ancient cross-checks](#3-the-ancient-cross-checks) ·
[Proposals](#proposals) · [Sources looked at](#sources-looked-at) ·
[Rows for `data/raw/README.md`](#rows-for-dataraw-readmemd) · [Blockers](#blockers)

## Method

**The texts.** From `PerseusDL/canonical-greekLit` (the repository at commit
`282e6f5`, 2026-11-02), committed gzipped under `data/raw/`:

- the Greek: `tlg0032.tlg006.perseus-grc2.xml`, E. C. Marchant's Oxford text (1904), all
  1,469 standard sections as TEI divisions;
- Brownson's English: `tlg0032.tlg006.perseus-eng2.xml` (Loeb, 1921–22), the same file
  Wave 10 read for the section starts (SHA-256 `f4c88203…`, unchanged since);
- Dakyns: `data/anabasis_dakyns.json` as the parser writes it, its text cut at the
  printed section marks, each Greek section compared with the Dakyns segment in force
  there (the mark not above it, the rule of `common.TextIndex`), Dakyns' footnotes and
  book preambles read as well.

Brownson translated his own Loeb Greek, not Marchant's; where Brownson and Marchant
differ, the difference may be a reading and is reported as such, never resolved here.

**Figures.** Every Greek section from 1.2.5 to the end (1,454 sections) was searched for
the words of measure and count (σταθμός, παρασάγγης, στάδιον, πλέθρον, ὀργυιά, πούς,
πῆχυς, ἡμέρα, νύξ, μήν, and the day-adjectives τριταῖος, πεμπταῖος, ἑκταῖος…): 301
sections. A small parser (in the scratch area, not committed) read the Greek numerals
beside each word, and the English numerals beside the English words, in Brownson's
section and in Dakyns' segment, and listed every mismatch (49 sections against Brownson,
78 segments against Dakyns, most of them unit conversions or parser noise); each mismatch
and every stage and parasang figure was then read by hand. "On the march" is taken to
mean the stages, parasangs, stadia, days of march and halts, the dimensions of the
country (rivers, walls, ditches, snow) and the manuscripts' totals; counts of men, money
and pay are left out except where Dakyns alters one in passing.

**Names.** Every capitalised word of the Greek (806 distinct forms, 2,893 occurrences)
was transliterated and matched against the dataset's names, alternative names and
`data/name_index.json` forms; the 486 automatic matches were vetted by hand (persons such
as Ξενίας, Μένων, Ἡρακλείδης removed, ethnics assigned), and 320 unmatched forms read
through for places. Then (a) for every citation of `data/places.json` the Greek form was
looked for in the sections its mark covers, and (b) every Dakyns segment was compared
with its Greek for places named in one and not the other.

**Cross-checks.** Arrian's *Periplus* (Hercher–Eberhard 1885), Diodorus 14.19–31
(Oldfather's Loeb Greek), Plutarch's *Artaxerxes* 7–8 (Perrin 1926) and Strabo
(Meineke 1877), all from the same repository, read in Greek. Distances were measured on
the dataset's points: along the fine Natural Earth coast of `data/geo.json` for the Pontic
stations, along the HydroRIVERS Euphrates stem of `geo.json` `named_rivers` for
Thapsacus, and as great circles otherwise; the stadion is the project's 188 m
(`docs/DECISIONS.md`, the scale bar), the ratio being given where a different stadion
would change the reading.

**The line.** `scripts/infer_route.py` was run twice on scratch copies of the repository
(outside it, never committed), in a fresh virtual environment: Python 3.13.18, numpy
2.5.4, scipy 1.18.1, shapely 2.2.0, tifffile 2026.10.15, Pillow 13.0.0 (the committed
file was made with Python 3.12.3, numpy 2.5.3, scipy 1.18.1, shapely 2.1.2, tifffile
2026.9.20, Pillow 12.3.0). The unchanged run reproduced the committed
`data/route.json` exactly, apart from `meta.run`, `meta.seconds`, `meta.versions` and
the per-leg `seconds`. The second run is the one proposal that touches a figure (G1).

## Counts

- Greek sections read for figures: 1,454 (1.2.5 to 7.8.27); with a word of measure or
  count: 301.
- Figures on the march tabled below: **80 rows** of stages, parasangs, march days and
  halts (§1a), **44 rows** of distances in stadia and dimensions (§1b), **3** totals of
  the manuscripts (§1c).
- Where Dakyns **omits** a figure of the Greek: **3** (the two stages and fifteen
  parasangs from the Pyramus to Issus, the Pyramus' width, the sixth or seventh day of
  Cheirisophus' command); **alters** one: **10** (the Psarus' width, the distance between
  the camps on the way to the Wall of Media, the height of the wall at Mespila, the
  stadion race, the party for the raid on Asidates, the stadia of 5.5.4, the parasangs and
  stadia of 7.8.26, and three of a looser kind: "more than a mile" for "about ten stadia",
  "not much more than three miles" for "not more than twenty-five stadia", "nearly seven
  miles" for "more than sixty stadia"); **adds** none. Every stage and
  parasang figure of the march other than the Pyramus–Issus stage agrees in the three
  texts, except Brownson's "thirteen parasangs" at 4.5.3.
- Figures of `data/legs.json` checked: **58 of 58** agree with the Greek; the Greek has
  one stage figure the file does not carry (leg 15); halts checked: **23 of 23** agree.
- Clues of `data/legs.json` resting on a Dakyns figure the Greek contradicts: **1**
  (leg 13, the Psarus "two hundred feet broad"); on a name Dakyns adds: **1** (leg 39,
  "the plain (of the Tigris)", whose constraint the Greek supports elsewhere).
- Place citations checked: **352** citations, 345 distinct place–passage pairs over 195
  named places; the Greek names the place in the sections the mark covers in **312**;
  in **33** it does not (a described stage, a setting, or a name Dakyns supplies).
- Places of the dataset whose name **is not in the Greek at all**: **2** (Atarneus,
  Pellene), besides those Xenophon never names (Cunaxa, the King's Ditch, the two
  Armenian stages); passages where the Greek names a place and Dakyns does not: **3**
  (the Pyramus at 1.4.1, Cilicia at 3.1.10, "Metropolis" at 5.4.15 as a name); where
  Dakyns names a place the Greek does not: **8** (Tarsus 1.3.1, Issi 1.4.4, Charmande
  1.6.1, the Euphrates 1.10.7, the Tigris 3.4.16, Cotyora 5.6.19, Harmene 6.2.1, Mysia
  for "Asia" at 7.8.7), besides Atarneus and Pellene.
- Unlocated Pleiades records the Greek forms find for places the provenance calls
  nameless: **9**.
- Ancient cross-checks: Arrian 7 station pairs from Byzantium to Trapezus and 5 river
  mouths; Diodorus 22 figures (14 agree, 5 differ, 3 without a parallel); Plutarch 3;
  Strabo 7.
- Proposals: **15** (G1 to G15): 1 changes a figure (G1), 10 change or add words in the
  data or the scripts (G2, G4 to G9, G11 to G13), 4 follow another, record, ask for a
  source or decline (G3, G10, G14, G15).

## 1. The figures

Columns: the section of the Greek; the Greek figure; Brownson; Dakyns, under the mark in
force; what `data/legs.json` carries (leg, and the span of stage numbers) or that it
carries nothing; the verdict. "Same" in Brownson's column means his English gives the
Greek's numbers.

### 1a. Stages, parasangs, days of march and halts

| § | Greek | Brownson | Dakyns (mark) | `legs.json` | verdict |
| --- | --- | --- | --- | --- | --- |
| 1.2.5 | σταθμοὺς τρεῖς παρασάγγας εἴκοσι καὶ δύο | same | three stages, two-and-twenty parasangs (1.2.1) | leg 1, 3/22, [1, 2] | agree |
| 1.2.6 | σταθμὸν ἕνα παρασάγγας ὀκτώ | same | a single stage, of eight parasangs (1.2.6) | leg 2, 1/8, [2, 3] | agree |
| 1.2.6 | ἔμεινεν ἡμέρας ἑπτά | same | seven days | halt 7 at Colossae | agree |
| 1.2.7 | σταθμοὺς τρεῖς παρασάγγας εἴκοσιν | same | three stages, twenty parasangs | leg 3, 3/20, [3, 4] | agree |
| 1.2.9 | ἔμεινε ἡμέρας τριάκοντα | same | thirty days | halt 30 at Celaenae | agree |
| 1.2.10 | σταθμοὺς δύο παρασάγγας δέκα; ἡμέρας τρεῖς | same | two stages, ten parasangs; three days (1.2.10) | leg 4, 2/10, [4, 5]; halt 3 | agree |
| 1.2.11 | σταθμοὺς δύο παρασάγγας δώδεκα | same | two stages, twelve parasangs | leg 5, 2/12, [5, 6] | agree |
| 1.2.11 | σταθμοὺς τρεῖς παρασάγγας τριάκοντα; ἡμέρας πέντε | same | three stages, thirty parasangs; five days | leg 6, 3/30, [6, 7]; halt 5 | agree |
| 1.2.13 | σταθμοὺς δύο παρασάγγας δέκα | same | two stages, ten parasangs | leg 7, 2/10, [7, 8] | agree |
| 1.2.14 | σταθμοὺς δύο παρασάγγας δέκα; ἡμέρας τρεῖς | same | two stages, ten parasangs; three days | leg 8, 2/10, [8, 9]; halt 3 | agree |
| 1.2.19 | σταθμοὺς τρεῖς παρασάγγας εἴκοσιν; τρεῖς ἡμέρας | same | three stages, twenty parasangs; three days (1.2.15) | leg 9, 3/20, [9, 10]; halt 3 | agree |
| 1.2.19 | διὰ τῆς Λυκαονίας σταθμοὺς πέντε παρασάγγας τριάκοντα | same | five stages, thirty parasangs | leg 10, 5/30, [10, 11] | agree |
| 1.2.20 | σταθμοὺς τέτταρας παρασάγγας εἴκοσι καὶ πέντε; ἡμέρας τρεῖς | same | four stages, twenty-five parasangs; three days | leg 10, 4/25, [11, 13]; halt 3 at Dana | agree |
| 1.2.21 | ἔμεινεν ἡμέραν ἐν τῷ πεδίῳ | same | halted a day in the plain (1.2.21) | halt 1 at the Cilician Gates | agree |
| 1.2.23 | σταθμοὺς τέτταρας παρασάγγας πέντε καὶ εἴκοσιν | same | four stages, twenty-five parasangs | leg 12, 4/25, [14, 16] | agree |
| 1.2.25 | προτέρα Κύρου πέντε ἡμέραις (Epyaxa at Tarsus) | same | five days in advance | branch `menon-into-cilicia`, clue | agree |
| 1.3.1 | ἔμειναν … ἡμέρας εἴκοσιν | same | twenty days (1.3.1) | halt 20 at Tarsus | agree |
| 1.3.20 | ἀπέχοντα δώδεκα σταθμούς (Abrocomas on the Euphrates) | same | twelve stages off (1.3.20) | nothing | agree; a report, not a march |
| 1.4.1 | σταθμοὺς δύο παρασάγγας δέκα ἐπὶ τὸν Ψάρον | same | two stages, ten parasangs (1.4.1) | leg 13, 2/10, [16, 17] | agree |
| 1.4.1 | σταθμὸν ἕνα παρασάγγας πέντε ἐπὶ τὸν Πύραμον | same | "a single stage, five parasangs, to Issi" | leg 14, 1/5, [17, 18] (Phase 8, b4 option A) | agree in number; Dakyns runs it on to Issi |
| 1.4.1 | **σταθμοὺς δύο παρασάγγας πεντεκαίδεκα εἰς Ἰσσούς** | same | **omitted** | leg 15: nothing (its note says why) | **Dakyns omits** (G1) |
| 1.4.2 | ἔμειναν ἡμέρας τρεῖς | same | three days | halt 3 at Issus | agree |
| 1.4.4 | σταθμὸν ἕνα παρασάγγας πέντε ἐπὶ πύλας | same | a single stage, five parasangs (1.4.3) | leg 16, 1/5, [19, 20] | agree |
| 1.4.6 | σταθμὸν ἕνα παρασάγγας πέντε εἰς Μυρίανδον; ἡμέρας ἑπτά | same | a single stage, five parasangs; seven days | leg 18, 1/5, [21, 22]; halt 7 | agree |
| 1.4.9 | σταθμοὺς τέτταρας παρασάγγας εἴκοσιν | same | four stages, twenty parasangs (1.4.8) | leg 19, 4/20, [22, 23] | agree |
| 1.4.10 | σταθμοὺς πέντε παρασάγγας τριάκοντα | same | five stages, thirty parasangs | leg 20, 5/30, [23, 24] | agree |
| 1.4.11 | σταθμοὺς τρεῖς παρασάγγας πεντεκαίδεκα; ἡμέρας πέντε | same | three stages, fifteen parasangs; five days (1.4.11) | leg 21, 3/15, [24, 25]; halt 5 at Thapsacus | agree |
| 1.4.19 | σταθμοὺς ἐννέα παρασάγγας πεντήκοντα; ἡμέρας τρεῖς | same | nine stages, fifty parasangs; three days (1.4.16) | leg 23, 9/50, [26, 28]; halt 3 | agree |
| 1.5.1 | σταθμοὺς ἐρήμους πέντε παρασάγγας τριάκοντα καὶ πέντε | same | five desert stages, thirty-five parasangs (1.5.1) | leg 24, 5/35, [28, 30] | agree |
| 1.5.5 | ἡμέρας τρεῖς (Corsote) | same | three days (1.5.3) | halt 3 at Corsote | agree |
| 1.5.5 | σταθμοὺς ἐρήμους τρισκαίδεκα παρασάγγας ἐνενήκοντα | same | thirteen desert stages, ninety parasangs | leg 26, 13/90, [31, 32] | agree |
| 1.7.1 | σταθμοὺς τρεῖς παρασάγγας δώδεκα; ἐν τῷ τρίτῳ σταθμῷ | same | three stages, twelve parasangs; on the third stage (1.7.1) | leg 27, 3/12, [32, 33] | agree |
| 1.7.14 | σταθμὸν ἕνα παρασάγγας τρεῖς | same | one stage, three parasangs (1.7.9) | leg 27, 1/3, [33, 34] | agree |
| 1.7.19–20 | τῇ ὑστεραίᾳ … τῇ δὲ τρίτῃ | the following day … the third day | next day … on the third day (1.7.15) | leg 28, 2 stages, [34, 35] | agree |
| 1.10.1 | τέτταρες δʼ ἐλέγοντο παρασάγγαι (Ariaeus' flight to the last camp) | same | four parasangs, it was said (1.10.1) | nothing | agree |
| 2.2.8 | εἰς τὸν πρῶτον σταθμόν … ἀμφὶ μέσας νύκτας | same | about midnight reached their first stage (2.2.3) | leg 29, clue | agree |
| 2.2.11 | ἑπτακαίδεκα σταθμῶν τῶν ἐγγυτάτω | same | the seventeen last stages (2.2.10) | nothing | agree |
| 2.3.17 | ἔμειναν ἡμέρας τρεῖς | same | three days (2.3.17) | leg 29, clue | agree |
| 2.4.1 | ἡμέρας πλείους ἢ εἴκοσιν | same | more than twenty days (2.4.1) | halt 20 at Cunaxa | agree (the file rounds "more than twenty" to 20) |
| 2.4.10 | **παρασάγγην καὶ πλέον** (the camps apart) | a parasang or more | **a parasang apart, or rather less** (2.4.7) | nothing | **Dakyns alters** (G10) |
| 2.4.12 | τρεῖς σταθμούς (to the Wall of Media) | same | three stages (2.4.7) | leg 29, 3, [35, 36] | agree |
| 2.4.13 | σταθμοὺς δύο παρασάγγας ὀκτώ | same | two stages, eight parasangs (2.4.13) | leg 30, 2/8, [36, 37] | agree |
| 2.4.25 | σταθμοὺς τέτταρας παρασάγγας εἴκοσιν | same | four stages, twenty parasangs (2.4.21) | leg 32, 4/20, [37, 39] | agree |
| 2.4.27 | σταθμοὺς ἐρήμους ἓξ παρασάγγας τριάκοντα | same | six desert stages, thirty parasangs (2.4.27) | leg 34, 6/30, [40, 42] | agree |
| 2.4.28 | σταθμοὺς ἐρήμους τέτταρας παρασάγγας εἴκοσι; ἐν τῷ πρώτῳ σταθμῷ (Caenae) | same | four desert stages, twenty parasangs; on the first of these stages | leg 36, 4/20, [42, 44]; leg 35 clue | agree |
| 2.5.1 | ἔμειναν ἡμέρας τρεῖς | same | three days (2.5.1) | halt 3 at the Zapatas | agree |
| 3.4.10 | σταθμὸν ἕνα παρασάγγας ἕξ | same | one stage of six parasangs (3.4.10) | leg 38, 1/6, [45, 46] | agree |
| 3.4.13 | σταθμὸν ἕνα παρασάγγας τέτταρας | same | one stage, four parasangs (3.4.10) | leg 39, 1/4, [46, 47] | agree |
| 3.4.23–24 | σταθμοὺς τέτταρας; τῷ πέμπτῳ | same | four stages, but ere the fifth (3.4.21) | leg 39, 4, [46, 47] | agree |
| 3.4.31–32 | ἔμειναν ἡμέρας τρεῖς; τετάρτῃ ἡμέρᾳ | same | three days; on the fourth day (3.4.26) | leg 39, clue | agree |
| 4.3.2 | ἑπτὰ ἡμέρας (through the Carduchi) | same | seven days (4.3.1) | leg 39, 7, [47, 48] | agree |
| 4.4.1 | οὐ μεῖον ἢ πέντε παρασάγγας | same | not less than five parasangs (4.4.1) | leg 40, 1/5, [48, 50] | agree |
| 4.4.3 | σταθμοὺς δύο παρασάγγας δέκα | same | two stages, ten parasangs | leg 40, 2/10, [48, 50] | agree |
| 4.4.3 | σταθμοὺς τρεῖς παρασάγγας πεντεκαίδεκα | same | three stages, fifteen parasangs | leg 40, 3/15, [48, 50] | agree |
| 4.4.7 | σταθμοὺς τρεῖς διὰ πεδίου παρασάγγας πεντεκαίδεκα | same | three stages, fifteen parasangs (4.4.5) | leg 41, 3/15, [50, 51] | agree |
| 4.5.2 | σταθμοὺς ἐρήμους τρεῖς παρασάγγας πεντεκαίδεκα | same | three desert stages, fifteen parasangs (4.5.1) | leg 41, 3/15, [50, 51] | agree |
| 4.5.3 | σταθμοὺς τρεῖς παρασάγγας πεντεκαίδεκα | **three stages, thirteen parasangs** | three stages, fifteen parasangs (4.5.1) | leg 42, 3/15, [51, 52] | Marchant and Dakyns agree; Brownson reads 13 (G15) |
| 4.6.1 | ἡμέρα ἦν ὀγδόη | when seven days had passed | when a week had passed, on the eighth day (4.6.1) | halt 7 at the Armenian villages | agree |
| 4.6.2 | ἐν τῷ τρίτῳ σταθμῷ | same | the third stage (4.6.2) | leg 44, 3, [53, 54] | agree |
| 4.6.4 | ἑπτὰ σταθμοὺς ἀνὰ πέντε παρασάγγας τῆς ἡμέρας | same | seven stages at the rate of five parasangs a day | leg 44, 7/35, [53, 54] | agree |
| 4.6.5 | σταθμοὺς δύο παρασάγγας δέκα | same | another couple of stages, ten parasangs | leg 45, 2/10, [54, 55] | agree |
| 4.7.1 | σταθμοὺς πέντε παρασάγγας τριάκοντα | same | five stages, thirty parasangs (4.7.1) | leg 45, 5/30, [55, 56] | agree |
| 4.7.15 | σταθμοὺς ἑπτὰ παρασάγγας πεντήκοντα | same | seven stages, fifty parasangs (4.7.13) | leg 45, 7/50, [56, 57] | agree |
| 4.7.18 | σταθμοὺς τέτταρας παρασάγγας εἴκοσι; ἡμέρας τρεῖς | same | four stages, twenty parasangs; three days | leg 46, 4/20, [58, 59]; clue | agree |
| 4.7.19 | σταθμοὺς τέτταρας παρασάγγας εἴκοσι | same | four stages of twenty parasangs (4.7.19) | leg 46, 4/20, [59, 60] | agree |
| 4.7.20–21 | πέντε ἡμερῶν; τῇ πέμπτῃ ἡμέρᾳ | same | within five days; on the fifth day | leg 47, 5, [60, 61] | agree |
| 4.8.1 | σταθμοὺς τρεῖς παρασάγγας δέκα; τῇ πρώτῃ ἡμέρᾳ | same | three stages, ten parasangs; on the first day (4.8.1) | leg 48, 3/10, [61, 63] | agree |
| 4.8.8 | ἐν τρισὶν ἡμέραις (the Macrones' escort) | same | three days (4.8.5) | leg 48, clue | agree |
| 4.8.22 | δύο σταθμοὺς παρασάγγας ἑπτά; ἡμέρας ἀμφὶ τὰς τριάκοντα | same | two stages, seven parasangs; about thirty days (4.8.22) | leg 48, 2/7, [63, 64]; halt 30 | agree |
| 5.3.2–3 | τριταῖοι εἰς Κερασοῦντα; ἡμέρας δέκα | on the third day; ten days | that day and the next, on the third; ten days (5.3.1) | leg 49, 3, [64, 66]; halt 10 | agree |
| 5.5.1 | ὀκτὼ σταθμούς | same | eight stages (5.5.1) | leg 50, 8, [67, 68] | agree |
| 5.5.3, 5.5.5 | δύο ἡμέρας; ἡμέρας τετταράκοντα πέντε | same | in two days; forty-five days (5.5.2) | leg 50, 2, [68, 69]; halt 45 | agree |
| 6.1.14–15 | ἔπλεον ἡμέραν καὶ νύκτα; τῇ δʼ ἄλλῃ (at Sinope) | a day and a night; on the second day | a day and a night; on the following day (6.1.11) | leg 51, 1, [69, 70] | agree (the file counts the day and night as one) |
| 6.1.17 | ἡμέρας πέντε | same | five days (6.1.17) | halt 5 at Harmene | agree |
| 6.2.1 | ἡμέρας δύο παρὰ γῆν | same | two days' voyage (6.2.1) | leg 53, 2, [71, 72] | agree |
| 6.2.12 | **ἡμέρᾳ ἕκτῃ ἢ ἑβδόμῃ** (the end of Cheirisophus' command) | same | **omitted** (6.2.10) | nothing | **Dakyns omits**; no bearing on the line |
| 6.4.2 | ἡμέρας μάλα μακρᾶς πλοῦς (Byzantium to Heraclea) | same | a long day's voyage (6.4.1) | leg 55, clue | agree |
| 6.6.38 | μίαν ἡμέραν καὶ νύκτα; ἑκταῖοι; ἡμέρας ἑπτά | same | one day and night; on the sixth day; seven days (6.6.35) | leg 56, 6, [75, 76]; halt 7 | agree |
| 7.3.12, 7.3.16 | ἑπτὰ ἡμερῶν; δώδεκα ἡμερῶν (from the sea) | same | seven days' journey; twelve days' journey (7.3.9, 7.3.16) | nothing | agree |
| 7.6.1 | δυοῖν μηνοῖν (with Seuthes) | same | nearly two months (7.6.1) | nothing | agree |

The day-adjectives (τριταῖοι, ἑκταῖοι) count inclusively, the day of setting out as the
first: τριταῖοι ἀφίκοντο is "arrived on the third day", three days on the road. The file
reads them that way (three stages to Cerasus, six to Chrysopolis), and so does Dakyns.

### 1b. Distances in stadia, and the dimensions of the country

| § | Greek | Brownson | Dakyns (mark) | where it is recorded | verdict |
| --- | --- | --- | --- | --- | --- |
| 1.2.5 | Maeander δύο πλέθρα | same | two hundred feet (1.2.1) | leg 1 clue | agree (Dakyns' footnote: a plethron about 101 feet) |
| 1.2.8 | Marsyas εἴκοσι καὶ πέντε ποδῶν | same | five-and-twenty feet (1.2.6) | — | agree |
| 1.2.23 | Cydnus δύο πλέθρων | same | two hundred feet (1.2.21) | — | agree |
| 1.4.1 | **Psarus τρία πλέθρα** | three plethra | **two hundred feet** (1.4.1) | **leg 13 clue: "two hundred feet broad"** | **Dakyns alters** (G2) |
| 1.4.1 | **Pyramus τὸ εὖρος στάδιον** | a stadium | **omitted** | — | **Dakyns omits** (with the stage) |
| 1.4.4 | between the walls στάδιοι τρεῖς; Carsus πλέθρου | same | scarcely more than six hundred yards; a hundred feet (1.4.3) | leg 17 clue | agree |
| 1.4.9 | Chalus πλέθρου | same | a hundred feet (1.4.8) | leg 19 clue | agree |
| 1.4.10 | Dardas πλέθρου | same | a hundred feet | leg 20 clue | agree |
| 1.4.11 | Euphrates τεττάρων σταδίων | same | nearly half a mile (1.4.11) | leg 21 clue | agree |
| 1.5.4 | Mascas πλεθριαῖος | same | one hundred feet (1.5.3) | leg 24 clue | agree |
| 1.7.14 | ditch ὀργυιαὶ πέντε wide, τρεῖς deep | five fathoms, three fathoms | thirty feet, eighteen feet (1.7.9) | leg 27 clue | agree |
| 1.7.15 | ditch ἐπὶ δώδεκα παρασάγγας; the passage ὡς εἴκοσι ποδῶν; canals πλεθριαῖαι, a parasang apart | same | twelve parasangs; twenty feet; a hundred feet, one parasang apart (1.7.15) | leg 27 clues | agree |
| 1.8.17 | τρία ἢ τέτταρα στάδια (the lines apart) | same | three or four furlongs (1.8.16) | — | agree |
| 1.10.4 | ὡς τριάκοντα στάδια | same | something like three miles (1.10.3) | — | agree |
| 2.2.6 | 360 stadia from the field to Babylon (the manuscripts' note) | same | 360 stades, in a footnote (2.2.3) | episode `reckoning-of-the-march-up` | agree |
| 2.4.12 | Wall of Media εὖρος εἴκοσι ποδῶν, ὕψος ἑκατόν, εἴκοσι παρασάγγαι | same | twenty feet, a hundred feet, twenty parasangs (2.4.7) | leg 29 clue | agree |
| 2.4.13 | Sittace πεντεκαίδεκα σταδίους from the river | same | fifteen furlongs (2.4.13) | — | agree |
| 2.4.25 | Physcus πλέθρου | same | a hundred feet (2.4.21) | leg 32 clue | agree |
| 2.5.1 | Zapatas τεττάρων πλέθρων | same | four hundred feet (2.5.1) | leg 36 clue | agree |
| 3.2.34 | κῶμαι … οὐ πλέον εἴκοσι σταδίων | same | not more than two miles and a half (3.2.31) | — | agree |
| 3.3.11 | οὐ πλέον πέντε καὶ εἴκοσι σταδίων (the whole day) | not more than twenty-five stadia | not much more than three miles (3.3.10) | — | Dakyns loosens "not more than" to "not much more than" |
| 3.4.3 | ὅσον ὀκτὼ σταδίους from the ravine | same | about a mile (3.4.3) | — | agree |
| 3.4.7–9 | Larisa: wall 25 ft wide, 100 high, circuit 2 parasangs, base 20 ft; pyramid 1 × 2 plethra | same | the same in feet (3.4.3) | — | agree |
| 3.4.10–11 | Mespila: base 50 × 50 ft; **wall 50 ft wide, ὕψος ἑκατόν**; circuit ἓξ παρασάγγαι | a hundred in height | **"the height thereof four hundred"** (3.4.10) | — | **Dakyns alters** (G10) |
| 3.4.34, 3.4.37 | οὐ μεῖον ἑξήκοντα σταδίων (the Persian camp); ὅσον ἑξήκοντα σταδίους (the march) | sixty stadia; no less than sixty stadia | seven or eight miles; seven and a half miles (3.4.34) | — | agree |
| 4.3.1, 4.3.5 | the Centrites ὡς δίπλεθρος; six or seven stadia from the mountains; banks three or four plethra off | same | two hundred feet; six or seven furlongs; a hundred yards or more (4.3.1) | — | agree |
| 4.3.16 | ὡς τέτταρες στάδιοι to the ford | same | about four furlongs (4.3.10) | — | agree |
| 4.4.7 | Tiribazus ἀπέχων ὡς δέκα σταδίους | about ten stadia | more than a mile off (4.4.5) | — | Dakyns turns "about" into "more than" |
| 4.5.4 | snow ὀργυιά deep | a fathom | six feet (4.5.1) | leg 42 clue | agree |
| 4.5.19, 4.5.22 | four stadia; πρὶν εἴκοσι στάδια | same | half a mile; twenty furlongs (4.5.19) | — | agree |
| 4.6.4 | Phasis εὖρος πλεθριαῖον | same | a hundred feet (4.6.2) | leg 44 clue | agree |
| 4.6.6, 4.6.11, 4.6.21 | εἰς τριάκοντα σταδίους; πλέον ἢ ἐφʼ ἑξήκοντα στάδια; ὡς δέκα σταδίους | same | three or four miles; nearly seven miles; ten furlongs | — | agree, but Dakyns turns "more than sixty stadia" into "nearly seven miles" |
| 4.7.6 | σχεδὸν τρία ἡμίπλεθρα; πλέθρον; ἡμίπλεθρον | same | 150, 100 and 50 feet (4.7.6) | — | agree |
| 4.7.18 | Harpasus τεττάρων πλέθρων | same | four hundred feet (4.7.13) | leg 45 clue | agree |
| 4.8.27 | **στάδιον** (the boys' race) | a stadium race | **"a mile race"** (4.8.27) | — | **Dakyns alters**; not a distance of the march |
| 5.2.4 | στάδια πέντε ἢ ἕξ (the peltasts ahead) | same | five or six furlongs (5.2.1) | — | agree |
| 5.4.31 | ὀγδοήκοντα στάδια between the Mossynoecian towns | same | ten miles (5.4.30) | — | agree |
| 5.6.9 | Thermodon, Iris τρία πλέθρα; Halys οὐκ ἔλαττον δύο σταδίων | same | three hundred feet; at least two furlongs (5.6.9) | — | agree |
| 6.2.2–3 | the cleft βάθος πλέον ἢ ἐπὶ δύο στάδια; Lycus δύο πλέθρων | same | more than two furlongs; two hundred feet (6.2.1) | — | agree |
| 6.3.1, 6.3.20 | ὡς τριάκοντα σταδίους from the sea; ὡς τετταράκοντα σταδίους | same | thirty furlongs; forty furlongs | branch `arcadians-to-calpe` clue | agree |
| 6.4.3–5 | cliff οὐδαμῇ μεῖον εἴκοσιν ὀργυιῶν; neck τεττάρων πλέθρων; ὅσον ἐπὶ εἴκοσι σταδίους inland | same | twenty fathoms; four hundred feet; twenty furlongs (6.4.3) | — | agree |
| 6.5.5, 6.5.8, 6.5.32 | πεντεκαίδεκα στάδια (twice); ὡς ἑξήκοντα to the camp | same | two miles (twice); something like seven miles | — | agree |
| 7.2.17, 7.3.2, 7.3.7 | ἑξήκοντα στάδια; ὡς δέκα στάδια; τριάκοντα σταδίους | same | sixty furlongs; ten furlongs; not much more than three miles | — | agree |
| 7.5.15 | ὡς τριάκοντα στάδια from the sea (above Selymbria) | same | about three miles (7.5.14) | leg 61 clue | agree |

### 1c. The manuscripts' totals

| § | Greek (Marchant) | Brownson | Dakyns (a footnote) | where it is recorded | verdict |
| --- | --- | --- | --- | --- | --- |
| 2.2.6 | σταθμοὶ 93, παρασάγγαι 535, στάδιοι 16,050; to Babylon 360 stadia | same | 93 stages, 535 parasangs, 16,050 furlongs; 360 stades (2.2.3, n. 1) | episode `reckoning-of-the-march-up` | agree |
| 5.5.4 | σταθμοὶ 122, παρασάγγαι 620, **στάδιοι μύριοι καὶ ὀκτακισχίλιοι καὶ ἑξακόσιοι** (18,600), ὀκτὼ μῆνες | 18,600 | **eighteen thousand stades** (5.5.2, n. 1) | episode `cotyora-march-tally`: "18,000 stades" | **Dakyns alters** (G6); 620 × 30 = 18,600 |
| 7.8.26 | σταθμοὶ 215, **παρασάγγαι 1,150, στάδια 34,255**, ἐνιαυτὸς καὶ τρεῖς μῆνες | same as Marchant | 215 stages, **1,155 parasangs, 34,650 stades** (7.8.20, n. 7) | episode `journey-tally-appendix`: 1,155 and 34,650 | **Dakyns differs** (G6): his figures are consistent with each other (1,155 × 30 = 34,650), Marchant's are not (1,150 × 30 = 34,500); a reading, which this check cannot settle |

### 1d. What a rule admitting the Greek's figure would take

Today a figure is recorded only in Dakyns' words: `seed_legs.py` finds the sentence by a
verbatim `find` phrase of Dakyns, parses the numbers out of his English, and cites the
section mark in force. The Greek has exactly one stage-and-parasang figure that Dakyns
lacks (1.4.1, to Issus), and no figure of the march where the two disagree. To record that
one figure the rule would need:

1. a source field on a figure, `"text": "greek"` beside the default `"dakyns"`;
2. the Greek read from the committed file, `data/raw/perseus_xenophon_anabasis_grc2.xml.gz`
   (standard library: `gzip` and `xml.etree`), the `find` phrase a verbatim fragment of
   the Greek (here σταθμοὺς δύο παρασάγγας πεντεκαίδεκα εἰς Ἰσσούς), the numbers parsed
   from the Greek numerals (a dozen words cover the march) or given in the table and
   checked against the fragment;
3. the citation the standard section the fragment stands in (1.4.1), which is also a mark
   Dakyns prints, so `TextIndex` resolves it;
4. `validate_legs()` taught that a Greek `read` is checked against the Greek file, and
   the provenance card and the sidebar sentence saying "in the Greek; not in Dakyns'
   translation";
5. the owner's word that the Greek may supply a figure where the translation is silent,
   never where the two disagree (they nowhere do).

## 2. The place names

### 2a. The Greek form at every cited passage

The table gives, for each named place, the Greek forms found in the sections its citations
cover (the mark and the sections up to the next mark), with the section of each, and
where a cited passage does not name the place in Greek, what the Greek has there. Persons'
names that coincide with places are left out. Where the Greek names a people for a region
(Μῆδοι, Κόλχοι), the ethnic is the form.

| place | Dakyns | the Greek at the cited passages | not named at |
| --- | --- | --- | --- |
| `sardis` | Sardis | Σάρδεις (1.2.2, 1.2.3, 1.2.4); Σάρδεων (1.2.5) |  |
| `maeander_river` | River Maeander | Μαίανδρον (1.2.5, 1.2.8); Μαίανδρος (1.2.7) |  |
| `colossae` | Colossae | Κολοσσάς (1.2.6) |  |
| `celaenae` | Celaenae | Κελαινάς (1.2.7); Κελαινῶν (1.2.7, 1.2.9); Κελαιναῖς (1.2.8) |  |
| `marsyas_river` | River Marsyas | Μαρσύου (1.2.8); Μαρσύαν (1.2.8); Μαρσύας (1.2.8) |  |
| `peltae` | Peltae | Πέλτας (1.2.10) |  |
| `ceramon_agora` | Ceramon Agora | Κεράμων (1.2.11) |  |
| `caystru_pedion` | Plain of the Cayster | Καΰστρου (1.2.11) |  |
| `thymbrium` | Thymbrium | Θύμβριον (1.2.13) |  |
| `tyriaeum` | Tyriaeum | Τυριάειον (1.2.14) |  |
| `iconium` | Iconium | Ἰκόνιον (1.2.19) |  |
| `lycaonia` | Lycaonia | Λυκαονίας (1.2.19) |  |
| `cappadocia` | Cappadocia | Καππαδοκίας (1.2.20, 1.9.7) |  |
| `dana` | Dana | Δάναν (1.2.20) |  |
| `cilician_gates` | Cilician Gates | Κιλικίαν (1.2.21); Κιλικίᾳ (1.2.21); Κίλικες (1.2.22); Κιλικίας (1.2.23); and 1 more |  |
| `cilicia` | Cilicia | Κιλικίαν (1.2.21); Κιλικίᾳ (1.2.21, 1.4.5); Κίλικες (1.2.22); Κιλικίας (1.2.23, 1.4.4); and 4 more |  |
| `tarsus` | Tarsus | Ταρσούς (1.2.23); Ταρσοὺς (1.2.25) | 1.3.1: the Greek has ἐνταῦθα, "there"; Dakyns supplies the name |
| `cydnus_river` | River Cydnus | Κύδνος (1.2.23) |  |
| `psarus_river` | River Psarus | Ψάρον (1.4.1) |  |
| `pyramus_river` | River Pyramus | Πύραμον (1.4.1) |  |
| `issus` | Issus | Ἰσσούς (1.4.1) |  |
| `syrian_gates` | Gates of Cilicia and Syria | Κιλικίας (1.4.4); Κιλίκων (1.4.4); Κιλικίᾳ (1.4.5) |  |
| `carsus_river` | River Carsus | Κάρσος (1.4.4) |  |
| `myriandus` | Myriandus | Μυρίανδον (1.4.6) |  |
| `chalus_river` | River Chalus | Χάλον (1.4.9) |  |
| `dardas_river` | River Dardas | Δάρδατος (1.4.10) |  |
| `thapsacus` | Thapsacus | Θάψακος (1.4.11) |  |
| `euphrates` | River Euphrates | Εὐφράτην (1.4.11, 1.4.14, 1.5.1…) |  |
| `syria` | Syria | Συρίας (1.4.10, 1.4.19); Σύροι (1.4.9) |  |
| `araxes_river_syria` | River Araxes (Syrian) | Ἀράξην (1.4.19) |  |
| `arabia` | Arabia | Ἀραβίας (1.5.1) |  |
| `mascas_river` | River Mascas | Μάσκαν (1.5.4); Μάσκα (1.5.4) |  |
| `corsote` | Corsote | Κορσωτή (1.5.4) |  |
| `pylae` | Pylae | Πύλας (1.5.5) |  |
| `charmande` | Charmande | Χαρμάνδη (1.5.10) |  |
| `babylonia` | Babylonia | Βαβυλωνίας (1.7.1) |  |
| `kings_ditch` | The King's Ditch | — | τάφρος, "the trench", never named |
| `cunaxa` | Battlefield (Cunaxa) | — | never named by Xenophon (Plutarch, *Art.* 8.2: Κούναξα) |
| `wall_of_media` | Wall of Media | Μηδίας (2.4.12) |  |
| `tigris` | River Tigris | Τίγρητος (2.4.13, 2.4.17, 2.4.21…); Τίγρητα (2.4.13, 2.4.14, 2.4.22…) |  |
| `sittace` | Sittace | Σιττάκη (2.4.13) |  |
| `physcus_river` | River Physcus | Φύσκον (2.4.25) |  |
| `opis` | Opis | Ὦπις (2.4.25) |  |
| `media` | Media | Μηδίας (2.4.27); Μῆδοι (3.4.7, 3.4.10, 3.4.11); Μήδων (3.4.8) |  |
| `villages_of_parysatis` | Villages of Parysatis | Παρυσάτιδος (2.4.27) |  |
| `caenae` | Caenae | Καιναί (2.4.28) |  |
| `zapatas_river` | River Zapatas | Ζαπάταν (2.5.1, 3.3.6) |  |
| `larisa` | Larisa (Assyrian) | Λάρισα (3.4.7) |  |
| `mespila` | Mespila | Μέσπιλα (3.4.10) |  |
| `carduchia` | Country of the Carduchi | Καρδοῦχοι (4.1.8, 4.1.9, 4.1.11); Καρδούχων (4.1.10, 4.3.1, 4.3.2); Καρδούχους (3.5.15, 3.5.17) |  |
| `centrites_river` | River Centrites | Κεντρίτην (4.3.1) |  |
| `armenia` | Armenia | Ἀρμενίαν (4.3.1, 4.3.3); Ἀρμένιοι (4.3.4); Ἀρμενίας (4.4.1); Ἀρμενία (4.4.4, 4.5.34); and 1 more | 4.5.1, 4.6.1: the setting, not named there |
| `teleboas_river` | River Teleboas | Τηλεβόαν (4.4.3) |  |
| `euphrates_sources` | Sources of the Euphrates | Εὐφράτην (4.5.2) |  |
| `armenian_snow_plain` | Snowy plain near Erzurum | — | no name in the Greek (a described stage) |
| `armenian_villages` | Underground villages near Erzurum | — | no name in the Greek (κῶμαι, described) |
| `phasis_river_armenia` | River Phasis (Armenian) | Φᾶσιν (4.6.4) |  |
| `phasiani` | Country of the Phasiani | Φασιανοί (4.6.5) |  |
| `taochi` | Country of the Taochi | Ταόχους (4.7.1); Τάοχοι (4.7.1) |  |
| `chalybes` | Country of the Chalybes | Χαλύβων (4.7.15); Χάλυβας (5.5.1) |  |
| `harpasus_river` | River Harpasus | Ἅρπασον (4.7.18) |  |
| `scythini` | Country of the Scythini | Σκυθηνῶν (4.7.18) |  |
| `gymnias` | Gymnias | Γυμνιάς (4.7.19) |  |
| `theches` | Mount Theches | Θήχης (4.7.21) |  |
| `euxine` | The Euxine Sea | Εὐξείνῳ (4.8.22); Πόντῳ (4.8.22, 5.6.15, 5.6.19); Πόντον (5.6.16, 5.6.20) | 4.7.19: ἡ θάλαττα, "the sea" |
| `macrones` | Country of the Macrones | Μακρώνων (4.8.1); Μάκρωνες (4.8.3, 4.8.5, 4.8.7…) |  |
| `colchis` | Country of the Colchians | Κόλχων (4.8.8, 4.8.22, 4.8.24); Κόλχοι (4.8.9); Κολχίδα (4.8.23) | 4.8.16: the setting, not named there |
| `trapezus` | Trapezus | Τραπεζοῦντα (4.8.22); Τραπεζούντιοι (4.8.23); Τραπεζούντιον (5.4.2) |  |
| `drilae` | Country of the Drilae | Δρίλας (5.2.1, 5.2.2); Δρίλαις (5.2.3) |  |
| `cerasus` | Cerasus | Κερασοῦντα (5.3.2, 5.7.16); Κερασουντίοις (5.7.13, 5.7.20); Κερασοῦντι (5.7.17, 5.7.19); Κερασούντιοι (5.7.17, 5.7.20, 5.7.22); and 1 more |  |
| `mossynoeci` | Country of the Mossynoeci | Μοσσυνοίκων (5.4.2, 5.4.4, 5.4.8…); Μοσσύνοικοι (5.4.5, 5.4.27, 5.4.28) |  |
| `tibareni` | Country of the Tibareni | Τιβαρηνούς (5.5.2); Τιβαρηνῶν (5.5.2, 5.5.3) |  |
| `cotyora` | Cotyora | Κοτύωρα (5.5.3, 5.5.4); Κοτυωριτῶν (5.5.6, 5.5.7) | 5.6.15: τοῖς παροῦσι, "who were there", Dakyns supplies the name; 5.8.1 the setting |
| `sinope` | Sinope | Σινώπην (6.1.15); Σινώπης (5.5.7, 6.1.15); Σινωπεῖς (6.1.15); Σινωπέων (4.8.22, 5.5.3, 5.5.8) | 6.1.17: the setting (Harmene), not named there |
| `harmene` | Harmene | Ἁρμήνην (6.1.15); Ἁρμήνῃ (6.1.17) |  |
| `heraclea_pontica` | Heraclea | Ἡράκλειαν (6.2.1); Ἡρακλεῶται (6.2.3, 6.2.8); Ἡρακλεώτας (6.2.4); Ἡρακλεωτῶν (6.2.17, 6.2.18); and 1 more |  |
| `acherusian_chersonese` | Acherusian Chersonese | Ἀχερουσιάδι (6.2.2) |  |
| `bithynian_thrace` | Bithynian Thrace | Θρᾷκες (6.3.4, 6.3.11, 6.4.2); Θρᾴκῃ (6.4.1); Θρᾴκη (6.4.1); Βιθυνοί (6.4.2) |  |
| `calpe` | Calpe Harbour | Κάλπης (6.2.17, 6.4.1, 6.4.3) | 6.4.22, 6.5.7: the setting, not named there |
| `chrysopolis` | Chrysopolis | Χρυσόπολιν (6.6.38) |  |
| `byzantium` | Byzantium | Βυζαντίῳ (6.2.13, 7.1.2); Βυζάντιον (7.1.3); Βυζάντιοι (7.1.19) | 7.1.13: the setting, not named there |
| `thracian_villages_byzantium` | Thracian villages above Byzantium | Θρᾳκίων (7.1.13); Θρᾴκης (7.1.14); Θρᾳκῶν (7.2.1) |  |
| `perinthus` | Perinthus | Πέρινθον (7.2.8, 7.2.11); Περινθίους (7.2.8); Περινθίων (7.2.11) |  |
| `selymbria` | Selymbria | Σηλυμβρίας (7.5.15) |  |
| `thynians` | Country of the Thynians | Θυνοί (7.2.22, 7.4.14) |  |
| `delta_of_thrace` | The Delta of Thrace | Δέλτα (7.1.33, 7.5.1); Θρᾴκης (7.1.33); Θρᾷκας (7.5.1) |  |
| `melinophagi` | Country of the Melinophagi | Μελινοφάγων (7.5.12) |  |
| `salmydessus` | Salmydessus | Σαλμυδησσόν (7.5.12) |  |
| `lampsacus` | Lampsacus | Λάμψακον (7.8.1); Λαμψακηνοὶ (7.8.3); Λαμψάκῳ (7.8.6) |  |
| `ophrynium` | Ophrynium | Ὀφρύνιον (7.8.5) |  |
| `troad` | The Troad | Τρῳάδος (7.8.7) |  |
| `mount_ida` | Mount Ida | Ἴδην (7.8.7) |  |
| `antandrus` | Antandrus | Ἄντανδρον (7.8.7) |  |
| `thebe_plain` | Plain of Thebe | Θήβης (7.8.7) |  |
| `adramyttium` | Adramyttium | Ἀδραμυττίου (7.8.8) |  |
| `certonus` | Certonus | Κερτωνοῦ (7.8.8) |  |
| `caicus_plain` | Plain of the Caicus | Καΐκου (7.8.8) |  |
| `pergamum` | Pergamum | Πέργαμον (7.8.8, 7.8.23) |  |
| `asidates_tower` | Tower of Asidates | Ἀσιδάτης (7.8.9, 7.8.21); Ἀσιδάτην (7.8.12) | ἡ τύρσις, "the tower"; named only through Asidates |
| `halisarna` | Halisarna | Ἁλισάρνης (7.8.17) |  |
| `parthenium` | Parthenium | Παρθενίου (7.8.15); Παρθένιον (7.8.21) |  |
| `apollonia_mysia` | Apollonia (Mysian) | Ἀπολλωνίας (7.8.15) |  |
| `comania` | Comania | Κομανίας (7.8.15) |  |
| `persia` | Persia | Περσικοῦ (1.8.21); Πέρσης (1.6.1, 1.8.1, 7.8.9); Περσῶν (1.6.1, 1.8.29); Πέρσας (1.6.4, 1.8.6) |  |
| `lydia` | Lydia | Λυδίας (1.9.7); Λυδὸν (3.1.31) |  |
| `greater_phrygia` | Greater Phrygia | Φρυγίας (1.2.6, 1.2.7, 1.2.19…); Φρυγίαν (6.4.24) |  |
| `castolus` | Plain of Castolus | Καστωλοῦ (1.1.2, 1.9.7) |  |
| `miletus` | Miletus | Μιλήτου (1.1.6); Μιλήτῳ (1.1.7); Μίλητον (1.1.7); Μιλησία (1.10.3) |  |
| `ionia` | Ionia | Ἰωνικαὶ (1.1.6) |  |
| `peloponnese` | The Peloponnese | Πελοποννησίους (1.1.6); Πελοποννήσου (1.4.2) |  |
| `lacedaemon` | Lacedaemon | Λακεδαιμόνιος (1.1.9, 1.4.2, 1.4.3); Λακωνικὸς (4.1.18); Σπαρτιάτην (4.8.25); Λάκωνα (5.1.15); and 6 more | 6.6.2: ὁ ἁρμοστής (Dakyns "the Spartan governor"); 7.2.3: Aristarchus' office only |
| `chersonese` | The Chersonese | Χερρονήσῳ (1.1.9); Χερρονήσου (1.1.9, 1.3.4); Χερρόνησον (7.1.13, 7.6.14) |  |
| `thrace` | Thrace | Θρᾳξὶ (1.1.9); Θρᾷκας (1.3.4); Θρᾷξ (2.2.7, 7.1.5); Θρᾳκῶν (2.2.7); and 1 more | 7.2.28: the Odrysian line, not "Thrace" |
| `thessaly` | Thessaly | Θετταλὸς (1.1.10, 1.2.6, 5.8.23); Θετταλίᾳ (1.1.10) |  |
| `boeotia` | Boeotia | Βοιώτιον (1.1.11); Βοιώτιος (5.6.19); Βοιωτίας (3.1.31) | 3.1.26: the verb βοιωτιάζων, "speaking Boeotian" |
| `stymphalus` | Stymphalus | Στυμφάλιον (1.1.11); Στυμφάλιος (3.1.31) |  |
| `achaea` | Achaea | Ἀχαιόν (1.1.11); Ἀχαιὸς (6.2.4, 7.2.1); Ἀχαιὸν (6.2.7); Ἀχαιοί (6.2.9, 6.2.10); and 3 more |  |
| `megara` | Megara | Μεγαρεὺς (1.2.3, 1.4.7); Μεγαρέων (6.2.1) |  |
| `arcadia` | Arcadia | Ἀρκάδι (1.2.1); Ἀρκάς (2.5.31); Ἀρκὰς (2.5.33, 4.1.18, 7.3.23); Ἀρκάδες (6.2.9, 6.2.10, 6.2.12); and 1 more |  |
| `pisidia` | Pisidia | Πισίδας (1.1.11, 1.2.1, 1.2.4); Πισιδῶν (1.1.11) |  |
| `mysia` | Mysia | Μυσίᾳ (1.2.11); Μυσοὺς (1.6.7); Μυσίας (7.8.8) | 7.8.1: the Greek has παρὰ θάλατταν τῆς Ἀσίας, "along the sea of Asia" (7.8.7); Dakyns "the seaboard of Mysia". The Greek names Mysia at 7.8.8 (Πέργαμον τῆς Μυσίας) |
| `aeolis` | The Aeolis | Αἰολίδος (5.6.24) |  |
| `parrhasia` | Parrhasia | Παρράσιον (1.1.2); Παρράσιος (4.1.27, 4.7.8, 6.5.2) |  |
| `samos` | Samos | Σάμιος (1.7.5) |  |
| `egypt` | Egypt | Αἰγύπτιος (1.4.2); Αἰγύπτιοι (1.8.9) |  |
| `phoenicia` | Phoenicia | Φοινίκης (1.4.5, 1.7.12); Φοινίκων (1.4.6) |  |
| `syracuse` | Syracuse | Συρακόσιος (1.2.9) |  |
| `ambracia` | Ambracia | Ἀμπρακιώτην (1.7.18) |  |
| `susa` | Susa | Σούσων (2.4.25) |  |
| `ecbatana` | Ecbatana | Ἐκβατάνων (2.4.25) |  |
| `babylon` | Babylon | Βαβυλῶνα (1.4.11, 1.4.13) |  |
| `amphipolis` | Amphipolis | Ἀμφιπολίτης (1.10.7) |  |
| `crete` | Crete | Κρῆτας (1.2.9) |  |
| `rhodes` | Rhodes | Ῥοδίους (3.3.16); Ῥόδιοι (3.3.17, 3.4.15); Ῥόδιος (3.5.8) |  |
| `teuthrania` | Teuthrania | Τευθρανίας (2.1.3) |  |
| `thebes` | Thebes | Θηβαῖος (2.1.10, 7.1.33) |  |
| `leontini` | Leontini | Λεοντίνῳ (2.6.16) |  |
| `dolopia` | Dolopia | Δόλοπας (1.2.6) |  |
| `aenis` | Aenis | Αἰνιᾶνας (1.2.6); Αἰνιᾶνες (6.1.7) |  |
| `olynthus` | Olynthus | Ὀλυνθίους (1.2.6); Ὀλύνθιος (7.4.7) |  |
| `athens` | Athens | Ἀθηναῖος (3.1.4, 3.3.20, 5.1.16…); Ἀθηναίῳ (3.1.5); Ἀθήνας (3.1.5, 3.2.11); Ἀθήνησι (4.8.4); and 1 more |  |
| `delphi` | Delphi | Δελφοὺς (3.1.5); Δελφοῖς (5.3.5) |  |
| `elis` | Elis | Ἠλεῖος (3.1.34) |  |
| `lotus_eaters` | Land of the Lotus-eaters | — | λωτοφάγοι, lower case in the edition (3.2.25) |
| `assyria` | Assyria | Ἀσσύριοι (7.8.15) |  |
| `sicyon` | Sicyon | Σικυώνιος (3.4.47) |  |
| `methydrium` | Methydrium | Μεθυδριεὺς (4.1.27, 4.6.20, 4.7.9); Μεθυδριεύς (4.7.12) |  |
| `acarnania` | Acarnania | Ἀκαρνάν (4.8.18) | 4.3.22: Αἰσχίνης without an ethnic; Dakyns adds "an Arcarnanian" (the Greek gives Ἀκαρνάν at 4.8.18) |
| `chios` | Chios | Χῖος (4.1.28) |  |
| `lusi` | Lusi | Λουσιεὺς (4.2.21); Λουσιέα (4.7.11); Λουσιεύς (4.7.12) |  |
| `temnos` | Temnos | Τημνίτην (4.4.15) |  |
| `ephesus` | Ephesus | Ἐφεσίᾳ (5.3.4); Ἐφεσίας (5.3.6); Ἐφέσῳ (5.3.8, 5.3.12) |  |
| `scillus` | Scillus | Σκιλλοῦντι (5.3.7, 5.3.8) |  |
| `olympia` | Olympia | Ὀλυμπίαν (5.3.7, 5.3.11); Ὀλυμπίᾳ (5.3.11) |  |
| `phasis_colchis` | Phasis (Colchian) | Φᾶσιν (5.6.36, 5.7.1, 5.7.5) |  |
| `dardanus` | Dardanus | Δαρδανεὺς (5.6.19, 5.6.21); Δαρδανέα (5.6.21) |  |
| `asine` | Asine | Ἀσιναῖος (5.3.4) |  |
| `paphlagonia` | Paphlagonia | Παφλαγόνας (5.5.12); Παφλαγονίας (5.6.1, 6.1.1, 6.1.2); Παφλαγόνα (5.6.3); Παφλαγόνες (6.1.1, 6.1.6) |  |
| `magnesia` | Magnesia | Μάγνητες (6.1.7) |  |
| `mantinea` | Mantinea | Μαντινεῖς (6.1.11) |  |
| `orchomenus_arcadia` | Orchomenus (Arcadian) | — | 6.4.22: Κλεάνορος τοῦ Ἀρκάδος, "the Arcadian" (known; the mention's ref_note says so) |
| `chalcedon` | Chalcedon | Καλχηδονίας (6.6.38) |  |
| `maroneia` | Maroneia | Μαρωνείτης (7.3.16) |  |
| `odrysae` | Territory of the Odrysae | Ὀδρυσῶν (7.2.32); Ὀδρύσου (7.5.1) |  |
| `melanditae` | Country of the Melanditae | Μελανδῖται (7.2.32) |  |
| `tranipsae` | Country of the Tranipsae | Τρανίψαι (7.2.32) |  |
| `hellespont` | The Hellespont | Ἑλλήσποντον (1.1.9, 7.2.5); Ἑλλησποντιακαὶ (1.1.9) |  |
| `phlius` | Phlius | Φλειάσιος (7.8.1) |  |
| `eretria` | Eretria | Ἐρετριέως (7.8.8) |  |
| `hyrcania` | Hyrcania | Ὑρκάνιοι (7.8.15) |  |
| `atarneus` | Atarneus | — | **absent from the Greek**: 7.8.8 reads διʼ Ἀδραμυττίου καὶ Κερτωνοῦ … εἰς Καΐκου πεδίον; Brownson has no Atarneus either |
| `carcasus_river` | River Carcasus | Κάρκασον (7.8.18) |  |
| `parium` | Parium | Πάριον (7.2.7); Παρίου (7.2.25, 7.3.20); Παριανούς (7.3.16) |  |
| `abydos` | Abydos | Ἀβύδου (1.1.9) |  |
| `aspendus` | Aspendus | Ἀσπενδίους (1.2.12) |  |
| `soli` | Soli | Σόλοις (1.2.24) |  |
| `tralles` | Tralles | Τράλλεσι (1.4.8) |  |
| `phocaea` | Phocaea | Φωκαΐδα (1.10.2) |  |
| `argos` | Argos | Ἀργεῖον (4.2.13); Ἀργεῖος (4.2.17) |  |
| `oeta` | Mount Oeta | Οἰταῖος (4.6.20) |  |
| `thurii` | Thurii | Θούριος (5.1.2) |  |
| `pellene` | Pellene | — | **absent from the Greek**: 5.2.15 has Agasias alone; neither Philoxenus nor Pellene occurs anywhere in the Greek or in Brownson |
| `selinus_scillus` | River Selinus (Scillus) | Σελινοῦς (5.3.8) |  |
| `pholoe` | Mount Pholoe | Φολόης (5.3.10) |  |
| `thermodon_river` | River Thermodon | Θερμώδοντα (5.6.9); Θερμώδοντος (6.2.1) |  |
| `iris_river` | River Iris | Ἶριν (5.6.9); Ἴριος (6.2.1) |  |
| `halys_river` | River Halys | Ἅλυν (5.6.9, 5.6.10); Ἅλυος (6.2.1) |  |
| `parthenius_river` | River Parthenius | Παρθένιος (5.6.9); Παρθενίου (6.2.1) |  |
| `lycus_river` | River Lycus | Λύκος (6.2.3) |  |
| `mariandyni` | Country of the Mariandyni | Μαριανδυνῶν (6.2.1) |  |
| `cyzicus` | Cyzicus | Κυζίκῳ (7.2.5) |  |
| `bisanthe` | Bisanthe | Βισάνθην (7.2.38, 7.5.8) |  |
| `macistus` | Macistus | Μακίστιος (7.4.16) |  |
| `ganos` | Ganos | Γάνον (7.5.8) |  |
| `neontichos` | Neontichos | Νέον τεῖχος (7.5.8) |  |

### 2b. Where the Greek and Dakyns name different places

**The Greek names, Dakyns does not.**

- **1.4.1 the Pyramus**: ἐπὶ τὸν Πύραμον ποταμόν, οὗ ἦν τὸ εὖρος στάδιον. Known
  (Phase 8, b4); the stage is in the dataset with a `ref_note`. The width (a stadion) has
  no clue (G1).
- **3.1.10 Cilicia**: ἐπεὶ μέντοι εἰς Κιλικίαν ἦλθον, σαφὲς πᾶσιν ἤδη ἐδόκει εἶναι ὅτι ὁ
  στόλος εἴη ἐπὶ βασιλέα ("when they came to Cilicia it was plain to all that the
  expedition was against the king"). Dakyns' sentence leaves the clause out. Cilicia has
  mentions enough; nothing to add.
- **5.4.15 Metropolis**: πρὸ τῆς πόλεως τῆς Μητροπόλεως καλουμένης αὐτοῖς, the
  Mossynoecian capital; Brownson "the city which is called by them Metropolis"; Dakyns
  "the city, or mother city, as it is called". A place of the march with a name in the
  Greek, not in the dataset. Pleiades has it, 860834 Metropolis (Barrington 87, unlocated), with
  only a rough point 1.5 km from Pleiades' Mossynoeci (857239), where the dataset's label
  already stands; Diodorus 14.30.6 calls the stronghold μητρόπολις τῶν ἄλλων ἐρυμάτων, a
  common noun. No coordinate better than the label's; recorded here only (G14).

**Dakyns names, the Greek does not.**

- **Atarneus, 7.8.8.** The Greek: ἐντεῦθεν διʼ Ἀδραμυττίου καὶ Κερτωνοῦ ὁδεύσαντες εἰς
  Καΐκου πεδίον ἐλθόντες Πέργαμον καταλαμβάνουσι τῆς Μυσίας. Brownson likewise. Dakyns'
  "by Atarneus" follows another reading; his note (in the mention's `ref_note`) says Hug
  omits the words as a gloss. Marchant omits them too (G5).
- **Pellene, 5.2.12.** The Greek of 5.2.15 has Agasias alone climbing into the Drilae's
  stronghold: Ἀγασίας Στυμφάλιος καταθέμενος τὰ ὅπλα ἐν χιτῶνι μόνον ἀνέβη. Neither
  Philoxenus nor Pellene occurs anywhere in Marchant's Greek or in Brownson. The place
  `pellene` rests on Dakyns' text alone (G4).
- **Glosses that supply a name for "there", "the river" or "the plain":** Tarsus at 1.3.1
  (ἐνταῦθα), Issi at 1.4.4 (ἐντεῦθεν), "(opposite Charmande)" at 1.6.1, "the line of the
  Euphrates" at 1.10.7 (παρὰ τὸν ποταμόν), "the plain (of the Tigris)" at 3.4.16 (διὰ
  τοῦ πεδίου), Cotyora at 5.6.19 (τοῖς παροῦσι, "who were there"), Harmene at 6.2.1
  (ἐντεῦθεν). Each is right; only the Tigris one is used by the data (leg 39, G9).
- **Mysia for Asia, 7.8.7.** The Greek: εἶτα παρὰ θάλατταν πορευόμενοι τῆς Ἀσίας εἰς
  Θήβης πεδίον; Brownson "along the coast"; Dakyns "the seaboard of Mysia". The `mysia`
  mention cites 7.8.1, the mark over this passage; the Greek names Mysia at 7.8.8
  (Πέργαμον … τῆς Μυσίας), which Dakyns gives too, "Pergamus in Mysia" (G8).
- **The Acarnanian at 4.3.22**: the Greek names Aeschines without an ethnic there; it gives
  Αἰσχίνης Ἀκαρνάν at 4.8.18. Dakyns adds "an Arcarnanian" at the first. The
  `acarnania` mention cites both; harmless.

Not differences, for the record: the book preambles (2.1.1, 3.1.1, 4.1.1–4, 5.1.1,
7.1.1), which Dakyns prints in brackets as `preamble`; the manuscripts' totals and the
list of governors (2.2.6, 5.5.4, 7.8.25–26), which he prints as footnotes; and the
Lotus-eaters, lower case in the edition (λωτοφάγοι, 3.2.25).

### 2c. Forms for the name index and for Pleiades

**`data/name_index.json`** links Dakyns' English, so a Greek form serves it only through
an open question. Three of the `OPEN` words are answered or narrowed by the Greek:

- **Chaldaeans.** The Greek has Χαλδαῖοι (4.3.4, 5.5.17, 7.8.25) and Χάλυβες (4.4.18,
  4.5.34, 4.6.5, 4.7.15, 5.5.1, 7.8.25) as two names, side by side in the same list at 7.8.25. Diodorus
  (14.29.2) calls Xenophon's Chalybes of Book IV "the so-called Chaldaeans", which is how
  the identification began. The text keeps them apart; the `OPEN` note's reasoning holds
  (G15).
- **Lycium** is Λύκειον at 7.8.1, the Lyceum; **Jason's beach** is Ἰασονία ἀκτή at 6.2.1
  (Arrian's Iasonion cape, *Periplus* 16.2, is the same coast); **Mardian** is Μάρδοι at
  4.3.4. Nothing in the Greek locates any of them better than the notes do.

**Pleiades.** Nine places whose provenance says "No Pleiades place carries this name or
its variants" (or names a far namesake) have a Pleiades record under the Greek form,
every one of them **unlocated** (no representative point; Barrington's "unlocated"
lists), which is why `fetch_pleiades.py`, matching on located places only, never saw
them (G7):

| dataset | Greek | Pleiades | Barrington | location |
| --- | --- | --- | --- | --- |
| `ceramon_agora` | Κεράμων ἀγορά (1.2.11) | 614696 Keramon Agora | 62, unlocated | none: "now unable to be located" |
| `thymbrium` | Θύμβριον (1.2.13) | 614857 Thymbrion | 62, unlocated | none |
| `mascas_river` | Μάσκας (1.5.4) | 897804 Maskas (river) | 91, unlocated | none |
| `corsote` | Κορσωτή (1.5.4) | 897786 Korsote | 91, unlocated | none |
| `charmande` | Χαρμάνδη (1.5.10) | 897753 Charmande | 91, unlocated | none |
| `physcus_river` | Φύσκος (2.4.25) | 897831 Physkos (river) | 91, unlocated | none (the 599888 Physkos the provenance names, 1,505 km off, is the Carian town) |
| `caenae` | Καιναί (2.4.28) | 897779 Kainai/Kanai | 91, unlocated | none |
| `cunaxa` | (Plutarch's Κούναξα) | 897787 Kounaxa/Be Kenishta | 91, unlocated | none |
| `delta_of_thrace` | Δέλτα (7.1.33) | 730105 Delta | 74, unlocated | none |

None gives a coordinate, so none changes a point; each gives the place a Pleiades
identity and a Barrington map, and corrects a sentence of the provenance page. For the
others still unmatched (Peltae, the Cayster plain, Pylae, the King's Ditch, the villages
of Parysatis, the Armenian stages, the Thracian villages, the Melinophagi, Comania,
Melanditae, Tranipsae) the Greek forms (Πέλται, Καΰστρου πεδίον, Πύλαι, Μελινοφάγοι,
Κομανία, Μελανδῖται, Τρανίψαι) find nothing more in Pleiades.

## 3. The ancient cross-checks

### 3a. Arrian, *Periplus Ponti Euxini* 12–16

Arrian sails from the Hieron at the Bosporus mouth east to Trapezus, stadia between each
station (§12.2: the Hieron 120 stadia from Byzantium). Summed to the dataset's coastal
stations and set against the distance between the dataset's points along the fine coast
of `geo.json` (each point projected to the coast; the offsets are 0.2 to 4.0 km):

| stations | Arrian, stadia | at 188 m | dataset, along the coast | straight | metres per Arrian stadion |
| --- | --- | --- | --- | --- | --- |
| Byzantium → Calpe | 870 | 163.3 km | 119.6 km | 106.3 km | 137 |
| Calpe → Heraclea | 800 | 150.2 | 121.1 | 100.4 | 151 |
| Heraclea → Harmene | 2,100 | 394.2 | 352.5 | 315.2 | 168 |
| Harmene → Sinope | 40 | 7.5 | 18.4 | 6.0 | 461 (round the peninsula; 150 straight) |
| Sinope → Cotyora | 2,270 | 426.1 | 366.3 | 254.5 | 161 |
| Cotyora → Cerasus (Arrian's Pharnacia) | 330 | 61.9 | 44.7 | 43.8 | 136 |
| Cerasus → Trapezus | 745 | 139.8 | 126.5 | 112.0 | 170 |
| **Byzantium → Trapezus** | **7,155** | **1,343.0** | **1,149.2** | — | **161** |

What it shows:

- The whole coast comes to 161 m an Arrian stadion along the simplified coast, within
  the 136 to 170 m of every leg but the Harmene–Sinope crossing; a simplified coast is
  shorter than a sailing course, so the true figure is somewhat higher. **No station
  stands out**: no dataset point is placed so that its two neighbouring gaps disagree with
  Arrian in opposite senses, which is what a misplaced point would show.
- **Cerasus.** Arrian (16.3–4): Φαρνακία … πάλαι Κερασοῦς ἐκαλεῖτο, Σινωπέων καὶ αὕτη
  ἄποικος. The dataset's Cerasus (40.9128 N, 38.3895 E) is Giresun, which is Pharnacia;
  Arrian's identification supports the point, at 330 stadia from Cotyora (Ordu) and 745
  from Trapezus. Xenophon's three days from Trapezus (5.3.2) make 42 km a day along the
  coast.
- **Calpe midway.** Xenophon (6.4.3) puts Calpe in the middle between Byzantium and
  Heraclea; Arrian has 870 and 800 stadia, the dataset 119.6 and 121.1 km.
- **Harmene.** Arrian's 40 stadia (7.5 km) from Harmene to Sinope match the straight 6.0 km
  between the dataset's points; Pleiades' Armene (844865) is 4.6 km from ours.
- **The river mouths** (C18–C21 of `docs/MISSING_PLACES.md`, whether the mouths may be
  taken from the river lines). Scaling Arrian's stadia between Sinope and Cotyora, and
  between Harmene and Heraclea, to the dataset's coast puts the Halys mouth 6.5 km, the
  Thermodon's 10.1 km, the Parthenius' 11.1 km and the Lycus' 2.0 km from the mouths of the
  lines `fetch_geo.py` draws, and the Iris' 27.9 km west of its line's mouth (Arrian's
  Ancon harbour, "where the Iris enters", lies 160 stadia beyond Amisus; the delta has
  grown since). So the drawn lines end where Arrian's coast puts four of the five mouths
  (G13). The dataset's own Halys and Iris points are Pleiades' centres of the whole
  courses, far inland; that is unchanged.

Xenophon's own coastal figures against Arrian: Cotyora to Sinope by ship "a day and a
night" (6.1.14) for 2,270 stadia; Harmene to Heraclea "two days" (6.2.1) for 2,100;
Byzantium to Heraclea "a very long day" for a trireme (6.4.2) for 1,670. All three are
consistent with the ships of the time.

### 3b. Diodorus 14.19–31

| Diodorus | his figure | Xenophon (the Greek) | `legs.json` | verdict |
| --- | --- | --- | --- | --- |
| 14.20.1 | the pass into Cilicia narrow and precipitous ἐπὶ σταδίους εἴκοσι | no figure (1.2.21) | — | Diodorus only |
| 14.20.4 | twenty days at Tarsus | 1.3.1 twenty | halt 20 | agree |
| 14.21.4 | the Syrian Gates: the space between the mountains ὡς τριῶν σταδίων | 1.4.4 three stadia between the walls | — | agree |
| 14.21.5 | from the Gates ὁδοιπορήσας ἡμέρας εἴκοσι to Thapsacus | 1 + 4 + 5 + 3 stages and 7 days at Myriandus = 20 days | legs 18–21: 13 stages; halt 7 | agree exactly, the halt counted |
| 14.21.6 | five days at Thapsacus | 1.4.11 five | halt 5 | agree |
| 14.22.4 | the king's camp ditch 60 ft wide, 10 deep | (another ditch; Xenophon's of 1.7.14 is 5 × 3 fathoms) | — | no parallel |
| 14.23.1 | the lines τρεῖς σχεδὸν σταδίους apart | 1.8.17 three or four | — | agree |
| 14.26.2 | a three-day truce | 2.3.25 Tissaphernes back "on the third day" | — | different in kind |
| 14.27.4 | seven days through the Carduchian mountains | 4.3.2 seven | leg 39, 7 | agree |
| 14.27.6 | the Carduchian arrows more than two cubits | 4.2.28 more than two cubits | — | agree |
| 14.29.1 | eight days in the villages, then to the Phasis | 4.6.1 the eighth day; then 3 + 7 stages to the Phasis | halt 7; leg 44 | the halt agrees inclusively; Diodorus drops the ten stages |
| 14.29.1 | four days "there", through the Χάοι and Phasiani | 4.6.5 two stages, ten parasangs to the pass of the Chalybes, Taochi and Phasiani | leg 45 | **differs** (and Χάοι for Τάοχοι) |
| 14.29.1 | **fifteen days** in the captured settlements | no halt (4.6.27) | — | **Diodorus only** |
| 14.29.2 | seven days through "the so-called Chaldaeans" to the Ἅρπαγος, four plethra wide | 4.7.15–18 seven stages through the Chalybes to the Harpasus, four plethra | leg 45, 7/50 | agree in figures; other names |
| 14.29.2 | three days' rest among the Σκυτίνοι | 4.7.18 three | leg 46 clue | agree |
| 14.29.2 | τεταρταῖοι to the great city Γυμνασία | 4.7.19 four stages to Gymnias | leg 46, 4/20 | agree |
| 14.29.3 | **fifteen days** to Mount Χήνιον and the sea | 4.7.21 **the fifth day** to Theches | leg 47, 5 | **differs** (G11) |
| 14.30.3 | three days' recovery from the honey | 4.8.21 the third or fourth day | — | agree |
| 14.30.3, 14.30.5 | thirty days at Trapezus; thirty days waiting for Cheirisophus; τριταῖοι to Cerasus | 4.8.22 about thirty; 5.3.2 τριταῖοι | halt 30; leg 49, 3 | agree (Diodorus may double the thirty) |
| 14.30.7 | eight days through the Mossynoeci, **three** through Tibarene | 5.5.1 eight stages; 5.5.3 **two** days | leg 50, 8 + 2 | **differs** in the second |
| 14.31.1 | **fifty** days at Cotyora | 5.5.5 **forty-five** | halt 45 | **differs** |
| 14.31.3 | from Sinope by sea to Heraclea, the fleet at the Acherusian Chersonese | 6.2.1–2 | legs 53–54 | agree |

Of 22 figures: 14 agree, 5 differ (the truce, the days at the Phasis, the fifteen days to
the sea, Tibarene, Cotyora), 3 have no parallel (the pass into Cilicia, the king's camp
ditch, the fifteen-day halt). The differences cluster in Armenia and the Pontic hills, where
Paradeisopoulos (2013) uses Diodorus' extra days for his chronology; Diodorus' names are
corruptions or substitutions (Χάοι, Ἅρπαγος, Γυμνασία, Χήνιον, the Chaldaeans). His
figures are never Xenophon's text, so none is a candidate for `figures`; they belong, if
anywhere, in a leg's `notes` with the citation (G11).

### 3c. Plutarch, *Artaxerxes* 7–8

- **8.2**: ὁ μὲν οὖν τόπος, ἐν ᾧ παρετάξαντο, Κούναξα καλεῖται καὶ Βαβυλῶνος ἀπέχει
  σταδίους πεντακοσίους. Five hundred stadia, 94 km at 188 m. The manuscripts' note in
  Xenophon (2.2.6) has 360 stadia, 67.7 km. The dataset's Cunaxa stands **71.6 km** from
  its Babylon: with the Anabasis note, 22 km short of Plutarch. The name itself is
  Plutarch's (the dataset's `meta.notes` already says so).
- **7.1**: the king's ditch εὖρος ὀργυιῶν δέκα καὶ βάθος ἴσων, ἐπὶ σταδίους … τετρακοσίους:
  ten fathoms wide and as deep, 400 stadia long. Xenophon (1.7.14–15): five fathoms wide,
  three deep, twelve parasangs (360 stadia) long. Plutarch doubles the width and more than
  triples the depth; the lengths are near. The dataset's King's Ditch follows Xenophon.
- **8.4**: Clearchus came μυρίους σταδίους ἀπὸ θαλάσσης, the round ten thousand stadia
  that Xenophon (3.1.2) has as "not less than ten thousand stadia from Hellas".

### 3d. Strabo

- **16.1.22** (Eratosthenes): τὸ μὲν ἀπὸ τῆς Θαψάκου μέχρι Βαβυλῶνος … τετρακισχίλιοι
  καὶ ὀκτακόσιοι στάδιοι (4,800 stadia), and from the Zeugma in Commagene to Thapsacus
  οὐκ ἔλαττον τῶν δισχιλίων σταδίων (not less than 2,000). **16.1.21**: Thapsacus to
  Alexander's crossing of the Tigris 2,400 stadia. **2.1.21**: Thapsacus to the Armenian
  mountains northward 2,100. **16.1.11**: Alexander's boats carried from Phoenicia to
  Thapsacus in seven stages (σταθμοῖς ἑπτά).
- **Against the dataset.** Along the drawn Euphrates (`geo.json` `named_rivers`,
  HydroRIVERS, which keeps the meanders), the Zeugma (Pleiades 658636) lies 198 km above the
  dataset's Thapsacus (35.88 N, 38.55 E) and Babylon 1,005 km below it; straight, 144 km and
  656 km. Strabo's two figures (2,000 and 4,800, 29 % of the whole above Thapsacus) put the
  crossing about 354 km below the Zeugma along the same line, near 35.66 N, 39.82 E,
  some 156 km below the dataset's point and short of Deir ez-Zor (Rennell's Thapsacus);
  "not less than 2,000" pushes it further down. Read as absolute distances, 2,000 stadia
  are at least 315 km (Eratosthenes' stadion of 157.5 m) or 376 km (188 m), against
  198 km. Both readings set Thapsacus lower on the river than the dataset does; neither is
  precise enough to place it. This is F's question (Thapsacus, F (5)); recorded here
  for it (G14).
- **Xenophon's own measure of the same road** (the crossing to Cunaxa): 9 + 5 + 13 + 3 +
  1 stages, 50 + 35 + 90 + 12 + 3 = 190 parasangs, then two stages without a figure, and
  360 stadia to Babylon: about 6,100 stadia against Eratosthenes' 4,800, the parasang
  problem of the desert legs again.
- **Phoenicia to Thapsacus in seven stages** (16.1.11) against Xenophon's twelve from
  Myriandus (4 + 5 + 3); Strabo's start is not Myriandus, so no conclusion.
- **11.12.3**: the sources of the Euphrates and the Tigris περὶ δισχιλίους καὶ
  πεντακοσίους σταδίους apart (2,500 stadia, 470 km). Xenophon passes "the sources of the
  Tigris" (4.4.3) nine stages, 45 parasangs (1,350 stadia) before crossing the Euphrates
  "near its sources" (4.5.2). Strabo means the great sources; Xenophon's are tributaries
  (the Bitlis or Batman water and the Murat or Karasu), as every commentator reads them.
  No bearing on a point.
- **16.1.24**: πρὸς δὲ τῷ Τίγρει τὰ τῶν Γορδυαίων χωρία οὓς οἱ πάλαι Καρδούχους ἔλεγον,
  their towns Sareisa, Satalca and Pinaca, "a very strong fortress". Pinaca is
  Ainsworth's Fenik (Pleiades 874648, recorded in `docs/SOURCE_REVIEW.md` as Pinaka /
  Phaenica), the entry into the Carduchian hills: Strabo places the Carduchi on the
  Tigris there, as the dataset does.
- **12.2.9**: Mazaca lies τῶν Κιλικίων δὲ πυλῶν ὁδὸν ἡμερῶν ἓξ καὶ τοῦ Κύρου στρατοπέδου
  διὰ Τυάνων, "six days' journey from the Cilician Gates and the camp of Cyrus, by way of
  Tyana" (Jones). Strabo knew a station by the Gates named after Cyrus' camp, the halt of
  1.2.21 below the pass; Tyana is the dataset's Dana. No figure for the march.

## Proposals

Each says what stands, what is proposed, the sources, the confidence and the effect, and
ends with one line for the owner. Only G1 touches a figure; its run is reported.

**G1. The Greek's two stages and fifteen parasangs from the Pyramus to Issus (b4,
option B).**
- Stands: leg 15 (Pyramus → Issus) has no figure; its note says "the Greek's two stages
  and fifteen parasangs are not Dakyns' and are not recorded". Leg 14 carries Dakyns'
  "single stage, five parasangs" since Phase 8 (b4 A). Confidence `inferred`.
- Proposed: record 2 stages and 15 parasangs on leg 15, span [18, 19], cited 1.4.1, read
  from the Greek (σταθμοὺς δύο παρασάγγας πεντεκαίδεκα εἰς Ἰσσούς) by the rule of §1d;
  add the Pyramus' width (στάδιον) as a clue of leg 14 the same way if the rule is
  admitted.
- Sources: the Greek 1.4.1 (Marchant, `data/raw/perseus_xenophon_anabasis_grc2.xml.gz`);
  Brownson 1.4.1 ("two stages, fifteen parasangs, to Issus"); Rennell p. 48 and Ainsworth
  p. 53 (`docs/CORRECTIONS.md`, b4) read the same.
- Confidence: high that the Greek has it; it is the only figure of the march the
  translation lacks.
- Effect (scratch run, everything else unchanged): leg 15's path unchanged at 55.5 km; the
  figure gives 15 p over 55.6 km = **3.71 km a parasang**, flagged (outside 4.5–6.5) but
  inside the range that agrees (2.5–8.0), so the leg stays **`inferred`**; 27.8 km a
  stage. Totals: legs by confidence unchanged (13 attested, 13 inferred, 48 uncertain);
  parasang figures 39 → 40, flagged 27 → 28, legs with a flag 23 → 24; no path moves,
  path total 5,239.8 km unchanged.
- **Owner: approve (the rule of §1d, used for this one figure), or decline and keep the
  note.**

**G2. The Psarus "two hundred feet broad" (leg 13's clue).**
- Stands: leg 13's clue "two stages, ten parasangs, to the Psarus, two hundred feet broad",
  from Dakyns 1.4.1.
- Proposed: the clue's paraphrase to read "… to the Psarus, three plethra broad (Dakyns:
  two hundred feet)"; the `find` phrase unchanged, so the citation and the line are
  unchanged.
- Sources: the Greek 1.4.1 τρία πλέθρα; Brownson "three plethra"; Dakyns' own footnote
  (1.2.1, n. 3) gives a plethron as about 101 feet, and he converts every other width at
  that rate (the Maeander, the Cydnus, the Zapatas, the Harpasus).
- Confidence: high. Effect: the clue text on the provenance card and in the sidebar only.
- **Owner: approve.**

**G3. Leg 15's note.** If G1 is declined, the note's wording stands; if approved, the note
becomes "the figure is the Greek's; Dakyns' text runs the Psarus stage on to Issi".
- **Owner: follows G1.**

**G4. Pellene rests on Dakyns' text alone.**
- Stands: `pellene`, a `person_origin` mention at 5.2.12, "Philoxenus of Pellene, with
  Agasias, is first into the Drilae's stronghold", added on the owner's answer in Wave 10.
- Found: Marchant's Greek (5.2.15) and Brownson have Agasias alone; neither Philoxenus nor
  Pellene occurs anywhere in either.
- Proposed: a `ref_note` on the mention: "Philoxenus of Pellene is in Dakyns' text; the
  Oxford text (Marchant) and Brownson have Agasias alone at 5.2.15." The place stays.
- Confidence: high on the fact; whether the place stays is the owner's.
- Effect: none on the line; the mention's card says so.
- **Owner: approve the note (or decline the place).**

**G5. Atarneus.**
- Stands: `atarneus`, `route_nearby` at 7.8.8, with the `ref_note` "Dakyns' note: Hug
  omits the words 'by Atarneus' as a gloss."
- Proposed: extend the note: "…; Marchant's Oxford text and Brownson omit them too."
- **Owner: approve.**

**G6. The manuscripts' totals in two episode summaries.**
- Stands: `cotyora-march-tally` "18,000 stades" (Dakyns' footnote); `journey-tally-appendix`
  "1,155 parasangs, 34,650 stades" (Dakyns' footnote).
- Found: the Greek (Marchant, and Brownson) reads 18,600 at 5.5.4, and 1,150 parasangs and
  34,255 stadia at 7.8.26. 620 parasangs × 30 = 18,600, so Dakyns' 18,000 is a slip; at
  7.8.26 Dakyns' figures agree with each other and Marchant's do not, so his is a reading.
- Proposed: `cotyora-march-tally` to read 18,600 stades with a `location_note` clause "the
  Greek has 18,600; Dakyns' note prints 18,000"; `journey-tally-appendix` to keep Dakyns'
  figures and add "the Oxford text reads 1,150 parasangs and 34,255 stadia".
- Confidence: high. Effect: two summaries.
- **Owner: approve.**

**G7. Pleiades' unlocated records for nine places.**
- Stands: the provenance `reasoning` of Ceramon Agora, Thymbrium, the Mascas, Corsote,
  Charmande, the Physcus, Caenae, Cunaxa and the Delta of Thrace says no Pleiades place
  carries the name (or names a far namesake).
- Proposed: in `scripts/fetch_pleiades.py`, look up unlocated records too and, where one
  matches, end the reasoning with "Pleiades has the place unlocated: <id> <title>
  (Barrington <map>)", its URI in `references`; the method stays `stage_count`, `unsourced`
  or `centroid`, and no coordinate changes. The ids are in §2c.
- Sources: Pleiades `places.csv` and `names.csv`, the mirror (`isawnyu/pleiades-datasets`,
  HEAD `9277abf`, read 2026-11-04).
- Confidence: high (each is Barrington's unlocated entry for the name, and each
  description names Xenophon's place or its map). Effect: provenance only.
- **Owner: approve.**

**G8. Mysia cited where the Greek names it.**
- Stands: the `mysia` mention "The final operations round Pergamum take place in it",
  refs ["7.8.1"]; the passage under that mark says "Asia" in the Greek where Dakyns says
  "Mysia".
- Proposed: refs ["7.8.1", "7.8.8"]; 7.8.8 is a printed mark where both texts name Mysia
  (Πέργαμον … τῆς Μυσίας; "Pergamus in Mysia").
- **Owner: approve.**

**G9. Leg 39's Tigris corridor cited to the Greek's words.**
- Stands: leg 39's clue 1 "the march continued through the plain of the Tigris; …" (find
  phrase at 3.4.21) carries the corridor constraint (the Tigris within 30 km, until the
  Carduchi); "of the Tigris" is Dakyns' parenthesis at 3.4.16 (Greek διὰ τοῦ πεδίου).
- Found: the Greek names the plain by the river at 3.5.1, ἐν τούτῳ τῷ πεδίῳ παρὰ τὸν
  Τίγρητα ποταμόν, and the army is on the Tigris at 3.4.6 and 3.5.7; the constraint is
  sound.
- Proposed: rest the constraint on clue 2 (3.5.12, which already names the Tigris) or add
  a clue at 3.5.1 ("villages in this plain along the Tigris"), and drop "of the Tigris"
  from clue 1's paraphrase.
- Effect: none on the line (the same constraint, a different clue index).
- **Owner: approve.**

**G10. Dakyns' altered counts that no data uses.** "A parasang apart, or rather less" for
"a parasang and more" (2.4.10); "four hundred" for the hundred feet of Mespila's wall
(3.4.11); "a mile race" for the stadion (4.8.27); "thirty men" for three hundred (7.8.9;
Dakyns' next sentence keeps the six hundred who forced their way in); "more than a mile"
for about ten stadia (4.4.7); the sixth or seventh day of Cheirisophus' command left out
(6.2.12). Whether each is Dakyns' own or a slip of the Gutenberg transcription cannot be
told without the printed Dakyns, which archive.org would have and this session could not
reach (see Blockers). The parser's `ERRATA` takes only evident transcription slips, so
none qualifies yet. Nothing in `data/` repeats them (the Asidates episodes give no
number).
- **Owner: needs a source (a scan of Dakyns' *Works of Xenophon*, vol. I, 1890, read
  locally); then ERRATA for any that prove to be the transcription's.**

**G11. Diodorus' different days, as notes.**
- Stands: legs 45, 47 and 50 and the Cotyora halt carry Xenophon's figures only, which the
  Greek confirms.
- Proposed: a note on leg 47 "Diodorus 14.29.3 has fifteen days from Gymnias to the
  mountain (Χήνιον), against Xenophon's five"; on leg 45 "Diodorus 14.29.1 adds a halt of
  fifteen days in the captured settlements, which Xenophon does not have"; on leg 50
  "Diodorus 14.30.7: three days through Tibarene (Xenophon two), and fifty at Cotyora
  (forty-five)". Notes only, never figures or clues.
- Sources: Diodorus 14.29–31, `data/raw/perseus_diodorus_11-17_grc4.xml.gz`.
- Effect: none on the line; the leg cards gain a sentence.
- **Owner: approve or decline (they are not Xenophon's, and the cards are already long).**

**G12. Plutarch's Cunaxa.** A sentence in the provenance `reasoning` of `cunaxa`: "Plutarch
(*Art.* 8.2) puts Cunaxa 500 stadia from Babylon (94 km at 188 m); the manuscripts' note in
Xenophon (2.2.6) 360 stadia (68 km); our point is 72 km from Babylon." Nothing moves.
- **Owner: approve.**

**G13. Arrian in the provenance of Cerasus and for the river mouths.**
- Proposed: a sentence in `cerasus`' reasoning, "Arrian, *Periplus* 16.3–4, identifies
  Xenophon's Cerasus with Pharnacia (Giresun), 330 stadia from Cotyora and 745 from
  Trapezus", and, for C18–C21, the finding that Arrian's stadia put the Halys, Thermodon,
  Parthenius and Lycus mouths within 2 to 11 km of the drawn lines' mouths (the Iris 28 km
  off): an ancient check for the rule the owner has not yet decided.
- **Owner: approve the sentence; C18–C21 remains the owner's question.**

**G14. Strabo's Thapsacus and the Mossynoecian Metropolis: recorded, not proposed.**
Strabo's proportions set Thapsacus about 156 km lower on the Euphrates than the
dataset's point (§3d); that is F's question and this is handed to it. Metropolis (5.4.15)
has only Pleiades' rough point (860834), no better than the Mossynoeci label beside it.
- **Owner: needs a source.**

**G15. Readings left as they are.** Brownson's "thirteen parasangs" at 4.5.3 (Marchant
and Dakyns fifteen; leg 42 keeps fifteen); the Chaldaeans kept apart from the Chalybes
(the Greek names both in one list at 7.8.25; only Diodorus merges them); the spear of
"fifteen cubits" (4.7.16, Marchant and Dakyns) where Brownson has five.
- **Owner: decline a change.**

## Sources looked at

In the form of `docs/SOURCE_REVIEW.md`; to be folded into it under "The text checked
against the Greek (Wave 12, E, 2026-11-04)".

| source | what it gives | licence | verdict |
| --- | --- | --- | --- |
| Perseus, Xenophon *Anabasis*, Greek, Marchant (Oxford 1904), `tlg0032.tlg006.perseus-grc2.xml` (canonical-greekLit `282e6f5`) | all 1,469 standard sections; the figures and names read here | CC BY-SA 4.0 (the encoding); the text public domain | **chosen**: `data/raw/perseus_xenophon_anabasis_grc2.xml.gz` |
| Perseus, Brownson's English (Loeb 1921–22), `…perseus-eng2.xml` | the second witness; translated from Brownson's own Greek, so it records some readings Marchant does not (4.5.3, 4.7.16) | CC BY-SA 4.0 (the encoding); the translation public domain in the US | **chosen**: `data/raw/perseus_xenophon_anabasis_eng2.xml.gz` (the same file as Wave 10's, SHA-256 `f4c88203…`) |
| Perseus, Arrian *Periplus Ponti Euxini*, Hercher–Eberhard (Teubner 1885), `tlg0074.tlg004.perseus-grc2.xml` | the stadia of the south coast of the Pontus, Byzantium to Trapezus and on to Dioscurias | CC BY-SA 4.0; the text public domain | **chosen**: `data/raw/perseus_arrian_periplus_grc2.xml.gz` |
| Perseus, Diodorus Books 11–17, Greek of the Loeb (Oldfather, vol. VI, 1954, for Book 14), `tlg0060.tlg001.perseus-grc4.xml` | 14.19–31, the expedition in brief, with days of its own | CC BY-SA 4.0 as Perseus licenses it; the Loeb Greek may be in copyright in the US, which Perseus' licence covers | **chosen**: `data/raw/perseus_diodorus_11-17_grc4.xml.gz`; the only Book 14 in the repository (`grc5` and `grc6` are Books 1–5 and 18–20) |
| Vogel's Teubner Diodorus, vol. 3 (1893), on archive.org | the public-domain Greek of Book 14 | public domain | **second best**, not fetched: archive.org is refused from the cloud; at hand locally if the Loeb Greek's status matters |
| Perseus, Plutarch *Artaxerxes*, Perrin (Loeb 1926), Greek and English, `tlg0007.tlg064.perseus-grc2.xml`, `…eng2.xml` | 7.1 the ditch, 8.2 Cunaxa and its distance from Babylon | CC BY-SA 4.0; the 1926 texts public domain in the US | **chosen**: `data/raw/perseus_plutarch_artaxerxes_grc2.xml.gz`, `…_eng2.xml.gz` |
| Perseus, Strabo *Geographica*, Meineke (Teubner 1877), `tlg0099.tlg001.perseus-grc2.xml` | 2.1.21–24 and 16.1.21–24 (Thapsacus), 11.12.3 (the sources), 12.2.9 (Tyana), 16.1.11 | the repository's CC BY-SA 4.0 (the file itself states none); the text public domain | **chosen**: `data/raw/perseus_strabo_geography_grc2.xml.gz` |
| Perseus, Strabo in English: Jones (Loeb 1924–29, `eng4`) and Hamilton–Falconer (Bohn 1854–57, `eng3`) | translations | CC BY-SA 4.0 | **second best**: not needed, the Greek read directly; not committed |
| Perseus, Strabo 12.3 (the Pontic coast in stadia) | a second set of coastal distances | as above | **second best**: Arrian's itinerary is complete station by station and Strabo's is not; not tabled |
| Pleiades `places.csv`, `names.csv`, the mirror `isawnyu/pleiades-datasets` (HEAD `9277abf`) | Greek attested forms and unlocated records: the nine of §2c, Metropolis (860834), the Zeugma (658636), Tyana (648801), Thapsacus' rough point (674270) | CC BY | **chosen** for the lookups; not committed (the roadmap's rule) |
| Dakyns' printed *Works of Xenophon*, vol. I (Macmillan 1890), on archive.org | the check of G10: Dakyns' own words or the transcription's | public domain | **dead end** from the cloud: archive.org refused by the proxy (403) |
| The Perseus catalogue at `api.github.com` | listing the repository's files | — | **dead end**: refused for repositories outside the session; a shallow `git clone` of `PerseusDL/canonical-greekLit` served instead |

## Rows for `data/raw/README.md`

To be added by the local session on merge (this task does not edit that file). Each file
is the repository's XML exactly as obtained, gzipped with `gzip -9 -n`; the SHA-256 is of
the XML.

| file | what | source | licence | fetched |
| --- | --- | --- | --- | --- |
| `perseus_xenophon_anabasis_grc2.xml.gz` | Xenophon, *Anabasis*, the Greek of E. C. Marchant, *Xenophontis Opera Omnia* III (Oxford 1904), Perseus TEI, all standard sections; SHA-256 5bf59352cab3dec763ecff9f4061385b8307146d2501432a5f5b178d6f31a4c2 | https://github.com/PerseusDL/canonical-greekLit, `data/tlg0032/tlg006/tlg0032.tlg006.perseus-grc2.xml`, commit 282e6f5 | CC BY-SA 4.0 (Perseus Digital Library); the Greek text public domain | 2026-11-04 |
| `perseus_xenophon_anabasis_eng2.xml.gz` | Xenophon, *Anabasis*, tr. C. L. Brownson (Loeb 1921–22), Perseus TEI; SHA-256 f4c88203196a4f2ed315d47642d10f9515c568374139ba1e25e7934312586ea7 | same repository, `…/tlg0032.tlg006.perseus-eng2.xml` | CC BY-SA 4.0; the translation public domain in the US | 2026-11-04 |
| `perseus_arrian_periplus_grc2.xml.gz` | Arrian, *Periplus Ponti Euxini*, ed. R. Hercher and A. Eberhard, *Arriani Nicomediensis Scripta Minora* (Teubner 1885); SHA-256 aec9660315adbedfc5e2c00fdbd022eaf300fee0c116961a02a12d706b7efe8d | same repository, `data/tlg0074/tlg004/tlg0074.tlg004.perseus-grc2.xml` | CC BY-SA 4.0; the text public domain | 2026-11-04 |
| `perseus_diodorus_11-17_grc4.xml.gz` | Diodorus Siculus, Books 11–17, the Greek of the Loeb edition (C. H. Oldfather and others, 1946–63 printings; Book 14 in vol. VI); SHA-256 166fd9d2ce7461a876e3a3210b88267c0e622f79854729c12b0bb0e113212289 | same repository, `data/tlg0060/tlg001/tlg0060.tlg001.perseus-grc4.xml` | CC BY-SA 4.0 as Perseus licenses it | 2026-11-04 |
| `perseus_plutarch_artaxerxes_grc2.xml.gz`, `perseus_plutarch_artaxerxes_eng2.xml.gz` | Plutarch, *Artaxerxes*, Greek and English, B. Perrin, *Plutarch's Lives* XI (Loeb 1926); SHA-256 8d1c346c3da9d9297e461d6454a998732a177de3b1748090e3016756c670c59b and ad2cdf01ca07ee9858967f69d33916bda4da7f4996e709b4627e5c28ac88c82e | same repository, `data/tlg0007/tlg064/` | CC BY-SA 4.0; the texts public domain in the US | 2026-11-04 |
| `perseus_strabo_geography_grc2.xml.gz` | Strabo, *Geographica*, ed. A. Meineke (Teubner 1877); SHA-256 9bd4f8a520b71002a3a0a18c8823ba225c9ab82af83b8caf086d7b3732468d34 | same repository, `data/tlg0099/tlg001/tlg0099.tlg001.perseus-grc2.xml` | the repository's CC BY-SA 4.0 (the file states no licence of its own); the text public domain | 2026-11-04 |

`docs/SOURCES.md` would gain the same, and the share-alike: these are read, not carried
into any data file, so they bind nothing; if G1's rule is adopted, a Greek phrase quoted
as a `read` is a few words of a public-domain text.

## Blockers

- **The printed Dakyns.** archive.org (search and download) was refused by the cloud
  proxy with a 403, so the six altered counts of G10 could not be checked against the
  printed edition. Skipped; the local session can do it.
- **GitHub's API** refused listing `PerseusDL/canonical-greekLit` (not a repository of
  this session); a shallow `git clone --filter=blob:none` and
  `raw.githubusercontent.com` served instead. Not a blocker.
- Nothing else: the texts were reachable, the build ran (below), and the scratch runs
  of the inference completed.
