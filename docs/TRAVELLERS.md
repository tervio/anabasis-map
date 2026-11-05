# More travellers on the weakest stretches

Wave 12, side task G (`docs/ROADMAP.md`), run in the cloud on 2026-11-04. Public-domain
commentators and travellers not yet cited were read and what they identify was added
to `data/reconstructions.json` by its rules; the line was re-run once. This document is
the record: the sources and their verdicts, the counts, what the line did, and the
proposals for the owner. The verdict lines are also in `docs/SOURCE_REVIEW.md` (the
section of 2026-11-04), the sources in the reconstructions section of `docs/SOURCES.md`,
their files in `data/raw/README.md`, a credit each in `data/release.json`.

## The blocker, and how it was worked round

The cloud session reaches GitHub and nothing else. archive.org (the proxy refused the
connection; WebFetch could not resolve it), HathiTrust, gutenberg.org, Wikisource,
Wikimedia Commons, the Bayerische Staatsbibliothek, Gallica and Perseus did not answer;
the Google Books API answered 429. So the scans of Kinneir, Chesney, Hamilton, Tozer and
Koch, which exist on archive.org, **could not be read here**. They are not on GitHub
either: a search of GitHub's repositories by title and author found none.

What GitHub does hold is Project Gutenberg, mirrored by the GITenberg organisation as one
repository per eBook, and public repositories can be cloned through the session's git
proxy. A search of those repositories by author, title and subject (Xenophon, Anabasis,
Armenia, Kurdistan, Asia Minor, Mesopotamia, Euphrates, Tigris, Nineveh, Persia, Syria,
Trebizond and others) found Grote's volume IX and Lynch's *Armenia* among the
candidates, and Layard, Bird, Talbot and a dozen lesser books besides. Every one was
cloned, its HTML turned into text with the printed page numbers kept, and searched for
Xenophon, the Ten Thousand, the commentators and every stage's name; the passages found
were read in full. The five that gave identifications are committed under `data/raw/`
exactly as cloned (gzipped). The unread five remain the work of a local session:
**the owner's local copy can fetch them from archive.org**.

## The sources

| source | read from | verdict | waypoints | notes |
| --- | --- | --- | --- | --- |
| Kinneir, *Journey through Asia Minor, Armenia, and Koordistan* (1818) | not reachable | dead end from the cloud; two views via Grote | 0 | (2, under Grote) |
| Chesney, *Expedition for the Survey of the Rivers Euphrates and Tigris* (1850) | not reachable | dead end from the cloud; four views via Grote | 0 | (2, under Grote) |
| Hamilton, *Researches in Asia Minor, Pontus, and Armenia* (1842) | not reachable | dead end from the cloud; two views via Grote | 0 | (2, under Grote) |
| Tozer, *Turkish Armenia and Eastern Asia Minor* (1881) | not reachable | dead end from the cloud | 0 | 0 |
| Lynch, *Armenia: Travels and Studies* (1901) | Gutenberg #51492, #53568 | chosen, little in it | 1 | 1 |
| Koch, *Der Zug der Zehntausend* (1850) | not reachable | dead end from the cloud; a dozen views via Grote, the most valuable book left unread | 0 | (4, under Grote) |
| Grote, *A History of Greece*, vol. IX (1880) | Gutenberg #51182 | chosen | 12 | 21 |
| Layard, *Discoveries among the Ruins of Nineveh and Babylon* (1853) | Gutenberg #39897 | chosen, the best new source | 9 | 6 |
| Bird, *Journeys in Persia and Kurdistan*, vol. II (1891) | Gutenberg #38828 | chosen, one passage | 1 | 1 |
| Talbot, tr., *Expédition des dix mille* (1872), the notes | Gutenberg #70846 | chosen, minor | 4 | 1 |
| Watson's literal translation with notes; Witt's *Retreat of the Ten Thousand*; Burnaby; Garstang; Curzon; Morier; Curtis; Soane; Bird vol. I; and three more | Gutenberg (numbers in `docs/SOURCE_REVIEW.md`) | poor, dead end, or (Garstang) in copyright outside the US until 2027 | 0 | 0 |

