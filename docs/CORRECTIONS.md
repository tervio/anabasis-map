# Corrections proposed for Phase 8

Wave 10, side task B (`docs/ROADMAP.md`, "Side tasks in the cloud"): the research for
both parts of Phase 8, written up as proposals for the owner's checkpoint. **Nothing in
`data/`, `scripts/` or `dist/` is changed by this document.** Every coordinate below comes
from `data/raw/`, the text, or the two allowed gazetteers through their GitHub mirrors
(Natural Earth 10m populated places v5.1.2, `nvkelso/natural-earth-vector`; Pleiades
`places.csv` and `names.csv`, `isawnyu/pleiades-datasets`, read 2026-10-16), under the
rule of `data/reconstructions.json`. Each proposal says what stands now, what is
proposed, the sources with page or passage, the confidence and what the change would do.
Each ends with one line for the owner.

Compiled 2026-10-16 in a cloud session; prepared for Phase 8 of Wave 10, run locally.

**The owner's answer (2026-10-21): every recommendation taken**, all of it revisable once
the first version is published. Made in Phase 8 and recorded in `docs/DECISIONS.md` ("The
disputed points and the flagged corrections: the owner's answers"): a1, a2, a5 as
alternatives (a `HAND` table in `seed_alternatives.py`); a3 superseded by b3; b1, b2a,
b2b, b3, b5b, b5c, b5d as sourced moves, each old position kept in its provenance
`reasoning`; b4 option A only; b6. Left open, each needing a source: b1′, b2c, b5a.
Declined: a4, a6, b5e. The leg and stage numbers below are those of 2026-10-16; since
Ophrynium became a stage, every leg after Lampsacus is one higher.

**Wave 12 (2026-11-05): b4 settled without option B.** Dakyns' printed edition (*The Works
of Xenophon*, vol. I, Macmillan 1890, p. 91; `data/raw/dakyns_1890_vol1_ocr.txt.gz`) has the
Pyramus clause: "to the river Pyramus, which is about two hundred yards broad, and from the
Pyramus two stages--fifteen parasangs--to Issi". The Gutenberg file had dropped it, an
eye-skip, so the two stages and fifteen parasangs are Dakyns' own words and need no rule
exception. The clause is restored by the `ERRATA` of `scripts/fetch_text.py`, the owner's
rule that Gutenberg quirks do not show, and the figure is leg 15's: 15 parasangs over
55.5 km, 3.71 km a parasang, flagged but inside the agreeing range, the leg still
`inferred`; 28 of 40 parasang figures flagged.

**Wave 12 (2026-11-05): b1′ and b5a answered.** b1′: Caenae moved to Senn (Pleiades
894088) and the villages of Parysatis to Ainsworth's eighteen to twenty miles below it
(pp. 118–119), after a trial of both readings against Grote's Lesser Zab; Ainsworth's
own names for the spot (Tel Kunus, Tel Geloos) do not hold, Rich's narrative putting Tel
Geloos above Senn. Both of Book II's figures for the stretch are now in the band (5.8 and
6.5 km a parasang); 26 of 40 flagged. b5a: GSHHG's full shoreline was found (task F) and
declined for the mask while the drawn coast is Natural Earth. b2c still needs a source.
`docs/DECISIONS.md` has the record.

## Summary

| # | item | proposal | effect on the line | recommendation |
| --- | --- | --- | --- | --- |
| a1 | Theches | alternative: Paradeisopoulos' 8 km north of Hart (Pleiades Charton), 16 km from ours | none (alternatives are not read by the inference) | approve |
| a2 | Certonus | alternative: Ainsworth's Karene (Pleiades 550621), 36 km from ours | none | approve |
| a3 | Centrites | alternative: Paradeisopoulos' crossing at the Botan mouth, 45 km from ours (unless b3 moves the point there) | none | approve (or let b3 supersede it) |
| a4 | Teleboas | no alternative: every source with a coordinate lies within 12 km | none | decline |
| a5 | Armenian Phasis | alternative: Rennell's crossing at the bridge of Koban-kupri, 31 km from ours | none | approve |
| a6 | Colchian Phasis | nothing to add: secure, not a stage | none | decline |
| b1 | Zapatas on the Lesser Zab | move the point to the Great Zab's mouth; re-anchor its drawn stem | legs 36–37; the Caenae leg's parasangs go from 6.2 to 10.5 km and disagree with the text | approve, knowing the knock-on |
| b1′ | Caenae and the villages of Parysatis (outside the list) | Caenae at Senn would not repair the knock-on; the villages have no coordinate | legs 35–37 | needs a source |
| b2a | Mossynoeci label | move to Pleiades 857239, between Cerasus and Cotyora | none | approve |
| b2b | Tibareni label | move to Pleiades 857356, 28 km west of Cotyora instead of 57 | none | approve |
| b2c | Chalybes label | no source on the dataset's route until Koch 1850 (read 2026-11-06), whose line passes 12 km from the label; the extent change tested makes things worse | leg 45 (tested) | needs a source; Koch's is a note |
| b3 | Centrites 40 km off the Botan | move the point to Paradeisopoulos' crossing | legs 39–40: Carduchian days 30 → 70 km; Armenian leg 5.3 → 3.9 km/p | approve |
| b4 | Pyramus stage | (A) put Dakyns' "single stage, five parasangs" on Psarus → Pyramus; (B) also add the Greek's two stages, fifteen parasangs | leg 15 uncertain → inferred; flagged figures 26 → 25 (A) | approve A; B needs the owner's ruling |
| b5a | Perinthus, Selymbria | a finer coast needs a new source; none reachable from the cloud | — | needs a source |
| b5b | Antandrus | move to Pleiades Antandros, on land | legs 64–65, no snap | approve |
| b5c | Carsus | move to the Gates' own point (the river runs between the walls) | legs 17–18, no snap | approve |
| b5d | Phoenicia's label | move to Pleiades Phoenice (region), on land | none (not a stage) | approve |
| b5e | Delta of Thrace | no source for a position | none | decline |
| b6 | corridor-extent markers | the midpoint of the run instead of the leg's start | 5 region markers move; no figure changes | approve |

