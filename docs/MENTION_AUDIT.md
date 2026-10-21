# Mention audit

Wave 10, side task A (`docs/ROADMAP.md`, "Side tasks in the cloud"), 2026-10-16. Every
mention of `data/places.json` was checked against the passage it cites, and every clue,
figure, halt and sail citation of `data/legs.json` (the `LEGS` table of
`scripts/seed_legs.py`) against the text. This file is the record; `docs/STATUS.md` is
left to the local session to fold in.

**The owner's answer (2026-10-16): Gutenberg quirks should not show in outputs.** That
settles P8 and P9 by a general fix rather than case by case. Checked against Brownson's
Loeb translation, the one-line-late mark turned out to be the rule, not the exception:
196 of the file's 274 section numbers stand a line or more after the words their section
begins with. `scripts/fetch_text.py` now places every one at those words
(`SECTION_STARTS`), so the mark in force is right wherever a phrase stands: the three
P9 entries now cite 1.2.6, 1.4.11 and 5.3.3 by themselves, and P8's Callimachus (with
Aristonymus) is cited 4.1.27, where Brownson's section 27 begins with the volunteers.
Every other citation was re-read against its new window (`docs/DECISIONS.md`, "The
text is Dakyns, without the Gutenberg file's quirks"). The same rule corrected 33
misprints of the transcription, dropped the orphan marker "(3)" and attached the
continuation of note 4 to VII.5.

**The owner's answer to the rest (2026-10-21): every recommendation taken**, P1 by
widening the definition, P5 by deleting the mention, P10 as one figure of four stages
over 42 to 44 (`docs/DECISIONS.md`, "The mention audit: the owner's answers"). Like
every decision of the project, revisable once the first version is published.

## Method

- **The passage in force.** For each citation, the window of `data/anabasis_dakyns.json`
  from the section mark it resolves to (`common.TextIndex`) to the next higher mark of the
  chapter, footnotes included. All 314 mention citations resolve and every one names a
  mark that exists; there is nothing to fix at that level.
- **The name in the window.** Each place's forms (`data/name_index.json`, its name and
  `alt_names`) were searched in each window. 34 citations had no form in the window;
  each was read by hand (most are a passage that narrates the place without naming it,
  such as the trench for the King's Ditch or the snow plain; the rest are below).
- **The detail against the passage.** All 234 mentions were read beside their windows:
  does the passage say what the detail says, no more; is the `kind` right as
  `docs/DATA.md` defines the five; is `person` on the origin kinds only and the right
  person; does a `ref_note` say where the text falls short. Any claim not in the cited
  windows was looked for elsewhere in Dakyns before it was called wrong.
- **Quotation.** The longest run of words each detail shares with its windows: none
  is longer than five words, so every detail is a paraphrase.
- **The legs.** Every `find` phrase of `LEGS` was located, its section in force
  computed, and the clue, figure or halt read against the sentence around it: the
  numbers against Dakyns' number words, each figure's `span` against the stages of
  `places.json`, each clue's wording against what the cited passage says.
- **The rule of the audit.** Fixed in place only what is plainly wrong: a citation that
  lands on the wrong passage, a detail the text contradicts or does not contain, a wrong
  kind or person, a clue's citation or wording. Nothing that moves the line was
  changed (no figure, span, halt, constraint, mode or extent); those are proposals.
  Where a call was unclear the conservative reading was taken and it is a proposal.
- **One quirk of the source found on the way.** The Gutenberg file sometimes prints a
  marginal section number on the line after the one where the section begins (the
  number goes on the following line when the section starts late in a line). The
  "mark in force" rule then gives the previous mark, often 2,000 characters earlier:
  "Thence he marched on three stages--fifteen parasangs--to the river Euphrates" begins
  on the line before the 11 of I.4 and so was cited 1.4.8, though it is 1.4.11 in the
  Greek and the reader lands a page too early. Searched for systematically in both files
  (find phrases and place names that stand on the line just before a mark): five
  confirmed cases; the clues and the mention among them are fixed by citing the marked
  line, the figure and halt citations are proposals (P9).

## Counts

| | checked | fixed | proposed |
| --- | --- | --- | --- |
| mentions (`places.json`) | 234 (314 citations) | 38, on 37 places | 8 |
| clues (`legs.json`) | 134 | 14 reworded or re-cited, 5 added by splitting (139 now) | 0 |
| figures | 60 | 0 | 4 (two in P9, P10, P11) |
| halts | 24 | 0 | 1 (P9) |
| sail citations and detachments by sea | 6 and 3 | 0 | 0 |

The 38 mention fixes by field: 33 details, 11 citation lists, 4 kinds, 3 persons, 4
`ref_note`s (3 removed because the gap they recorded is gone, 1 added), 1 book. The
mention counts by kind move with the kinds: `contingent_origin` 14 → 16, `referenced`
49 → 47 (`person_origin` stays 65: Cleander leaves it, Proxenus of Thebes joins it).
Totals are unchanged: 234 mentions, 24 peoples encountered and 26 mentioned. No
coordinate, stage or place was added, moved or removed.

**The inferred line did not change.** Four attested clues changed wording or citation,
and `route.json` copies an attested clue into `attested_by` and the sidebar `sentence`,
so `scripts/infer_route.py` was re-run (numpy 2.4.6, scipy 1.17.1, tifffile 2026.3.3,
shapely 2.1.2, Pillow 12.3.0, the versions in the committed `meta`). A first run on the
untouched data reproduced the committed `route.json` except for `meta.run`,
`meta.seconds`, the per-leg `seconds` and Python 3.11.15 → 3.11.17. The run with the
audit's data then differs from the committed file only there and in the
`attested_by.text` and `sentence` of legs 39 (to the Centrites) and 55 (to Calpe):
every leg's points, every stage marker, every diagnostic and the counts (14 attested, 11
inferred, 48 uncertain) are identical. (Of the four attested clues changed, those of
legs 27 and 41 are on legs `uncertain` in `route.json`, so they are not copied there;
leg 29's `attested` index moved but its clue did not change.)

The build was run twice with no diff between the runs.

## Fixes: mentions

1. **Thymbrium** (`thymbrium`, route, Book 1): detail.
   - detail: “Halt beside the roadside spring said to be Midas's, where he trapped the satyr.” → “By the road, the spring said to be Midas's, where he caught the satyr by drugging it with wine.”
   - Why: The text gives no halt at Thymbrium (1.2.13 in the Greek; Dakyns 'Here, by the side of the road, is the spring of Midas').
2. **Cappadocia** (`cappadocia`, referenced, Book 1): detail, refs.
   - detail: “Part of the command Cyrus receives; Epyaxa is escorted home through it.” → “Part of the satrapy Cyrus was sent down to govern, with Lydia and Great Phrygia.”
   - refs: 1.2.15, 1.9.5 → 1.9.5
   - Why: Epyaxa is sent home 'by the quickest route' (1.2.15); it is the rest of the army that goes on through Cappadocia. The 1.2.15 citation belonged to that half of the detail and goes with it; the route mention already cites 1.2.15.
3. **Cilician Gates** (`cilician_gates`, route, Book 1): detail.
   - detail: “Narrow wagon road held by Syennesis and then abandoned.” → “Steep cart-road over the pass, held by Syennesis and then abandoned.”
   - Why: Dakyns: 'an exceedingly steep cart-road' (1.2.21); narrowness is not said.
4. **Cilicia** (`cilicia`, contingent_origin, Book 1): detail, refs, ref_note.
   - detail: “Cilician warships under Syennesis join the fleet at Issus.” → “Cilician troops: the queen's bodyguard of Cilicians and Aspendians, and Syennesis' garrison at the inner gate.”
   - refs: 1.4 → 1.2.10, 1.4.3
   - ref_note: “Dakyns' account of the fleet at Issus (1.4.2-3) names Peloponnesian ships and Tamos's squadron, not Cilician warships; the mention could not be located in the translation.” → —
   - Why: No Cilician warships are in the text (the ref_note said so); the Cilician bodies of troops the text does give are Epyaxa's bodyguard (1.2.10) and the garrison of Cilicians at the inner gate (1.4.3). The chapter-level citation and its ref_note are replaced by those two.
5. **River Euphrates** (`euphrates`, route, Book 4): detail.
   - detail: “Its sources reached and forded in Armenia on the return march.” → “Forded waist-deep in Armenia on the return march, its sources said to be not far off.”
   - Why: 4.5.1: 'crossed it in water up to the waist. The sources of the river were reported to be at no great distance'; the sources were not reached.
6. **Pylae** (`pylae`, route, Book 1): detail.
   - detail: “Reached after 13 stages / 90 parasangs of famine; pack animals eaten, grain bought at famine prices.” → “Reached after 13 desert stages / 90 parasangs; the baggage animals starve, grain sells at famine prices and the men live on meat.”
   - Why: 1.5.3 (Greek 1.5.5-6): the baggage animals 'perished of hunger' and the soldiers 'subsisted on meat alone'; that they ate the pack animals is not said.
7. **Charmande** (`charmande`, route_nearby, Book 1): detail.
   - detail: “Across the river; the soldiers cross on skin rafts to buy grain, wine and dates.” → “Across the river; the soldiers cross on rafts of stuffed skins to buy date wine and millet.”
   - Why: 1.5.8: 'wine made from the date-nut, and millet or panic-corn'; no dates.
8. **The King's Ditch** (`kings_ditch`, route, Book 1): detail.
   - detail: “Five fathoms deep, thirty wide, twelve parasangs long, dug as a defence; passed unopposed by the narrow gap beside the river.” → “Thirty feet broad and eighteen deep, carried twelve parasangs inland to the wall of Media, dug by the King as a defence; passed unopposed by the narrow gap beside the Euphrates.”
   - Why: 1.7.9: 'thirty feet broad, and eighteen feet deep' (five fathoms broad and three deep in the Greek); the detail had the breadth as the depth.
9. **Armenia** (`armenia`, person_origin, Book 4): refs.
   - refs: 4.5.5 → 4.5.33, 4.6.1
   - Why: 4.5.5 is the headman of Cheirisophus' village. The guide is the headman Xenophon's men take (4.5.19 window), who tells them the country is Armenia (4.5.33) and is handed over as guide (4.6.1).
10. **Armenian underground villages** (`armenian_villages`, route, Book 4): detail, refs.
   - detail: “Houses entered from above by ladder, with livestock indoors and barley wine drunk through reeds; 7-day rest under the comarch's hospitality.” → “Underground houses entered by ladder, with the livestock indoors and barley wine drunk through reeds; a week's rest, the headman kept as guide.”
   - refs: 4.5.19, 4.5.33 → 4.5.19, 4.5.33, 4.6.1
   - Why: The week is at 4.6.1, which was not cited; the headman was held under guard (4.5.26), Xenophon being the host, so 'under the comarch's hospitality' is reworded.
11. **River Phasis (Armenian)** (`phasis_river_armenia`, route, Book 4): detail.
   - detail: “A plethron wide; 4-day halt; not to be confused with the Colchian Phasis.” → “A hundred feet broad, reached after seven stages of five parasangs; not to be confused with the Colchian Phasis.”
   - Why: No halt at the Phasis is in the text (4.6.2).
12. **Trapezus** (`trapezus`, route, Book 4): detail.
   - detail: “Greek colony of Sinope in Colchian territory; 30-day stay, sacrifices to Zeus and Heracles, and the funeral games on the mountain.” → “Greek colony of Sinope in Colchian territory; 30-day stay, thank-offerings to Zeus the Saviour and Heracles, and the games on the mountain side.”
   - Why: 4.8.22 (Greek 4.8.25): the sacrifices vowed for safe guidance and 'a gymnastic contest on the mountain side'; they were not funeral games.
13. **Cerasus** (`cerasus`, route, Book 5): detail, refs.
   - detail: “Colony of Sinope; 10-day stay, the muster counting 8,600 survivors, division of spoil, and the killing of the Cerasuntine envoys.” → “Colony of Sinope; 10-day stay, the muster counting 8,600 survivors and the division of spoil; later, the stoning there of three envoys from the hill forts.”
   - refs: 5.3.1, 5.7.11 → 5.3.1, 5.7.11, 5.7.17
   - Why: 5.7.17: the three men stoned were envoys of the barbarians from the fastnesses friendly to the Cerasuntines, not Cerasuntine envoys; that passage was not cited.
14. **Acherusian Chersonese** (`acherusian_chersonese`, route, Book 6): detail.
   - detail: “Where Heracles is said to have gone down for Cerberus; the anchor-mark shown there.” → “Where Heracles is said to have gone down for Cerberus; the marks of his descent, a cleft over two stades deep, are still shown.”
   - Why: 6.2.1: 'they still show the marks of his descent, a deep cleft more than two furlongs down'; there is no anchor-mark.
15. **Calpe Harbour** (`calpe`, route, Book 6): refs.
   - refs: 6.2.16, 6.4.1, 6.5.7 → 6.2.16, 6.4.1, 6.4.3, 6.4.22, 6.5.7
   - Why: The suspicion that someone means to found a city there is at 6.4.3 and the rout of Neon's foragers at 6.4.22; neither was cited.
16. **Byzantium** (`byzantium`, person_origin, Book 6): kind, person, detail.
   - kind: `person_origin` → `referenced`
   - person: `Cleander` → —
   - detail: “Spartan governor at Byzantium.” → “Seat of Cleander, the Spartan governor, who talks of coming to Calpe with warships.”
   - Why: Cleander is a Spartan (Lacedaemon carries his origin); he is governor at Byzantium, not from it, so the mention is referenced, not person_origin.
17. **Selymbria** (`selymbria`, route, Book 7): detail.
   - detail: “Passed on the Thracian coast march.” → “The army quartered on the flat country above it, about three miles from the sea.”
   - Why: 7.5.14: 'They got into quarters on the flat country above Selybria at about three miles distance from the sea'.
18. **The Delta of Thrace** (`delta_of_thrace`, route, Book 7): detail.
   - detail: “Part of Seuthes' ancestral territory, recovered with Greek help.” → “The land of plenty Coeratadas offers to lead them to; reached in Seuthes' campaign, in the country of Teres the Odrysian.”
   - Why: 7.5.1: at the Delta 'they were no longer in the territory of the Maesades', Seuthes' father, 'but in the country of Teres the Odrysian'; 7.1.33 is Coeratadas' offer.
19. **Country of the Melinophagi** (`melinophagi`, route, Book 7): detail.
   - detail: “Thracians above the Hellespont, campaigned against with Seuthes.” → “The millet-eating Thracians, passed with the Pontus on the right on the way to Salmydessus.”
   - Why: 7.5.8 puts them on the Black Sea coast towards Salmydessus, not above the Hellespont.
20. **Halisarna** (`halisarna`, route_nearby, Book 7): detail.
   - detail: “Held by Gorgion; forces from here join the pursuit of Asidates.” → “Home, with Teuthrania, of Procles, who comes to the help of Xenophon's party in the raid on Asidates.”
   - Why: 7.8.14 (Greek 7.8.17): Procles 'from Halisarna and Teuthrania' joins Gongylus in the rescue of the Hellenes; Gorgion is not named with Halisarna.
21. **Halisarna** (`halisarna`, person_origin, Book 7): person, detail, refs, ref_note.
   - person: `Gorgion` → `Procles`
   - detail: “Son of Gongylus and Hellas, ruling Gambrium and Palaegambrium.” → “Procles, of Halisarna and Teuthrania, a descendant of Damaratus.”
   - refs: 7.8.8, 7.8.14 → 7.8.14
   - ref_note: “Dakyns names Procles, not Gorgion, with Halisarna and Teuthrania (7.8.17); Gorgion is Hellas's son at 7.8.8. The mention as recorded is not supported by the text.” → —
   - Why: The Waves 1-3 'For a human' note: the text names Procles, not Gorgion, with Halisarna (7.8.14). Gorgion is only Hellas' son (7.8.8), and his Gambrium is from the Hellenica; the ref_note that recorded the gap goes with it.
22. **Parthenium** (`parthenium`, route_nearby, Book 7): detail.
   - detail: “Held by Procles; troops from here join the operations round Pergamum.” → “Troops from here join the relief force against Xenophon's raid; Asidates is later taken in the villages below it.”
   - Why: Nothing in the text says Procles held Parthenium (Procles is of Halisarna and Teuthrania); the troops from Parthenium came against the Greeks (7.8.14) and Asidates was taken under it (7.8.20).
23. **Comania** (`comania`, referenced, Book 7): kind, detail.
   - kind: `referenced` → `contingent_origin`
   - detail: “Source of the Assyrian hoplites and Hyrcanian cavalry garrisoned in the region.” → “Source of the Assyrian heavy infantry in the relief force against Xenophon's raid.”
   - Why: 7.8.14: 'a body of Assyrian heavy infantry from Comania, and some Hyrcanian cavalry'; the Hyrcanians are not from Comania. A body of troops from here is contingent_origin, as Assyria's and Hyrcania's mentions of the same force are.
24. **Greater Phrygia** (`greater_phrygia`, referenced, Book 6): detail.
   - detail: “The satrapy of Pharnabazus, whose cavalry fights the Greeks near Calpe.” → “Pharnabazus' cavalry, come to aid the Bithynians, seeks to keep the Greeks out of Phrygia.”
   - Why: 6.4.22 (Greek 6.4.24) says the horsemen came 'to hinder the Hellenes from entering Phrygia'; it does not call Phrygia Pharnabazus' satrapy. (Which Phrygia it is: see the proposals.)
25. **Thrace** (`thrace`, person_origin, Book 7): detail, refs.
   - detail: “Odrysian Thracian dynasts.” → “Seuthes, his father Maesades, his ancestor Teres, and his envoy Medosades.”
   - refs: 7.1.1, 7.2.28 → 7.1.1, 7.2.21, 7.2.28
   - Why: Medosades is Seuthes' envoy (7.1.1), not a dynast; Teres is an ancestor named at 7.2.21, which was not cited.
26. **Thessaly** (`thessaly`, person_origin, Book 1): detail.
   - detail: “Thessalian general, of Pharsalus, friend of Aristippus.” → “Thessalian general who joins at Colossae with a thousand hoplites and five hundred peltasts.”
   - Why: Dakyns never says Pharsalus, and 1.2.6 says nothing of Aristippus; the detail now says what the cited passage says.
27. **Mysia** (`mysia`, referenced, Book 1): detail.
   - detail: “Ceramon Agora lies on its border; the Mysians raid the King's territory with impunity.” → “Ceramon Agora lies on its border; Orontas once went over to the Mysians against Cyrus.”
   - Why: 1.6.6 is Orontas' revolt to the Mysians; the Mysians' raids on the King's land are Xenophon's speech in Book III (3.2.23), outside this Book I mention.
28. **The Aeolis** (`aeolis`, referenced, Book 1): book, detail, refs, ref_note.
   - book: `1` → `5`
   - detail: “Among the territories from which Cyrus draws troops.” → “Timasion claims to know every corner of it, with Phrygia and the Troad.”
   - refs: 1.1 → 5.6.20
   - ref_note: “No passage in Dakyns' Book I names the Aeolis; the territories Cyrus draws on are given as Ionia (1.1.6) and Lydia, Great Phrygia and Cappadocia (1.9.7). The Aeolid is named at 5.6.24.” → —
   - Why: No passage of Book I names the Aeolis (the ref_note said so); Dakyns names the Aeolid once, in Timasion's speech at Cotyora (5.6.20, Greek 5.6.24). The mention is moved to that passage and its chapter-level citation and ref_note go.
29. **Egypt** (`egypt`, referenced, Book 1): kind.
   - kind: `referenced` → `contingent_origin`
   - Why: A body of troops from Egypt (1.8.1, Greek 1.8.9): contingent_origin, as the dataset records the King's Assyrian and Hyrcanian troops in Book VII.
30. **Syracuse** (`syracuse`, person_origin, Book 1): detail, ref_note.
   - detail: “Syracusan bringing 300 hoplites to Celaenae.” → “Syracusan who brings his hoplites to Celaenae.”
   - ref_note: — → “Dakyns gives Sosis three thousand hoplites; the Greek (1.2.9) has three hundred.”
   - Why: Dakyns says 'three thousand hoplites' (1.2.6); the detail gave the Greek figure. The number is dropped and the discrepancy recorded in a ref_note.
31. **Babylon** (`babylon`, referenced, Book 1): detail.
   - detail: “The objective revealed at Thapsacus; the Greeks reckon themselves ten thousand stades from home there.” → “The objective revealed at Thapsacus; Cyrus promises each man five minae when it is reached.”
   - Why: 'Ten thousand stades from home' is in no passage of Dakyns; 1.4.11 has the five minae promised 'as soon as Babylon was reached'.
32. **Thebes** (`thebes`, referenced, Book 2): kind, person, detail.
   - kind: `referenced` → `person_origin`
   - person: — → `Proxenus`
   - detail: “Proxenus's Boeotian background.” → “Proxenus the Theban, answering the King's demand for the Greeks' arms.”
   - Why: 2.1.9: 'Then Proxenus the Theban said': a named individual identified as from Thebes is person_origin.
33. **Dolopia** (`dolopia`, contingent_origin, Book 1): detail.
   - detail: “Dolopians among the troops formerly led by Menon and Aristippus.” → “Dolopes among the troops Menon brings to Colossae.”
   - Why: 1.2.6: Menon arrives with 'Dolopes, Aenianes, and Olynthians'; Aristippus is not in the passage.
34. **Athens** (`athens`, referenced, Book 3): detail.
   - detail: “Athenian sacrifices to Artemis Agrotera for Marathon.” → “The Athenians' vow to Artemis of a goat for every Persian slain, recalled by Xenophon.”
   - Why: 3.2.11 names neither Agrotera nor Marathon (Marathon is a context object for that reason).
35. **Sicyon** (`sicyon`, person_origin, Book 3): refs.
   - refs: 3.4.39 → 3.4.47
   - Why: Soteridas' complaint is Greek 3.4.47; the Gutenberg file prints the 47 on the line after 'But Soteridas', so the mark in force for his name was 39, 2,000 characters earlier. 'Sicyonian' and the speech stand on the line marked 47.
36. **Dardanus** (`dardanus`, person_origin, Book 5): refs.
   - refs: 5.6.15 → 5.6.15, 5.6.20
   - Why: The promise to lead the army to the Troad is Timasion's speech at 5.6.20, which was not cited.
37. **The Hellespont** (`hellespont`, referenced, Book 1): detail.
   - detail: “Clearchus's Thracian war is fought above it; troops cross it to join Cyrus.” → “Clearchus's Thracian war is fought north of it, and the Hellespontine cities help pay his troops.”
   - Why: 1.1.9 says the Hellespontine cities contributed funds; troops crossing it to join Cyrus is not in the passage.
38. **Eretria** (`eretria`, person_origin, Book 7): detail.
   - detail: “Eretrian whose descendants hold Pergamum, Halisarna and Gambrium as a Persian grant.” → “Eretrian, husband of Hellas, at whose house in Pergamum Xenophon lodges.”
   - Why: The family's holdings as a Persian grant come from the Hellenica (Dakyns' footnote cites Hell. III.1.6); 7.8.8 says only that Xenophon was entertained at the house of Hellas, the wife of Gongylus the Eretrian.