Why each verdict is what it is, source by source, is in the 2026-11-04 table of
`docs/SOURCE_REVIEW.md`. In short:

- **Grote** is a historian who doubts more than he identifies. His own points are Pylae
  a few miles below Hit (four, by his reckoning of the distances), the undefended trench
  thirty-two miles of march beyond Pylae, the battlefield a little below Felujah, the
  villages of Parysatis probably on the Lesser Zab, the Tigris left near Jezireh ibn
  Omar, the Teleboas as the Kara-Su of Mush, and Gymnias probably at Gumisch-Khana; he
  says that after the Teleboas no point can be identified. His footnotes are the only
  record reachable here of Chesney, Kinneir, Hamilton and Koch: their views are notes
  under Grote's name, "at second hand", never waypoints.
- **Layard** rode from Bitlis down the Bohtan to Tilleh in 1849 and wrote a page on the
  retreat from the Zab to the Euphrates (pp. 55–60) and another on the Zab (pp.
  188–189). He identifies on the ground: the Zab ford about twenty-five miles up from
  the confluence, above the Ghazir; Larissa at Nimroud and Mespila at Kouyunjik; the
  first halt at Batnai; the pass to Zakho; the end of the Tigris road near Fynyk; the
  first Carduchian night near Funduk; the Centrites at Tilleh; the Teleboas as the river
  of Bitlis. He declines to follow the route beyond the Euphrates.
- **Lynch** surveys Armenia without discussing the route: Xenophon's camp beyond the
  mouth of the Pyxitis at Trebizond (I, 31) and the Centrites as the Bohtan (II, 69).
- **Bird** puts the entry into Armenia at the eastern sources of the Tigris, by the
  meeting of the roads to Mush, Van and Bitlis beyond the plain of Rahwan (II, 348).
- **Talbot**'s notes give modern names, one of them for a stage that had no waypoint:
  the Physcus as the Odorneh (the Adhaim).

## How the coordinates were made

By the file's rules (`meta.rule`, `meta.coord_methods`): a name the author gives looked
up in Natural Earth (Muş, Bitlis, Zakho, Gümüşhane), Pleiades (Iconium, Tyana, Nimrud,
Nineveh, Pinaka for Fenik, Trapezus, Chrysopolis, Kerasous) or GeoNames, by geonameid,
with its province checked against the author's description (Cizre, Baţnāy, Fındık,
Çattepe alias Til, Gölbaşı alias Rahove, the Maçka or Değirmen Dere); or the author's
own figures. Four come from his figures along a river: Grote's Pylae (6.4 km down the
Euphrates stem of `data/geo.json` from GeoNames' Hit), his battlefield (5.6 km below
Falluja), his trench (32/50 of the straight line from his Pylae to Falluja, moved 1.1
km to the river the trench reached) and Layard's Zab ford (40.2 km up the Zab stem from
the confluence, which lands 7 km above the Khazir's junction and 11 km north-north-east
of Abū Shītah, as his two descriptions require). Two are an author's river taken where
the march along the Tigris' left bank met it, at its HydroRIVERS confluence: Grote's
Lesser Zab for the villages of Parysatis (35.244 N, 43.427 E) and Talbot's Adhaim for the
Physcus. Each says so in its `coord_method.detail`. Every new entry is marked `added`.

Traps met, for whoever looks names up next: Pleiades 857295 *Pyxites* is Barrington's
river near Prytanis east of Rize, not the Pyxitis of the nineteenth-century writers, which
is the Değirmendere at Trabzon (Lynch's estuary east of Boz Tepe, whose valley leads to
Baiburt). GeoNames has no "Rahwa" or "Kordereh"; Gölbaşı carries Rahove as an alternate
name. GeoNames' *Kaynarca*, alternate name *Baskan* (308486, Muş province), is very likely
Koch's warm spring "near the village of Bashkan in Wardo", but Koch is reported, not read.

## The counts

`data/reconstructions.json`, before and after (the build recomputes `meta.counts`):

