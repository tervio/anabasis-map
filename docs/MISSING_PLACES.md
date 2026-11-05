# The places Xenophon names that the dataset lacks

Wave 10, side task C (`docs/ROADMAP.md`, "Two more side tasks"): the 30 places among
the open questions of `docs/NAME_REPORT.md` (the `OPEN` table of
`scripts/seed_name_index.py`) that the text names and `data/places.json` does not have,
written up as proposals for the owner. **Nothing in `data/`, `scripts/`, `src/`, `dist/`
or any other document is changed by this one.** The local session is rewriting the legs
and the route (Phase 5) at the same time, so every leg number below is the one in
`data/route.json` on `master` at 82c8b9f and may have moved by the time a proposal is
taken.

Compiled 2026-10-16 in a cloud session. Each proposal is numbered (C1 to C30) so that it
can be answered by number, and ends with one line for the owner: approve, decline, or
needs a source.

**The owner's answer (2026-10-21): every recommendation taken**, all of it revisable once
the first version is published. The 26 approved places are in `data/places.json`, Ophrynium
as stage 86; the Pontic rivers at Pleiades' points (the point question of C18 to C21
answered that way); the Selinus at Scillus with its word left unlinked. Five citations
were moved to the marks the re-anchored text has (Abydos 1.1.9; the Thermodon, Iris and
Halys 5.6.9; Bisanthe, Ganos, Neontichos 7.5.8). Still needing a source: C11, C16, C27.
Declined: C30. Recorded in `docs/DECISIONS.md`, "The places the dataset lacked: the
owner's answers".

## How this was done

- **The occurrences.** Every occurrence of each word (and of its other forms: Parians,
  Aspendians, Argive and so on) was found in `data/anabasis_dakyns.json`, paragraphs and
  Dakyns' notes, and cited by the section mark in force where the word stands, computed
  from the paragraph's `marks` (the citation rule of `docs/DATA.md`), never typed in.
  Every citation used below was resolved through `common.TextIndex` and lands on its own
  mark. The raw Gutenberg file was searched for the one-line-late marks the mention
  audit found (`docs/MENTION_AUDIT.md`, P9): none of these words stands on the line
  before a mark; the one that stands on a marked line (the Parthenius, 5.6.9) begins
  that section in the Greek as in Dakyns. Occurrences in Dakyns' own notes are listed
  but never cited as mentions, since a mention paraphrases Xenophon.
- **The Pleiades matches.** `places.csv` and `names.csv` from the GitHub mirror
  (`raw.githubusercontent.com/isawnyu/pleiades-datasets/main/data/gis/`), read
  2026-10-16, searched by title and by every romanised and attested name. For each
  match: the id, the title, the representative point as Pleiades gives it, its
  `location_precision`, and the Barrington Atlas Directory's modern name where the
  record quotes one (the `modern` fields below take it from there). Where several
  records share a name, all are listed and the choice argued from the text. A river's
  "precise" representative point is the Barrington label's position, not a crossing.
- **The commentators.** Ainsworth 1844 and Rennell 1816 (the OCR texts in `data/raw/`)
  and Paradeisopoulos 2013 and 2014 (the PDFs) were searched for every name. Only
  Ainsworth says anything about the four on the march (pages from the running heads:
  227, 229, 230); Paradeisopoulos names none of the 30; Rennell's mentions of the Pontic
  rivers are identifications Pleiades already carries. Nothing from a commentary goes
  into a mention; it is cited here as context only.
- **Distances** are haversine kilometres (`common.haversine_km`); a distance to the
  drawn line is to the nearest segment of the leg's `points` in `data/route.json`.
  Nothing was inferred and `scripts/infer_route.py` was not run.
- **The name index.** For each proposed entry the forms it would claim were computed
  in memory with `seed_name_index.build_index` over the dataset plus the proposed
  entry, nothing written: that is where the "OPEN words that become forms" below come
  from, and it is how the one clash (Lycius, under C30) was found.
- **Kinds** follow `docs/DATA.md`: `route` where the army (or, as at the tower of
  Asidates, the party whose way the line draws) was there; `route_nearby` where the text
  has it passed or seen; `referenced` where the army was elsewhere, Xenophon's one-man
  voyage to Parium included (case D24 of `docs/DECISIONS.md`: one man's movement, not a
  division of the march); `person_origin` and `contingent_origin` for the ethnics.

## Summary

| # | place | the text | the army | Pleiades | proposed | the line | owner |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C1 | Atarneus | 7.8.8 | passed by | 550469 Atarneus, precise | city, `route_nearby` | none (the leg 67 clue names it; no constraint proposed) | approve |
| C2 | River Carcasus | 7.8.14 | crossed by the raid on the tower | 550624 Karkasos (river) | river, `route`, `low` | none (the leg 70 clue names it); a diagnostic on the tower | approve |
| C3 | Ophrynium | 7.8.1 | Xenophon there; the march through the Troad sets out from it | 550787 Ophryneion, precise | city, `route`, **a new stage 86** | leg 63 split in two; 98 stages, 74 legs; re-run after Phase 5 | approve |
| C4 | Parium | 7.2.3, 7.2.21, 7.3.16 | Xenophon only | 511354 Parium, precise | city, `referenced` | none | approve |
| C5 | Abydos | 1.1.5 | named only | 501325 Abydos, precise | city, `referenced` | none | approve |
| C6 | Aspendus | 1.2.10 | named only | 638776 Aspendos, precise | city, `contingent_origin` | none | approve |
| C7 | Soli | 1.2.21 | named only | 648781 Soloi, precise | city, `referenced` | none | approve |
| C8 | Tralles | 1.4.8 | named only | 599987 Tralles, precise | city, `referenced` | none | approve |
| C9 | Phocaea | 1.10.1 | named only | 550823 Phocaea, precise | city, `person_origin` | none | approve |
| C10 | Argos | 4.2.13 | named only | 570106 Argos, precise | city, `person_origin` | none | approve |
| C11 | the Mardians | 4.3.1 | met in arms at the Centrites | 874589 Mardoi?, Barrington's own query | people, `contingent_origin` | none | needs a source |
| C12 | Mount Oeta | 4.6.17 | named only | 540968 Oeta (mountain), precise | mountain, `person_origin` | none | approve |
| C13 | Thurii | 5.1.1 | named only | 452457 Sybaris/Thurii/Copia, precise | city, `person_origin` | none | approve |
| C14 | Pellene | 5.2.12 | named only | 570576 Pellene, precise | city, `person_origin` | none | approve |
| C15 | River Selinus at Scillus | 5.3.7 | named only | 570659 Selino(u)s (river), precise | river, `referenced`, the word left unlinked | none | approve |
| C16 | River Selinus at Ephesus | 5.3.7 | named only | none (Pleiades has the lake Selinousia, not the river) | — | none | needs a source |
| C17 | Mount Pholoe | 5.3.7 | named only | 570607 Pholoe (mountain), precise | mountain, `referenced` | none | approve |
| C18 | River Thermodon | 5.6.4, 6.2.1 | mouth passed at sea | 857352 Thermodon (river), precise | river, `referenced` + `route_nearby` | none | approve |
| C19 | River Iris | 5.6.4, 6.2.1 | mouth passed at sea | 857171 Iris (river), precise (a whole-course box) | river, `referenced` + `route_nearby` | none | approve |
| C20 | River Halys | 5.6.4, 5.6.9, 6.2.1 | mouth passed at sea | 857148 Halys (river), precise (a whole-course box) | river, `referenced` + `route_nearby` | none | approve |
| C21 | River Parthenius | 5.6.9, 6.2.1 | mouth passed at sea | 845036 Parthenios (river), precise | river, `referenced` + `route_nearby` | none | approve |
| C22 | River Lycus | 6.2.1 | beside the camp at Heraclea | 845006 Lykos (river), precise | river, `route_nearby` | none | approve |
| C23 | the Mariandyni | 6.2.1 | in their land at Heraclea | 845013 Mariandynoi, precise | people, `route` (encountered) | none | approve |
| C24 | Cyzicus | 7.2.3 | named only | 511218 Cyzicus, precise | city, `referenced` | none | approve |
| C25 | Bisanthe | 7.2.34, 7.5.1 | named only | 511187 Bisanthe/Rhaidestos, precise | city, `referenced` | none | approve |
| C26 | Macistus | 7.4.12 | named only | 570453 Makistos, precise | city, `person_origin` | none | approve |
| C27 | Locris | 7.4.18 | named only | three Locrides, the text says not which | — | none | needs a source |
| C28 | Ganos | 7.5.1 | named only | 511415 Serreion Teichos/Ganos, precise | town, `referenced` | none | approve |
| C29 | Neontichos | 7.5.1 | named only | 511334 Neon Teichos, precise (Barrington queries the site) | town, `referenced`, `medium` | none | approve |
| C30 | the Lyceum | 7.8.1 | named only | 122572945 Lyceum, precise, 0.8 km from our Athens | — | none | decline |

