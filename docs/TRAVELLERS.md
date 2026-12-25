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
**the owner's local copy can fetch them from archive.org** (all read since: the last
three sections).

## The sources

| source | read from | verdict | waypoints | notes |
| --- | --- | --- | --- | --- |
| Kinneir, *Journey through Asia Minor, Armenia, and Koordistan* (1818) | not reachable | dead end from the cloud; two views via Grote; **chosen** once read (below) | 0 (19 locally) | (2, under Grote; 9 locally) |
| Chesney, *Expedition for the Survey of the Rivers Euphrates and Tigris* (1850) | not reachable | dead end from the cloud; four views via Grote; **chosen** once read (below) | 0 (40 locally) | (2, under Grote; 11 locally) |
| Hamilton, *Researches in Asia Minor, Pontus, and Armenia* (1842) | not reachable | dead end from the cloud; two views via Grote; **chosen** once read (below) | 0 (11 locally) | (2, under Grote; 3 locally) |
| Tozer, *Turkish Armenia and Eastern Asia Minor* (1881) | not reachable | dead end from the cloud; **chosen** once read (below) | 0 (4 locally) | 0 (5 locally) |
| Lynch, *Armenia: Travels and Studies* (1901) | Gutenberg #51492, #53568 | chosen, little in it | 1 | 1 |
| Koch, *Der Zug der Zehntausend* (1850) | not reachable; read locally on 2026-11-06 (below) | dead end from the cloud; a dozen views via Grote, the most valuable book left unread; **chosen** once read | 0 (53 locally) | (4, under Grote; 30 locally) |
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
(Read locally on 2026-11-06, it is: Koch's waypoint for the spring is Kaynarca, below.)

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
Approved; Koch done locally on 2026-11-06, the other five on 2026-12-25 (both below).

## For task H

None of the Gutenberg files carries the books' maps (Lynch's and Layard's plates and
plans, Chesney's and Kiepert's maps that Grote measures on). The maps H would
georeference must come from archive.org scans, so H too needs the local session or a
wider network allowance. Lynch's bibliography adds three items to look for (all read on 2026-12-25, the last
section below): M. P. Briot, whom the journal and Lynch print as Rorit,
"Identification of the Mount Thêchês of Xenophon", *JRGS* 40 (1870) 463–473; W. Strecker
in *ZGE* 4 (1869) 512 and 549; H. Kiepert, "Nachträgliches über Hocharmenien und den
Rückzug der Griechen unter Xenophon (nach W. Strecker)", *ZGE* 18 (1883) 388–392.

## Koch, read locally (2026-11-06)

The first book of P6, read in the owner's local session. archive.org's OCR text of the
Google Books scan (`bub_gb_ewZYAAAAcAAJ_2`) is committed unedited as
`data/raw/koch_1850_zug_der_zehntausend_ocr.txt.gz`. Pages are cited as printed, from the
running heads; in the main text the printed page is the scan's leaf less 13. Three
figures the OCR loses (pp. 63, 78, 91) were read off the page images.

Karl Koch was a botanist who crossed Armenia and Pontus in 1843–44, and he is the one
commentator of his time who knew the country of Books III–V on the ground. He found the
warm spring at Baskan himself, slept in the earth houses of Gümgüm and saw the Kaçkar
from its foot. For Books I, II and VII he works from Ainsworth, Hamilton, Layard, Lynch
and the maps. He warns (p. VI) that the names of the first two sheets, pp. 1–32, were
printed without his proofs.

**What he gave.** 53 waypoints (38 stages, 15 legs) and 30 notes.

- 51 waypoints are gazetteer points by the file's rules: GeoNames by geonameid with the
  province checked against his description, Pleiades, and HydroRIVERS confluences.
- Two are from his own figures:
  - Thapsacus opposite Raqqa (p. 37), on the right bank;
  - the Centrites crossing two and a half hours below Siirt (p. 78). His hour is
    five-sixths of a parasang (5 parasangs = 6 Wegstunden, p. 85), so 4.69 km.
- Where his point is a name no gazetteer has (Ssifeira, the Massat's sources, the pass
  of Ulu-Bunar), the entry is a note, or the nearest named place with the gap stated.
- Tarsus and the Harpasus gained their first waypoint, and 29 of the 40 `low` stages
  have a Koch entry.
- `data/reconstructions.json` now holds 10 sources, 211 waypoints and 132 notes (from
  9, 158 and 102).

**Grote checked against Koch.** Grote's footnotes were the only record of Koch so far,
and three of them do not match his pages:

- **Thymbrium and Tyriaeum.** Grote (p. 18) has Koch finding no site for either. Koch
  gives both: Thymbrium near Ulu-Bunar-Derbend, the pass of the great spring (p. 22), and
  Tyriaeum near Ilgın, with Hamilton.
