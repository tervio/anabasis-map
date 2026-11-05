# Sources for the questions that wait on one

Wave 12, side task F (`docs/ROADMAP.md`, "Wave 12: research for the first revision, in
the cloud"): sources for the questions that wait on one, and the georeferencing pilot
for H. Every item is written up as a proposal for the owner, in the form of
`docs/CORRECTIONS.md`. Each proposal says what stands now, what is proposed, the
sources with page or passage, the confidence and what the change would do to the line,
and ends with one line for the owner: approve, decline, or needs a source.

**Nothing in `data/`, `scripts/`, `src/` or `dist/` is changed by this document**,
except three new files under `data/raw/` for the sources it cites (their rows for
`data/raw/README.md` are at the end, not in that file). `docs/STATUS.md`,
`docs/DECISIONS.md` and `docs/CHANGES.md` are not touched; the local session folds the
record in on merge.

Compiled 2026-11-04 in a cloud session.

## Summary

| # | item | proposal | effect on the line | for the owner |
| --- | --- | --- | --- | --- |
| F1a | villages of Parysatis (b1′) | move to Tall ‘Allūs (GeoNames 417355), the mound on the left bank that agrees with both of Ainsworth's distances for his Tel Kunus / Tel Geloos | with F1b: two parasang flags cleared (2.79 → 5.59, 10.51 → 6.24 km/p) | approve with F1b, `low` |
| F1b | Caenae (b1′) | move to Senn (Pleiades 894088), Ainsworth's and Rennell's Caenae | as F1a; alone, it does not help (b1′) | approve with F1a |
| F1c | the pilot for H | **blocked**: no scan of Lynch's or Rich's map could be reached from the cloud | — | the owner decides where H runs |
| F2a | the Chalybes on the route (b2c) | no source puts them on the dataset's route; Paradeisopoulos' Khaldians now have a coordinate (Zivin), 148 km east | none | needs a source |
| F2b | splitting `chalybes` | split off the Pontic Chalybes of 5.5.1 as a label at Pleiades 857083 | none (a label, not a stage) | approve, or decline to keep one people |
| F3 | finer coast at Perinthus and Selymbria (b5a) | GSHHG 2.3.6 full resolution (LGPL) as the land source of the mask: both on land; Thebe plain then 0.36 km at sea | 14 coastal legs and 4 branches move by at most 5.5 km; no confidence changes | approve as a Wave 7 change, knowing the knock-on |
| F4a | the Mardians (C11) | the Greek is Μάρδοι; no readable source places Xenophon's | — | needs a source |
| F4b | the Selinus at Ephesus (C16) | no record, no point | — | needs a source |
| F4c | Locris (C27) | the Greek is Λοκρόν, no qualifier; no source says which Locris | — | needs a source |
| F5a | Thapsacus (735 km from Pleiades) | the point stays; its `modern` is corrected (it is not at Dibsi Faraj); two sourced alternatives (Sura, El Dar). Dibsi Faraj itself would clear two flags but has no readable source | none (if only the alternatives and the wording are taken) | approve the alternatives and the wording; Dibsi Faraj needs a source |
| F5b | Gymnias (127 km from Pleiades) | the point stays (Bayburt is the conventional view, cited at second hand); three sourced alternatives (Erzurum, Comasour, Gyumri) | none | approve |
| F5c | Charmande (55 km from Hit) | move to Hit (Pleiades 894008), as Ainsworth and Rennell both identify it | none (not a stage) | approve |

Side finding for the local session (not proposed): Ainsworth's Zab ferry "Kelek Yezidi",
about thirty miles above the mouth, matches GeoNames 96833 Xebat (Aski Kalak); see the end.

## How this was done

- **The network.** This cloud session's proxy answers only GitHub
  (`raw.githubusercontent.com`, `api.github.com`), PyPI (`pypi.org`,
  `files.pythonhosted.org`), conda (`conda.anaconda.org`) and the S3 and GCS front
  doors. It refuses with 403 every host that holds a scan or a gazetteer page:
  `archive.org` and its `ia*.us.archive.org`, `web.archive.org` and
  `scholar.archive.org` hosts; `commons.wikimedia.org`, `upload.wikimedia.org`,
  `en.wikipedia.org`, `en.wikisource.org`, `www.wikidata.org`; `www.bl.uk`,
  `babel.hathitrust.org`, `books.google.com`, `books.googleusercontent.com`,
  `gallica.bnf.fr`, `www.loc.gov`, `tile.loc.gov`, `www.davidrumsey.com`,
  `www.oldmapsonline.org`, `collections.leventhalmap.org`, `www.digitale-sammlungen.de`,
  `digi.ub.uni-heidelberg.de`, `www.e-rara.ch`, `iiif.bodleian.ox.ac.uk`,
  `live.staticflickr.com` (the BL's Flickr images), `api.europeana.eu`; and, for the
  coast, `www.soest.hawaii.edu` and `www.ngdc.noaa.gov`, as in Wave 10. The owner can
  allow hosts in the cloud environment's network settings (Allowed domains); until
  then, finding scans is a local task.
- **The gazetteers.** GeoNames through the committed extract
  (`data/raw/geonames_box.tsv.gz`, `scripts/geonames_lookup.py`); Pleiades `places.csv`
  and `names.csv` from the GitHub mirror (`isawnyu/pleiades-datasets`, main), read
  2026-11-04; Natural Earth 10m land v5.1.2 from its mirror, for comparison only. A
  GeoNames match is taken only where its province and its distance from the place the
  author describes agree, and each match below says both.
- **Distances** are haversine kilometres. Distances along the Tigris are along its
  HydroRIVERS stem (`data/raw/hydrorivers_v10_box.geojson.gz`), traced reach by reach
  down `NEXT_DOWN` from Mosul: river kilometres, meanders included.
- **The runs.** `scripts/infer_route.py` on scratch copies of the repository outside it,
  never committed, in a fresh virtual environment with the packages pip resolved on
  2026-11-04: Python 3.13.18, numpy 2.5.4, scipy 1.18.1, tifffile 2026.10.15, shapely
  2.2.0, Pillow 13.0.0 (the committed `route.json`: Python 3.12.3, numpy 2.5.3, scipy
  1.18.1, tifffile 2026.9.20, shapely 2.1.2, Pillow 12.3.0). **Baseline:** an unchanged
  run reproduced the committed `data/route.json` exactly (every leg's points, the
  stages, the counts), apart from `meta.run`, `meta.seconds`, `meta.versions` and the
  per-leg seconds; 1.7 minutes. Every "before" below is the committed file. Each
  scenario is a full run, since the parasang diagnostic is measured between markers
  along the whole line. The tables list only legs whose path changed by more than
  0.1 km or whose figures changed by more than 0.02 km a parasang or in their flag;
  the other differences are the 0.1 km rounding of `km_along`. The flag range is
  4.5–6.5 km a parasang and the disagreeing range outside 2.5–8 (`meta.parameters`).
  No scenario made a march path touch water or left a leg unroutable, and no leg's
  confidence changed in any scenario.
- **The build** (`python3 scripts/build.py`) was run twice on this branch with the three
  new raw files in place: it passes, and neither run changes a generated file.
- **The Greek and Brownson** were read by standard section in the Perseus files, now
  committed (`data/raw/perseus_xenophon_anabasis_grc2.xml.gz`, Marchant's OCT; and
  `perseus_xenophon_anabasis_eng2.xml.gz`, Brownson's Loeb, the same file Wave 10 read: SHA-256
  f4c88203…). Perseus numbers the sections in the Greek way, which is sometimes one
  off the mark the dataset cites (4.3.4 here is the dataset's 4.3.1, 5.3.8 its 5.3.7,
  2.4.28 the second half of its 2.4.27); both are given.

## F1. The villages of Parysatis and Caenae (b1′), and the pilot for H

### What stands

- `villages_of_parysatis` 34.2 N, 44.0 E, `low`, "uncertain, middle Tigris" (provenance:
  `stage_count`); `caenae` 34.5 N, 43.9 E, `low` (`stage_count`).
- Leg 34 Opis → villages: the six desert stages, thirty parasangs of 2.4.27 run at
  **2.79 km a parasang, flagged** (83.8 km). Leg 36 Caenae → Zapatas, with leg 35: the
  four stages, twenty parasangs of 2.4.27 (Brownson 2.4.28) from the villages to the
  Zapatas run at **10.51 km a parasang, flagged and disagreeing** (210.2 km), since b1
  put the Zapatas at the Great Zab's mouth.
- `data/reconstructions.json`: Ainsworth p. 117 note (Tel Kunus on Lynch's map, Tel
  Geloos on Rich's; no waypoint because neither gazetteer then allowed had it);
  Ainsworth p. 118 and Rennell pp. 129–131 waypoints for Caenae at Senn (Pleiades
  894088), 91.8 km from the dataset's point.

### What the sources say

- **Ainsworth p. 117:** from Opis at the Adhem (Adhaim) mouth, "six days' march thirty
  parasangs (ninety miles)", and the villages "would, both in Lynch's and in Rich's maps,
  fall pretty nearly at the position marked as Tel Kunus, in the first, and Tel Geloos
  in the second".
- **Ainsworth p. 118:** "A long march of from eighteen to twenty miles from Tel Kunus
  would have brought the Greeks to a point where Coenae would have been opposite to
  them, supposing that place to be represented by the existing mounds and ruins called
  Senn."
- **Ainsworth p. 119**, the same figure again: "The distance of eighteen to twenty miles
  traversed from the villages of Parysatis to opposite Coenae".
- **The text**, 2.4.27–28: the march has the Tigris on the left, so the villages lie on
  the left (east) bank, and Caenae across the river.
- Ainsworth counts three miles to the parasang ("thirty parasangs (ninety miles)"); his
  miles are taken as statute miles.

### The maps: the pilot for H

- **Wanted:** Lynch's survey of the Tigris (the Indian Navy sheets of H. B. Lynch and
  his colleagues, before 1844, since Ainsworth used them) and the map in C. J. Rich,
  *Narrative of a Residence in Koordistan* (1836), both public domain.
- **Found:** nothing. Every host that holds such scans refused the connection (the list
  under "How this was done"). No GitHub, PyPI or conda package carries either map. So
  no sheet was found, none could be measured, and there was nothing to georeference.
- **What the pilot took:** about twenty minutes to establish that no route to a scan
  exists from this environment. The resolution, the control points, the fit and the
  hours of a georeferencing remain unmeasured; that is still what H needs to know.
- **For the owner:** H cannot run in a cloud session with this network policy. It needs
  either the local session, or a cloud environment with `archive.org`, its
  `ia*.us.archive.org` download hosts, `commons.wikimedia.org` and
  `upload.wikimedia.org` (and `www.bl.uk` for the India Office survey sheets) added to
  its allowed domains. The first step there is the same as here: find Lynch's sheet of
  the Tigris between Tekrit and the Zab and Rich's map, and read off Tel Kunus and Tel
  Geloos. That is also what would raise F1a above `low`.

### GeoNames instead of the sheet

Searches of the extract for Kunus (`k[aou]n+[ou]s`, `[kqg][aoeu]n+[aoeiu]s`) and for
Geloos (`[gj]h?[ae]l+[ou]+s`, `al+u+s`) within 120–150 km of 35.0 N, 43.6 E:

- No Kunus. The nearest similar names are Tall al Kanīsah (94885, 34.6167 N, 43.7333 E,
  "the mound of the church"), 66 km from Senn, too far for an 18–20 mile march; and
  Qaryat Kan‘ūş (96668, "Ganus"), 79 km away, north of the Zab on the right bank. Neither
  is taken.
- **Geloos: GeoNames 417355 Tall ‘Allūs**, T.HLL (a hill or mound), IQ-18 (Salah
  ad-Din), 34.9314 N, 43.6258 E, 8 km east of the Tigris, on the left bank.
  - Distances:

    | from | to Tall ‘Allūs | Ainsworth's figure |
    | --- | --- | --- |
    | Senn, straight | 37.7 km (23 mi) | 18–20 mi |
    | the Adhaim mouth, straight | 120.1 km (75 mi) | 90 mi by the march |
    | Ainsworth's 19 miles laid down the Tigris stem from Senn: 35.064 N, 43.544 E | 16.5 km | |
    | his 90 miles laid up the stem from the Adhaim mouth: 34.750 N, 43.635 E | 20.2 km | |

    The two figures laid along the river disagree by 35 km. River kilometres run longer
    than a march, since the stem meanders: from the Adhaim mouth to Senn it is 222 km
    of river against Ainsworth's 108–110 miles (174–177 km) of march. Tall ‘Allūs lies
    between the two readings, 88.3 km north of the dataset's point.
  - The name: Rich's "Tel Geloos" and GeoNames' "Tall ‘Allūs" share the mound, the
    double l and the -ūs. The initial differs: Rich's G against a transcribed ‘ayn. The
    likeness is not proof. The province (the left bank, on the desert side, below the
    Hamrin) and the distance agree, which is the roadmap's test.

### Scenarios

Both scenarios also put Caenae at Senn (Pleiades 894088, 35.2252 N, 43.4194 E). The
Pleiades point falls inside a meander, on the left-bank side of the HydroRIVERS line, so
the `bank` constraint of legs 35 and 36 is kept, not dropped.

| leg | before | `villages_allus` (Tall ‘Allūs) | `villages_90mi` (90 miles up the stem) |
| --- | --- | --- | --- |
| 34 Opis → villages (6 st., 30 p) | 83.8 km; **2.79 km/p, flagged** | 167.6 km; **5.59 km/p** | 150.2 km; 5.00 km/p |
| 35 villages → Caenae | 35.1 km | 38.1 km | 58.4 km |
| 36 Caenae → Zapatas (with 35: 4 st., 20 p) | 175.1 km; **10.51 km/p, flagged and disagreeing** | 86.6 km; **6.24 km/p** | 86.6 km; 7.26 km/p, flagged |
| totals | 27 flagged figures, 23 legs with a flag | **25**, 21 | 26, 22 |

- Legs 34–36 stay `uncertain` in both, because both endpoints stay `low`. Nothing else
  moves.
- Caenae alone (Wave 10's `zapatas_caenae`) left 2.4.27 at 10.65 km/p. The villages
  were the misfit, and Tall ‘Allūs repairs both of the stretch's figures.
- The first stage from the villages: Xenophon sees Caenae across the river "on the
  first stage". Tall ‘Allūs → Senn is a 38 km march by the inferred path, longer than
  the parasang average but inside Ainsworth's "long march".

### F1a. Proposal: the villages of Parysatis

> *On merge (2026-11-05), the local session read Rich's own narrative* (vol. II, ch. XVIII,
> pp. 136–140, `data/raw/rich_1836_koordistan_vol2_ocr.txt.gz`): his Tel Geloos is a mound
> by Kyara (Qayyarah, about 35.8 N), passed on the raft before Kalaat Shirgath (Assur) and
> the mouth of the Lesser Zab. Tall ‘Allūs, 95 km lower, is therefore not Rich's mound, and
> Ainsworth's naming of the villages contradicts his own distances; only the distances
> stand. The proposal below was not taken in this form (`docs/DECISIONS.md`).

- **Proposed:** `villages_of_parysatis` to **34.9314 N, 43.6258 E**, GeoNames 417355
  Tall ‘Allūs. `coord_confidence` stays `low`. `modern`: "near Tall ‘Allūs, east of
  Baiji, Salah ad-Din, Iraq". Provenance `reasoning`: Ainsworth pp. 117–119 (Tel Kunus
  / Tel Geloos; ninety miles from the Adhem; 18–20 miles below the point opposite Senn),
  the GeoNames match with its province and distances, the name difference, and the old
  position.
- **The reconstructions file:** the Ainsworth p. 117 note becomes a waypoint (method
  `gazetteer`, GeoNames 417355, with the caveat on the name). That edit is the local
  session's, with the other Wave 9 notes GeoNames can coordinate.
- **Confidence:** low. Two figures and a mound whose name half matches; the sheet that
  would settle it is unread.
- **Owner:** approve together with F1b, at `low`; or needs a source if the name is to
  be confirmed on Rich's map first (H).

### F1b. Proposal: Caenae

- **Proposed:** `caenae` to **35.2252 N, 43.4194 E**, Pleiades 894088 Shjara/[al-Sinn?]
  (precise), the Senn of Ainsworth p. 118 and Rennell pp. 129–131. `modern`: "Senn
  (al-Sinn), opposite the mouth of the Lesser Zab, Iraq". GeoNames has no Senn (searched
  `s[ie]nn?` within 30 km).