If every recommendation is taken: 26 places added (195 named places instead of 169),
one of them a stage (98 stages, 74 legs), one a people (51 peoples and nations, the
Mariandyni encountered), seven of them rivers; 26 words leave `OPEN` for forms (42 open
questions become 16) and about 36 more occurrences are linked in the text (the counts
the report gives for those words).

## What every addition brings with it

These follow from the build's rules whatever is chosen, and are not repeated under each
proposal.

- **The word leaves `OPEN`.** The build refuses a word that is both a form and open, so
  each approved place's words are deleted from `OPEN` in `seed_name_index.py` and the
  seeder is re-run; the forms then come from the place's `name` and `alt_names` by the
  seeder's own stem rule, as computed under each proposal. Where a stem cannot reach
  Dakyns' ethnic (Argive, Oetean), the ethnic goes into `alt_names`, as Wave 2 did for
  Temenite and the Carduchians.
- **A provenance entry.** `common.validate_provenance` wants one entry per place. Either
  `scripts/fetch_pleiades.py` is re-run (network; it overwrites the file) with each
  homonym pinned in `EXTRA_CANDIDATES` (Argos 570106, Pellene 570576, Soloi 648781,
  Tralles 599987, Thermodon 857352, Parthenios 845036, Lykos 845006, Selinous 570659,
  Neon Teichos 511334, Ganos 511415), or the entries are written by hand in the form
  the script writes (`method: pleiades_match`, the Pleiades block with `distance_km` 0,
  since every proposed point is Pleiades' own).
- **River warnings.** `common.check_named_rivers` warns for a river place with no line in
  `geo.json` `named_rivers`. Each new river (C2, C15, C18 to C22: seven) adds one warning
  until `fetch_geo.py`'s `NAMED_RIVERS` table gives it a HydroRIVERS stem or a `none`
  with the reason (network), as for the Marsyas and the Carsus today.
- **Counts and docs.** `meta.counts` is rewritten by the build; the numbers quoted in
  `CLAUDE.md`, `docs/DATA.md` and `README.md` (169 named places, 50 peoples, 97 stages,
  73 legs) change with what is taken.
- **The land mask.** Every proposed point was tested as `common.validate_terrain` tests
  a place: all stand on land or, for Soli and Bisanthe, on a water cell with land in
  the next cell, which the build accepts without a warning. None would fail the build
  (a `high` place far out on water does).
- **Places outside the frame.** Thurii (C13) lies west of the map box (19–49° E), with
  Syracuse, Leontini and the Lotus-eaters: the SVG names it in its `<desc>` as it does
  the six already outside.
- **Crowding.** Macistus (C26), the Scillus Selinus (C15) and Pholoe (C17) lie within
  15 km of Olympia and Scillus; Ophrynium (C3) 5 km from Dardanus; the Lyceum would lie
  0.8 km from Athens (one reason C30 is declined). All but Ophrynium are "mentioned"
  places, shown only under the toggle and at the labels' zoom.

## On or beside the march

### C1. Atarneus

- **Text.** 7.8.8: from Antandrus along the Mysian seaboard to the plain of Thebe, then
  "through Adramytium and Certonus (4) by Atarneus", into the plain of the Caicus, and
  so to Pergamus. Dakyns' note 4 to VII.8 (not cited as a mention): the site of Certonus
  is not ascertained, and Hug omits "they made their way by Atarneus" as a gloss.
- **The army.** Passed by it, between Certonus and the plain of the Caicus: the Greek
  *par' Atarnea* says alongside, not through. `route_nearby`.
- **Pleiades.** 550469 *Atarneus*, 39.09145 N, 26.92132 E, precise (Barrington Directory:
  Kale Tepe, near Dikili). 550470 *Atarneus sub Pitanem* (38.92831 N, 26.85959 E) is a
  different, later place by Pitane and is not meant.
- **Commentators.** Ainsworth 1844, p. 230: the Greeks "went by Atarne, an Aeolian city,
  the Atarnea of Pliny and Atarneus of Strabo, between Adramyttium and Pitane, to the
  plain of Caicus".
- **Proposed entry.**

  ```json
  {"id": "atarneus", "name": "Atarneus", "feature_type": "city",
   "modern": "Kale Tepe near Dikili, Izmir Province, Turkiye",
   "lat": 39.0915, "lon": 26.9213, "coord_confidence": "high", "route_sequence": null,
   "mentions": [{"kind": "route_nearby", "book": 7,
     "detail": "Passed by on the way from Certonus into the plain of the Caicus.",
     "refs": ["7.8.8"],
     "ref_note": "Dakyns' note: Hug omits the words 'by Atarneus' as a gloss."}]}
  ```

- **Name index.** `Atarneus` (1 occurrence) leaves `OPEN` and becomes a form.
- **The line.** Atarneus is a place a leg's clue names: leg 67 (Adramyttium to
  Certonus) carries the clue "Certonus by Atarneus" (7.8.8) and the note "Atarneus,
  which the text names as passed, is not a place in the dataset", which would need
  rewording in `seed_legs.py` (the note only; the line does not move, and nothing about
  a note asks for `infer_route.py`). Two things the owner may want to know and that are
  not proposed:
  - The text's order puts Atarneus after Certonus, so the clue belongs as much to leg 68
    (Certonus to the plain of the Caicus) as to leg 67. Moving or splitting it changes
    no geometry.
  - A `via` constraint through Atarneus is **not** proposed: "by" does not say how near,
    the words may be a gloss, and it would send leg 68 to the coast: Certonus to
    Atarneus 37.5 km plus Atarneus to the Caicus plain 32.7 km, 70.2 km against the
    present 30.6 km path. Atarneus is 29.3 km from leg 68 as drawn.
  - A diagnostic for the provenance page, nothing moved: Atarneus lies 37.5 km from the
    dataset's Certonus (39.35 N, 27.2 E, `low`) but 11.9 km from Ainsworth's Certonus,
    Pleiades 550621 *Karene?* (already a waypoint of `reconstructions.json`, and the
    alternative proposed as a2 in `docs/CORRECTIONS.md`). "Certonus by Atarneus" reads
    naturally with Certonus on the coast.
- **Owner:** approve.

### C2. River Carcasus

- **Text.** 7.8.14: in the fighting retreat from the tower of Asidates, with Gongylus and
  Procles come to the rescue, Xenophon's men keep their shields to the missiles and
  "barely crossed the river Carcasus, nearly half of them wounded", then reach home with
  about two hundred captives.
- **The army.** The night raid's party, not the army (case D29 of `docs/DECISIONS.md`):
  the way the dataset already draws as leg 70, Pergamum to the tower, with the tower's
  mention `route`. The river is on that way, so `route`, like the tower.
- **Pleiades.** 550624 *Karkasos (river)*, 39.25353 N, 27.34633 E, precise (BAtlas 56 E3;
  Barrington Directory: Ilias Çay). Its box is 2 by 3 km: a label point. No other
  Karkasos in Pleiades.