## Fixes: clues (`scripts/seed_legs.py`, re-seeded)

Each is a change to a `find` phrase (which moves the citation) or to the paraphrase;
the indices of `attested` and of the constraints were kept pointing at the same clue.

1. **Leg 2, to Colossae.** "crossed the Maeander, one stage of eight parasangs
   through Phrygia to Colossae": 1.2.1 → **1.2.6**. The sentence begins on the line
   before the printed 6 (the one-line-late mark); the find phrase now starts on the
   marked line.
2. **Leg 21, to Thapsacus.** "three stages, fifteen parasangs, to the Euphrates…":
   1.4.8 → **1.4.11**, the same quirk.
3. **Leg 27, to the King's Ditch** (the attested clue). "the trench left a narrow
   passage of twenty feet by the Euphrates…": 1.7.9 → **1.7.15**. The find phrase was
   the sentence on the trench's length; the narrow passage is at 1.7.15. The bank
   constraint resting on the clue takes the new citation; its geometry is unchanged.
4. **Leg 29, to the wall of Media.** "…over trenches and conduits bridged with palms;
   three days in villages" (2.3.3) → "…bridged with palm trunks" (**2.3.10**, the
   one-line-late mark again), and the three days split off as their own clue, "three
   days in the villages, where Tissaphernes comes with the king's brother-in-law"
   (**2.3.17**, where they stand). `attested` moved from 2 to 3 to stay on the wall
   clue.