- **Confidence:** stays `low`. The record carries Pleiades' own query. Two agreeing
  identifications and a precise Pleiades point could carry `medium`, which would make
  leg 36 depend only on the Zapatas; that is the owner's judgment, not proposed here.
- **Owner:** approve with F1a. Alone it does not help (b1′), so not alone.

## F2. The Chalybes

### F2a. The Chalybes on the route (b2c)

- **Stands:** the label 40.3 N, 40.5 E, a representative centroid in the
  Bayburt–Gümüşhane uplands, 43 km west of the dataset's Harpasus (the Çoruh, 40.35 N,
  41.0 E). The text's order is Taochi → Chalybes (seven stages, fifty parasangs, 4.7.15)
  → the Harpasus (4.7.18), so on the dataset's western route the label stands beyond
  the river the army reached after them. Leg 45's figure for them runs at 0.59 km/p,
  flagged.
- **What the readable sources add this time:**
  - **Paradeisopoulos 2014, pp. 235–236:** the conventional route of this segment
    (Lehmann-Haupt and Lendle, as he reports them) runs "from Pasinler on the Araxes to
    Yusufeli on the Çoruh/Oltu confluence", and "there is not sufficient documentation
    on the location of the Chalybes" on it. His own Chalybes are Khaldians, "in the
    valley of the small river Zivin northeast of Horasan" (after Sagona 2004). He adds
    Pliny's Armenochalybes "to the south of lake Çıldır".
  - **Paradeisopoulos 2013, p. 648:** "Almost all proposals accept as Harpasos the
    Çoruh river and assume a westward march in its valley towards Xenophon's Gymnias (at
    Bayburt)".
  - **GeoNames now coordinates his Khaldians:** 739232 Süngütaşı (formerly Zivin),
    P.PPL, TR-84 Kars, 40.2137 N, 42.2431 E; 750227 Büyükçay (Zivin Çayı), the stream,
    40.0833 N, 42.3167 E; the Urartian sites he names as Micingirt are 745161 İnkaya and
    738699 Topkaya (both "Aşağımicingirt") and 749800 Çamyazı ("Yukarı Micingirt"),
    40.19–40.22 N, 42.37–42.40 E. All lie in Kars province, north of the Aras. Zivin is
    **148 km east** of the dataset's label and 107 km from its Harpasus.
  - **Rennell p. 234:** the Chaldaeans of Chalderan. GeoNames 319823 Çaldıran (P.PPLA2,
    TR-65 Van), 39.1432 N, 43.9107 E, and 319822 Çaldıran Ovası, the plain. This is
    Rennell's eastern route, not the dataset's.
  - **Ainsworth p. 184:** east of the Arpaçay; no place.