- **Commentators.** Not in Ainsworth, Rennell or Paradeisopoulos.
- **Proposed entry.**

  ```json
  {"id": "carcasus_river", "name": "River Carcasus", "alt_names": ["Karkasos"],
   "feature_type": "river",
   "modern": "probably the Ilyas Cayi, a tributary of the Bakircay, Turkiye",
   "lat": 39.2535, "lon": 27.3463, "coord_confidence": "low", "route_sequence": null,
   "mentions": [{"kind": "route", "book": 7,
     "detail": "Barely recrossed by Xenophon's raiding party in its fighting retreat from Asidates' tower, half of them wounded.",
     "refs": ["7.8.14"]}]}
  ```

  `low`, because the point is Barrington's label and the crossing the text describes
  cannot be placed (the dataset's rule for a river is the crossing or confluence
  described, `places.json` `meta.notes`).
- **Name index.** `Carcasus` (1) leaves `OPEN`; the forms are Carcasus and Karkasos.
- **The line.** A place a leg's clue names: leg 70 (Pergamum to the tower) has "the
  retreat in a hollow square, the Carcasus barely crossed" (7.8.14). Adding the place
  changes no geometry. A `bank` constraint would need the river in `geo.json`
  `named_rivers` (a `NAMED_RIVERS` entry, network) and is not proposed. The episode
  VII.27 (`fighting-retreat-across-the-carcasus`, leg 70 at 0.5, `low`) keeps its
  placeholder; locating it is side task D's question.
- **A diagnostic, nothing moved.** The Pleiades point is 19.4 km north-east of Pergamum,
  22.6 km from the dataset's tower (39.05 N, 27.35 E, `low`) and 17.1 km from leg 70's
  line. In the committed HydroRIVERS file (`data/raw/hydrorivers_v10_box.geojson.gz`),
  the reach through the point (HYRIV_ID 20631068, 0.6 km from it) flows south-south-west
  and joins the Bakırçay at about 39.12 N, 27.28 E, 8.5 km east of Pergamum; leg 70 as
  drawn crosses the Bakırçay 1 km below that confluence and never crosses the tributary.
  So if the Carcasus is Barrington's Karkasos, a retreat from the tower to Pergamum that
  crosses it puts the tower east or north-east of that stream, not south-east across the
  Caicus where the dataset has it. A matter for the provenance page beside the tower,
  under the rule that stage coordinates never move.
- **Owner:** approve.

### C3. Ophrynium

- **Text.** 7.8.1: at Lampsacus Eucleides the seer tells Xenophon that Zeus Meilichios
  stands in his way; "the next day Xenophon went on to Ophrynium and sacrificed",
  burning whole swine after his family's custom, with good signs; that day Bion and
  Nausicleides arrive with gifts and buy back the horse he had sold in Lampsacus. The
  next paragraph opens "From that place they marched through the Troad" (still 7.8.1:
  the 8 stands two lines on).
- **The army.** The text names Xenophon only, but "from that place they marched" makes
  Ophrynium where the march through the Troad set out, and the owner's reading of the
  divided marches already takes it so (case D66, "not a division": Xenophon going on to
  Ophrynium, then "from that place they marched through the Troad"). `route`.
- **Pleiades.** 550787 *Ophryneion*, 40.02470 N, 26.33782 E, precise (Barrington Directory:
  near Erenköy; the record: about 1.5 km north-east of İntepe, formerly Erenköy).
- **Commentators.** Ainsworth 1844, p. 229: Xenophon "went to Ophrynium, a town of
  Dardania, near which stood the grove of Hector". No coordinate beyond the name.
- **Proposed entry**, as a point stage between Lampsacus and the Troad:

  ```json
  {"id": "ophrynium", "name": "Ophrynium", "alt_names": ["Ophryneion"],
   "feature_type": "city",
   "modern": "near Intepe (Erenkoy), Canakkale Province, Turkiye",
   "lat": 40.0247, "lon": 26.3378, "coord_confidence": "high", "route_sequence": 86,
   "mentions": [{"kind": "route", "book": 7,
     "detail": "The day after the landing Xenophon sacrifices whole swine here to Zeus Meilichios and gets good omens; the march through the Troad sets out from here.",
     "refs": ["7.8.1"]}]}
  ```