- **The Euphrates ford.** Koch's pp. 90–91 give the place, above the mouth of the
  Tscharbahur. The latitude 39° 3′ and the road by Koili that Grote reports with it are
  not there; they may come from Koch's other writings, which were not read.
- **Theches.** The Tekieh-Dagh that Grote weighs is d'Anville's. Koch rejects it,
  putting the Tekieh above Bayburt (pp. 106–107), and his own Theches is the Kaçkar.

Grote's reports of Pylae, the Centrites and the warm spring are as Koch has them. The
four Grote notes that stood for Koch now point to his entries.

**Two findings for the open questions.**

- **Caenae (b1′).** Koch puts Caenae at Kala Scherkat (Assur) and the villages of
  Parysatis about at the Lesser Zab's mouth (pp. 58–59), as Grote does. His case against
  Ainsworth's Senn rests on a slip: he puts Senn opposite the Great Zab, three days short
  of where the Greeks reached it. Senn in fact stands at the Lesser Zab's mouth, where
  Koch himself puts the villages. So his scheme is the villages there and Caenae a day on
  at Assur, on the right bank as the text has it. It disagrees with the dataset's pair,
  the villages at Ainsworth's distances below Caenae at Senn.
- **The Chalybes (b2c).** Koch places the Chalybes on the route (pp. 102–103, 197),
  south and south-west of the Taochi: the plain of Erzurum and the massif of the
  Trebisond–Erzurum caravan road. The army went north-west to the first pass at the
  sources of the Massat, then north-east to near İspir. This is the first source in the
  dataset that puts them on the line. It is recorded as a note: the passage describes a
  country, and "the sources of the Massat" fits more than one Masat stream in GeoNames.
  The label stands where it stood.

**Where he disagrees with the dataset's points.** These are the build's
`km_from_our_point`, 25 km or more. Nothing was moved.

| stage | Koch's point | km from ours |
| --- | --- | --- |
| Gymnias | perhaps Artanudsh (Ardanuç), less probably Artahan | 183 |
| Mount Theches | the Kaçkar, the Greeks on its west side | 93 |
| Underground villages | the basin of Gümgüm (Varto) | 82 |
| River Phasis (Armenian) | the Araxes in the lower Passin plain near Mandshigerd (Aşağı Mecingert) | 71 |
| Taochi | the people of Daikh (Tao), their fort perhaps Olti | 50 |
| River Teleboas | the Karasu, in the district of Tschukur (Norşin, Güroymak) | 48 |
| Thapsacus | opposite Raqqa | 42 |
| Thynians | the plain of Çorlu | 38 |
| Villages of Parysatis | about at the Lesser Zab's mouth (Grote's point) | 32 |
| Caenae | Kala Scherkat (Assur) | 29 |
| Sources of the Euphrates | the Murat above the Tscharbahur's mouth | 25 |

**What the line did.** `scripts/infer_route.py` was run once (46 s) with the committed
run's packages. Nine legs moved and nothing else did:

- the legs were 7, 12, 13, 19, 38, 39, 50, 61 and 63;
- none moved by more than 0.8 km (leg 39 the most, then leg 38 at 0.6 km), and no path
  changed by more than 0.2 km in length;
- three region markers moved by a few hundred metres: Cilicia, the Carduchi and the
  Tibareni (0.3 km).

No confidence changed (13 attested, 13 inferred, 48 uncertain), and neither did any
parasang flag (26 of 40). The reconstructions still move 14 land legs by more than a
kilometre, now of 57 with a waypoint in reach.

His far points lie outside their legs' windows and attract nothing: Thapsacus, the
Teleboas, the warm spring, the villages, the Phasis, Gymnias and Theches. The
`docs/DECISIONS.md` per-leg table is updated.

**Proposals for the owner.**

- **K1. Sourced alternatives** (lit on hover, no effect on the line), for the sites where
  Koch's point is 15 km or more from the map's and no existing alternative has it:
  - `caenae` at Assur (pp. 58–59);
  - `thapsacus` opposite Raqqa (p. 37);
  - `gymnias` at Ardanuç (pp. 105–106, 200);
  - `theches` at the Kaçkar (pp. 106–107, 201);
  - `armenian_villages` at Varto (pp. 93–94);
  - `phasis_river_armenia` at Aşağı Mecingert (pp. 98–99);
  - `euphrates_sources` above the Tscharbahur's mouth (pp. 90–91).

  For `villages_of_parysatis`, Koch's point is Grote's alternative already: add him to
  its note. The Teleboas is a weaker case, the same river as the dataset's, with a
  district placed rather than a crossing. The Centrites crossing (14 km) is under the
  15 km rule. Peoples' labels (the Taochi, the Thynians) are left out, because Koch
  places countries, not positions for a name. **For the owner: approve or trim.**