- **Verdict:** every source with a place puts the Chalybes east, on a route with an
  eastern Harpasus. The one source for the dataset's western route reports that it
  places them nowhere. Moving the label to Zivin would put it 107 km from the river the
  dataset's army reaches next, which is worse.
- **The Zivin and Çaldıran coordinates** are for the local session's turning of Wave 9
  notes into waypoints (Paradeisopoulos 2014 p. 239 and Rennell p. 234 notes); they lie
  outside leg 45's window and would attract nothing.
- **Owner:** needs a source (a reconstruction of the western route that places the
  Chalybes). Nothing to approve.

### F2b. Splitting the place `chalybes`

- **Stands:** one place, two mentions: 4.7.13 (the Chalybes of Book IV, stage 57) and
  5.5.1 ("A second Chalybes, few and subject to the Mossynoeci, living by ironworking").
  The second mention is drawn at a label in the Armenian uplands, about 300 km from the
  coast where the army met them.
- **Sources:**
  - The text, 5.5.1: after eight stages through the Mossynoeci "they arrive among the
    Chalybes" (ἀφικνοῦνται εἰς Χάλυβας), then the Tibareni (5.5.2), whose country holds
    Cotyora.
  - Brownson's note on 5.5.1 (`data/raw/perseus_xenophon_anabasis_eng2.xml.gz`): "Apparently
    an outlying tribe of the people whose territory the Greeks had previously passed
    through. cp. Xen. Anab. 4.7.15 ff." One people in two places.
  - Pleiades 857083 *Chalybes*, 40.9931 N, 37.0721 E, precise; Barrington Directory
    "between Terme Çay and Bolaman". That is west of Cotyora (37.88 E), so beyond leg
    50's end against the text's order, as the Tibareni were before b2b. It is
    Barrington's Roman-period placing.