- **Name index.** `Ophrynium` (1) leaves `OPEN`; the forms are Ophrynium and Ophryneion.
- **The line.** A new stage, so it touches the line; nothing was run. What it would
  change:
  - `places.json`: Ophrynium is stage 86, and the Troad to Apollonia (86 to 97) become
    87 to 98: 98 stages, 75 points and 23 regions, 74 legs.
  - `seed_legs.py`: a `LEGS` entry for `ophrynium` (march; a clue on "The next day
    Xenophon went on to Ophrynium", 7.8.1; no figures), and the `troad` clue reworded
    from "from Lampsacus through the Troad" to "from Ophrynium through the Troad" (its
    `find` phrase, "From that place they marched through the Troad", is unchanged).
  - Leg 63, Lampsacus to Mount Ida through the Troad (74.4 km path, chord 74.0 km,
    `attested`), becomes two: Lampsacus to Ophrynium along the Hellespont shore past
    Abydos and Dardanus (chord 46.3 km, no region), and Ophrynium to Mount Ida through
    the Troad (chord 60.0 km). The chords add up to 106.3 km against 74.0 now, so the
    stretch grows by about 32 km or more; neither leg has a figure, so no parasang
    diagnostic is affected. Ophrynium lies inside the Troad polygon of `areas.json`
    (tested with `common.point_in_ring`), so the second leg starts in the region and its
    marker (the midpoint of the path's run inside it) moves; Lampsacus lies outside it.
    Ophrynium is now 36.5 km west of leg 63's line.
  - `route.json` has to be re-inferred (`infer_route.py`, about two minutes): the build's
    route validation will not accept 74 legs in `legs.json` against 73 in `route.json`.
    This should wait until Phase 5 has landed, since that phase rewrites both files.
  - `episodes.json`: VII.23 (`ophrynium-holocaust`, now leg 63 at 0.3, `low`) could be
    placed at Ophrynium itself, the text naming the place; VII.27 (leg 70) becomes leg 71.
    Both are the owner's to set (the file is curated by hand), and the confidence is
    side task D's question.
  - Nothing in `reconstructions.json` refers to the stretch except its Lampsacus waypoint,
    which is by stage id and unaffected.
  - If the owner prefers no new stage: the same entry with `route_sequence: null` changes
    nothing in the line, and leaves a `route` place 36.5 km off the drawn line.
- **Owner:** approve (as a stage, after Phase 5).

### C4. Parium

- **Text.**
  - 7.2.3: Anaxibius, coasting from Byzantium, meets Aristarchus at Cyzicus, then
    "reached Parium" and sends to Pharnabazus, who turns a cold shoulder; Anaxibius then
    gives Xenophon a thirty-oared galley and sends him to regather the army and bring it
    to Perinthus (the paragraph after, still 7.2.3).
  - 7.2.21: Xenophon reminds Seuthes that Medosades came to him "when I had crossed
    over from Parium to rejoin the army".
  - 7.3.16: at Seuthes' dinner Heracleides presses "some Parians", come with gifts to
    befriend Medocus, king of the Odrysians, to give to Seuthes instead; and Xenophon,
    who "crossed from Parium" with one boy and his travel money, has nothing to give.
- **The army.** Never there. Xenophon was, alone (case D24 of `docs/DECISIONS.md`, one
  man's movement, not drawn). `referenced`, the army being elsewhere.
- **Pleiades.** 511354 *Parium/Col. Gemella Iulia \*Hadriana*, 40.42369 N, 27.07026 E,
  precise (Barrington Directory: Kemer).
- **Commentators.** Ainsworth 1844, p. 227: Anaxibius went to Parium, "a town upon the
  Propontis, situated between Cyzicus and the Hellespont".
- **Proposed entry.**

  ```json
  {"id": "parium", "name": "Parium", "feature_type": "city",
   "modern": "Kemer, Canakkale Province, Turkiye",
   "lat": 40.4237, "lon": 27.0703, "coord_confidence": "high", "route_sequence": null,
   "mentions": [
    {"kind": "referenced", "book": 7,
     "detail": "Anaxibius, snubbed here by Pharnabazus, sends Xenophon back across the Propontis in a galley to regather the army.",
     "refs": ["7.2.3", "7.2.21", "7.3.16"]},
    {"kind": "referenced", "book": 7,
     "detail": "Parian envoys bringing gifts to Medocus are pressed at Seuthes' dinner to give to Seuthes instead.",
     "refs": ["7.3.16"]}]}
  ```

- **Name index.** `Parium` (3) and `Parians` (1) leave `OPEN`; the stem Pari- reaches
  Parians by itself and nothing else in the text.
- **The line.** None: not a stage, no clue names it. Parium is 13.9 km from leg 62, the
  sail from Selymbria to Lampsacus. The episode VII.7 (`xenophon-sent-back`) already
  names it in its note.
- **Owner:** approve.

## Book I

### C5. Abydos

- **Text.** 1.1.5: a third army was being raised for Cyrus "in the Chersonese, over
  against Abydos", by Clearchus. Dakyns' note 3 to V.6 names Abydos too (Dercylidas as
  harmost there), not cited.
- **The army.** Named only. `referenced`.
- **Pleiades.** 501325 *Abydos*, 40.19421 N, 26.41131 E, precise (Barrington Directory:
  Maltepe). The other Abydos (756512) is in Egypt.
- **Proposed entry.**

  ```json
  {"id": "abydos", "name": "Abydos", "feature_type": "city",
   "modern": "Maltepe near Canakkale, Turkiye",
   "lat": 40.1942, "lon": 26.4113, "coord_confidence": "high", "route_sequence": null,
   "mentions": [{"kind": "referenced", "book": 1,
     "detail": "Clearchus raises Cyrus' third army in the Chersonese over against it.",
     "refs": ["1.1.5"]}]}
  ```

- **Name index.** `Abydos` (1) leaves `OPEN`.
- **The line.** None.
- **Owner:** approve.

### C6. Aspendus

- **Text.** 1.2.10: Epyaxa, Syennesis' queen, comes to Cyrus with "a bodyguard of
  Cilicians and Aspendians".
- **The army.** Named only; a body of troops from the city. `contingent_origin`, as
  Cilicia already has for the same passage.
- **Pleiades.** 638776 *Aspendos/Primoupolis*, 36.94037 N, 31.16970 E, precise (Barrington
  Directory: Belkis). No other Aspendos.
- **Proposed entry.**

  ```json
  {"id": "aspendus", "name": "Aspendus", "feature_type": "city",
   "modern": "Belkis, Antalya Province, Turkiye",
   "lat": 36.9404, "lon": 31.1697, "coord_confidence": "high", "route_sequence": null,
   "mentions": [{"kind": "contingent_origin", "book": 1,
     "detail": "Aspendians, with Cilicians, guard Epyaxa on her visit to Cyrus.",
     "refs": ["1.2.10"]}]}
  ```

- **Name index.** `Aspendians` (1) leaves `OPEN`; the stem Aspend- reaches it.
- **The line.** None. Aspendus is in Pamphylia, 72 km from the Pisidia label, 153 km
  from the march.
- **Owner:** approve.

### C7. Soli

- **Text.** 1.2.21: Tarsus is found deserted, its people gone with Syennesis to a
  stronghold in the hills, all but the tavern-keepers; "the sea-board inhabitants of
  Soli and Issi also remained".
- **The army.** At Tarsus, 37 km away; Soli named only. `referenced`.
- **Pleiades.** 648781 *Soloi/Pompeiopolis*, 36.74005 N, 34.53922 E, precise (Barrington
  Directory: Viranşehir). The other Soloi (707624) is on Cyprus; the text's is Cilician.
- **Proposed entry.**

  ```json
  {"id": "soli", "name": "Soli", "feature_type": "city",
   "modern": "Viransehir, Mersin Province, Turkiye",
   "lat": 36.7401, "lon": 34.5392, "coord_confidence": "high", "route_sequence": null,
   "mentions": [{"kind": "referenced", "book": 1,
     "detail": "Its seaboard people, like those of Issi, stay put when Tarsus empties before Cyrus.",
     "refs": ["1.2.21"]}]}
  ```

- **Name index.** `Soli` (1) leaves `OPEN`.
- **The line.** None.
- **Owner:** approve.

### C8. Tralles

- **Text.** 1.4.8: when Xenias and Pasion desert, Cyrus says he has "their children and
  wives safe under lock and key in Tralles", and will give them back.
- **The army.** Named only. `referenced`.
- **Pleiades.** 599987 *Tralles/Dia/Seleuceia ad Maeandrum/Kaisareia*, 37.85983 N,
  27.83460 E, precise (Barrington Directory: Aydın). The other record, 614866 *Tralleis
  (in Lydia)*, has no coordinates and its own note keeps it apart from the city at Aydın.
- **Proposed entry.**

  ```json
  {"id": "tralles", "name": "Tralles", "feature_type": "city",
   "modern": "Aydin, Turkiye",
   "lat": 37.8598, "lon": 27.8346, "coord_confidence": "high", "route_sequence": null,
   "mentions": [{"kind": "referenced", "book": 1,
     "detail": "Cyrus holds the deserters' wives and children there, and promises to give them back.",
     "refs": ["1.4.8"]}]}
  ```

- **Name index.** `Tralles` (1) leaves `OPEN`.
- **The line.** None.
- **Owner:** approve.

### C9. Phocaea

- **Text.** 1.10.1: in the plundering of Cyrus' camp the King takes "the Phocaean
  woman, who was a concubine of Cyrus, witty and beautiful"; the Milesian, the younger,
  escapes.
- **The army.** Named only. `person_origin`, as Miletus already has for the second
  concubine.
- **Pleiades.** 550823 *Phocaea*, 38.67030 N, 26.75656 E, precise (Barrington Directory:
  Foça).
- **Proposed entry.**

  ```json
  {"id": "phocaea", "name": "Phocaea", "feature_type": "city",
   "modern": "Foca, Izmir Province, Turkiye",
   "lat": 38.6703, "lon": 26.7566, "coord_confidence": "high", "route_sequence": null,
   "mentions": [{"kind": "person_origin", "book": 1,
     "detail": "Cyrus' concubine the Phocaean, witty and beautiful, taken when the King plunders the camp.",
     "person": "the Phocaean concubine of Cyrus", "refs": ["1.10.1"]}]}
  ```

  Her name (Aspasia, in Plutarch) is not Xenophon's and is left out.
- **Name index.** `Phocaean` (1) leaves `OPEN`; the stem Phocae- reaches it.
- **The line.** None.
- **Owner:** approve.

## Book IV

### C10. Argos

- **Text.** 4.2.13 (twice): Xenophon leaves "Archagoras, an Argive exile" with two
  Athenians to hold the first ridge; later "the Argive Archagoras" arrives in flight to
  say it is lost and Cephisodorus and Amphicrates are dead.
- **The army.** Named only. `person_origin`.
- **Pleiades.** 570106 *Argos*, 37.63087 N, 22.72043 E, precise (Barrington Directory:
  Argos). Eight other records share the name (an Argos in Macedonia, 491527; one in
  the Dodecanese, 599516; a queried one, 589708; five unlocated); the Argolid city is the one an "Argive" names.
- **Proposed entry.**

  ```json
  {"id": "argos", "name": "Argos", "alt_names": ["Argive"], "feature_type": "city",
   "modern": "Argos, Argolis, Greece",
   "lat": 37.6309, "lon": 22.7204, "coord_confidence": "high", "route_sequence": null,
   "mentions": [{"kind": "person_origin", "book": 4,
     "detail": "Archagoras, an Argive exile, holds the first ridge for Xenophon and brings word when it falls.",
     "person": "Archagoras", "refs": ["4.2.13"]}]}
  ```

- **Name index.** `Argive` (2) leaves `OPEN`. The stem rule leaves "Argos" whole (Arg-
  is too short), so "Argive" must be an `alt_name` (or `EXTRA`). The ship Argo stays in
  `IGNORE`: "Argos" does not reach it.
- **The line.** None.
- **Owner:** approve.

### C11. The Mardians

- **Text.** 4.3.1: across the Centrites, horse and foot hold the far bank: "Armenian and
  Mardian and Chaldaean mercenaries belonging to Orontas and Artuchas".
- **The army.** Met in arms at the crossing, but as hired troops: the text says nothing
  of where the Mardians live. `contingent_origin`, as the dataset gives Hyrcania for the
  Hyrcanian horse.
- **Pleiades.** Four records: 874589 *Mardoi?*, 38.83605 N, 44.11183 E, precise (BAtlas
  89 F1; Barrington Directory: "in plains of Saray; and in district of upper Kara Su to
  N?"), the Atlas's own query, east of Lake Van; 884114 *(A)Mardoi*, 36.36150 N,
  49.60819 E (BAtlas 90 D4), south of the Caspian; 828287 *Mardi* (near Tuapse?) and
  930214 *Mardoi* (BAtlas 94), both unlocated. Nothing in the text, the notes or
  `data/raw/` ties Xenophon's Mardians to any one of them; the record east of Van is
  the nearest to Orontas' Armenia, but choosing it would be our identification, and
  Barrington queries even the record.
- **If a source is found**, the entry would be:

  ```json
  {"id": "mardi", "name": "Country of the Mardi", "alt_names": ["Mardians"],
   "feature_type": "people/territory",
   "modern": "uncertain; Barrington places a Mardoi? in the Saray plain east of Lake Van, Turkiye",
   "lat": 38.8361, "lon": 44.1118, "coord_confidence": "region", "route_sequence": null,
   "mentions": [{"kind": "contingent_origin", "book": 4,
     "detail": "Mardian mercenaries of Orontas and Artuchas, with Armenians and Chaldaeans, hold the far bank of the Centrites.",
     "refs": ["4.3.1"]}]}
  ```

  A "mentioned" people label 182 km from the Carduchi, with no polygon.
- **Name index.** None until then; `Mardian` stays open, its note to say what is
  missing (a source placing Xenophon's Mardians). It would become a form by the stem
  Mard-.
- **The line.** None.
- **Owner:** needs a source.

### C12. Mount Oeta

- **Text.** 4.6.17: at the pass held by the Chalybes, Taochians and Phasianians,
  "Nicomachus the Oetean" leads light troops beside Aristonymus' hoplites to seize the
  heights by night and light watch-fires.
- **The army.** Named only. `person_origin`.
- **Pleiades.** 540968 *Oeta (mountain)*, 38.80438 N, 22.26920 E, precise (BAtlas 55 C3);
  the record: "a mountain range of southern Phthiotis and northern Phocis". No record for
  the Oetaeans as a people or for Oitaia as a district; the mountain is what their name
  means.
- **Proposed entry.**

  ```json
  {"id": "oeta", "name": "Mount Oeta", "alt_names": ["Oetean"], "feature_type": "mountain",
   "modern": "mountains of southern Phthiotis, Greece",
   "lat": 38.8044, "lon": 22.2692, "coord_confidence": "medium", "route_sequence": null,
   "mentions": [{"kind": "person_origin", "book": 4,
     "detail": "Nicomachus, an Oetean, leads light troops with Aristonymus to seize the heights by night.",
     "person": "Nicomachus", "refs": ["4.6.17"]}]}
  ```

  12 km from the Aenis label, the Aenianes' land beside Oeta.
- **Name index.** `Oetean` (1) leaves `OPEN`; it must be an `alt_name`, the stem rule
  keeping "Oeta" whole.
- **The line.** None.
- **Owner:** approve.

## Book V

### C13. Thurii

- **Text.** 5.1.1: at the council at Trapezus "the first speaker was Antileon of
  Thurii": tired of packing, marching and standing guard, he would sail home.
- **The army.** Named only. `person_origin`.
- **Pleiades.** 452457 *Sybaris/Thurii/Copia*, 39.71732 N, 16.49426 E, precise (Barrington
  Directory: Sibari/Copia).
- **Proposed entry.**

  ```json
  {"id": "thurii", "name": "Thurii", "feature_type": "city",
   "modern": "near Sibari, Calabria, Italy",
   "lat": 39.7173, "lon": 16.4943, "coord_confidence": "high", "route_sequence": null,
   "mentions": [{"kind": "person_origin", "book": 5,
     "detail": "Antileon of Thurii opens the council at Trapezus: weary of marching, he would sail home.",
     "person": "Antileon", "refs": ["5.1.1"]}]}
  ```

- **Name index.** `Thurii` (1) leaves `OPEN`.
- **The line.** None. Outside the map box (see above).
- **Owner:** approve.

### C14. Pellene

- **Text.** 5.2.12: at the stronghold of the Drilae the defenders leave their stockade,
  and "Agasias the Stymphalian and Philoxenus of Pellene" strip off their heavy arms and
  climb in first.
- **The army.** Named only. `person_origin`.
- **Pleiades.** 570576 *Pellene*, 38.04320 N, 22.54834 E, precise (Barrington Directory:
  Zugra), the Achaean city. Two others share the name: 570575 *Pellana* (names include
  Pellene) in Laconia, and 573434, a roughly placed Achaean village Strabo mentions. The text
  says only "of Pellene"; the Achaean city is the city of that name in the period, and
  the army's Achaeans are many, but the choice is ours, so it is said in the provenance.
- **Proposed entry.**

  ```json
  {"id": "pellene", "name": "Pellene", "feature_type": "city",
   "modern": "Zugra, Corinthia, Greece",
   "lat": 38.0432, "lon": 22.5483, "coord_confidence": "high", "route_sequence": null,
   "mentions": [{"kind": "person_origin", "book": 5,
     "detail": "Philoxenus of Pellene, with Agasias, is first into the Drilae's stronghold, his heavy arms laid aside.",
     "person": "Philoxenus", "refs": ["5.2.12"]}]}
  ```

- **Name index.** `Pellene` (1) leaves `OPEN`.
- **The line.** None.
- **Owner:** approve.

### C15. River Selinus at Scillus

- **Text.** 5.3.7: the plot Xenophon bought for Artemis at Scillus "had its own Selinus
  river flowing through it, just as at Ephesus the river Selinus flows past the temple
  of Artemis", with fish and mussels in both.
- **The army.** Named only, in Xenophon's digression on Scillus. `referenced` (Book V.3
  is the later digression, `places.json` `meta.notes`).
- **Pleiades.** 570659 *Selino(u)s (river near Krestena)*, 37.60052 N, 21.60811 E,
  precise (BAtlas 58 B2); the record: a left tributary of the Alpheius past Krestena and
  Makrisia, "ancient Skillous". The other Selinous records are other rivers and towns (in Sicily,
  Cilicia, elsewhere in Greece, and the Pergamene river, 550874 and 599931).
- **Proposed entry.**

  ```json
  {"id": "selinus_scillus", "name": "River Selinus (Scillus)", "feature_type": "river",
   "modern": "the stream past Krestena, Elis, Greece",
   "lat": 37.6005, "lon": 21.6081, "coord_confidence": "medium", "route_sequence": null,
   "mentions": [{"kind": "referenced", "book": 5,
     "detail": "Runs through Xenophon's plot for Artemis at Scillus, as its namesake runs past her temple at Ephesus.",
     "refs": ["5.3.7"]}]}
  ```

- **Name index.** The one difficulty. Both occurrences of "Selinus" stand in the same
  sentence and the same book, one for each river, so a form "Selinus" would link the
  Ephesian river to the Scillus one, and the per-book resolution of ambiguous forms
  cannot tell them apart. Proposed: `NOT_FORMS["selinus_scillus"] = {"Selinus"}`, and
  `Selinus` stays in `OPEN` with its note rewritten ("the Scillus river is in the
  dataset; the word names both rivers in one sentence, so it is not linked"). No word
  leaves `OPEN`.
- **The line.** None.
- **Owner:** approve (with the word left unlinked); decline if the owner would rather
  keep Scillus' river as detail of Scillus, as the open note foresaw.

### C16. River Selinus at Ephesus

- **Text.** 5.3.7, as above: the Selinus "flows past the temple of Artemis" at Ephesus.
- **The army.** Named only. `referenced` if added.
- **Pleiades.** No record for the Ephesian river. The nearest is 599932 *Selinousia
  (lake)*, 37.98685 N, 27.30432 E (Barrington Directory: Gebekilise Gölü), a wetland by
  Ephesus that Strabo names; it is not the river and lends it no point. The Pergamene
  Selinous (550874, 599931) is another river. No coordinate by an allowed method.
- **Proposed.** Nothing as a place. The fact can live where it is, in Ephesus' existing
  `referenced` mention (5.3.3, 5.3.7), whose detail already speaks of the temple and of
  Scillus' copy of it.
- **Name index.** Follows C15.
- **The line.** None.
- **Owner:** needs a source.

### C17. Mount Pholoe

- **Text.** 5.3.7: for Xenophon's festival the game is taken "partly from the sacred
  district itself, partly from Pholoe (5)": pigs, gazelles and stags. Dakyns' note 5,
  not cited: a mountain north of the Alpheus, an offshoot of Erymanthus.
- **The army.** Named only, in the digression. `referenced`.
- **Pleiades.** 570607 *Pholoe (mountain)*, 37.73050 N, 21.74574 E, precise (BAtlas 58 B2).
  573457 *Pholoe* is an unlocated settlement.
- **Proposed entry.**

  ```json
  {"id": "pholoe", "name": "Mount Pholoe", "feature_type": "mountain",
   "modern": "upland north of the Alpheus, Elis, Greece",
   "lat": 37.7305, "lon": 21.7457, "coord_confidence": "medium", "route_sequence": null,
   "mentions": [{"kind": "referenced", "book": 5,
     "detail": "Some of the game for Xenophon's festival of Artemis at Scillus is hunted there.",
     "refs": ["5.3.7"]}]}
  ```

- **Name index.** `Pholoe` (1) leaves `OPEN`.
- **The line.** None.
- **Owner:** approve.

### The Pontic rivers (C18 to C21): what they share

- **Text.** Two passages name all four.
  - 5.6.4 and 5.6.9: Hecatonymus of Sinope, arguing for the sea, says that beyond the
    mountains and the plain the army would meet rivers: "First the Thermodon, three
    hundred feet broad", then the Iris, as broad, "and thirdly, the Halys, at least two
    furlongs broad, which you could not possibly cross without vessels"; "in the same
    way too the Parthenius is impassable", which follows the Halys. The marginal 9
    stands on the Parthenius' line, so the first three are cited 5.6.4, the mark in
    force (sections 5 to 8 are not printed in the Gutenberg file), and the Parthenius
    5.6.9; the Halys is named in both.
  - 6.2.1: sailing from Harmene to Heraclea the fleet sights Jason's beach "and then the
    mouths of the rivers, first the Thermodon, then the Iris, then the Halys, and next
    to it the Parthenius". Dakyns' note 1 to VI.2 (not cited, but the reason for the
    `ref_note`): Hug and other commentators hold the passage spurious, since Jason's
    beach and the first three rivers lie between Cotyora and Sinope, that is, on the
    voyage of 6.1.11 (leg 51), not on this one (leg 53).
  - 7.5.14 has a Thermodon too, but in Dakyns' note 4 to VII.5 on the Salmydessian
    coast, which the parser left in the body (`docs/STATUS.md`, "To do"); never cited.
- **The army.** Never on them. Hecatonymus' land route was not taken; at sea the fleet
  sighted the mouths. `referenced` for the speech, `route_nearby` for the voyage
  ("seen", `docs/DATA.md`).
- **The point.** The dataset gives a river the coordinate of the crossing or confluence
  described. Here what is described is the mouth (6.2.1), and the crossing of the speech
  is hypothetical. Pleiades' points for the Thermodon (Terme) and the Parthenius
  (Bartın) are near their lower courses; those for the Iris and the Halys are the
  centres of boxes spanning the whole course, 112 km and 220 km from the sail line. Proposed: the
  Pleiades point in every case, `medium` (identification agreed, point approximate),
  since it is the only coordinate the allowed methods give. A question for the owner:
  the mouths could be taken from the basemap's own Natural Earth lines (the Kızılırmak
  ends at 41.646 N, 35.915 E; the Yeşilırmak reaches the sea, under the name Natural
  Earth gives its whole line, "Kelkit", at 41.366 N, 36.661 E), but a river line is not
  one of the three methods `reconstructions.json`'s rule allows (an author's figures, a
  name in a gazetteer, a georeferenced public-domain map), so that would be a new rule.
- **The legs.** Clues name them on two legs: leg 51's (Cotyora to Sinope, by sea)
  "Hecatonymus' argument for going by sea: … the Thermodon, Iris, Halys and Parthenius
  uncrossable without boats" (5.6.9), and leg 53's (Harmene to Heraclea, by sea) "past
  Jason's beach and the mouths of the Thermodon, Iris, Halys and Parthenius" (6.2.1).
  Both legs are `sail` with a coast corridor; adding the rivers changes neither. A note
  on leg 53 in `LEGS` citing Dakyns' note would make the misplacement explicit there; it
  is offered, not needed. The episode VI.5 (`jasons-beach-river-mouths`, leg 53 at 0.5,
  `low`) already says so in its location note.

### C18. River Thermodon

- **Pleiades.** 857352 *Thermodon (river)*, 41.20517 N, 36.97558 E, precise (BAtlas 87 B3;
  Barrington Directory: Terme Çay); box about 7 by 3 km by the mouth. 543884 is the
  Boeotian Thermodon, unlocated.
- **Proposed entry.**

  ```json
  {"id": "thermodon_river", "name": "River Thermodon", "feature_type": "river",
   "modern": "Terme Cayi, Samsun Province, Turkiye",
   "lat": 41.2052, "lon": 36.9756, "coord_confidence": "medium", "route_sequence": null,
   "mentions": [
    {"kind": "referenced", "book": 5,
     "detail": "First of the rivers that Hecatonymus says bar the land route, about three hundred feet broad.",
     "refs": ["5.6.4"]},
    {"kind": "route_nearby", "book": 6,
     "detail": "Its mouth is sighted from the fleet on the way to Heraclea.",
     "refs": ["6.2.1"],
     "ref_note": "Dakyns' note: the passage is suspected; the Thermodon, Iris and Halys lie between Cotyora and Sinope, passed on the voyage of 6.1.11."}]}
  ```

  36.9 km from leg 51's line, the voyage that did pass it.
- **Name index.** `Thermodon` (3, the one in Dakyns' displaced note among them) leaves
  `OPEN`.
- **Owner:** approve.

### C19. River Iris

- **Pleiades.** 857171 *Iris (river)*, 40.58386 N, 36.55682 E, precise (BAtlas 87 A4;
  Barrington Directory: Yeşil Irmak); box 35.7–37.8° E, 40.1–41.4° N, the whole course.
- **Proposed entry.**

  ```json
  {"id": "iris_river", "name": "River Iris", "feature_type": "river",
   "modern": "Yesilirmak, Turkiye",
   "lat": 40.5839, "lon": 36.5568, "coord_confidence": "medium", "route_sequence": null,
   "mentions": [
    {"kind": "referenced", "book": 5,
     "detail": "Second of Hecatonymus' rivers, as broad as the Thermodon.",
     "refs": ["5.6.4"]},
    {"kind": "route_nearby", "book": 6,
     "detail": "Its mouth is sighted from the fleet on the way to Heraclea.",
     "refs": ["6.2.1"],
     "ref_note": "Dakyns' note: the passage is suspected; the Thermodon, Iris and Halys lie between Cotyora and Sinope, passed on the voyage of 6.1.11."}]}
  ```

- **Name index.** `Iris` (2) leaves `OPEN`.
- **Owner:** approve (the point question above open).

### C20. River Halys

- **Pleiades.** 857148 *Halys (river)*, 39.92472 N, 35.16856 E, precise (BAtlas 87 A3;
  Barrington Directory: Kızıl Irmak); box 33.4–38.4° E, 38.7–41.7° N, the whole course.
- **Proposed entry.**

  ```json
  {"id": "halys_river", "name": "River Halys", "feature_type": "river",
   "modern": "Kizilirmak, Turkiye",
   "lat": 39.9247, "lon": 35.1686, "coord_confidence": "medium", "route_sequence": null,
   "mentions": [
    {"kind": "referenced", "book": 5,
     "detail": "Third of Hecatonymus' rivers, two stades broad at least and not to be crossed without boats.",
     "refs": ["5.6.4", "5.6.9"]},
    {"kind": "route_nearby", "book": 6,
     "detail": "Its mouth is sighted from the fleet on the way to Heraclea.",
     "refs": ["6.2.1"],
     "ref_note": "Dakyns' note: the passage is suspected; the Thermodon, Iris and Halys lie between Cotyora and Sinope, passed on the voyage of 6.1.11."}]}
  ```

- **Name index.** `Halys` (3) leaves `OPEN`.
- **Owner:** approve (the point question above open).

### C21. River Parthenius

- **Pleiades.** 845036 *Parthenios (river)*, 41.63082 N, 32.31171 E, precise (BAtlas 86 C2;
  Barrington Directory: Bartın Su); box by the lower course. 609495 *Parthenios* (39.75 N,
  30.75 E, rough) is an inland namesake. The Mysian Parthenium of 7.8 is another
  place, kept apart already by `NOT_FORMS["parthenium"]`.
- **Proposed entry.**

  ```json
  {"id": "parthenius_river", "name": "River Parthenius", "feature_type": "river",
   "modern": "Bartin Cayi, Bartin Province, Turkiye",
   "lat": 41.6308, "lon": 32.3117, "coord_confidence": "medium", "route_sequence": null,
   "mentions": [
    {"kind": "referenced", "book": 5,
     "detail": "Beyond the Halys, and as impassable, says Hecatonymus.",
     "refs": ["5.6.9"]},
    {"kind": "route_nearby", "book": 6,
     "detail": "The last river mouth the fleet passes before Heraclea.",
     "refs": ["6.2.1"],
     "ref_note": "Dakyns' note: the passage is suspected by Hug and others; of its rivers only the Parthenius lies on this voyage."}]}
  ```

  38.6 km from leg 53's line.
- **Name index.** `Parthenius` (2) leaves `OPEN`; `NOT_FORMS["parthenium"]` stays, and
  now does real work.
- **Owner:** approve.

## Book VI

### C22. River Lycus

- **Text.** 6.2.1: at Heraclea, after the Heracleots' gifts, "through the flat country
  here flows the Lycus river, as it is called, about two hundred feet in breadth".
- **The army.** At Heraclea, in that flat country; the text does not say it crossed the
  river. `route_nearby`.
- **Pleiades.** 845006 *Lykos (river)*, 41.24887 N, 31.53074 E, precise (BAtlas 86 B2;
  Barrington Directory: Gülüç Çayı); the record: empties into the Black Sea near
  Heraclea Pontica. Ten other Lykos records are other rivers (the Pontic Kelkit,
  the Great Zab, the Maeander's tributary and the rest).
- **Proposed entry.**

  ```json
  {"id": "lycus_river", "name": "River Lycus", "feature_type": "river",
   "modern": "Gulunc Cayi near Karadeniz Eregli, Turkiye",
   "lat": 41.2489, "lon": 31.5307, "coord_confidence": "medium", "route_sequence": null,
   "mentions": [{"kind": "route_nearby", "book": 6,
     "detail": "Flows, about two hundred feet broad, through the flat country of Heraclea where the army lay.",
     "refs": ["6.2.1"]}]}
  ```

- **Name index.** `Lycus` (1) leaves `OPEN`. The stem rule keeps "Lycus" whole (Lyc- is
  too short), so it does not reach Lycius, Lycon or the Lycaea in `IGNORE`.
- **The line.** None: no clue names it. 10.5 km from Heraclea and 9.4 km from leg 55's
  line (the Acherusian Chersonese to Calpe), which runs west, away from it.
- **Owner:** approve.

### C23. The Mariandyni

- **Text.** 6.2.1: Heraclea, "a Hellenic city and a colony of the Megarians, situated in
  the territory of the Mariandynians".
- **The army.** Lay at Heraclea, in their territory. `route`, which makes the people
  "encountered" by `common.prominence` and its label drawn at full weight at every zoom,
  like the Tibareni or the Thynians.
- **Pleiades.** 845013 *Mariandynoi*, 41.00352 N, 31.44137 E, precise (BAtlas 86 A3;
  Barrington Directory: "between Sangarius and Billaios fll."). 845014 *Mariandynus
  Sinus* is the gulf.
- **Proposed entry.**

  ```json
  {"id": "mariandyni", "name": "Country of the Mariandyni", "alt_names": ["Mariandynians"],
   "feature_type": "people/territory",
   "modern": "between the Sakarya and the Billaios (Filyos), around Karadeniz Eregli, Turkiye",
   "lat": 41.0035, "lon": 31.4414, "coord_confidence": "region", "route_sequence": null,
   "mentions": [{"kind": "route", "book": 6,
     "detail": "Heraclea, where the army comes to anchor, lies in their territory.",
     "refs": ["6.2.1"]}]}
  ```

  A label, 31.5 km south of Heraclea; no polygon (none is argued, and
  `areas.json` gains nothing). The SVG places its labels once at build time (all 50
  placed today): a 51st on that coast should be checked when built.
- **Name index.** `Mariandynians` (1) leaves `OPEN`.
- **The line.** None: not a stage (Heraclea is the stage), and no clue names it.
- **Owner:** approve.

## Book VII

### C24. Cyzicus

- **Text.** 7.2.3: "Anaxibius, while prosecuting his voyage from Byzantium, was met at
  Cyzicus by Aristarchus", the new governor; a new admiral is on his way.
- **The army.** Named only. `referenced`.
- **Pleiades.** 511218 *Cyzicus*, 40.38556 N, 27.88319 E, precise (Barrington Directory:
  Belkiz Kale). Ainsworth 1844, p. 227: "represented by the ruins of Bal Kiz".
- **Proposed entry.**

  ```json
  {"id": "cyzicus", "name": "Cyzicus", "feature_type": "city",
   "modern": "Belkiz Kale, Balikesir Province, Turkiye",
   "lat": 40.3856, "lon": 27.8832, "coord_confidence": "high", "route_sequence": null,
   "mentions": [{"kind": "referenced", "book": 7,
     "detail": "Anaxibius, sailing from Byzantium, meets Aristarchus, the new governor, there.",
     "refs": ["7.2.3"]}]}
  ```

- **Name index.** `Cyzicus` (1) leaves `OPEN`.
- **The line.** None.
- **Owner:** approve.

### C25. Bisanthe

- **Text.**
  - 7.2.34: at the pact in his tower Seuthes promises Xenophon his daughter and "Bisanthe
    as a dwelling-place, which is the fairest of all my possessions on the seaboard".
  - 7.5.1: until the quarrel over pay Seuthes had often spoken of handing over
    "Bisanthe, Ganos, and Neontichos"; from then on never.
  - Dakyns' notes (not cited): note 1 to VII.1 (the Sacred Mountain runs "from Bisanthe
    (Rhodosto)"), note 5 to VII.2 (a Samian colony, Thracian name Rhaedestus, now
    Rodosto), note 2 to VII.5.
- **The army.** Never there. `referenced`.
- **Pleiades.** 511187 *Bisanthe/Rhaidestos*, 40.97841 N, 27.50802 E, precise (Barrington
  Directory: Tekirdağ). 507377 *Bisanthe* is unlocated.
- **Proposed entry.**

  ```json
  {"id": "bisanthe", "name": "Bisanthe", "alt_names": ["Rhaedestus"], "feature_type": "city",
   "modern": "Tekirdag, Turkiye",
   "lat": 40.9784, "lon": 27.5080, "coord_confidence": "high", "route_sequence": null,
   "mentions": [{"kind": "referenced", "book": 7,
     "detail": "The finest of Seuthes' seaboard places, promised to Xenophon as his home and then never named again.",
     "refs": ["7.2.34", "7.5.1"]}]}
  ```

  Rhaedestus is Dakyns' own form in his note; "Rhaedestus" does not occur in the body.
- **Name index.** `Bisanthe` (2) leaves `OPEN`.
- **The line.** None. 17.2 km from leg 62's sail line.
- **Owner:** approve.

### C26. Macistus

- **Text.** 7.4.12: in the night attack on the villages, "Silanus, a Macistian (2), a
  youth of some eighteen years" sounds the trumpet and Xenophon's men leap out of the
  burning house. Dakyns' note 2, not cited: "Of Macistus, a town in the Triphylia near
  Scillus." (Not the Ambraciot seer Silanus of Books V and VI.)
- **The army.** Named only. `person_origin`.
- **Pleiades.** 570453 *Makistos*, 37.60439 N, 21.67552 E, precise (BAtlas 58 B2;
  Barrington Directory: Skilloundia/Mazi).
- **Proposed entry.**

  ```json
  {"id": "macistus", "name": "Macistus", "feature_type": "city",
   "modern": "near Mazi (Skillountia), Elis, Greece",
   "lat": 37.6044, "lon": 21.6755, "coord_confidence": "medium", "route_sequence": null,
   "mentions": [{"kind": "person_origin", "book": 7,
     "detail": "Silanus, a Macistian of about eighteen, sounds the trumpet for the sortie from the burning house.",
     "person": "Silanus", "refs": ["7.4.12"]}]}
  ```

  `medium`: the site is the Atlas's identification at a modern village, not an excavated
  city. 3.6 km from the dataset's Scillus.
- **Name index.** `Macistian` (1) leaves `OPEN`; the stem Macist- reaches it.
- **The line.** None.
- **Owner:** approve.

### C27. Locris

- **Text.** 7.4.18: Thynian javelins wound two captains, "Hieronymus, an Euodean (3), and
  Theogenes, a Locrian".
- **The army.** Named only. `person_origin` if added.
- **Pleiades.** No record named Locris alone. 540918 *Locris Opuntia* (38.68431 N,
  22.97753 E) and 540917 *Locris Epiknemidia* (38.74571 N, 22.79281 E), both precise;
  540919 *Locris Ozolia*, unlocated; and in Italy 452369 *Lokroi Epizephyrioi*. The text
  does not say which Locris Theogenes came from, and no note or source in `data/raw/`
  does; picking one, or inventing a point between them, would be ours.
- **Proposed.** Nothing until a source says which. `Locrian` stays open, its note saying
  that.
- **The line.** None.
- **Owner:** needs a source.

### C28. Ganos

- **Text.** 7.5.1: one of the three places, "Bisanthe, Ganos, and Neontichos (2)", that
  Seuthes had spoken of handing over and now never mentions, Heracleides having warned
  him against giving fortified towns to a man with an army. Dakyns' note 2, not cited:
  Ganos, "a little lower down the coast", with Neontichos once belonged to Alcibiades.
- **The army.** Never there. `referenced`.
- **Pleiades.** 511415 *Serreion Teichos/Ganos*, 40.75054 N, 27.32435 E, precise
  (Barrington Directory: Ganos); the record: near modern Ganos.
- **Proposed entry.**

  ```json
  {"id": "ganos", "name": "Ganos", "feature_type": "town",
   "modern": "Ganos, Tekirdag Province, Turkiye",
   "lat": 40.7505, "lon": 27.3244, "coord_confidence": "high", "route_sequence": null,
   "mentions": [{"kind": "referenced", "book": 7,
     "detail": "One of the three seaboard forts Seuthes had promised Xenophon and now never names.",
     "refs": ["7.5.1"]}]}
  ```

- **Name index.** `Ganos` (1) leaves `OPEN`.
- **The line.** None.
- **Owner:** approve.

### C29. Neontichos

- **Text.** 7.5.1, as for Ganos.
- **The army.** Never there. `referenced`.
- **Pleiades.** 511334 *Neon Teichos*, 41.01792 N, 27.82453 E, precise (BAtlas 52 B2;
  Barrington Directory: "Servili?", the Atlas's query). The two other records are not
  Thracian: 550773 *Neonteichos* in Aeolis and 828295 *Neon Teichos* east of Azov.
  Pleiades' point lies 12 km west of Perinthus, east of Bisanthe, where Dakyns' note
  seems to put it below Ganos; the note is loose and the Atlas is the citable source.
- **Proposed entry.**

  ```json
  {"id": "neontichos", "name": "Neontichos", "feature_type": "town",
   "modern": "uncertain, Propontis coast west of Marmara Ereglisi, Turkiye",
   "lat": 41.0179, "lon": 27.8245, "coord_confidence": "medium", "route_sequence": null,
   "mentions": [{"kind": "referenced", "book": 7,
     "detail": "One of the three seaboard forts Seuthes had promised Xenophon and now never names.",
     "refs": ["7.5.1"]}]}
  ```

  `medium` for the Atlas's query mark.
- **Name index.** `Neontichos` (1) leaves `OPEN`.
- **The line.** None.
- **Owner:** approve.

### C30. The Lyceum

*Since 2026-11-05 the text reads "Lyceum", as the 1890 print does (`docs/COLLATION.md`); "Lycium" was the Gutenberg file's.*

- **Text.** 7.8.1: Eucleides the seer is "the son of Cleagoras, who painted 'the dreams
  (1)' in the Lycium". Dakyns' note 1 discusses the reading (dreams or frescoes), not
  the place.
- **The army.** Named only. `referenced` if added.
- **Pleiades.** 122572945 *Lyceum*, 37.97403 N, 23.74337 E, precise (a box of 100 by
  120 m); the record: the sanctuary of Apollo Lyceios in Athens.
- **Why decline.** A site within a city, 0.8 km from the dataset's Athens point, below the
  scale of either map, where it would only sit on top of Athens; and a place whose one
  mention concerns a painter's father. If added anyway, as `{"id": "lyceum", "name":
  "Lyceum", "alt_names": ["Lycium"], "feature_type": "sanctuary", "modern": "Athens,
  Greece", "lat": 37.9740, "lon": 23.7434, "coord_confidence": "high", …}` with a
  `referenced` mention at 7.8.1, the stem Lyci- of "Lycium" would also claim **Lycius**,
  the cavalry commander in `IGNORE`, and the build refuses a word that is both: a
  `NOT_FORMS["lyceum"] = {"Lycius"}` would be needed.
- **The alternative the open note offers.** `Lycium` as a form of Athens through
  `EXTRA["athens"]` (forms in `EXTRA` make no stems, so no clash), linking the word to
  Athens on the text page with no new place. Then `Lycium` leaves `OPEN`.
- **The line.** None.
- **Owner:** decline (as a place; the Athens form is the owner's choice).

## Not among the 30

The other open words of `docs/NAME_REPORT.md` are not places the dataset lacks in the
same sense and are left to their notes: Hellas and its ethnics, Asia and Europe (a
question of continent-scale labels); the Chaldaeans (whether they are the Chalybes);
"Jason's beach" (6.2.1, in the passage Dakyns' note marks as suspected; Pleiades 857168
*Iasonion (promuntory)*, 41.1364 N, 37.6829 E, would be its point if the owner wants
it, on the stretch between Cotyora and Sinope where the note puts it); and "Euodean"
(7.4.18, a reading Dakyns' note 3 doubts).

## Counts

| | now | if every recommendation is taken |
| --- | --- | --- |
| named places | 169 | 195 |
| stages, legs | 97, 73 | 98, 74 |
| peoples and nations | 50 (24 encountered) | 51 (25 encountered) |
| river places with no line (build warnings) | 5 | 12 |
| mentions | 234 | 265 |
| open questions in the report | 42 | 16 |
| words leaving `OPEN` for forms | | 26 |
| occurrences newly linked in the text | | about 36 |

The "now" column is `python3 scripts/build.py --check` on `master` at 82c8b9f. The
mention count adds, by proposal: C4 and C18 to C21 two each, the other 21 approved
proposals one each (31). The river warnings now are the Marsyas, the Carsus, the Dardas,
the Mascas and the Physcus.