5. **Leg 31, to Sittace.** "the camp in a park by the river" → "the camp by the city
   near a large park" (2.4.13: "encamped by the side of that city, near a large and
   beautiful park").
6. **Leg 33, to Opis.** "Opis, a large city by the Physcus…": 2.4.7 → **2.4.21**. The
   find phrase was the sentence naming Sittace; the note that said "2.4.25" (the Greek
   section) now gives 2.4.21 and says 2.4.25 is the Greek.
7. **Leg 39, through the Carduchi to the Centrites.** "three days in the hill villages
   for the wounded; the descent to the plain; the mountain spur above the plain taken by
   the peak" (3.4.34) split in two: "three days in the hill villages for the wounded,
   with plentiful provisions" (**3.4.26**) and "the descent to the plain; the mountain
   spur above it held by the enemy and taken from the peak" (3.4.34).
8. **Leg 39.** "seven days through the Carduchian mountains, one continuous battle, by
   the single road the guides knew and the col taken by a night circuit" → "…one
   continuous battle, costing more than all the king and Tissaphernes had done" (4.3.1
   says the latter; the road and the col are Book IV.1–2, not the passage cited).
9. **Leg 39** (the attested clue). "the first attempt to cross failed, more than
   breast-deep over slippery stones; the ford found four furlongs upstream, crossed to
   the fork" (4.3.10) → "the march to the ford, four furlongs along the bank with the
   river on the left, the enemy's horse keeping pace on the far side" (4.3.10), and the
   failed attempt as its own clue at **4.3.6**, where it stands. "Upstream" and "the
   fork" are not in the text.