- **Proposed:** a new place for the coast, the 5.5.1 mention moved to it:

  ```json
  {"id": "chalybes_pontic", "name": "Country of the Chalybes (Pontic)",
   "feature_type": "people/territory",
   "modern": "the coast west of Ordu, Turkiye (Barrington: between Terme Çay and Bolaman)",
   "lat": 40.9931, "lon": 37.0721, "coord_confidence": "region", "route_sequence": null,
   "mentions": [{"kind": "route", "book": 5,
     "detail": "A second Chalybes, few and subject to the Mossynoeci, living by ironworking.",
     "refs": ["5.5.1"]}]}
  ```

  - `chalybes` keeps 4.7.13 alone.
  - The provenance `reasoning` of both cites Brownson's note (one people), and the new
    one cites Pleiades 857083 with the order problem stated, as for the Tibareni.
  - Not a stage: leg 50's `through` stays the Mossynoeci and the Tibareni, so no leg
    renumbers.
  - `prominence()` derives it from its `route` mention.
  - The name index needs a per-book split for the word "Chalybes" (Book IV to
    `chalybes`, Book V to the new place), the per-book resolution it already does for
    ambiguous forms.
- **Effect on the line:** none (a label, not a stage). The 5.5.1 mention is then drawn
  where Xenophon met them.
- **Owner:** approve; or decline, to keep one people under one label as Brownson's note
  reads them.

## F3. A finer coast for Perinthus and Selymbria (b5a)

- **Stands:** both `high`; on the mask's water cells, the build warns; the search snaps
  them 0.93 and 0.84 km to land (Salmydessus 0.58 km). Wave 10 found that the cause is
  the 1:10m coast itself, and that the cloud could not reach GSHHG.