- **K2. The Chalybes' sentence.** `CLAUDE.md` and b2c said no source places them on the
  route. Both now cite Koch, as a note; the label is not moved. **For the owner: whether
  Koch's country is reason to revisit the Chalybes' label (the "Chalybes split" left
  open).**

## The Theches papers, read locally (2026-12-25)

The items under "For task H", and the study of 2023 that reviews them all. The files are
in `data/raw/` (its README has the links); pages are cited as printed.

**The name.** The French engineer who found the mound is Briot. The *JRGS* prints Rorit
throughout, Kiepert's report of 1870 Borit; Kiepert gives the right name in 1883
(*ZGE* 18, p. 388 n.), and Brennan and Tuplin confirm it.

**What they gave.** 18 waypoints and 9 notes: 229 waypoints and 141 notes in all, from 14
sources.

| who | Theches | km from ours | Gymnias |
| --- | --- | ---: | --- |
| Strecker 1870 | the Kolat range (pp. 13–14) | 42 | near Sünür, west of Bayburt (p. 13) |
| Kiepert 1870 | nearer the coast than the main ridge, towards Sürmene (pp. 19–21), a note | – | the same edge of the plain (p. 21) |
| Briot 1870 | a summit about 6 km south of the Vavuk pass (pp. 465–468) | 39 | near İspir (pp. 463, 472) |
| Brennan and Tuplin 2023 | viable: the Madur ridge (p. 138) | 8 | in the Gümüşhane–Bayburt region, as usually held (p. 131) |
| | viable: the north-west spur of Polut (p. 139) | 14 | |
| | viable: İskobel (pp. 134–135) | 36 | |
| Mitford 2000, in Brennan and Tuplin | on the Roman road over the Kolat range (pp. 133–134), a note | – | |

- Briot's point is not his own coordinate. It is the highest summit of the relief grid
  that fits his figures: 2,409 m, 5.7 km from the pass, 3.4 km from the village of
  Tarhanas (now Kocayokuş).
- The Vavuk summit is where Briot stood, not the pass GeoNames gives; the alternative on
  the map stands at the summit.
- Strecker takes the army west of the Bingöl, against every other commentator read here.
  His Phasis is the Peri-Su and his Harpasus the western Euphrates. Kiepert answers him
  point by point (pp. 17–25) and keeps the line by Hınıs and the Araxes.
- Brennan and Tuplin conclude that Theches cannot be demonstrated: each site is right
  only if the army came by a certain road, and nothing we have says which (p. 142).

**What the line did.** Nothing. `infer_route.py` was run again with the new waypoints:
every leg's path, every marker, every confidence and every parasang figure is as it was.
Of the 18 waypoints, those within a leg's window rose from 1 to 8 for Gymnias to Theches
and from 12 to 21 for Theches to Trapezus. But a waypoint
pulls only within 3 km (`RECON_KM`), and the nearest of them to its own leg, the Madur
peak, is 3.5 km from the path.

**What was changed, by the owner's answer of 2026-12-25.** Theches gains five
alternatives (Madur, Polut, İskobel, Kolat, Briot's summit) and Gymnias one (Sünür), in
`scripts/seed_alternatives.py`; Madur and Polut are under the table's 15 km and are given
all the same. The open question on the two places cites the papers. The points of
Theches and Gymnias are not moved.

## The remaining travellers, read locally (2026-12-25)

The rest of P6: Chesney, Kinneir, Hamilton, Tozer and Ramsay's *Historical Geography*.
80 waypoints and 28 notes: 309 waypoints and 169 notes in all, from 19 sources. Pages
are cited as printed; Chesney's and Hamilton's with the volume.

**What each is good for.**

- **Chesney** measured the Euphrates, and his river stages can be checked against each
  other. Pylae, 27 geographical miles below Hit, falls 23.7 from Falluja on our map, where
  he has about 24 to the wall's end near there. The mounds of Muhammed, 37 miles down the
  river from Falluja, fall 64 km from Babylon, where he has about 36 miles (67 km). For
  Phrygia he follows Hamilton, for the Carduchian mountains Ainsworth, so his agreement
  there is not a second witness.
- **Kinneir** wrote before Rich, Ainsworth and Layard. His Larissa is Nineveh and his
  Mespila Tel Skuf, one stage too far north, and he takes the army by Amadia, as no one
  else does. His Euphrates ford near Malazgirt is Ainsworth's, a generation earlier.
- **Hamilton** and **Ramsay** are the sources Phrygia lacked. They agree on Tyriaeum at
  Ilgın, and on the plain of Caystrus by Çay and Bolvadin. They differ on the Ceramon
  Agora (Uşak or İslamköy) and on Thymbrium (by Akşehir or near Doğanhisar).
- **Tozer** confirms the usual rivers and says which of his identifications are guesses.

**Grote's reports checked.** Chesney has Pylae about 27 miles below Hit, not the 25 Grote
gives (p. 36). Kinneir calls the Teleboas the river that flows through Mush and names no
Ak-Su. The other reports (Thapsacus, the mounds, Cerasus) match. Grote's notes now point
to the books.

**Where they disagreed with the dataset's points** (15 km or more, before the two moves of
T1 below):