10. **Leg 41, to the sources of the Euphrates.** "Tiribazus' camp on the high pass
    taken; the pass crossed in deep snow…" (4.5.1) split: "Tiribazus' camp beyond the
    hills rushed and taken by the light infantry" (**4.4.19**) and "the high pass
    crossed in deep snow with several guides, the same day Tiribazus had meant to
    attack" (4.5.1). The camp was not on the pass. `attested` moved from 1 to 2.
11. **Leg 55, to Calpe** (the attested clue, and the coast corridor's). The clue cited
    6.3.10 but began with the Arcadians' night landing (6.3.1) and ended with
    Xenophon "finding the Arcadians' track", which the passage does not say. Now
    "Cheirisophus marches along the seaboard to Calpe Haven; Xenophon's division goes
    through the heart of the country and learns that the Arcadians are besieged on a
    knoll" (6.3.10), and "the Arcadians land at Calpe Haven by night and strike the
    villages thirty furlongs from the sea" as its own clue at **6.3.1**.
12. **Leg 58, to the Thracian villages.** "marched out of Byzantium, the gates shut
    behind them; the generals push on…" → "the five generals left push on to villages
    of the Thracians facing Byzantium and camp there" (7.2.1; the gates are Book VII.1).
13. **Leg 59, to Perinthus.** "Aristarchus shuts the gates and forbids the crossing to
    Asia" → "Aristarchus forbids the shipmasters to carry them across to Asia" (7.2.10:
    "he first forbade the skippers and shipmasters to carry the troops across"; no
    gates).