## How the runs were made

`scripts/infer_route.py` was run on a scratch copy of the repository (outside it, never
committed), in a fresh virtual environment with the packages of `requirements.txt` as
pip resolved them on 2026-10-16: Python 3.13.16, numpy 2.5.4, scipy 1.18.1, tifffile
2026.10.15, shapely 2.2.0, Pillow 12.3.0. The committed `route.json` was made with
Python 3.11.15, numpy 2.4.6, scipy 1.17.1, tifffile 2026.3.3, shapely 2.1.2, Pillow
12.3.0.

**Baseline.** An unchanged run reproduced the committed `data/route.json` exactly,
apart from `meta.run`, `meta.seconds`, `meta.versions` and the per-leg `seconds`. So the
inference survives this package drift, a finding Phase 0 can reuse. Every figure
"before" below is the committed file.

**Scenarios.** Each proposal that could move the line was applied to its own scratch
copy and run in full: the parasang diagnostic is measured between markers along the
whole line, so a partial `--legs` run cannot give it. Eleven scenarios, about two
minutes each. The tables below list only legs whose path, confidence, flags or figures
changed beyond the 0.1 km rounding of `km_along`. No scenario made a march path touch
water, and none left a leg unroutable.

**The alternatives** (part a) were added to a scratch `places.json` and the build run
with `--check`: all four entries validate, and the counts are otherwise unchanged.

## Part (a): alternatives beyond Pleiades

What stands: `scripts/seed_alternatives.py` seeds only Pleiades points 15 km or more
from ours on settlement-like places. Hand-added entries survive a re-seed, but the
script has no table for them. The roadmap asks for the additions to go "through
`seed_alternatives.py`'s table". Conservative reading: this session adds no table and
edits no script. The entries are given below in the file's shape
(`{lat, lon, source, uri, note}`), ready for a `HAND` table keyed by place id, merged
before the Pleiades ones. Alternatives are not read by `infer_route.py`, so none of
them moves the line; each lights up on hover on both maps. The 15 km threshold the
seeder uses for a rival is kept as the test of what counts as an alternative.

### a1. Mount Theches

- **Stands:** 40.6 N, 40.1 E, `low`, "placed from the text and the line of march"
  (provenance). One alternative, Pleiades 857349 (rough, 52 km). Legs 47–48 are
  uncertain on its account.