| stage | author | his point | km from ours |
| --- | --- | --- | ---: |
| Euphrates sources | Kinneir | about the meridian of Malazgirt | 107 |
| Cerasus | Chesney, Hamilton | the Kerasun Dere, 34 km west of Trebizond | 79 |
| Caenae | Kinneir | Tikrit, a question | 72 |
| Caenae | Chesney | below Assur | 25 |
| River Dardas | Chesney | the Nahr el-Dhahab at El Bab | 63 |
| River Chalus | Chesney | the upper Quwayq (Balık Suyu) | 54 |
| Ceramon Agora | Chesney | Uşak | 52 |
| Ceramon Agora | Hamilton | north-east of Uşak | 49 |
| Ceramon Agora | Ramsay | İslamköy (Banaz) | 22 |
| Plain of the Cayster | Ramsay | between Çay, İshaklı and Bolvadin | 44 |
| Plain of the Cayster | Chesney, Hamilton | Çay | 37 |
| Sittace | Chesney | 10 miles north-west of Baghdad | 43 |
| Villages of Parysatis | Chesney | 3 miles above the Lesser Zab | 36 |
| Larissa, Mespila | Kinneir | Nineveh, Tel Skuf | 34, 27 |
| Drilae | Kinneir | Akçaabat | 34 |
| Thymbrium | Ramsay | near Doğanhisar | 32 |
| River Phasis | Chesney | Köprüköy | 23 |
| River Centrites | Kinneir | the Botan by Siirt | 22 |
| Phasiani | Tozer | the plain of Pasin | 20 |
| Thapsacus | Chesney | the ford of Al Hammam | 18 |

**What the line did.** Three legs moved by more than a kilometre and a half. Mespila to the
Centrites now goes by Fındık, Chesney's road through the mountains (15 km at most, 203 →
207 km), and with it the Carduchi marker moves 11 km. Celaenae to Peltae goes by Işıklı,
where Hamilton and Chesney look for Peltae (12 km, 48 → 51 km). Peltae to the Ceramon
Agora moved 1.6 km. Eight more legs moved by 0.3 to 1.2 km. No confidence changed, and
26 of 40 parasang figures are flagged as before. Total path 5,252 → 5,260 km.

**The owner's answers (2026-12-25): both yes.** T1 is done: the two points are moved, their
old positions in `data/provenance.json`; the line re-run gives the figures of the trial, 25 of
40 flagged, and changes no leg but the three. T2 is done, in `scripts/seed_alternatives.py`.

- **T1. Move the Ceramon Agora and the plain of Caystrus.** *Before*, both were "uncertain" in
  the dataset and stood 53 km apart, for thirty parasangs in the text; the next leg had 86 km for
  ten. *Proposed*: the Ceramon Agora at İslamköy (Ramsay pp. 41–42, 138; GeoNames 322051,
  38.7371 N, 29.7519 E) and the plain of Caystrus at Çay (Hamilton II 202–203, Chesney II
  206, Ramsay pp. 140 and 435 for the plain; GeoNames 319104, 38.5917 N, 31.0286 E).
  *Tried on a scratch copy*: the thirty parasangs go from 1.83 to 4.12 km each, the ten
  to Thymbrium from 8.61 to 4.53, and the twelve from Peltae from 4.38 to 4.20. The band
  begins at 4.5, so one of the three comes inside it and the flagged figures go from 26 to
  25; the two worst of Phrygia are cured or nearly so. **Recommended.** The alternative is
  to give the points as alternatives and move nothing.
- **T2. Alternatives**, sourced and 15 km or more from our points: Uşak for the Ceramon
  Agora (Hamilton), Doğanhisar for Thymbrium (Ramsay), El Bab for the Dardas (Chesney),
  north-west of Baghdad for Sittace (Chesney), the Kerasun Dere for Cerasus (Hamilton,
  Ainsworth, Chesney). **Recommended.** Koch's list (K1) is still open and overlaps this
  one in places.