| | before | after |
| --- | --- | --- |
| sources | 4 | 9 |
| waypoints | 128 | 155 (+27: Grote 12, Layard 9, Talbot 4, Lynch 1, Bird 1) |
| notes | 74 | 104 (+30: Grote 21, Layard 6, Lynch 1, Bird 1, Talbot 1) |
| stage waypoints / leg waypoints | 109 / 19 | 130 / 25 |
| by method: author / gazetteer | 20 / 108 | 26 / 129 |
| stages with a waypoint | 65 | 68 |
| `low` stages with a waypoint (of 40) | 27 | 30 |

Stages that gained their **first** waypoint: the King's Ditch (Grote), the River Physcus
(Talbot), the villages of Parysatis (Grote). Of the 40 `low` stages, 19 gained a
waypoint or a note.

Per stage or leg, the new entries (waypoints / notes) and the stage's confidence:

| stage or leg | conf. | added | from |
| --- | --- | --- | --- |
| Caystru Pedion | low | 0 / 1 | Grote |
| Thymbrium | low | 0 / 1 | Grote |
| Tyriaeum | medium | 0 / 1 | Grote |
| Iconium | high | 1 / 0 | Grote |
| Dana | medium | 1 / 0 | Grote |
| River Chalus | low | 0 / 1 | Grote |
| Thapsacus | low | 0 / 1 | Grote |
| Corsote → Pylae (Charmande) | leg | 0 / 1 | Grote |
| Pylae | low | 1 / 1 | Grote (the note Chesney's and Koch's) |
| The King's Ditch | low | 1 / 0 | Grote |
| Battlefield (Cunaxa) | low | 1 / 1 | Grote (the note Chesney's) |
| Wall of Media | low | 0 / 1 | Grote |
| River Physcus | low | 1 / 0 | Talbot |
| Opis | low | 0 / 1 | Grote |
| Villages of Parysatis | low | 1 / 0 | Grote |
| Caenae | low | 0 / 1 | Grote |
| River Zapatas | medium | 1 / 0 | Layard |
| Larisa | medium | 1 / 0 | Layard |
| Mespila | medium | 2 / 0 | Grote, Layard |
| Mespila → Centrites | leg | 5 / 0 | Grote (Cizre); Layard (Batnai, Zakho, Fynyk, Funduk) |
| River Centrites | medium | 1 / 4 | Layard; notes Grote, Grote for Koch, Lynch, Talbot for D'Anville |
| Centrites → Teleboas | leg | 1 / 1 | Bird; note Layard |
| River Teleboas | low | 2 / 1 | Grote, Layard; note Grote for Kinneir |
| Teleboas → Sources of the Euphrates | leg | 0 / 2 | Layard, Bird |
| Sources of the Euphrates | low | 0 / 1 | Grote (Koch's ford) |
| Sources → Snowy plain | leg | 0 / 2 | Grote, Layard |
| Snowy plain → Underground villages | leg | 0 / 1 | Grote for Koch (the warm spring) |
| River Phasis (Armenian) | low | 0 / 1 | Layard |
| River Harpasus | low | 0 / 2 | Grote, Layard |
| Gymnias | low | 1 / 0 | Grote |
| Mount Theches | low | 0 / 2 | Grote, Layard |
| Trapezus | high | 3 / 0 | Grote, Lynch (the camp), Talbot |
| Cerasus | medium | 1 / 1 | Talbot; note Grote for Kinneir and Hamilton |
| Chrysopolis | high | 2 / 0 | Grote, Talbot |
| The Delta of Thrace | low | 0 / 1 | Grote |

Nothing was found for the Pontic and Thracian `low` stages beyond the Delta's note, nor
for the Mysian ones of Book VII: none of the readable books discusses them.

## What the line did

`scripts/infer_route.py` was run once on the branch (1 min 53 s), in a virtual
environment with the package versions of the committed run (numpy 2.5.3, scipy 1.18.1,
tifffile 2026.9.20, shapely 2.1.2, Pillow 12.3.0; Python 3.13 where the last run had
3.12). To keep the environment's effect apart from the waypoints', master was first run
unchanged in a scratch worktree: it reproduced the committed `data/route.json` exactly,
every leg, branch and stage. So every difference below is the new waypoints'.

Three legs moved; nothing else did:

| leg | path km | largest shift | parasang diagnostic | confidence | moved by the reconstructions (run without them) |
| --- | --- | --- | --- | --- | --- |
| 27 Pylae → King's Ditch | 99.0 → 99.2 | 0.8 km | 6.68 (flagged) unchanged; 6.27 → 6.30 | uncertain, unchanged | yes, 3.14 → 3.73 km; share 0.06 → 0.11 |
| 39 Mespila → Centrites | 202.0 → 202.7 | 3.4 km | no parasang figure | attested, unchanged | **no → yes**, 0.46 → 3.07 km; share 0.03 → 0.06 |
| 40 Centrites → Teleboas | 115.6 → 115.5 | 0.4 km | 3.85 (flagged) unchanged | uncertain, unchanged | no, 0.73 → 0.46 km; share 0.04 → 0.05 |

Every other leg kept its path to the metre; on 16 legs and Menon's branch the count of
waypoints considered rose (193 in all, from 156). The reconstructions now move 13 land
legs, not 12. No confidence changed (13 attested, 13 inferred, 48 uncertain), and no
parasang flag (27 of 39 figures flagged, before and after). The cumulative distance of
the stages from leg 39 on grows by 0.8 km, which nudges a few span lengths by 0.1 km;
three region markers moved, Babylonia 0.13 km, Armenia 0.02, the Carduchi 0.01.

Most of the new waypoints that argue against the dataset lie outside their leg's window
and attract nothing (Grote's Pylae on leg 27, his trench on leg 28, his battlefield, his
villages of Parysatis, Layard's Teleboas at Bitlis, Grote's Gymnias on leg 47): they are
recorded, and their distances below are the diagnostics.

## Where the travellers disagree with the dataset's points

The build's `km_from_our_point`; nothing was moved.

| stage | author | his point | km from ours |
| --- | --- | --- | --- |
| Villages of Parysatis | Grote | on the Lesser Zab, its confluence | 127 |
| King's Ditch | Grote | 32 miles of march below Pylae | 89 |
| Gymnias | Grote | Gümüşhane | 66 |
| River Teleboas | Layard | the river of Bitlis, at the town | 66 |
| Pylae | Grote | four miles below Hit | 50 |
| Battlefield (Cunaxa) | Grote | a little below Falluja | 44 |
| River Zapatas | Layard | the ford 25 miles up the Zab | 33 |
| River Physcus | Talbot | the Adhaim's mouth | 22 |

## Proposals

Each coordinate proposal was tried on a scratch worktree of master with the current
`data/reconstructions.json` (the moves applied together, since they touch separate
legs); that run is not committed.

**P1. The villages of Parysatis on the Lesser Zab, with Caenae at Senn** (b1′ of
`docs/CORRECTIONS.md`). *Now*: the villages at 34.2 N, 44.0 E and Caenae at 34.5 N, 43.9
E, both `low`; Opis to the villages (30 parasangs) runs at 2.79 km a parasang and the
villages to the Zapatas (20) at 10.52, both flagged. *Proposed*: the villages at the
Lesser Zab's confluence, 35.244 N, 43.427 E (Grote, pp. 68–69: "probably these villages
... were situated on the Lesser Zab"), and Caenae across the Tigris at Senn, Pleiades
894088, 35.2252 N, 43.4194 E (Rennell pp. 129–131 and Ainsworth p. 118, already
waypoints). Grote himself rejects Senn by its name (p. 66), but his villages put Caenae,
seen on the first of the next five marches, beside it; the pairing is this task's, not
his. *Effect*: leg 34 83.8 → 206.9 km, 2.79 → 6.90 km a parasang (still flagged, just
above 6.5); leg 35 35.1 → 2.2 km; leg 36 175.1 → 86.6 km, 10.52 → 4.45 (still flagged,
just below 4.5); Opis to the Zapatas 294.0 → 295.7 km over the same 50 parasangs;
confidence uncertain throughout. The two worst figures of Book II come within 0.4 of
the band. *Confidence*: low to medium, one author's "probably" for the villages and two
for Caenae. **For the owner: approve, the two together; task F's Tel Kunus, if it finds
the spot, would refine the villages' point.**

**P2. Grote's Babylonian points** (Pylae, the King's Ditch, the battlefield). *Now*:
Pylae 33.5 N, 43.4 E; the Ditch 33.0 N, 44.25 E; the battlefield 33.15 N, 44.2 E, all
`low`; Pylae to Babylonia (12 parasangs) at 6.68, flagged. *Proposed*: Grote's three
points (pp. 36, 40, 42). *Effect*: leg 26 Corsote → Pylae 275.8 → 237.9 km, 3.06 → 2.64
(flagged); leg 27 **becomes unroutable** (the chord is drawn): the Babylonia extent of
`seed_legs.py` `REGIONS` does not reach Grote's ditch, so 12 parasangs fall at 4.67 and
the last 3 at 0.0; leg 28 17.6 → 35.7 km; leg 29 29.6 → 51.5 km. The four authors
disagree among themselves (Ainsworth's Pylae fourteen miles above Falluja against
Rennell's, Paradeisopoulos' and Grote's below Hit), and the move would need the region's
extent re-argued. **For the owner: decline.**

**P3. Layard's Teleboas, the river of Bitlis.** *Now*: the Karasu near Muş (38.73 N,
41.5 E, `low`), as Ainsworth, Grote and (for the place) Paradeisopoulos read it.
*Proposed*: Bitlis (Layard p. 59). *Effect*: leg 40 115.5 → 81.7 km, 3.85 → 2.72 km a
parasang (worse); leg 41 59.1 → 119.0 km, 1.97 → 3.97 (better); both still flagged. One
author against three. **For the owner: decline the move; approve it as an
`alternatives` entry for `teleboas_river` (P5).**

**P4. Grote's Gymnias at Gümüşhane.** *Now*: 40.26 N, 40.22 E near Bayburt, `low`.
*Proposed*: Gümüşhane (Grote p. 118). *Effect*: leg 46 77.1 → 144.7 km, the two figures
3.15 and 0.70 → 3.71 and 3.52 (both still flagged); leg 47 40.1 → 63.6 km, with Mount
Theches, which stays where it is, 55 km back east of Gymnias, and Grote does not identify
Theches. **For the owner: decline the move; approve it as an alternative (P5).**

**P5. Four sourced alternatives** for the places' `alternatives` (lit on hover, no effect
on the line): `teleboas_river` at Bitlis (Layard, p. 59), `gymnias` at Gümüşhane (Grote,
p. 118), `pylae` four miles below Hit (Grote, pp. 36, 42), `cunaxa` a little below
Falluja (Grote, p. 42, with Rennell's waypoint near Anbar). Each has its coordinate and
method in its waypoint. **For the owner: approve** (a local edit, since this task may not
touch `data/places.json`).

**P6. Read the five unreachable books locally.** Koch first: Grote reports a dozen of his
views with pages, among them the warm spring at Bashkan, which GeoNames' Kaynarca
(alternate name Baskan, 308486) would coordinate at once; then Chesney (Pylae 25 miles
below Hit, the Mounds of Mohammed, his map of Book I), Kinneir (the Teleboas as the
Ak-Su, p. 484), Hamilton (Kerasus by the Kerasoun Dere Su; Gymnias' silver mines) and
Tozer. Ramsay's *Historical Geography of Asia Minor* (1890), which Garstang reports for
Tyriaeum, belongs with them. **For the owner: approve, as a local task (archive.org).**

## For task H

None of the Gutenberg files carries the books' maps (Lynch's and Layard's plates and
plans, Chesney's and Kiepert's maps that Grote measures on). The maps H would
georeference must come from archive.org scans, so H too needs the local session or a
wider network allowance. Lynch's bibliography adds three items to look for: M. P. Rorit,
"Identification of the Mount Thêchês of Xenophon", *JRGS* 40 (1870) 463–473; W. Strecker
in *ZGE* 4 (1869) 512 and 549; H. Kiepert, "Nachträgliches über Hocharmenien und den
Rückzug der Griechen unter Xenophon (nach W. Strecker)", *ZGE* 18 (1883) 388–392.