- **Found:** GSHHG 2.3.6 is reachable after all, inside the PyPI package
  **`basemap-data-hires` 2.0.0** (Matplotlib Basemap, 91 MB wheel, SHA-256
  d38c431e…). Its `gshhs_f.dat` is GSHHG 2.3.6 at full resolution, extracted with GMT 5,
  under LGPL-3.0-or-later (the package's METADATA and COPYING.LESSER). The format:
  `gshhsmeta_f.dat` lines give level, area, point count, south, north, byte offset and
  byte count, and `gshhs_f.dat` holds little-endian float32 longitude–latitude pairs.
- **Committed:** the polygons touching the map box, clipped to it, as
  `data/raw/gshhg_2.3.6_full_box.geojson.gz` (3,478 features: 3,191 level 1 land, 257
  level 2 lakes, 30 level 3; 1.4 MB). The extraction is under "Rows for
  `data/raw/README.md`".
- **The points**, distance to the coast in a local projection:

  | place | Natural Earth 10m land | GSHHG full |
  | --- | --- | --- |
  | Perinthus (40.9706, 27.9569) | at sea 0.44 km | **on land, 0.02 km** |
  | Selymbria (41.0736, 28.2456) | at sea 0.63 km | **on land, 0.39 km** |
  | Pleiades 511357 Perinthus | at sea 0.30 km | on land, 0.32 km |
  | Pleiades 511414 Selymbria | at sea 0.15 km | on land, 0.84 km |
  | Salmydessus (41.6333, 28.1) | at sea 0.57 km | at sea 0.14 km |
  | Delta of Thrace (41.45, 28.4) | at sea 0.77 km | at sea 0.82 km |
  | Bisanthe (40.9784, 27.508) | at sea 0.34 km | on land, 0.57 km |
  | Thebe plain (39.55, 26.95) | on land 0.47 km | **at sea 0.31 km** |
  | Antandrus (39.5716, 26.7863) | on land 0.43 km | on land 0.32 km |

  Wave 10's figures for Natural Earth (0.34 and 0.55 km) were measured another way.
  The verdict is the same.
- **The mask** (scenario `coast_gshhg`):
  - Rebuilt with `fetch_terrain.build_mask` unchanged, the GSHHG level-1 land (minus the
    Caspian, which Natural Earth also leaves out) taking Natural Earth's place. The
    paleo boxes and the basemap's own lakes are applied as before, so no modern
    reservoir comes in from GSHHG's lakes.
  - 92,559 of 29,376,000 cells change (0.32 %): 30,880 land to water, 61,679 water to
    land, along every coast. The most change is at the Sea of Azov, the Gulf of
    Corinth, the Nile delta lagoons and the Aegean coasts.
  - The build's water warnings go from three (Perinthus, Selymbria, the Delta) to one
    (the Delta).
  - Snapped endpoints go from Perinthus 0.93, Salmydessus 0.58, Selymbria 0.84 km to
    **Salmydessus 0.35 and Thebe plain 0.36 km**: the plain's point, from the Edremit
    plain's edge, falls in the GSHHG sea.
- **Effect on the line** (only the mask changed):

  | leg | before | after |
  | --- | --- | --- |
  | 48 Theches → Trapezus | 62.8 km; 4.17 and 3.01 km/p, flagged | 63.1 km; 4.19 and 3.04 km/p, flagged |
  | 49 Trapezus → Cerasus | 123.2 km | 128.7 km |
  | 50 Cerasus → Cotyora | 45.9 km | 45.5 km |
  | 51 Cotyora → Sinope | 283.2 km | 282.5 km |
  | 52 Sinope → Harmene | 20.9 km | 21.0 km |
  | 53 Harmene → Heraclea | 353.3 km | 357.4 km |
  | 54 Heraclea → Acherusian Chersonese | 0.6 km | 3.8 km |
  | 55 Acherusian Chersonese → Calpe | 142.2 km, moved by the reconstructions | 141.7 km, moved by the roads instead |
  | 56 Calpe → Chrysopolis | 107.3 km | 107.6 km |
  | 59 Thracian villages → Perinthus | 53.8 km | 54.0 km |
  | 60 Perinthus → Salmydessus | 76.1 km | 76.7 km |
  | 61 Salmydessus → Selymbria | 65.0 km | 64.6 km |
  | 62 Selymbria → Lampsacus | 159.4 km | 158.9 km |
  | 66 Antandrus → Thebe plain | 16.8 km | 17.6 km |
  | branches D2, D3, D4 (both) | 123.8, 47.1, 110.0, 116.1 km | 125.3, 45.9, 111.8, 115.6 km |

  - Totals: path 5,239.8 → 5,252.4 km; moved by the roads 27 → 28 legs, by the
    reconstructions 10 → 9.
  - No confidence and no flag changes.
  - The relief images were not rebuilt. Their water is the same mask, so they would
    change along the coasts by the same cells, well inside the size budget.
- **The licence:** GSHHG is LGPL-3.0-or-later. A mask derived from it carries that
  licence's terms for the derived data. `docs/SOURCES.md` and `data/release.json`
  would need to say so, as they do for the share-alike polygons.
- **On approval, touched:**
  - `scripts/fetch_terrain.py`: the land source read from the committed extract, with
    no network for the land any more;
  - then `python3 scripts/fetch_terrain.py`, which rewrites `data/terrain.json`, the
    relief images and the mask;
  - `scripts/infer_route.py` once;
  - the Thebe plain warning, which joins the Delta's;
  - `docs/DECISIONS.md`, `docs/SOURCES.md`, `CLAUDE.md` (the known weak point on
    Perinthus and Selymbria) and the credits.
  - The basemap's drawn coast (`data/geo.json`, Natural Earth) would no longer be the
    mask's coast. At the scales drawn the two differ by less than a pixel at most zooms,
    but they would differ: the alternative is to draw GSHHG too, a larger change.
- **Owner:** approve as a Wave 7 change, knowing the knock-on (Thebe plain into the
  sea, the drawn coast no longer the mask's); or decline and keep the three warnings,
  which say the truth about the 1:10m coast.

## F4. The Mardians, the Selinus at Ephesus, Locris

All three were searched again: in the three readable commentators (Ainsworth, Rennell,
Paradeisopoulos 2013 and 2014: no mention of the Mardians, of either Selinus or of
Locris), in Dakyns' notes (none), in the Perseus Greek and Brownson's notes, in Pleiades
(titles, descriptions, details and every name form) and, for the river, in GeoNames.

### F4a. The Mardians (C11)

- The Greek of 4.3.4 (the dataset's 4.3.1): Ἀρμένιοι καὶ Μάρδοι καὶ Χαλδαῖοι
  μισθοφόροι. The form is **Μάρδοι**, the Mardoi, as Pleiades spells its records.
  Brownson has no note.
- Pleiades has the same four records as in Wave 10:
  - 874589 *Mardoi?*, east of Lake Van, the Atlas's own query, its bounding box over
    the Saray plain;
  - 884114 *(A)Mardoi*, south of the Caspian;
  - 828287 *Mardi*, unlocated;
  - 930214 *Mardoi*, "a tribe described by Strabo, along with the Curtii, as
    'robbers'", unlocated.

  None cites Xenophon in the mirror's fields.
- Nothing readable ties Xenophon's hired Mardians to any of them.
- **Owner:** needs a source. The form Μάρδοι is for the name index's note.

### F4b. The Selinus at Ephesus (C16)

- The Greek of 5.3.8 (the dataset's 5.3.7): ἐν Ἐφέσῳ δὲ παρὰ τὸν τῆς Ἀρτέμιδος νεὼν
  Σελινοῦς ποταμὸς παραρρεῖ.
- Pleiades has no record for the Ephesian river. The only Ephesian match is 599932
  *Selinousia (lake)* (Strabo's wetland by Ephesus, Barrington Directory: Gebekilise Gölü), and the
  Pergamene Selinous (550874, 599931) is another river.
- GeoNames would need a modern name, which no readable source gives.
- **Owner:** needs a source.

### F4c. Locris (C27)

- The Greek of 7.4.18: Θεογένην Λοκρὸν λοχαγόν, "Theogenes a Locrian, a captain", with
  no Opuntian, Ozolian or Epizephyrian. Brownson has no note.
- Pleiades: 540918 *Locris Opuntia* and 540917 *Locris Epiknemidia* (precise), 540919
  *Locris Ozolia* (rough), 452369 *Lokroi Epizephyrioi* (Italy).
- No source says which.
- **Owner:** needs a source.

## F5. The three large disagreements

### F5a. Thapsacus

- **Stands:** 35.88 N, 38.55 E, `low`, `modern` "probably Dibsi Faraj, Syria",
  provenance `stage_count`, no references. The Euphrates' river place stands on the same
  point (the crossing, stage 26).
  - Leg 21 Dardas → Thapsacus: three stages, fifteen parasangs (1.4.10–11) at
    7.10 km/p, flagged.
  - Leg 23 Euphrates → Araxes: nine stages, fifty parasangs (1.4.19) at 4.15 km/p,
    flagged.
  - Pleiades 674270 *Thapsacus* is a placeholder, rough, at 31.5 N, 44.5 E ("the
    location … is no longer known"), 735 km away: unusable as a point or an alternative.
- **Found: the point is not at Dibsi Faraj.** Dibsi Faraj is GeoNames 170679 (P.PPL,
  SY-04 Raqqa), 35.9162 N, 38.2300 E, and Pleiades 668201 *Athis/Neocaesarea*
  (Barrington Directory: Dibsi Faraj), 35.9632 N, 38.1826 E. The dataset's point lies
  29 km east of the first and 34 km from the second, near the Tabqa dam. The `modern`
  wording and the coordinate disagree. Neither has a readable source: no commentator in
  `data/raw/` identifies Thapsacus with Dibsi Faraj.
- **The readable sources:**
  - Ainsworth p. 69: the ford at Sura, Pleiades 668376 *Soura* (al-Suriyya), 20.8 km
    east; Deir rejected.
  - Rennell pp. 58–60: El Dar (Deir ez-Zor), 155.4 km downstream.
  - Paradeisopoulos 2013: Thapsacos in his tables, no place.

  Both identifications are already waypoints.
- **Scenarios** (Thapsacus and the Euphrates crossing moved together, since the text
  fords the river at Thapsacus):

  | leg | before | `thapsacus_soura` (Ainsworth) | `thapsacus_dibsi` (GeoNames 170679) |
  | --- | --- | --- | --- |
  | 21 Dardas → Thapsacus (3 st., 15 p) | 106.5 km; 7.10 km/p, flagged | 131.0 km; **8.73 km/p, disagreeing** | 75.0 km; **5.00 km/p** |
  | 23 Euphrates → Araxes (9 st., 50 p) | 207.4 km; 4.15 km/p, flagged | 183.2 km; 3.66 km/p, flagged; now moved by the roads | 238.4 km; **4.77 km/p**; now moved by the roads |
  | totals: flagged figures | 27 | 27 | **25** |

  Ainsworth's Sura makes Book I worse. Rennell's El Dar was not run: 155 km down the
  river, it would leave 217 km of chord from the Dardas for fifteen parasangs.
  Dibsi Faraj fits both figures, but it is the dataset's own unsourced guess, so the
  run is a diagnostic, not a source.
- **Proposed:**
  1. The point stays. Its `modern` is corrected to what the point is: "uncertain, on the
     Euphrates near Tabqa, Syria". The provenance `reasoning` records that Dibsi Faraj
     (GeoNames 170679; Pleiades 668201) lies 29 km west and is not the point, and what
     the run above shows.
  2. Two sourced `alternatives` (for the `HAND` table of `seed_alternatives.py`):

     ```json
     "thapsacus": [
       {"lat": 35.8974, "lon": 38.7795, "source": "Ainsworth 1844, p. 69",
        "uri": "https://pleiades.stoa.org/places/668376",
        "note": "Ainsworth's Thapsacus is the ford of the Anezeh at Suriyeh (Sura), forty-five miles below Balis; the point is Pleiades 668376 Soura, 21 km from the map's point. Which is right is not settled."},
       {"lat": 35.3304, "lon": 40.13, "source": "Rennell 1816, pp. 58-60",
        "uri": "https://archive.org/details/10216448bsb",
        "note": "Rennell's Thapsacus is El Dar (Deir ez-Zor), about two and a half marches above the Khabour; the point is the Natural Earth town, 155 km from the map's point. Which is right is not settled."}
     ]
     ```

  3. Moving the point (and the crossing) to Dibsi Faraj would clear two flags. It needs
     a readable source that identifies Thapsacus with Dibsi Faraj; the modern
     commentators who do are copyrighted, and none is in `data/raw/`.
- **Effect on the line:** none for 1 and 2.
- **Owner:** approve 1 and 2; Dibsi Faraj needs a source.

### F5b. Gymnias

- **Stands:** 40.26 N, 40.22 E, `low`, `modern` "uncertain, near Bayburt": that is
  Bayburt itself. Provenance `pleiades_match` to 874492 at 126.7 km. The one
  alternative is Pleiades 874492 *Gymnias/Daranissa/Datamisa*, whose Barrington
  Directory entry reads "Pasinler, formerly Hasankale".
- **The readable sources:**
  - **Paradeisopoulos 2013, p. 648:** "Almost all proposals accept as Harpasos the Çoruh
    … towards Xenophon's Gymnias (at Bayburt)"; n. 11 gives Bayburt 187 km from
    Yusufeli.
  - **Paradeisopoulos 2014, p. 232 n. 46:** Lendle (*Kommentar* 260) has the army reach
    "'Gymnias' (Bayburt) after a 'three weeks' detour' via the valleys of the rivers
    Tortum, Oltu, and Çoruh". The dataset's point is the conventional one, by this
    report. That is a citation at second hand, the form the roadmap allows for the
    copyrighted reconstructions.
  - Ainsworth p. 186: Erzurum (already a waypoint, 98.5 km).
  - Rennell pp. 236–237: Comasour, "a town or large village named by some Comasour, and
    by others, Coumbas and Kumakie", on the north bank of the Aras about 35 miles below
    its source, on the eastern border of Passin. **GeoNames 742749 Kırkgözeler (formerly
    Komasor)**, P.PPL, TR-25 Erzurum, 39.9982 N, 42.0350 E: in Horasan district, by the
    Aras, east of Pasinler, as he describes; 157.0 km from the dataset's point. The other
    Komasor (737457, Kars, 40.55 N) is 60 km from the Aras and is not taken.
  - Paradeisopoulos 2013 p. 665: Gyumri (already a waypoint, 312.2 km).
- **Should the point move?** No. The five placings are Bayburt, Erzurum, Pasinler,
  Comasour and Gyumri, spread over 312 km, and the dataset's is the reported consensus.
  The flagged figures of leg 46 (3.15 and 0.70 km/p) belong to the Armenian weak point,
  which no single move repairs.
- **Proposed:**
  1. The provenance `reasoning` cites Paradeisopoulos 2013 p. 648 and 2014 p. 232 n. 46
     for Bayburt (Lendle's Gymnias, at second hand).
  2. Three sourced alternatives (`HAND`), beside Pleiades':

     ```json
     "gymnias": [
       {"lat": 39.9204, "lon": 41.29, "source": "Ainsworth 1844, p. 186",
        "uri": "https://archive.org/details/travelsintrackt00ainsgoog",
        "note": "Ainsworth's Gymnias is Erz-Rum (Erzurum), reached in four marches from the river of Kars; the point is the Natural Earth town, 99 km from the map's point. Which is right is not settled."},
       {"lat": 39.9982, "lon": 42.035, "source": "Rennell 1816, pp. 236-237",
        "uri": "https://archive.org/details/10216448bsb",
        "note": "Rennell's Gymnias is Comasour on the north bank of the Aras, on the eastern border of Passin; the point is GeoNames 742749 Kirkgozeler (formerly Komasor), Horasan, 157 km from the map's point. Which is right is not settled."},
       {"lat": 40.7894, "lon": 43.8475, "source": "Paradeisopoulos 2013, GRBS 53, p. 665",
        "uri": "https://grbs.library.duke.edu/",
        "note": "Paradeisopoulos' Gymnias is Gyumri, after Diodorus' fifteen days to Theches; the point is the Natural Earth town, 312 km from the map's point. Which is right is not settled."}
     ]
     ```

     The Rennell note in `reconstructions.json` (p. 236) becomes a waypoint by the same
     GeoNames match; that is the local session's edit.
- **Effect on the line:** none.
- **Owner:** approve.

### F5c. Charmande

- **Stands:** 34.0 N, 42.4 E, `low`, not a stage, `modern` "uncertain, west bank of the
  Euphrates", provenance `unsourced` ("placed from general knowledge").
- **Sources:**
  - Ainsworth p. 84: "Charmande, across the river, is the modern Hit"; his table of
    positions p. 237 gives Hit 33° 38′ 8″ N, 42° 52′ 15″ E (Murphy).
  - Rennell p. 107: "Carmande is Hit, on the Arabian side".
  - Pleiades 894008 *Idu/Diacira/Hit*, 33.6436 N, 42.8215 E, precise (Barrington
    Directory: Hit). GeoNames 95788 Hīt, 33.6366 N, 42.8277 E, 0.9 km from it.
  - The text, 1.5.10: across the Euphrates "in the course of these desert marches"
    (Brownson), which Hit satisfies. It lies on the right bank, and between Corsote
    (34.45 N, 40.92 E) and Pylae (33.5 N, 43.4 E) along the river, so the order holds.
  - Both readings are already waypoints of leg 26 (Corsote → Pylae).
- **Proposed:** `charmande` to **33.6436 N, 42.8215 E**, Pleiades 894008, 55.6 km down
  the river from the old point. `modern`
  "Hit, Anbar, Iraq"; provenance `pleiades_match` or `modern_site` with both authors
  cited and the old position kept in `reasoning`. `coord_confidence` stays `low`, or
  `medium` if the owner judges two agreeing identifications and a precise site enough.
- **Effect on the line:** none. Charmande is not a stage and `infer_route.py` does not
  read it; the waypoints that attract leg 26 are unchanged.
- **Owner:** approve.

## Side finding: the ford of the Zapatas

Ainsworth p. 119 names two ferries on the Great Zab:

- "Kelek Yezidi, or the ferry of the Yezidis", "about thirty miles from the junction of
  the Zab with the Tigris";
- "Kelek Gopar", ten miles beyond it, "where the river is said to be fordable at
  favourable seasons", where he would have the Greeks cross.

In GeoNames:

- 96833 **Xebat (Aski Kalak)**, P.PPLA2, IQ-11 Erbil, 36.2780 N, 43.6707 E, the old
  ferry town on the Great Zab: 43.4 km in a straight line from the mouth, which fits
  thirty miles of river. It is the likely Kelek Yezidi, though the name alone ("kelek",
  the skin raft) is common.
- No Gopar was found. Gwer (9256255, 36.04 N, 43.49 E) is 14 km from the mouth and does
  not fit the distance.

The Wave 9 note "probably at Kelek, which is in no gazetteer" (the `reconstructions.json`
note on p. 119) could become a waypoint at Aski Kalak for the ferry, with the ford ten
miles further up left as a note. That is for the local session. It lies 43 km from the
dataset's Zapatas, so it would only matter as an attractor for leg 36.

## Sources looked at, with verdicts

In the form of `docs/SOURCE_REVIEW.md`, for a new section "Sources for the open
questions (Wave 12, F, 2026-11-04)".

| source | what it gives | licence | verdict |
| --- | --- | --- | --- |
| Lynch's survey of the Tigris (Indian Navy, before 1844), Ainsworth's "Lynch's map" | Tel Kunus | public domain | **dead end** from the cloud: no host with a scan answered (archive.org, Commons, BL, HathiTrust, Google Books); for the local session or H |
| C. J. Rich, *Narrative of a Residence in Koordistan* (1836), its map | Tel Geloos | public domain | **dead end** from the cloud, as above |
| GeoNames extract, `data/raw/geonames_box.tsv.gz` | Tall ‘Allūs (417355), Dibsi Faraj (170679), Kırkgözeler/Komasor (742749), Zivin (739232, 750227), Micingirt (745161, 738699, 749800), Çaldıran (319823, 319822), Hīt (95788), Aski Kalak (96833); no Kunus, no Senn, no Gopar | CC BY 4.0 | **chosen**: each match with its province and distance stated |
| Pleiades `places.csv`, `names.csv` (GitHub mirror, 2026-11-04) | Senn 894088, Hit 894008, Soura 668376, Athis/Neocaesarea (Dibsi Faraj) 668201, Chalybes 857083, the Mardoi records, the Locrides; 674270 Thapsacus is a rough placeholder | CC BY | **chosen** for the points; 674270 **poor** (no location) |
| `basemap-data-hires` 2.0.0 on PyPI, `gshhs_f.dat` (GSHHG 2.3.6 full, via GMT 5) | the full-resolution shoreline | LGPL-3.0-or-later | **chosen** for b5a: the first route to GSHHG from the cloud; extract committed |
| GSHHG at www.soest.hawaii.edu and www.ngdc.noaa.gov | the same, at the source | LGPL | **dead end** from the cloud (403), as in Wave 10 |
| conda-forge `gshhg-gmt` | GSHHG in GMT's netCDF form | LGPL | **second best**: the host answered, the package was not fetched, since the PyPI copy served |
| Natural Earth 10m land v5.1.2 (mirror) | the current mask's land | public domain | **kept**, for the comparison |
| Perseus Greek, `tlg0032.tlg006.perseus-grc2.xml` (Marchant) | Μάρδοι (4.3.4), Σελινοῦς (5.3.8), Λοκρόν (7.4.18), the 2.4.27–28 and 1.5.10 figures | CC BY-SA 4.0 (the encoding); the text public domain | **chosen** for the name forms; committed |
| Brownson, `...perseus-eng2.xml` | the note on 5.5.1 (the Pontic Chalybes an outlying tribe of the Book IV people); no note on the Mardians, the Selinus or Locris | CC BY-SA 4.0 (the encoding); the translation public domain in the US | **chosen** for F2b; committed |
| Paradeisopoulos 2013 and 2014 (`data/raw/`), re-read | p. 648 (2013) and p. 232 n. 46 (2014): Bayburt the conventional Gymnias, Lendle's; pp. 235–236 (2014): the Khaldians at Zivin, the conventional route Pasinler–Yusufeli with the Chalybes undocumented | CC BY 3.0 | **chosen** for F2a and F5b |
| Ainsworth 1844 (`data/raw/`), re-read pp. 117–119 | the two distances for the villages; the Zab ferries Kelek Yezidi and Kelek Gopar | public domain | **chosen** for F1a and the side finding |
| Rennell 1816 (`data/raw/`), re-read pp. 236–237 | Comasour's description | public domain | **chosen** for F5b |
| Ainsworth, Rennell, Paradeisopoulos on the Mardians, the Ephesian Selinus, Locris | nothing | — | **dead end** |
| archive.org, Wikimedia Commons, the BL, HathiTrust, Google Books, Gallica, the Library of Congress, David Rumsey, Old Maps Online, the Leventhal Center, the MDZ, Heidelberg, e-rara, the Bodleian, Europeana, Wikipedia, Wikisource, Wikidata (2026-11-04) | scans and their catalogues | various | **not reachable** from this cloud environment (proxy 403); not a verdict on the sources |

## Rows for `data/raw/README.md`

| file | what | source | licence | fetched |
| --- | --- | --- | --- | --- |
| `gshhg_2.3.6_full_box.geojson.gz` | GSHHG 2.3.6 full-resolution shoreline polygons touching the map box (19–49°E, 29–46°N), clipped to it: 3,478 features with `level` (1 land, 2 lake, 3 island in lake), `gshhg_id`, `area_km2` (of the whole polygon) and `npts`; coordinates as stored (float32), written to 5 decimals; gzipped with a zero timestamp. Made from `mpl_toolkits/basemap_data/gshhs_f.dat` and `gshhsmeta_f.dat` of the wheel by reading each meta line (level, area, points, south, north, offset, bytes), the little-endian float32 pairs at the offset, a shapely `buffer(0)` where a ring self-intersects, and `intersection` with the box | `basemap-data-hires` 2.0.0, https://pypi.org/project/basemap-data-hires/ (wheel SHA-256 d38c431e9ab348bfda72bc8cfef6b45814c1e5cec69f4aff0754ebb10fedcf43), itself GSHHG 2.3.6 (Wessel and Smith, https://www.soest.hawaii.edu/pwessel/gshhg/) extracted with GMT 5 | LGPL-3.0-or-later (the package's COPYING and COPYING.LESSER) | 2026-11-04 |
| `tlg0032.tlg006.perseus-grc2.xml` | Xenophon, *Anabasis*, Greek, ed. E. C. Marchant (OCT), Perseus TEI by book, chapter and standard section (SHA-256 5bf59352cab3dec763ecff9f4061385b8307146d2501432a5f5b178d6f31a4c2) | `PerseusDL/canonical-greekLit`, `data/tlg0032/tlg006/`, master, raw.githubusercontent.com | CC BY-SA 4.0 (the encoding); the text public domain | 2026-11-04 |
| `tlg0032.tlg006.perseus-eng2.xml` | the same in C. L. Brownson's Loeb translation (1922), with his notes (SHA-256 f4c88203196a4f2ed315d47642d10f9515c568374139ba1e25e7934312586ea7, the file Wave 10 read for the section boundaries) | as above | CC BY-SA 4.0 (the encoding); the translation public domain in the US | 2026-11-04 |

Side task E (the Greek check) reads the same two Perseus files. If it commits them
too, they are byte-identical under the same names, and the merge is a no-op.

*On merge (2026-11-05):* E committed the same two files gzipped under other names
(`perseus_xenophon_anabasis_grc2.xml.gz`, `…_eng2.xml.gz`), byte-identical once
uncompressed; the uncompressed copies were removed and the references above point to E's.

## Blockers

- **The pilot for H** (F1c): no host with a public-domain scan of the Lynch or Rich
  maps, or of any map, is reachable from this cloud environment; the proxy answers 403.
  The pilot's measurements (resolution, control points, fit, hours) could not be taken.
  To run H in the cloud, the owner would add `archive.org`, `*.us.archive.org`,
  `commons.wikimedia.org` and `upload.wikimedia.org` (and `www.bl.uk`) to the
  environment's allowed domains (the steps are at
  https://code.claude.com/docs/en/cloud-environments#network-access); otherwise H runs
  locally.
- Nothing else blocked. GSHHG, which Wave 10 could not reach, came through PyPI.