14. **Leg 71, to Halisarna.** "Procles from Halisarna and Teuthrania comes to Asidates'
    rescue" → "…joins the rescue of Xenophon's party" (7.8.14: Gongylus and Procles
    come out to help the Hellenes, who are hard pressed).

Every figure was found to give the stathmoi and parasangs Dakyns writes, and every span
the stages it covers, except the three in P9 to P11.

## Proposals

Each needs the owner's decision; nothing here was changed.

**P1. `person_origin` for an unnamed person.** `docs/DATA.md` defines the kind as "a
named individual is identified as being from here". Two mentions carry an unnamed one:
Armenia's village headman ("the village chief (comarch)", 4.5.33, 4.6.1) and Miletus'
"Cyrus's second concubine" (1.10.1, "the Milesian, who was the younger"). Either the
definition is widened to "a named or singled-out individual", or the two become
`referenced` without `person`. The first keeps the map as it is. *Approve one of the
two, or decline.*

**P2. Artagerses is not called a Persian.** Persia's Book I `person_origin` lists
"Orontas, Pategyas, Artagerses, Artapates and others". Dakyns calls Orontas (1.6.1) and
Pategyas (1.8.1) Persians and dresses Artapates "such as the noblest Persians wear"
(1.8.27); Artagerses is only the commander of the King's six thousand horse (1.7.9,
1.8.21). Proposed: drop Artagerses from `person`. *Approve or decline.*