- **Sources:**
  - Paradeisopoulos 2013 (*GRBS* 53), p. 667: the sea was seen "from the heights of Mt.
    Theches, approximately 8 km north of present-day Hart (Aydintepe)". His n. 90 gives
    the itinerary Gyumri – Göle – Yusufeli – Ispir – Hart – Theches, the last step 8 km.
  - Hart is in Pleiades: 857085 *Charton*, 40.39453 N, 40.16159 E, precise, whose
    Barrington Directory note is "Hart" (`places.csv` `details`).
  - Not usable under the rule: Ainsworth p. 188 (Kop Dağı) and Rennell pp. 238–239
    (the ridge of Teke in Tekman, "not less than 45 geographical miles from the
    shore"), both in no gazetteer and without figures; Dakyns' own note at 4.7.21
    (Grote's "Tekieh-Dagh to the east of Gumisch-Kana"), also in no gazetteer.
- **Proposed:** an alternative at **40.4664 N, 40.1616 E**: 8 km due north of Charton,
  the author's figure. That is 15.7 km from our point, so a rival by the seeder's
  test. Entry: `source` "Paradeisopoulos 2013, GRBS 53, p. 667"; `uri`
  https://grbs.library.duke.edu/; `note` "Paradeisopoulos puts Theches about 8 km
  north of Hart (Aydintepe), at the end of a fifteen-day march from Gyumri by Ispir
  (p. 667 and n. 90). Hart is Pleiades 857085 Charton (Barrington Directory: Hart); the
  point is 8 km due north of it, 16 km from the map's point. Which is right is not
  settled."
- **Confidence:** the coordinate is as good as the rule allows (a gazetteer town and
  the author's distance); the identification is one author's, argued from Diodorus'
  fifteen days, and he promises the details for a later article.
- **Effect:** none on the line.
- **Owner:** approve.

### a2. Certonus

- **Stands:** 39.35 N, 27.2 E, `low`. Pleiades 550675 *Kytonion?/Kertonos?* lies 11.3 km
  away, under the seeder's threshold, so no alternative is shown. Dakyns' note at 7.8.8
  says the site "is not ascertained" and reports the conjecture Cytonium, which is what
  that Pleiades record stands for.
- **Sources:** Ainsworth 1844, p. 230: Certonus (Kertonium) is the Karene of Herodotus
  and Pliny, "represented by the ruins in Kelles liman". Pleiades 550621 *Karene?*,
  39.17898 N, 26.84228 E, precise (Barrington Directory: Assar Kaya/Taşağıl). Already a
  waypoint of `reconstructions.json`.
- **Proposed:** an alternative at **39.1790 N, 26.8423 E**, 36.2 km from ours. Entry:
  `source` "Ainsworth 1844, p. 230"; `uri` https://pleiades.stoa.org/places/550621;
  `note` "Ainsworth reads Certonus as Karene of Herodotus and Pliny, the ruins in
  Kelles liman (p. 230); the point is Pleiades 550621 Karene? (Barrington Directory:
  Assar Kaya/Tasagil), 36 km from the map's point. Which is right is not settled."
- **Confidence:** a 19th-century identification on a coastal site; the Pleiades record
  carries its own question mark.
- **Effect:** none on the line (legs 67–68 stay uncertain on the point's `low`).
- **Owner:** approve.

### a3. River Centrites

- **Stands:** 37.55 N, 42.22 E, `medium`, 40 km south of the Botan in the Carduchian
  mountains (see b3). Pleiades 874545 is the river's representative point, 42 km away;
  river places get no seeded alternative.
- **Sources:**
  - Paradeisopoulos 2013, p. 655, after Schachner and Sağlamtimur, *IstMitt* 58 (2008):
    the crossing "2 km north of Çattepe", at the Botan's mouth, 31 km from Siirt. Already
    a waypoint at 37.745 N, 41.777 E, read off HydroRIVERS. It lies 1.5 km from the
    drawn Botan.
  - Not usable under the rule: Ainsworth p. 169 (the ford at Janiminiyah, east of
    Se'rt) and Rennell p. 201 (by Kala Zerke, one caravan stage east of Seert), both in
    no gazetteer.
- **Proposed:** an alternative at **37.745 N, 41.777 E**, 44.6 km from ours. Entry:
  `source` "Paradeisopoulos 2013, GRBS 53, p. 655"; `uri`
  https://grbs.library.duke.edu/; `note` "Paradeisopoulos, after Schachner and
  Saglamtimur 2008, puts the crossing 2 km north of Cattepe at the Botan's mouth, 31 km
  from Siirt (p. 655); the point is read off HydroRIVERS at the confluence, 45 km from
  the map's point, which stands in the mountains south of the river."
- **Effect:** none on the line.
- **Owner:** approve. If b3 is approved, this point becomes the place's own
  coordinate and a3 is moot: decline it then.

### a4. River Teleboas

- **Stands:** 38.73 N, 41.5 E, `low`, 5 km from the drawn Karasu of Muş.
- **Sources:**
  - Ainsworth p. 172 and Paradeisopoulos 2013 p. 655: at Muş, 2.1 km from ours (both
    already waypoints).
  - Paradeisopoulos 2014 (*GRBS* 54), p. 228: the Murat itself, forded west of (below)
    its confluence with the small Karasu of Muş. That confluence is at 38.827 N,
    41.435 E in HydroRIVERS (the downstream end of the drawn Teleboas stem), 12.2 km
    from ours.
  - Rennell p. 207 (the Aksou of Delisle's map): no coordinate.
- **Proposed:** no alternative. The only point with a coordinate that differs is under
  the 15 km threshold, and it stands in the same plain. The different river reading
  (Murat, not Karasu) belongs in the provenance `reasoning` and the `NAMED_RIVERS` note,
  which already say "other editors read the Murat itself".
- **Owner:** decline.

### a5. River Phasis (Armenian)

- **Stands:** 39.95 N, 41.6 E, `low`, 19 km from the drawn Aras. Pleiades 874645 is the
  river's rough point, 51 km away.
- **Sources:**
  - Rennell 1816, p. 225: the guide deserted "about 36 G. miles to the eastward of
    Erzerum; 8 to the S. E. of the bridge of Kobankupri (over the river Arash)".
  - Rennell p. 232: "Admitting that they crossed the Phasis in the quarter of
    Koban-kupri …". The bridge is therefore 8 geographical miles (14.8 km) north-west
    of his desertion point, which `reconstructions.json` already places from p. 225 at
    39.9204 N, 42.0713 E.
  - Paradeisopoulos 2013, p. 662: the Araxes met 10 km west of Pasinler, 13.9 km from
    ours, under the threshold.
  - Ainsworth p. 179: the Aras, no point.
- **Proposed:** an alternative at **40.0146 N, 41.9483 E**, from Rennell's figures. It
  lies 1.9 km from the drawn Aras and 30.5 km from ours. Entry: `source` "Rennell 1816,
  pp. 225, 232"; `uri` https://archive.org/details/10216448bsb; `note` "Rennell would
  have the Phasis (the Aras) crossed 'in the quarter of Koban-kupri', the bridge over
  the Aras 8 geographical miles north-west of where he puts the guide's desertion, 36
  east of Erzurum (pp. 225, 232); the point is from his figures, 2 km from the drawn
  Aras and 31 km from the map's point. He says himself that the crossing cannot be
  placed."
- **Confidence:** low. Rennell himself says (p. 229) that "the point at which Xenophon
  crossed the Phasis, cannot be placed", and the p. 232 sentence is conditional. It is
  shown as a question, which is what an alternative is.
- **Owner:** approve.
- **Since (2026-12-31):** the place itself was moved to Chesney's ford near Köprüköy, 9 km from
  this alternative (`docs/DECISIONS.md`, "Three rivers moved").

### a6. Phasis (Colchian)

Not a stage (`route_sequence` null). The Rioni at Poti is secure: Pleiades 857275
*Phasis* (settlement) lies 2 km from ours, and the drawn Rioni 6 km. Nothing is
disputed, so nothing is added. **Owner:** decline.

## Part (b): the deficiencies flagged for a human

### b1. The Zapatas on the Lesser Zab

- **Stands:** 35.25 N, 43.63 E, `medium`, `alt_names` ["Great Zab"], `modern` "Zab
  al-Kabir, Iraq". The record names the Great Zab while its point stands on the Lesser
  Zab. The `NAMED_RIVERS` anchor in `scripts/fetch_geo.py` is reach 20704306
  (139 m³/s, at 35.244 N, 43.456 E), which is the Lesser Zab, labelled "the Great Zab".
  The Wave 9 finding (`docs/SOURCE_REVIEW.md`, end) and `docs/DECISIONS.md` ("The Pontic
  labels and the Zab") flag it.
- **Sources:**
  - Rennell pp. 126–127: "the greater Zab, not the lesser", forded near its conflux,
    about 42 geographical miles below Mosul.
  - Ainsworth p. 119: the Great Zab, the ford sought about forty miles up, probably at
    Kelek, which is in no gazetteer.
  - HydroRIVERS: the Great Zab joins the Tigris at 35.99 N, 43.344 E, where the Tigris
    steps from 822 to 981 m³/s. Its last reach is 20693357 (160.7 m³/s).
  - Pleiades 894183 *Zabas Megas* is the river (its point is 217 km upstream).
  - Both readable reconstructions already carry the confluence as their waypoint.
  - The text: 2.5.1 (the Zapatas four plethra broad, the three days' halt) and 3.3.6
    (the crossing).
- **Proposed:**
  - `zapatas_river` to **35.99 N, 43.344 E**, the confluence, as `reconstructions.json`
    records it for both authors. Ainsworth's upstream ford has no coordinate.
    `coord_confidence` stays `medium`.
  - In `scripts/fetch_geo.py`, re-anchor `NAMED_RIVERS["zapatas_river"]` to reach
    20693357 and rewrite its note, then re-run the script (network) to regenerate
    `data/geo.json`. Without that, the build would warn that the point is 68 km from
    its line.
- **Effect** (scenario `zapatas`):

  | leg | before | after |
  | --- | --- | --- |
  | 36 Caenae → Zapatas | 88.5 km; figure 42–44, 20 p over 123.6 km = 6.18 km/p; uncertain (Caenae `low`) | 175.1 km; 20 p over 210.3 km = **10.51 km/p, flagged and disagreeing** (outside 2.5–8); uncertain on two counts |
  | 37 Zapatas → Larisa | 99.6 km, 2 stages = 49.8 km a stage; inferred | 12.3 km, 6.2 km a stage; inferred |

  Totals: parasang figures flagged 26 → 27; legs moved by the reconstructions 11 → 10
  (leg 37 has nothing left to move). The Zapatas → Larisa stage now fits Nimrud, 12 km
  from the confluence.
- **Confidence:** high that the Zapatas is the Great Zab, the record's own
  identification. Where on it the ford was is open (near the mouth, Rennell; about
  forty miles up, Ainsworth).
- **The knock-on:** the figure of 2.5.1 (four stages, twenty parasangs from the
  villages of Parysatis) then disagrees with the text, because the dataset's villages
  (34.2 N) and Caenae (34.5 N) stand about 90 km south of where both authors put them
  (see b1′). The move swaps one inconsistency (a Great Zab labelled on the Lesser Zab)
  for an honest one (a stretch whose southern stages are still too far south). The
  diagnostic says so in words, which is the map's convention.
- **On approval, touched:** `data/places.json` (point), `scripts/fetch_geo.py` and
  `data/geo.json` (stem), `data/provenance.json` (`reasoning`), the `km_from_our_point`
  of two `reconstructions.json` waypoints (both become 0), `docs/DECISIONS.md` (the
  river table, the Pontic-and-Zab paragraph), `CLAUDE.md` (the known weak point), then
  `infer_route.py` once.
- **Owner:** approve.

### b1′. Caenae and the villages of Parysatis (outside the roadmap's list; for information)

- Rennell pp. 129–131 and Ainsworth p. 118 put Caenae at Senn, opposite the Lesser
  Zab's mouth: Pleiades 894088, 35.2252 N, 43.4194 E, 91.8 km north of the dataset's
  `low` point.
- Scenario `zapatas_caenae` (b1 plus Caenae at Senn):
  - leg 35 (villages → Caenae, one stage) becomes 126.3 km;
  - leg 36 becomes 86.6 km;
  - the 2.5.1 figure becomes 10.65 km/p, still disagreeing.
- The misfit then sits with the villages of Parysatis (34.2 N, 44.0 E, `low`). Ainsworth
  p. 117 puts them at Tel Kunus "ninety miles from the Adhem", a place in no gazetteer,
  with a distance but no course. Rennell p. 129–131 has the six marches from Opis cross
  the Hamrin ridge opposite Samarra.
- **Owner:** needs a source. Moving Caenae alone does not repair b1's knock-on. A
  follow-up could decide whether Ainsworth's ninety miles along the Tigris from the
  Adhem mouth may be laid along the HydroRIVERS stem, as Wave 9 did for Rennell's
  ascent above Cizre.

### b2. The Chalybes, Mossynoeci and Tibareni labels beyond their legs

A people's label is its own coordinate and never an endpoint. Leg 50's extents for the
Mossynoeci and Tibareni are coast corridors that do not depend on the labels. The
`pontic_labels` scenario confirms it: moving both labels changed **nothing** in
`route.json`.

#### b2a. Mossynoeci

- **Stands:** 41.0 N, 37.6 E, a representative centroid 23 km west of Cotyora, beyond
  leg 50's end. Pleiades 857239 lies 50 km away.
- **Sources:**
  - Pleiades 857239 *Mossynoeci*, 40.8112 N, 38.1379 E (Barrington 87 C4; Directory
    note "from Yasun Burnu to Giresun").
  - Rennell p. 259: between Cerasus and Cotyora.
  - The text, 5.4.2 and 5.5.1: from Cerasus the army reaches their frontier and crosses
    their country in eight stages.
  - Ainsworth p. 202 has them from Coralla to Kerasun, east of Cerasus, against the
    text's order. Not followed.
- **Proposed:** the label to **40.8112 N, 38.1379 E**, between Cerasus (38.39 E) and
  Cotyora (37.88 E), on land, 29 km from Cotyora.
- **Effect:** none on the line.
- **Owner:** approve.

#### b2b. Tibareni

- **Stands:** 41.15 N, 37.2 E, near Ünye, 57 km west of Cotyora.
- **Sources:**
  - Pleiades 857356 *Tibareni*, 40.9139 N, 37.5539 E (Barrington 87 C4; Directory note
    "Sidene, Yasun Burnu, Ordu").
  - Ainsworth p. 184 and Rennell p. 257: the district of Cotyora.
  - The text, 5.5.2: Cotyora "situated in the territory of the Tibarenians".
- **Proposed:** the label to **40.9139 N, 37.5539 E**, 28 km west of Cotyora. Still
  beyond the leg's end, but Cotyora lies in their country, and Barrington draws their
  name there. The remaining gap is a source's, not ours.
- **Effect:** none on the line.
- **Owner:** approve.

#### b2c. Chalybes (Book IV)

- **Stands:** 40.3 N, 40.5 E, a representative centroid in the Bayburt–Gümüşhane
  uplands, 43 km west of the dataset's Harpasus (the Çoruh, 40.35 N, 41.0 E). Leg 45's
  extent for them is a 30 km disc about the label (`seed_legs.py` `REGIONS`), so the
  path loops west and back. The three figures of leg 45 run at 1.12, 1.75 and
  0.59 km/p.
- **Sources:**
  - Every readable source puts them east, with a different Harpasus: Ainsworth p. 184
    (east of the Arpaçay), Rennell p. 234 (the Chaldaeans of Chalderan, between the
    Aras and the Kur) and Paradeisopoulos 2014 p. 239 (the Khaldians at the Urartian
    castles north of the Aras). None of these gives a coordinate.
  - Pleiades' Chalybes (857083, 40.99 N, 37.07 E) are the Pontic Chalybes of 5.5.1,
    300 km away.
  - None of them places the Chalybes on the dataset's own route between the Taochi and
    the Çoruh.
- **Tested instead** (scenario `chalybes_unknown`, the extent made `unknown`, which
  moves no coordinate): the loop goes and leg 45 shortens from 106.8 to 80.1 km. But the
  Chalybes' seven stages and fifty parasangs then fall on 8.2 km (0.16 km/p, against
  0.59). The loop was hiding a deeper misfit: the dataset's Phasis-to-Harpasus stretch
  is 68 km of chord for ninety parasangs, whatever the Chalybes do. That is the
  Armenian weak point `CLAUDE.md` already names. Not recommended.
- **Also found:** the place `chalybes` carries both the Chalybes of Book IV (4.7.15,
  stage 57) and the Pontic Chalybes of 5.5.1, "few and subject to the Mossynoecians",
  whom Pleiades places on the coast west of Ordu. Splitting them is a question for the
  owner, not a correction proposed here.
- **Owner:** needs a source.
- **Since (2026-11-06):** Koch 1850, read locally (`docs/TRAVELLERS.md`, the last
  section), is the first source that places the Chalybes on the dataset's route
  (pp. 102–103, 197).
  - His Chalybes lie south and south-west of the Taochi: the plain of Erzurum and the
    massif of the Trebisond–Erzurum caravan road.
  - His army goes north-west to the first pass at the sources of the Massat, then
    north-east to near İspir, his Harpasus, 14 km from the dataset's.
  - GeoNames' village Masat (741718) lies 12 km from the label, and the Masat Deresi
    (741716) 15 km. So his line makes the loop west that the dataset's path makes.
  - It is a note, not a waypoint, because the passage describes a country and names no
    one stream. The label and the extent are unchanged.

### b3. The Centrites 40 km off the Botan

- **Stands:** 37.55 N, 42.22 E, `medium`, in the Carduchian mountains 40.3 km south of
  the drawn Botan. The build warns, and `fetch_geo.py`'s `NAMED_RIVERS` note says so.
- **Sources:** as a3.
  - Paradeisopoulos 2013, p. 655, after Schachner and Sağlamtimur 2008: 2 km north of
    Çattepe, at the Botan's mouth. That is 31 km from Siirt, the "large village with a
    palace" five parasangs on (4.4.1).
  - The text, 4.3.1: the plain of the Centrites, "six or seven furlongs" from the
    mountains.
  - Pleiades 874545's representative point (37.918 N, 42.342 E) lies 5.8 km off the
    stem. It is a river's representative point, not a crossing, and was tested only as a
    second option.
- **Proposed:** `centrites_river` to **37.745 N, 41.777 E**, 1.5 km from the drawn
  Botan. `coord_confidence` stays `medium`: the river is secure and the crossing argued
  in print. Ainsworth and Rennell would put the ford further upstream, east of Siirt,
  without a coordinate. Making it `low` would turn leg 39 from attested to uncertain.
- **Effect** (scenario `centrites_p`; the `centrites_pl` option in brackets):

  | leg | before | after |
  | --- | --- | --- |
  | 39 Mespila → Centrites | 159.0 km; the seven Carduchian days (4.3.1, span 47–48) over 30.2 km = 4.3 km a day; attested | 202.0 km; the seven days over 69.7 km = 10.0 km a day; attested (194.8 km; 9.1 km a day) |
  | 40 Centrites → Teleboas | 158.4 km; 30 p over 158.3 km = 5.28 km/p; uncertain (Teleboas `low`) | 115.6 km; 30 p = **3.85 km/p, flagged**, inside the agreeing range; uncertain as before (124.0 km; 4.13 km/p) |

  Markers: Armenia's marker moves to the crossing itself. The argued Armenia rectangle
  (37.6–39.0 N) now contains the whole leg, so the marker takes the leg's start (b6
  would change that). Totals: flagged figures 26 → 27; legs moved by the
  reconstructions 11 → 10. Paradeisopoulos' own distances by Siirt and Bitlis come to
  31 + 99 + 83 km (p. 655). He notes that the gap between them and Xenophon's figures
  has led others to a direct northerly march, which is what the least-cost path takes
  here.
- **On approval, touched:** `data/places.json`, `data/provenance.json` (`reasoning`),
  the `NAMED_RIVERS` note in `fetch_geo.py` and `data/geo.json` (no new anchor needed),
  the waypoint's `km_from_our_point` (becomes 0), `docs/DECISIONS.md` (the river table),
  `CLAUDE.md` (the weak point), then `infer_route.py`.
- **Owner:** approve.

### b4. The Pyramus stage that Dakyns' text lacks

- **Stands:** Dakyns' 1.4.1 runs "from the Psarus he marched a single stage--five
  parasangs--to Issi", without the Pyramus clause. The dataset's Pyramus mention says
  so in its `ref_note`. `seed_legs.py` puts that figure on leg 15 (Pyramus → Issus) with
  the span 17–19, Psarus to Issus. Its diagnostic is 5 p over 84.1 km = 16.82 km/p,
  disagreeing, which makes leg 15 uncertain. Leg 14 (Psarus → Pyramus) has no figure.
- **Sources:**
  - Rennell p. 48: two marches of five parasangs each to the Sarus, and another of the
    same length to the Pyramus; then "From the Pyramus he came in two marches to Issus",
    the two marches given at fifteen parasangs. Paraphrased where the OCR is garbled.
  - Ainsworth pp. 52–53: "From the Pharus, the army made in one march five parasangs to
    the river Pyramus"; and "from the Pyramus to Issus, recorded to be fifteen
    parasangs".
  - Both read the Greek, which these sources are the only readable witness to here.
- **Proposed:**
  - **(A)** keep Dakyns' figure and its find phrase, but give it the span 17–18 and the
    `pyramus_river` entry. The Greek and both commentators show that this "single stage
    of five parasangs" is the Psarus → Pyramus stage, the eye having skipped to Issi.
    `seed_legs.py`: move the figure from `issus` to `pyramus_river`, drop `issus`'s
    `span=[17, 19]`, and rewrite the Pyramus note. This overturns the Wave 9 note "Only
    what Dakyns' text gives is recorded", so it is the owner's decision.
  - **(B)** in addition, record the Greek's two stages and fifteen parasangs on leg 15
    (span 18–19). That needs a rule exception: every figure today carries a verbatim
    Dakyns phrase, and these numbers are not in Dakyns. They would have to be cited to
    Rennell p. 48 and Ainsworth p. 53.
- **Effect** (scenarios `pyramus_respan`, `pyramus_greek`; no path moves):

  | leg | before | after (A) | after (A + B) |
  | --- | --- | --- | --- |
  | 14 Psarus → Pyramus | no figure; inferred | 5 p over 28.5 km = 5.7 km/p; inferred | the same |
  | 15 Pyramus → Issus | 16.82 km/p, disagreeing; **uncertain** | no figure; **inferred** | 15 p over 55.6 km = 3.71 km/p, flagged, inside the agreeing range; **inferred** |

  Totals: legs by confidence 14/11/48 → 14/12/47 in both. Flagged figures 26 → 25 with
  A; 26 of 40 with B.
- **Confidence:** high that the five parasangs belong to the Pyramus stage.
- **Owner:** approve A; B needs the owner's ruling on figures that are not in Dakyns.

### b5. The six places in the sea on the land mask

The build warns for six places: Perinthus, Selymbria, the Delta of Thrace, the Carsus,
Antandrus and Phoenicia. Five stages are snapped for the search: the Carsus 2.76 km,
Antandrus 4.48 km, Perinthus 0.93 km, Selymbria 0.84 km, and Salmydessus 0.58 km (a
`city/coast`, not warned).

#### b5a. Perinthus and Selymbria: a finer coast

- **Stands:** both `high`, 0.93 and 0.84 km into the sea on the mask.
- **Found:** the cause is the 1:10m coast itself, not the 15″ rasterisation. Tested
  against the unsimplified Natural Earth 10m land polygon (v5.1.2, the mirror
  `fetch_terrain.py` uses), Perinthus lies 0.34 km and Selymbria 0.55 km outside it.
  Pleiades' own points (511357, 511414) lie outside it too, by 0.23 and 0.13 km, and
  fall on water cells of the mask. So no change of point helps. A finer coast needs a
  new source in `fetch_terrain.py`.
- **Candidates:**
  - GSHHG full resolution (LGPL, NOAA/SOEST);
  - the OpenStreetMap land polygons (ODbL, whose share-alike would carry into a mask
    derived from them, as `data/raw/README.md` warns for the AWMC shoreline).
  - Neither could be tested here: this cloud session's proxy refused www.ngdc.noaa.gov,
    www.soest.hawaii.edu and osmdata.openstreetmap.de.
- A finer coast would also move the mask everywhere, and with it the relief image, the
  water check and every coastal path. It is a Wave 7 change, not a point edit.
- **Owner:** needs a source. Suggested next step, locally: fetch GSHHG full, test the
  two points, and record the verdict in `docs/SOURCE_REVIEW.md`.

#### b5b. Antandrus

- **Stands:** 39.5333 N, 26.8833 E, `medium`, "near Altinoluk … from general
  knowledge", 4.5 km out in the Gulf of Edremit. Pleiades 550433 lies 9.3 km away, under
  the alternative threshold.
- **Sources:**
  - Pleiades 550433 *Antandros*, 39.5716 N, 26.7863 E, precise (Barrington 56 D2;
    Directory "Devren/Avcılar … near Altınoluk"), on land.
  - Ainsworth p. 230: "a site on the shore west of Adramytti still called Antandro".
  - The text, 7.8.7: over Ida to Antandrus.
- **Proposed:** `antandrus` to **39.5716 N, 26.7863 E**, `coord_confidence` `high`.
- **Effect** (scenario `sea_places`):
  - leg 64 (Ida → Antandrus): 20.6 → 18.1 km;
  - leg 65 (Antandrus → plain of Thebe): 16.6 → 16.8 km, the chord 6.0 → 14.2 km;
  - both stay attested; the 4.48 km snap disappears.
- **Owner:** approve.

#### b5c. The Carsus

- **Stands:** 36.62 N, 36.16 E, `low`, 2.8 km into the sea, routed from the nearest land
  cell. Leg 17 (Gates → Carsus) is 5.0 km; leg 18 (Carsus → Myriandus) is 1.74 km/p,
  disagreeing.
- **Sources:**
  - The text: between the two fortresses of the Gates "flows a river named the Carsus"
    (the dataset's mention, 1.4.3).
  - Rennell pp. 51–52 and Ainsworth p. 58: the Merkez-su at the walls.
  - Pleiades 658508 *Kilikiai Pylai* (Barrington 67 C3, "near Sarıseki"), 36.6583 N,
    36.2279 E. This is the coastal Gates, not Pleiades 658608 *Syriai Pylai* at Belen,
    and already the waypoint for both authors.
- **Proposed** (the conservative reading): the Carsus to the dataset's own Gates point,
  **36.6 N, 36.2 E**, on land. The text puts the river between the walls, and leg 17
  becomes zero-length, as Thapsacus/Euphrates and the Mascas/Corsote already are.
  `seed_legs.py` sets `zero_length` itself.
  - Effect (scenario `sea_places`): leg 17 becomes 0 km; leg 18 7.2 km, 1.44 km/p,
    still disagreeing because Myriandus is `low`; the snap disappears.
  - Option, beyond the list because it moves the Gates too: both the Gates and the
    Carsus to Pleiades' Kilikiai Pylai (scenario `carsus_gates_pleiades`). Leg 16
    (Issus → Gates) becomes 24.5 km, 4.9 km/p (from 6.18); leg 18 13.9 km, 2.78 km/p,
    which no longer disagrees.
- **Owner:** approve (the Gates' point). The Pleiades option needs the owner's word on
  moving the Gates.

#### b5d. Phoenicia

- **Stands:** 34.1 N, 35.6 E, a representative centroid 3.8 km off the Lebanese coast.
  Referenced only (1.4.3, 1.7.9); not a stage.
- **Sources:** Pleiades 678334 *Phoenice* (region), 33.25 N, 35.25 E, rough, on land,
  100 km south, in the hinterland of Tyre and Sidon. The provenance already cites it.
- **Proposed:** the label to the Pleiades point.
- **Effect:** none on the line.
- **Owner:** approve. Declining costs nothing but the warning.

#### b5e. The Delta of Thrace

- **Stands:** 41.45 N, 28.4 E, `low`, 0.9 km into the Black Sea. Its extent is
  `unknown`, its marker placed midway between the Thynian and Melinophagi markers, so
  the label's position decides nothing in the inference.
- **Sources:** Dakyns' note at 7.1.33 says the locality is not known. Rennell p. 268
  reads it as the triangle between the Euxine, the Propontis and the Bosporus: a shape,
  not a point. The dataset's point stands 3 km from Pleiades 511405 *Salmydessos*
  (coastal region), which is not the Delta.
- **Proposed:** nothing.
- **Owner:** decline.

### b6. The corridor-extent marker: the leg's start or the run's midpoint

- **Stands:** `place_markers()` in `infer_route.py`: a region whose extent covers the
  whole leg gets its marker at the entry, the leg's start (`docs/DECISIONS.md`, the
  markers rule). Five regions: Cilicia (a polygon, leg 12), Syria (23), Arabia (24),
  Media (34) and Bithynian Thrace (55). Each sits 0.0 km from the stage before it.
- **Proposed:** the midpoint of the run, as for every other region, a one-line change
  in `place_markers()` and its note. No source is needed: it is a drawing rule.
- **Effect** (scenario `marker_midpoint`): no path, confidence or figure changes. No
  figure's span ends on one of these five regions, so the parasang diagnostics are
  untouched. The markers move into the leg:

  | region | km after the stage before (before → after) |
  | --- | --- |
  | Cilicia | 0.0 → 21.6 |
  | Syria | 0.0 → 103.6 |
  | Arabia | 0.0 → 52.6 |
  | Media | 0.0 → 41.9 |
  | Bithynian Thrace | 0.0 → 58.0 |

  The stage slider would then show each region at a place of its own instead of on top
  of the stage before. `CLAUDE.md`'s weak-point paragraph and `docs/DECISIONS.md` would
  need the sentence about "the region's marker sits at the leg's start" rewritten. If b3
  is approved, Armenia becomes a sixth such case and takes its midpoint too.
- **Owner:** approve.

## Readings taken where the brief was unclear

- "Both Phasis rivers" was read as the Armenian Phasis and the Colchian Phasis (a5,
  a6).
- The alternatives are proposed as entries for a table `seed_alternatives.py` does not
  yet have; no script was edited.
- The Zapatas coordinate is the confluence both authors' waypoints already use, not a
  ford guessed upstream.
- Caenae and the villages of Parysatis are reported as a consequence of b1, not
  proposed as a correction (b1′).
- For the Chalybes no label move is proposed; the extent change was tested and is not
  recommended (b2c).
- For the Carsus the proposal uses the dataset's own Gates point; moving the Gates is
  left as an option (b5c).
- No new coastline source was fetched: the hosts were refused, and the choice of one is
  a source decision (b5a).
- None of the scratch runs, their `route.json` files or the venv were committed.

## Totals if every "approve" is taken

The proposals interact: b1 and b3 move different legs; b5b and b5c are independent; b6
moves markers only. Read together:
- legs by confidence would go from 14/11/48 to 14/12/47 (b4 A);
- the endpoints snapped from five to three (Perinthus, Salmydessus, Selymbria);
- the flagged figures from 26 to 27 (b1 +1, b3 +1, b4 A −1, b5c none);
- four places would gain an alternative (Theches, Certonus, the Armenian Phasis, and
  the Centrites unless b3 supersedes it).

These were not run as one combined scenario: Phase 8 re-runs `infer_route.py` once at
the end, on whatever is approved.