**P3. Aristarchus and Polynicus are not called Lacedaemonians.** Lacedaemon's Book VII
`person_origin` is "Aristarchus, Charminus, Polynicus". Dakyns names "Charminus, a
Lacedaemonian, and Polynicus" (7.6.1): Polynicus is Thibron's agent, nationality not
given. Aristarchus is "the new governor, who was to succeed Cleander at Byzantium"
(7.2.3), which implies a Spartan but does not say it. Proposed: drop Polynicus;
keep Aristarchus with a `ref_note` saying the text implies it from his office. *Approve,
decline, or drop both.*

**P4. The Aeolis in Book VII.** The mention "The region of Gongylus's and Procles'
holdings" cites chapter 7.8 with a `ref_note` saying Book VII does not name the Aeolis;
Dakyns puts Pergamus "in Mysia" (7.8.8). The Aeolis now has a supported mention (Book
V, 5.6.20, fix 28 above), so this one can go. Proposed: delete it. *Approve or
decline.*

**P5. Assyria in Book III.** "Larisa and Mespila described as cities of the former
Assyrian and Median empire" cites 3.4.3 and 3.4.10 with a `ref_note` that the text says
the Medes and never names Assyria. Dakyns' footnotes put Larissa at Nimrud and Mespila
at Nineveh, but call neither Assyrian. Proposed: delete it (Assyria keeps its Book VII
contingent), or reword it to say what the footnotes say and keep the `ref_note`.
*Approve one, or decline.*

**P6. Which Phrygia in Book VI.** At 6.4.22 (Greek 6.4.24) Pharnabazus' horse tries "to
hinder the Hellenes from entering Phrygia": that is Hellespontine Phrygia, Pharnabazus'
satrapy (Timasion names "the Aeolid, and Phrygia, and the Troad, and indeed the whole
satrapy of Pharnabazus", 5.6.20), not the Great Phrygia of Book I whose point the
mention hangs on. The dataset has one Phrygia. Proposed: a `ref_note` on the mention
saying so; a separate Hellespontine Phrygia place would need a sourced coordinate (a
Pleiades point) and is not proposed here. *Approve the note, or needs a source for a new
place.*

**P7. Cilicia's warships.** Fixed (fix 4): the mention now carries the Cilician troops
the text does give. Recorded here because it changes what the mention is about, not
only its wording; if the owner would rather drop the mention than re-point it, that is
a deletion. *Approve as fixed, or delete.*

**P8. Callimachus of Parrhasia at 4.1.19.** The 27 of IV.1 is printed on the line after
"Callimachus from Parrhasia"; whether the Greek section 27 begins before his name could
not be settled from Dakyns, so the citation stays 4.1.19 by the rule in force. *Needs a
look at the Greek.*

**P9. Figure and halt citations a line early.** The same one-line-late marks as in the
fixed clues, on three entries whose `find` phrase also drives the figure parser or the
halt, which the audit does not touch:
- leg 2, the Colossae figure (1 stage, 8 parasangs): 1.2.1 → 1.2.6;
- leg 21, the Thapsacus figure (3 stages, 15 parasangs): 1.4.8 → 1.4.11;
- leg 49, the Cerasus halt (10 days): 5.3.1 → 5.3.3.

The values would not change, only `ref` (and `read`, if done by a new `find` phrase with
an override). A general fix would be a rule in `seed_legs.py`'s `locate`: a phrase whose
sentence runs onto a marked line, beginning on the line just before it, cites that mark;
`docs/DATA.md`'s citation paragraph would say so. The rule is not obviously right for
every case (at 7.8.8 the section does begin on the marked line), so it is offered for
these three only. *Approve the three, the rule, or decline.*

**P10. The Zapatas figure counts three stages over four.** Leg 36: "four desert
stages--twenty parasangs--keeping the Tigris on the left" (2.4.27) is split, the first
stage to Caenae (1 stage, no parasangs, span 42–43) and the rest to the Zapatas (3
stages, 20 parasangs, span 42–44). The twenty parasangs are for all four stages, and
42–44 is all four, so the second figure should be 4 stages over 42–44 (with the Caenae
figure then a sub-count), or 3 stages over 43–44 with the parasangs partial. The
parasang diagnostic (20 parasangs over 42–44) is right either way; only the stage count
over the span is off. *Approve one, or decline.*

**P11. The Mossynoeci's eight stages.** Leg 50: "Through this country… the Hellenes
marched, eight stages in all, and reached the Chalybes" (5.5.1) has span 66–68, from
Cerasus. The eight stages are through the Mossynoecian country, which they entered
after an uncounted march from Cerasus to its frontier (5.4.1). The figure has no
parasangs, so no diagnostic depends on it. Proposed: span 67–68 (from the Mossynoeci's
marker), or leave it with a note. *Approve, or decline.*

## Checked and left as they are

- The standing `ref_note`s: Cunaxa (1.8, never named), the Pyramus (not in Dakyns'
  text), Democrates "a Temenite" (4.4.12), Cleanor "the Arcadian" in Book VI (6.4.22):
  each says truly where the text falls short.
- The Waves 1 to 3 "For a human" notes: the Gorgion mention at Halisarna was the error
  for Procles they suspected (fixes 20 and 21; Parthenium's "held by Procles", fix 22, was
  the same confusion); the book corrections of Wave 2 hold; the context objects carry
  no mentions.
- Leg 28's halt of more than twenty days is recorded at Cunaxa though it was spent in
  the villages of the truce; the leg's note already says so.
- Apollonides and Hieronymus are named in a neighbouring window of the same chapter
  (Dakyns spells the second "Hieronymous"); their citations stand.
