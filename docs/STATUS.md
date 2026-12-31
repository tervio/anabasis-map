# Status

Recovery point for the roadmap session (`docs/ROADMAP.md`). Updated at every step that
finishes, skips or blocks something.

Pull requests and commit ids named here and in the other documents before 2026-12-31 are those of the
private archive, `tervio/anabasis-map-archive` (`docs/RELEASE.md`, the clean history).

Waves 1 to 3: branch `claude/loving-dijkstra-961un9`, PR tervio/anabasis-map#2, merged.
Waves 4 and 5: branch `claude/amazing-hawking-e5d2cd`, PR tervio/anabasis-map#3, merged.
Wave 6: branch `claude/brave-ritchie-n8424o`, PR tervio/anabasis-map#4, merged.
Waves 7 and 8: branch `claude/festive-feynman-x7ybgi`, PR tervio/anabasis-map#5, merged.
Wave 9: branch `claude/fervent-euler-ombnqr`, one draft PR against `master`.

## Done
- Wave 12, research for the first revision (2026-11-04 to 11-05; `docs/ROADMAP.md`;
  the decisions in `docs/DECISIONS.md`, "Wave 12: the research folded in").
  - **GeoNames admitted** as the third gazetteer (2026-11-04): the extract committed,
    13 Wave 9 notes turned into waypoints, the build recomputing the derived counts of
    `data/reconstructions.json`.
  - **Four cloud tasks**, merged as PRs #11 to #14: E, the text against the Greek
    (`docs/GREEK_CHECK.md`); F, sources for the open questions (`docs/SOURCES_FOUND.md`);
    G, five more travellers and 27 waypoints (`docs/TRAVELLERS.md`); I, the Gutenberg
    text collated with Dakyns' print of 1890 (`docs/COLLATION.md`). H, the georeferenced
    maps, was not run: the cloud reaches no scans, and Rich's narrative (committed)
    answers its main target.
  - **The text:** 243 errata and the lost note restored from the print, the Pyramus
    clause among them, so leg 15 has Dakyns' own figure (b4 settled); three `find`
    phrases follow the print.
  - **The owner's answers (2026-11-05), every recommendation taken:** Caenae to Senn and
    the villages of Parysatis to Ainsworth's distance below it, after trial runs against
    Grote (b1′; Book II's two figures there now in the band); Charmande to Hit; GSHHG
    declined for the mask (b5a); G's other moves declined and kept as alternatives;
    sourced alternatives for six places; E's wording, Pleiades' unlocated records,
    Diodorus' days as notes; three more notes become GeoNames waypoints. Media's marker
    rule mended where a line leaves its corridor and comes back.
  - **After it:** 74 legs, 13 attested, 13 inferred, 48 uncertain; 26 of 40 parasang
    figures flagged; 158 waypoints, 102 notes; nine open questions for readers; the
    per-leg table of `docs/DECISIONS.md` regenerated. Not decided: splitting the
    Chalybes (F2b).
  - **After it (2026-11-06, the owner's answer):** the two alternatives left over from
    Wave 10 added, Dakyns' Delcus (Derkos) for the Delta of Thrace and Pleiades' Drilai
    in the Gümüşhane basin. Both places are labels, so both maps now draw a label's
    alternatives as they draw a point's, from the middle of the label.
  - **Koch read locally (2026-11-06, P6's first book; `docs/TRAVELLERS.md`, the last
    section):** *Der Zug der Zehntausend* (1850) from archive.org, its OCR text committed
    under `data/raw/`. 53 waypoints and 30 notes: 211 waypoints and 132 notes in all,
    from 10 sources. Three of Grote's reports of Koch turned out not to match his pages.
    The line moved on nine legs, by 0.8 km at most; no confidence and no parasang flag
    changed; the per-leg table was patched. Koch is the first source to put the
    Chalybes on the route (b2c, a note). For the owner: the alternatives of K1 and the
    Chalybes question of K2. Nothing in `data/places.json` was changed.
  - **The four pages checked in Chrome (2026-12-25)** at phone, laptop and desktop sizes,
    dark and light, and the faults mended (`docs/CHANGES.md`): the legend, the fit, the
    phone widths, the link colours, the region markers' wording, the Chalybes' question.
    Not checked: Firefox, Safari, a real phone. The owner's review (Wave 11, step 1)
    still stands.
  - **The Theches papers read locally (2026-12-25; `docs/TRAVELLERS.md`, the last
    section):** Strecker and Kiepert 1870, Briot 1870 (printed Rorit), Kiepert's reports
    of 1870 and 1883, Brennan and Tuplin 2023. 18 waypoints and 9 notes: 229 and 141 in
    all, from 14 sources. By the owner's answer, five alternatives for Theches and one
    for Gymnias, and the open question updated; no point moved. The inference was re-run
    and no leg, marker or confidence changed.
  - **The remaining travellers read locally (2026-12-25, the rest of P6;
    `docs/TRAVELLERS.md`, the last section):** Chesney 1850, Kinneir 1818, Hamilton 1842,
    Tozer 1881, Ramsay 1890. 80 waypoints and 28 notes: 309 and 169 in all, from 19
    sources. Two legs moved visibly (Celaenae to Peltae 12 km, Mespila to the Centrites
    15 km); no confidence and no count of flagged figures changed. By the owner's
    answers (T1, T2) the Ceramon Agora is moved to İslamköy by Banaz and the plain of Caystrus
    to Çay, and five alternatives are added (Ceramon Agora, Thymbrium, the Dardas, Sittace,
    Cerasus); 25 of 40 parasang figures are flagged now, 26 before.
  - **The look (2026-12-31, the owner's requests):** land in an earth colour and sea in the
    lakes' colour on both maps; prose up to 170 mm wide (234 mm since 2026-12-31, when the larger type was allowed for); the version line removed from the
    map, the text and the provenance page. The right margin: justified
    with hyphens in a wide column, ragged below about 600 px. The interactive map ends at its
    basemap's edge, Egypt's label is in the Delta, and marker clicks work again. Checked in
    Chromium, Firefox and WebKit at iPad to ultra-wide sizes. The site is not meant for phones.
  - **The map is the landing page (2026-12-31, the owner's request):** `anabasis_map.html` is
    now `index.html` and the former index is `about.html`; entries below keep the old names.
    A fallback message on the map page for a slow load or no script, a line for phones, a
    description for search. `meta.counts` of `data/provenance.json` recounted by the build
    (176 matches; it said 174).
  - **Names (2026-12-31, the owner's request):** ancient or modern, never of Dakyns' day outside
    a quoted source; the rule in `docs/DECISIONS.md`, "Ancient names, modern names". The line
    was inferred again for the wording, with the recorded package versions: every path is the
    same to the last vertex, and 16 distances from researchers' points to two stages moved
    earlier in Phrygia are brought up to date.
  - **Rivers (2026-12-31, the owner's request):** all 26 checked; the Halys and the Iris moved to
    their mouths, the Armenian Phasis to Chesney's ford on the Aras, legs 44 and 45 inferred
    again (no other leg changed); a named river is drawn once (`docs/DECISIONS.md`, "Three
    rivers moved, and each river drawn once").
  - **Markers and labels (2026-12-31, the owner's requests):** title 401–399 BC; places off
    the march in terracotta; markers and labels grow slowly with the zoom; labels placed
    where there is room (`docs/DECISIONS.md`, "A label goes where there is room"). All type
    about 30% larger, with the layouts refitted ("All type about 30% larger").
    Labels at every zoom where there is room, with a hover that says there is a record to open.
  - **The march ends at Pergamum (2026-12-31, the owner's decision):** 94 stages, 70 legs, the raid on Asidates a sortie
    drawn thin; one licence, CC BY-SA 4.0, by tervio (`docs/DECISIONS.md`).
  - **Ready for a public repository (2026-12-31, the owner's request):** clean history (`docs/RELEASE.md`); the
    HydroRIVERS extract out of the repository (`scripts/fetch_rivers.py`; without it `fetch_geo.py` keeps the lines it has);
    the sentence on Claude, icon and preview picture.
  - **Lakes (2026-12-31, the owner's request):** 17 lakes the basemap lacked, Copais among them, the
    Dead Sea whole, and names on 29; the Mediterranean is "The Sea (Mediterranean)"
    (`docs/DECISIONS.md`, "Lakes: names, and those the map lacked"). Open: no source dates the
    shores of the Armenian and Anatolian lakes to 400 BC.

- Session set-up: dependencies installed, build passes on `master`, this file created.
- Wave 1a: the text. `scripts/fetch_text.py` parses `data/raw/pg1170.txt` into
  `data/anabasis_dakyns.json` (7 books, 51 chapters, 424 paragraphs, 274 marginal
  section numbers, 157 footnotes, no warnings). `scripts/build_text.py` renders
  `dist/anabasis.html`. `scripts/common.py` now holds the projection, loading,
  validation, citation resolution and link checking; `scripts/build.py` orchestrates
  and `scripts/build_map.py` does what `build.py` used to. Source and licence recorded
  in `docs/SOURCES.md`.
  - Finding that changed the plan: the Gutenberg text prints the section number on
    the line where the section *begins*, and only 79 of 424 paragraphs carry one on
    their first line (167 have one or more mid-paragraph, 177 none). So every marginal
    number is anchored, not only paragraph starts: `<p id="1.2.6">` where the number is
    on the first line, `<span class="sec" id="1.2.8">` where it is mid-paragraph, and
    `1.2.6b` for a paragraph with no number. A citation resolves to the nearest mark
    not above it. `docs/ROADMAP.md` is amended to say so.
  - Quirk of the source: one inline marker, "(3)" after Cleanor's name in II.5, has no
    footnote in the Gutenberg file. It is left as plain text.

- Wave 1b: provenance. `scripts/fetch_pleiades.py` tries the daily dump on
  atlantides.org, then per-place JSON at pleiades.stoa.org, then the GitHub mirror
  `isawnyu/pleiades-datasets` (`places.csv` + `names.csv`). The first two were refused
  by the session's network policy (recorded in `provenance.json` `meta.attempts`); the
  mirror worked. Result: 148 of 176 places matched (by name and respellings, confirmed
  by proximity within a per-feature-type distance; 19 hand-listed candidates by
  Pleiades id in `EXTRA_CANDIDATES`), 19 `stage_count`, 4 `centroid`, 4 `unsourced`,
  1 `modern_site`. `scripts/build_provenance.py` renders `dist/provenance.html`. No
  coordinate was moved.
  - For a human: Pleiades' Thapsacus is a rough point 735 km from ours (their note says
    the site is lost); Gymnias 127 km; Sittace 100 km; the Pontic Chalybes 299 km from
    our Armenian point (not matched); the Colchis region point 257 km from our
    Colchians centroid (not matched); Cayster plain and Caicus plain have only river
    namesakes in Pleiades (not matched, by rule). Unmatched altogether: Peltae, Ceramon
    Agora, Thymbrium, Mascas, Corsote, Pylae, Charmande, the King's Ditch, Cunaxa,
    Physcus, the villages of Parysatis, Caenae, the Armenian snow plain and villages,
    the Thracian villages, the Delta, the Melinophagi, Asidates' tower, Comania,
    Parrhasia, Egypt, Melanditae, Tranipsae.
- Wave 1c: the SVG map. `scripts/build_svg.py` renders `dist/anabasis_map.svg`: basemap,
  route, markers by confidence, anchor labels read from the template's `ANCHORS`,
  CSS-only hover/focus tooltip per marker (name, modern name, confidence, mentions by
  book), `:target` highlight, theme tokens with `prefers-color-scheme`, no script
  element (the build refuses one). Framed to the basemap box; 170 of 176 places drawn,
  the six outside the box named in `<desc>`.
- Wave 1 docs: README, DATA.md, DECISIONS.md, SOURCES.md, CLAUDE.md and the roadmap's
  anchor convention updated to match what exists.

- Wave 2: `refs` on every mention. All 241 mentions now cite their passage (321
  citations in all); every citation is checked by the build to be well-formed, in the
  mention's book, and to resolve to an anchor in the text (`refs_required=True`). Each
  section number was computed from the text by a chapter-and-phrase lookup, not typed
  in. Dakyns' spellings added to `alt_names` where they differ (Selybria, Adramytium,
  Larissa, Pergamus, Great Phrygia, Lusia, Maronea, Aeolid, Issi, Chalcedonia, Calpe
  Haven, Asiatic Thrace) and the forms Dakyns uses for peoples whose place name never
  appears as such (Carduchians and Kurds, Phasianians, Taochians, Scythenians,
  Tibarenians, Mossynoecians, Colchians, Thynians, Odrysians, Dolopes, Aenianes,
  Millet-eating Thracians, Temenite, Arcarnanian). `docs/DATA.md` updated.
  - **Book numbers corrected** (the passage the mention paraphrases is plainly in
    another book; the detail was left as written): Susa and Ecbatana 1 → 2 (2.4.25);
    Larisa (Thessalian) 2 → 1 (1.1.10); Dolopia, Aenis, Olynthus contingents 2 → 1
    (1.2.6); Egypt's troops in the King's line 2 → 1 (1.8.9); Parrhasia's Callimachus
    and Methydrium's Aristonymus 3 → 4.
  - **Chapter-level citations with `ref_note`** (the passage could not be found): the
    battlefield of Cunaxa (1.8, never named); Cilician warships at Issus (1.4, not in
    Dakyns); the Aeolis in Book I (1.1) and Book VII (7.8); a Zacynthian soldier (2.5,
    no Zacynthian anywhere in the text); Gambrium (7.8, from Hellenica III.1.6).
  - **Section-level citations with `ref_note`** (the passage exists but the text does
    not say quite what the mention says): Taurus ("the mountains", 1.2.21); the Pyramus
    (omitted by Dakyns, 1.4.1); Larisa of Aristippus (Dakyns' footnote, 1.1.9);
    Marathon, Salamis, Plataea (victories recalled, battlefields unnamed, 3.2.11);
    Assyria at Larissa and Mespila ("the Medes", 3.4.3); Democrates "a Temenite"
    (4.4.12); Cleanor "the Arcadian" in Book VI (6.4.22); Gorgion attached to Halisarna
    where Dakyns has Procles (7.8.14).
  - **For a human**: the places Xenophon does not name in the Anabasis in Dakyns' text
    are Marathon, Salamis, Plataea, Gambrium and Palaegambrium, the Taurus, Larisa
    (Thessalian), Zacynthus, and (in Dakyns only) the Pyramus. The halisarna/Gorgion
    mention looks like an error for Procles. None of these were removed or reworded.

- Wave 3: cross-links, all outputs.
  - Map: `anabasis_map.html#<id>` selects the place on load and on `hashchange` and
    brings it into view at the current zoom; selecting writes the hash (no history
    entry); each mention's citations link to `anabasis.html#<anchor>` through a
    citation-to-anchor table the build inlines (`meta.ref_anchors`); the place links to
    `provenance.html#<id>` and, when inside its frame, to the SVG.
  - SVG: tooltip mention labels link to the text, the name to provenance; an invisible
    bridge keeps the tooltip open while the pointer moves from the marker onto it.
  - Text: `scripts/seed_name_index.py` seeds `data/name_index.json` (393 forms, 313 of
    them occurring in the text; 3 ambiguous forms resolved per occurrence by book).
    `build_text.py` links every occurrence: 911 occurrences across 161 places, 0
    ambiguous occurrences left unlinked. `docs/NAME_REPORT.md`, written by the build,
    lists the 248 capitalised words that matched nothing (people, gods, Hellas and
    Hellenes, sentence-initial words) and the 14 places with no linked occurrence
    (all in the `ref_note` list above: the text never names them as such).
  - Provenance page: links to the map, the SVG (or "outside the frame" for the six
    places the SVG does not draw) and each mention's passage.
  - `dist/index.html` links the four outputs with a sentence each.
  - Validation: every link in every output is checked against a real `id`, or, for the
    map, against the place ids its script answers to; every citation anchor the map
    inlines is checked to exist in the text page. Browser checks (Playwright, not part
    of the build) confirmed hash selection, zoom untouched, tooltip hover and links.
  - Docs updated: README, DATA.md, DECISIONS.md, CLAUDE.md.

- Follow-up after the owner's inspection (post Wave 3):
  - **Context objects.** The seven places Xenophon never names (Marathon, Salamis,
    Plataea, Gambrium, Zacynthus, Larisa of Aristippus, the Taurus) are now
    `context: true`: background labels on both maps, muted and italic, explanation as a
    tooltip; not listed, not selectable, no mentions, no route stage. The Taurus was
    stage 14, so the march was renumbered. Counts now: 169 named places, 97 on the
    march, 234 mentions, 7 context objects. No coordinate moved.
  - **Alternative locations.** `scripts/seed_alternatives.py` adds Pleiades' point as
    an `alternative` where a settlement-like place matched Pleiades 15 km or more away:
    Gymnias, Theches, Sittace, Opis, the Wall of Media, Parthenium. Both maps light the
    alternative up, dashed and joined to our point, while the place is hovered or
    selected, with the explanation on the point; the detail panel and the provenance
    page list them. Hand-added alternatives with another source survive a re-seed.
  - Name index re-seeded without the context objects (387 forms, 2 ambiguous).
  - **The Euxine is no longer a stage.** Its point (in the sea north of Sinope) was
    stage 62, between Theches and the Macrones, so the route line ran out to sea. It is
    now a `route_nearby` place with no stage: sighted from Theches, then coasted along
    and sailed. Stages after it renumbered; the march has 97 stages.

- Wave 4: the Gulf head as it was, not as it is. Source as the roadmap decides: Geyer
  and Sauvage 2020, the 700–300 BC coastline, from the committed de Graauw digitisation
  (CC BY 4.0); no network used. `scripts/seed_paleo.py` writes `data/paleo.json`:
  a `coast` layer (2 lines, 22 vertices after joining: the bay and a 4-vertex fragment
  of the Khor Musa shore at the frame's edge), a `rivers` layer (5 lines, 80 vertices:
  Euphrates below Nasiriyah to a mouth near Teredon at `low` confidence; Tigris below
  32.2°N and its last reach to the bay head; Eulaeus/Karun K2; Choaspes/Karkheh) and a
  `lake` layer with no lines (Lake Hammar dropped, the Chaldaean lake being a point in
  the source). `common.substitute_paleo` drops the modern geometry inside each layer's
  box (4 coast pieces, 5 river pieces, 2 lake rings), joins the reconstruction to the
  modern lines within 0.03° (1 coast join, 2 river joins; the coast's SW end is 2 km
  from the modern Kuwait coast at the Khor Subiya mouth) and keeps the dropped shore for
  both maps to draw dotted. Validation per the roadmap (`common.validate_paleo`) runs in
  the build. Both maps: the reconstructed coast with the coast token and weight, the
  modern shoreline thin and dotted, PERSIAN GULF in the reconstructed water, one legend
  line from `paleo.meta.legend`. Provenance page: a section "The basemap at the head of
  the Gulf". Docs: README, DECISIONS (the disagreeing reconstructions, the classic line
  described and not drawn), SOURCES, DATA, CLAUDE.md.
  - Not drawn, and why (also in `paleo.json` `meta.not_drawn`): the three earlier
    coastlines and Tigris courses, the canals, the Karun's tracks K1 and K3, the Dez
    (nothing to join it to), the Chaldaean lake (a point, not an extent).
  - The AWMC/Barrington file is not used; nothing inherits ODbL.

- Wave 5: peoples and nations. Prominence derived from the mentions
  (`common.prominence`): 24 encountered (a `route` or `route_nearby` mention), 26
  mentioned, matching the roadmap's count. Both maps draw the 50 as labels in spaced
  capitals (`common.people_label`: "CARDUCHI"), no ring: encountered at full weight and
  always shown, mentioned smaller and muted under the existing toggle. The interactive
  map places the labels on every draw, settlement labels first, then peoples by priority
  (selected, hovered, encountered in route order, mentioned by name), each taking the
  first of nine offsets that keeps it clear, else hidden until the zoom makes room; the
  SVG is placed once by the build with the same offsets (21 candidates, all 50 placed
  clear). The label is the hover, selection, `:target` and hash target; the detail
  panel and the SVG tooltip say the prominence and the extent. Sidebar: a "Peoples and
  nations" section, encountered in route order then mentioned by name, same keyboard
  path. `data/areas.json`: 3 polygons, where a citable source lets an extent be argued:
  Cilicia (`argued`, the plain of 1.2.22 between its two Gates, sea side from the
  basemap), the Carduchi (`argued`, Tigris to Centrites, 3.5.15-17, 4.1.2-3, 4.3.1-2;
  east side closed at the upper Great Zab and said to be a convention), the Peloponnese
  (`conventional`, the basemap coast closed across the Isthmus). Drawn as a soft dashed
  area under the label (encountered) or an outline on hover and selection (mentioned).
  Validation per the roadmap (`common.validate_areas`, centroid tolerance 25 km; all
  three centroids inside). Provenance page: a prominence line and an extent line on all
  50 entries. Docs: DATA (areas file, the prominence rule), DECISIONS (each polygon's
  argument, and what is not drawn and why), SOURCES, README, CLAUDE.md, the roadmap's
  completion note.
  - **Not drawn, deliberately** (47 of 50): the Pontic and Armenian peoples and the
    Thracians have an extent along the route in the text and none across it; the
    provinces and Greek regions have conventional bounds in the Barrington Atlas, which
    could not be consulted (see Blockers); the Delta of Thrace's locality is unknown
    (Dakyns' note at 7.1.33). Each can gain a polygon once a map can be cited.

- Wave 6: sourced polygons for the peoples and nations (2026-10-01). `scripts/fetch_regions.py`
  reads the three Commons maps under `data/raw/`, fetches Natural Earth (coastline and
  countries, the GitHub mirror) and the Pleiades CSVs (the GitHub mirror), and writes
  `data/areas.json`; `--cache DIR` keeps the downloads, `--report` prints the check table.
  - **What the maps hold** differed from the roadmap's premises. The Anatolia map
    (CC BY-SA 3.0) has no region geometry: every path is a modern country outline or the
    inset, the regions are text; it sources nothing. The satrapy map (CC BY-SA 4.0) holds
    its borders only in three embedded PNGs (3390 × 1913 px, about 1.7 km a pixel); its
    81 paths are settlement markers and the frame. The Greek map (CC BY 4.0) is vector,
    and bounds the Troad, the Aiolis and Ionia as well as the Greek regions.
  - **Greek map fit**: an affine on twelve Pleiades control points (mountains, capes;
    median 4.9 km), then iterative closest point of the map's own sea polygon against
    the Natural Earth 10 m coastline: median 2.3 km, p90 11.1 km, p95 16.8 km over 9,247
    coast vertices. A conic was fitted for the record (median 2.0, p90 8.5 km) and not
    used, the roadmap's rule being a conic only above 25 km at p90. Borders snapped to
    the Natural Earth land and to each other where they stop short (all within 13 km),
    polygonised into 125 faces, labelled by the map's text. Written: Arcadia, Boeotia,
    Achaea, Acarnania, Thessaly, Magnesia, Aenis, Dolopia, the Troad, the Aeolis, Ionia,
    and the Peloponnese as the union of nine (12).
  - **Satrapy map fit**: a Lambert conformal conic with the map's vertical 50E meridian
    plus a similarity, seeded from the fourteen city labels the roadmap names (matched
    to Pleiades by id; median 59 km, enough to assign graticule lines) and refined by
    iterative closest point on the graticule raster: median 0.62 km, p90 1.12 km, max
    1.55 km over 23,183 pixels (lat_1 14.4, lat_2 49.6, lat_0 35.5, 1,628 m per unit,
    rotation 1.08°). Independent check: 40 city markers matched to Pleiades by name
    near the prediction, median 3.0 km, p90 7.6 km (worst Guzana 13 km). Regions: the
    empire fill split by the pink border pixels (dots on a line filled in; the dots-only
    minor borders, about 15 px apart, not recoverable), 981 pieces, 44 labelled by the
    map's own text, each border pixel given to the nearest piece; a satrapy's polygon is
    the piece that carries its label and nothing else, with Natural Earth sea sides;
    the width of every boundary a written region shares is in `meta.satrapy_raster`
    for a reader (the map ranks lines by width). Written: Armenia (the labelled western
    piece; an unnamed piece lies east of it), Media (clipped at 49E, two fifths cut),
    Cappadocia (Paphlagonia and Pontus inside), Assyria, Babylonia, Syria (Eber-Nari),
    Greater Phrygia, Lydia (Sparda), Cilicia (a vassal on the map), Thrace (Skudra) (10).
  - **Replaced**: Cilicia and the Peloponnese now carry the map's outline, with the
    Wave 5 ring as `alternatives[0]`, drawn dotted while the place is lit on both maps
    and listed in the panel, the SVG tooltip and the provenance page. The Carduchi stay
    argued. `data/areas.json`: 23 entries, 22 sourced, every sourced one with map,
    licence, fit residual and, where one exists, the cross-checks.
  - **Did not map** (`meta.unmapped`, 14 lines): Mysia (no inland border on the Greek
    map; the Hellespontine satrapy is not the people), Bithynian Thrace (same),
    Lycaonia and Pisidia (on no usable map), Paphlagonia (minor-satrapy dots),
    Phoenicia (inside Eber-Nari), Egypt, Persia and Hyrcania (outside the map box, as are
    their centroids), Arabia (the map's is 500 km from Xenophon's), Colchis (a vassal on
    the Rioni, 200 km from the Colchians, and label-only by rule).
  - **Cross-checks** (`checks` on each entry; `docs/DECISIONS.md` has the reading):
    Pleiades member hulls for 12 regions, AWMC arcs for 20; agreement where expected,
    disagreement for Armenia and Media (the whole region against the map's piece), the
    Troad (Pleiades' Troas reaches to Lampsacus), Ionia and Aeolis (islands), Cappadocia
    (the Barrington arc runs along the Taurus, in the map's unnamed southern piece).
  - **Anatolia map**: Turkey outline fitted to Natural Earth by ICP, median 2.7 km, p90
    10.9 km; its thirteen region labels lie 6 to 139 km from our centroids, within each
    region's size: a sanity check only (`meta.fits.anatolia`).
  - **Licence**: the ten satrapy polygons are CC BY-SA 4.0 (`docs/SOURCES.md` says so);
    the twelve Greek ones CC BY 4.0; nothing derives from the AWMC linework (ODbL).
  - Validation: a sourced entry must record its licence and fit residual (warning above
    25 km median); alternatives are validated like polygons. Build layout: `build_map.py`
    inlines `area.alternatives`, `licence`, `fit`; the template draws the alternative
    dotted; `build_svg.py` and `build_provenance.py` show source, licence, residual and
    alternative. Docs: DATA, DECISIONS, SOURCES, SOURCE_REVIEW (verdicts revised), README,
    CLAUDE.md, `data/raw/README.md`, the roadmap's completion note.

- Wave 7: relief under the lines, and detail that grows with the zoom (2026-10-01).
  - **Relief.** `scripts/fetch_terrain.py` reads the committed ETOPO 2022 DEM
    (`data/raw/etopo2022_15s_box.tif`, 7200 × 4080 cells at 15 arc-seconds) with
    tifffile, no GDAL, and writes `data/terrain.json`, `data/relief.webp` (the HTML map,
    2.0 MB), `data/relief.jpg` (the SVG, 2.8 MB) and `data/terrain_mask.png` (65 KB).
    The DEM's own resolution fits the budget, so no drop to 30 arc-seconds: the
    interactive map is 3.5 MB on disk (budget 8), the SVG 4.1 MB (budget 6); the sizes
    at 15" and the rule are in `terrain.json` `meta.budget`. One greyscale hillshade
    (azimuth 315°, altitude 45°, vertical exaggeration 2, a slope shade), water flat
    at mid-grey, placed by the projection under the water on both pages and blended
    with `mix-blend-mode: hard-light` at an opacity per theme (`--relief-blend`,
    `--relief-opacity`); no hypsometric tint.
  - **The water mask comes from vectors.** Natural Earth 10m land polygons (fetched
    from the GitHub mirror, the Caspian a hole in them), minus the ancient water of the
    Gulf head (the coast replace box split by the coast the build draws there into
    three faces: the bay, 37% modern sea, taken as water as the face holding most of
    the sea; the land face, 2%; a sliver at the frame's edge, 72%, water), minus the
    lakes the basemap draws at its fine level. 20.2 M land cells, 9.2 M water.
  - **Fine layers.** `scripts/fetch_geo.py` now writes `geo.json` with `fine` coasts
    (7,375 vertices, 102 pieces) and lakes (975 vertices) at 0.003° from the same
    Natural Earth layers, and `fine.rivers` from HydroRIVERS reaches of at least
    10 m³/s (19,556 vertices, 728 lines, merged at the junctions); the interactive map
    switches to them above zoom 3.5, the SVG draws the fine coasts and lakes with the
    coarse rivers. `common.substitute_paleo` applies the reconstruction to both levels
    and cuts the named rivers at the box. `geo.json` is 586 KB.
  - **The rivers Xenophon names.** `NAMED_RIVERS` in `fetch_geo.py` anchors 15 river
    places to a HydroRIVERS reach by hand and traces the main stem through it (4,016
    vertices): Maeander, Cydnus, Sarus, Pyramus, Chalus, Euphrates, Araxes (Khabur),
    Tigris, Zapatas, Centrites, Teleboas, sources of the Euphrates, Armenian Phasis,
    Harpasus, Colchian Phasis; four conventional (Teleboas, Harpasus, Armenian Phasis,
    the Euphrates sources). Five get no line and say why: Marsyas, Carsus, Dardas,
    Mascas, Physcus. The build warns for a place more than 5 km from its line
    (Centrites 40 km, Armenian Phasis 20 km, Zapatas 8 km, Colchian Phasis 6 km) and
    for the five without one; no point moved.
  - **Validation.** `common.validate_terrain`: bbox equal to the basemap's, image and
    mask dimensions and byte counts as the file says, every named non-water place on a
    land cell within one cell. Six are not and are warnings (Perinthus and Selymbria
    0.9 and 0.8 km off the 1:10m coast, the Delta of Thrace 0.9 km, the Carsus 2.8 km,
    Phoenicia's centroid 3.8 km, Antandrus 4.5 km); a `high` point more than three
    cells from land would fail, and none does. The build warns above either size
    budget. `validate_geo` covers the fine layers and the named rivers.
  - **Pages.** The template gains a `__TERRAIN__` slot, a ground rect for the image to
    blend against, two water groups toggled in `draw()`, a group for the named rivers
    (their identification as a tooltip) and the credit line "Relief: ETOPO 2022 (NOAA
    NCEI); rivers: HydroRIVERS (Lehner and Grill 2013)"; the SVG the same picture, the
    JPEG inlined; `index.html` credits both. Screenshots in both themes at the march's
    scale and at zoom (Cilicia, the Carduchian mountains, the Troad, the Gulf head)
    checked the blend, the switch and the named rivers.
  - **For a human.** The Centrites point (`medium`, "Botan Su") lies 40 km south of
    the Botan's course in HydroRIVERS, inside the Carduchian mountains. The Armenian
    Phasis point lies 20 km west of the Aras stem. Six places sit in the sea on the land
    mask (above). All recorded, nothing moved.
  - Docs: README, DATA (geo.json and terrain.json sections), DECISIONS (the blend and
    the resolution, the mask, the six places in the sea, the two levels, each river
    identification; the "rivers Natural Earth does not have" weak point rewritten),
    SOURCES, SOURCE_REVIEW (verdicts confirmed, two revisions), CLAUDE.md, the
    roadmap's completion note; `requirements.txt` gains tifffile.

- Wave 8: the line of march as a path, not a chord (2026-10-01).
  - **The legs.** `scripts/seed_legs.py` writes `data/legs.json`: 96 legs, one per
    consecutive pair of stages; 60 figures of stages or parasangs found in Dakyns'
    text through verbatim phrases in the script's `LEGS` table, their numbers parsed
    from his number words and their citations computed from the text (44 parasang
    counts in all, as the roadmap's 51 mentions less the seven that are not legs: the
    trench, the wall, the two city circuits, the canals, the satrap's village, the
    flight after the battle); 56 legs with a stage count, 40 with a full parasang
    count (808 parasangs) and one partial (the Phasis: 35 over the last seven of ten);
    132 clues, 30 constraints (bank 7, corridor 23), 34 legs with an attested way;
    modes: 84 march, 6 sail (Cotyora to Sinope and Harmene, Harmene to Heraclea and
    its headland, Chrysopolis to Byzantium, Salmydessus to Lampsacus), 6 mixed (the
    sick by ship from Trapezus to Cotyora: 4 legs; Heraclea to Calpe: 2); 2 zero-length
    (Thapsacus and its crossing, the Mascas and Corsote). A figure that spans more legs
    than one (the Gates to Tarsus, Lycaonia to Dana, the Psarus to Issus, the crossing
    to the Araxes, the Araxes to Corsote, the Tigris to the Physcus, Opis to the
    villages of Parysatis, the villages to the Zab, Cerasus to the Tibareni) sits on the
    leg where it ends with `covers`. Nothing from a commentary is a clue; the one
    commentator (Paradeisopoulos) is a note.
  - **The inference.** `scripts/infer_route.py` writes `data/route.json` in about a
    minute and a half: per leg, Dijkstra on a 16-neighbour directed graph over a
    padded window of the 15-arc-second DEM, the cost being Tobler walking time on the
    signed slope, water impassable from the Wave 7 mask, HydroRIVERS reaches as
    barriers priced by discharge (free under 10 m³/s, 1 h + Q/100 h to enter above it,
    uncrossable at 300 m³/s except within 3 km of a via point or a river-place
    endpoint), Itiner-e roads as a factor of 0.6–0.95 within 1 km, run with and
    without; the constraints of `legs.json` as masks (bank, avoid), penalties
    (corridor) and chaining (via). Sea legs are the shortest water path, coasting
    where the text says so; the Salmydessus-to-Lampsacus leg runs through the
    Bosporus. No window needed coarsening; no leg was unreachable. Parameters,
    sources and package versions are in `meta`; `docs/DECISIONS.md` describes the
    method for a reader who wants to reproduce it, with the per-leg table.
  - **The numbers.** 9 legs attested, 10 inferred, 77 uncertain (an endpoint `low` or
    a region's centroid, or the parasangs disagreeing); the roads moved 38 of the 88
    land paths by more than a kilometre, none of them in Mesopotamia, Armenia or the
    Carduchian mountains; 28 of the 40 parasang counts fall outside 4.5–6.5 km a
    parasang (the desert at 3.1 and 4.5, the Armenian and Pontic legs at 1.8–2.2, the
    region centroids at 11, 20 and 41); 6,787 km of path against 6,179 km of chords.
    The bank constraint was dropped on three legs whose endpoints lie on the other
    side of the HydroRIVERS Euphrates (the Arabia centroid, the King's Ditch and
    Cunaxa), and the file says so. A stage that sits on a blocking river (Thapsacus,
    Corsote) is a crossing like a river place; without that rule two legs had no path.
  - **The drawing.** Both maps draw `route.json` and nothing else: attested and
    inferred legs in the route token, uncertain dashed, sail legs dotted over the
    water, a mixed leg both; the legend says "Line of march, inferred from the terrain;
    dashed where uncertain" with a row for the sea. The stage slider shows the legs up
    to the stage; the intro draws one solid overlay path along the whole polyline and
    hands over to the legs. `build.py --chords` draws the chords instead and the legend
    says so. The provenance page gets "The line of march": per leg the numbers, one
    sentence of reasoning, the constraints applied and dropped, the notes, and links
    to the passages and the places.
  - **Validation.** `common.validate_legs` (one leg per pair in order, modes, every
    citation resolving, constraints and `attested` naming a clue, `covers` sane) and
    `common.validate_route` (one leg per pair, mode as `legs.json`, confidence from the
    vocabulary, first and last point within 1 km of the stages, every point in the
    box) run in the build; the fetch script samples every march path every 300 m
    against the mask and lists the legs where a sample lands on water, which are the
    legs whose stage itself lies in the sea (the Carsus, Perinthus, Selymbria, the
    Delta, Antandrus).
  - **For a human.** (1) The region stages: the inferred line has to pass through the
    centroids of Media (260 km east of the Tigris), Armenia (near Erzurum, north of the
    Teleboas), the Carduchi (Hakkari), Cilicia (east of Tarsus) and Babylonia (south of
    the battlefield), and makes excursions the army did not; the legs are dashed and the
    parasang diagnostics record it. (2) The Arabia centroid lies on the far bank of
    the Euphrates from the army. (3) The Scythini centroid is 7 km from Gymnias over
    four stages and twenty parasangs. (4) Dakyns' text has no Pyramus stage: his one
    stage of five parasangs from the Psarus to Issus covers 84 km. (5) The dataset
    puts Selymbria before the Thynians and sails to Lampsacus from Salmydessus, where
    the text has the army at Selybria after Salmydessus and sailing from the Propontis
    shore; the legs follow the dataset's order and say so. (6) Halisarna and Apollonia
    are stages the text has only as the home of rescuers; the legs are drawn and noted.
    Nothing was moved.
  - Docs: README (the line of march), DATA (legs.json, route.json), DECISIONS (the
    method, confidence, the findings, the per-leg table), SOURCES (roads, Tobler,
    Paradeisopoulos), SOURCE_REVIEW (verdicts), CLAUDE.md, the roadmap's completion
    note; `requirements.txt` says what infer_route.py uses.

- Wave 9: stages as points and regions, and the march as the most likely line
  (2026-10-01).
  - **Stage kinds.** `common.stage_kind` derives `point` or `region` from the feature
    type: 74 points, 23 regions (Lycaonia, Cappadocia, Cilicia, Syria, Arabia, Babylonia,
    Media, the Carduchi, Armenia, the Phasiani, Taochi, Chalybes, Scythini, Macrones,
    Colchians, Drilae, Mossynoeci, Tibareni, Bithynian Thrace, the Thynians, the Delta,
    the Melinophagi, the Troad). A region keeps its number, mentions, prominence and
    label and stops being a waypoint; the build fails if the first or last stage is a
    region. `data/places.json` was edited once, for the Thracian order: Selymbria moves
    from 80 to 84 and the Thynians, the Delta, the Melinophagi and Salmydessus up one
    (7.5.1, 7.5.12, 7.5.15, 7.7.1, 7.8.1; `docs/DECISIONS.md`). No coordinate moved.
  - **The legs.** `scripts/seed_legs.py` re-seeded: 73 legs between the point stages,
    each with `through` (23 region entries) and an extent per region from the script's
    `REGIONS` table: 4 `areas.json` polygons (Cilicia, Babylonia, the Carduchi, the
    Troad), 18 argued (9 discs about the label, 7 corridors along a river or the coast
    between two points, 2 polygons drawn from the text: Cappadocia and Armenia), 1
    unknown (the Delta). The Cappadocia, Syria, Armenia and Media polygons are not used,
    because the text puts the march outside them, and each says why. The Drilae are an
    excursion. 60 figures, each with a `span` of stage numbers (a region's marker counts
    as a stage); 32 legs with a full parasang count (791), 46 with a stage count; 134
    clues, 30 constraints (`until`/`after` added on two), 14 attested. Modes: 67 march,
    6 sail, every sail leg `cited`; 3 marches with a detachment `also_by_sea` (the sick
    from Trapezus and from Cerasus, the Arcadians and Xenophon's own division to Calpe);
    `mixed` is gone. What Wave 9 dropped from Wave 8 is in the file's
    `meta.changes_from_wave8`.
  - **The reconstructions.** `data/reconstructions.json`, curated by hand from the
    four readable sources under `data/raw/` (three agents read them for identifications
    with page and verbatim quote; every quote was machine-checked against the file):
    114 waypoints (Ainsworth 51, Rennell 41, Paradeisopoulos 2013 22) and 88 notes
    (identifications no coordinate could be given under the rule, with why). Coordinates:
    20 from the authors' own figures (Ainsworth's observed positions, p. 237; Rennell's
    and Paradeisopoulos' distances and bearings; points placed on a river the author
    names), 94 from a gazetteer (Pleiades, Natural Earth populated places, three
    HydroRIVERS confluences). 62 stages have a waypoint; 58 waypoints lie within 15 km of
    our point, 24 beyond 50 km. Validated by the build.
  - **The inference.** `scripts/infer_route.py` chains the regions by dynamic
    programming (a virtual source joined to every reachable cell of the previous region
    at its cost, so the best entry cells are chosen jointly), applies constraints per
    segment, treats the reconstructions as an attractor (0.8 per agreeing source within
    3 km, floor 0.5), runs every leg four times (roads and reconstructions each on and
    off) and records the movement, never routes a march over water (every 100 m
    sampled; two consecutive samples on water fail the run), snaps the five stages in
    the sea for the search only (the Carsus 2.8 km, Perinthus 0.9, Selymbria 0.8,
    Salmydessus 0.6, Antandrus 4.5), and writes `stages[]`, a marker on the line for
    every stage. 2.1 minutes, deterministic, parameters and versions in `meta`.
  - **The numbers.** 73 legs: 14 attested, 11 inferred, 48 uncertain (Wave 8: 9, 10, 77
    of 96), all drawn solid; the roads moved 26 of 65 land paths by more than 1 km, the
    reconstructions 11 of the 53 with a waypoint in reach (largest: Dana to the Gates
    7.0 km, Pylae to the Ditch 3.1 km); 26 of 39 parasang counts flagged (the absurd
    values of the centroids are gone: the worst are the Psarus to Issus at 16.8, where
    Dakyns lost a stage, and the Chalybes at 0.6, whose label stands west of the
    Harpasus); 5,190 km of path against 4,733 km of chords; no leg unroutable, no march
    path on water.
  - **The pages.** Both maps draw every march leg solid, sail legs dotted, and a small
    open marker on the line for each region stage; the interactive map lists a region
    as "through Lycaonia", draws each leg up to the marker of the stage reached, shows
    the leg's sentence of uncertainty in the stage's panel, draws a detachment's voyage
    thin, and has a "show uncertainty" toggle (off by default) that dashes the uncertain
    legs; the SVG is solid and does not draw the detachments. The legend reads "Line of
    march, inferred from the text, the terrain and the reconstructions" and "By sea".
    The provenance page gives each leg its regions and markers, its figures with the
    implied km per parasang, the two attractors' effects, the reconstructions
    considered (and which were in reach), the sail citation; each stage entry its
    marker, its leg's sentence and the reconstructions that identify it. Browser-checked
    with Playwright (slider, toggle, markers, the detail panel; no script errors).
  - **Validation.** `common.validate_legs` (one leg per pair of point stages, `through`
    equal to the regions between, every extent complete, sail cited, spans sane, a
    warning for a polygon not used without a reason), `validate_route` (markers one per
    stage, a region's a vertex of its leg inside its extent), `validate_reconstructions`
    (source, page, coordinate method, box, paraphrase length) run in the build; the
    water check is the fetch script's and fails. Running the build twice gives no diff.
  - **For a human.** (1) The dataset's Zapatas point (35.25 N, 43.63 E) and the stem
    Wave 7 drew for it lie on the Lesser Zab (139 m³/s there); the Great Zab, which every
    reconstruction reads, joins the Tigris 80 km north. (2) The Chalybes label stands
    west of the Harpasus and the Mossynoeci and Tibareni labels 23 and 57 km west of
    Cotyora, beyond the legs that pass them; the path loops west for the Chalybes
    (0.6 km a parasang) and the Pontic extents follow the text's order instead of the
    labels. (3) The reconstructions put Thapsacus, Cunaxa, Sittace, Caenae, the
    Euphrates sources, Gymnias, Theches and Cerasus 25 to 250 km from the dataset's
    points; recorded on the provenance page, nothing moved. (4) Where a corridor extent
    covers a whole leg the region's marker sits at the leg's start, as the roadmap's rule
    says (Cilicia, Syria, Arabia, Media, Bithynian Thrace). (5) The identifications the
    two allowed gazetteers cannot coordinate (Hınıs, Pasinler, Kağızman, Aydıntepe,
    Sandıklı, Kop Dağı, the Çaldıran plain) are notes until a gazetteer is admitted.
  - Docs: README, DATA (stage kinds, `through`, extents, `reconstructions.json`,
    `stages[]`), DECISIONS (the extent per region, the sea legs, the Thracian order, the
    reconstructions followed, confidence and the solid line, the diagnostics, the
    per-leg table re-run), SOURCES, SOURCE_REVIEW (the reconstructions re-verdicted, the
    gazetteers), CLAUDE.md, the roadmap's completion note. No new dependency.
- Wave 10, Phase 0: ground check (2026-10-14). The tree clean, the build twice with no
  diff, the venv importing every package in `requirements.txt`, and
  `infer_route.py` re-run here identical to the committed `route.json` apart from
  `meta.run`, `meta.seconds` and `meta.versions`, on newer packages than the cloud run
  (Python 3.12.3, numpy 2.5.3, scipy 1.18.1, tifffile 2026.9.20 against 3.11.15,
  2.4.6, 1.17.1, 2026.3.3), in 0.7 minutes.
- Wave 10, Phase 1: the scale bar (2026-10-14 to 2026-10-16). Both maps carry a scale bar in
  kilometres and in the book's units, parasangs and stadia, true at 38°N and saying so.
  - **The figures.** Dakyns' footnotes were searched first, as the rule says, and he
    gives them: "30 stades, nearly 1 league, 3 1/2 statute miles" (his note 2 to I.2,
    anchored at 1.2.1), so the parasang is the conventional 30 stadia (Herodotus 2.6,
    5.53) at 5.63 km and the stadion 188 m. The alternatives in use (177–185 m a
    stadion, 5.3–5.55 km a parasang) and the parasang diagnostic's finding on
    Xenophon's own (32 legs with a full count; median 4.4 km a parasang, quartiles 2.9
    and 5.5, spread 1.0–16.8; 23 of 32 below 5.3) are in `docs/DECISIONS.md`; the
    caption says "Xenophon's is sometimes shorter".
  - **Interactive map.** `scaleBar()` in the overlay, called from `draw()` and rebuilt
    only when the zoom or the viewport changes: one baseline, kilometres above it,
    parasangs below with their stadia under them, stadia alone once a parasang no
    longer fits (a threshold the viewport sets: a zoom of about 45 at 1000×700, beyond
    the zoom limit of 60 at 1400×900); each unit the largest value of its ladder no
    longer than a third of the viewport. The kilometres take 1, 1.5, 2, 3, 5, 7.5 × 10^n,
    whose steps never exceed 5/3, so the kilometre bar is always between a fifth and a
    third of the viewport (20.0 to 33.3 per cent over the whole zoom range at widths of
    1080, 680, 500 and 420 px); a first pass used 1-2-5, which a review found falling
    to 2/15 of the width over a third of the zoom range. Parasangs and stadia take whole
    numbers, 1, 2, 3, 5 × 10^n. The budget shrinks where the legend leaves less room; tick labels at every tick, every other or the
    ends as the spacing allows; right-aligned above the pan hint, at the bottom where
    the hint is hidden; hidden under 420 px; theme tokens only. `PARASANG_KM` and
    `STADIA_PER_PARASANG` sit beside the projection constants and the caption's figure
    is printed from them.
  - **SVG.** A fixed bar, 400 km over the baseline and 60 parasangs (1,800 stadia,
    numbered at every other tick) under it, its length computed in `build_svg.py` from
    `common.px`, `K` and the frame's scale (0.456 user units a kilometre, so 182.4
    units, the 4.56° of longitude that 400 km span on the grid at 38°N); `build_svg.py`
    reads the two unit figures out of the template so the maps cannot drift; still no
    script element. The first pass put the bar inside the legend, which grew 98 units
    and covered the Lacedaemon and Asine markers; the bar now has its own box right of
    the legend, over the empty land south of the Mediterranean, with the source credits
    moved under it, so the legend is shorter than before Phase 1 and also clears Crete,
    whose marker it used to half cover. The build now fails if either box covers a
    place's marker.
  - **Verified.** `--check` passes; the build twice gives no diff; rendered headless at
    1400×900 and 1000×700 in both themes (500 km over 100 parasangs), in a 440-px and a
    390-px iframe (headless Chrome lays nothing out under 500 px wide: the bar shown at
    440 with the hint hidden, hidden at 390), and at zooms of 6 and 40 at 1400×900
    (10 parasangs, then 1 parasang = 30 stadia) and 60 at 1000×700 (stadia alone, 0 to
    20); the SVG's bar read against its legend and checked against the grid in
    numbers. After the review's two fixes: the ladder checked in numbers over the whole
    zoom range, both pages rendered again (500 km at the default view and 100 km zoomed
    in, about a quarter of the width; the SVG's two boxes clear of every marker).
    Sizes: `anabasis_map.html` 3,692,109 bytes, `anabasis_map.svg` 4,253,635 bytes,
    under the 8 and 6 MB budgets.
  - Docs: DECISIONS (the figures, the sources, the diagnostic's numbers, the 38°N
    statement), README, CLAUDE.md, this file. `docs/ROADMAP.md` untouched. No new
    dependency.
- Wave 10, Phase 2: episodes, the candidates (2026-10-16). `docs/EPISODES.md` lists
  183 candidate episodes for the owner to choose from, by book in text order, each with
  its number (II.3, the third of Book II), its id, a suggested tier, where it happened,
  how surely, one line of what happens and its passages linked to the text. **Owner checkpoint: mark the rows to keep.**

  | | count |
  | --- | --- |
  | candidates | 183 |
  | tier A, B, C | 40, 81, 62 |
  | at a place, on a leg, in a region, not locatable | 116, 51, 12, 4 |

  - **How.** One reader per book listed every candidate (216 rows); a merger dropped
    duplicates and fragments of one incident (to 177), read every one of the 444 cited
    sections to check it narrates the incident (one citation moved, two added), checked
    every place and leg against the data, set the tiers and rephrased three one-lines
    that ran too close to Dakyns; a completeness critic named what was missing, a
    second reader per book found it in the text, and a final merge took 7 rows in.
  - **For Phase 3.** The readers' kinds include `other` (51) and `diplomacy` (16),
    outside the legend set the roadmap names; they need mapping when the chosen rows
    become `data/episodes.json`. A position on a leg is the share of the leg's stages
    the text supports, not of its drawn length, and two rows on leg 39 and leg 43 sit
    out of text order on purpose (the army retraced a day); Phase 3 fixes the
    convention. The three distance tallies of the manuscripts are listed but are not
    incidents.
- Wave 10, Phase 4: divided marches, the cases (2026-10-16). `docs/DECISIONS.md`,
  "Divided marches: the cases, for the owner's approval", holds the case table and the
  model per case. **Owner checkpoint: approve the cases and answer the three questions
  there; nothing is built until then (Phase 5).**

  | | count |
  | --- | --- |
  | cases read | 67 |
  | divisions | 4 |
  | borderline, not proposed | 25 |
  | not divisions | 38 |

  - **The four.** Menon's division into Cilicia while Cyrus took the Gates (Iconium to
    Tarsus, legs 10 to 12); the sea party from Trapezus to Cerasus and again from
    Cerasus to Cotyora (legs 49 and 50, today's `also_by_sea`); the three-way division
    from Heraclea to Calpe (leg 55). The fleet off the Syrian coast, one of the
    roadmap's starting points, is borderline: likely, but its voyage is not narrated.
  - **How.** One reader per book listed every separate movement, borderline ones
    included (65); one judge per book read each case's passages, gave the verdict,
    corrected the units, places and citations, and found 2 the readers missed.
  - **For the model.** Menon's way has no road in the text, and a least-cost path from
    Iconium to Tarsus would use the Gates the text rules out for him, so the branch needs
    an argued constraint (Rennell 1816 gives him the Gülek pass and Cyrus a pass near
    Tyana). Xenophon's landing between Heraclea and Calpe is unnamed (Ainsworth: the
    Alabli river; Rennell: the Sakarya mouth), and the rule that his way is the main line
    would turn leg 55 into a voyage and a march.
- Wave 10, side task A: the mention audit (2026-10-16, cloud session, PR #7). Every
  mention of `places.json` and every clue, figure, halt and sail citation of
  `legs.json` checked against the passage it cites; the record, with every fix's
  before and after, is `docs/MENTION_AUDIT.md`.

  | | checked | fixed | proposed |
  | --- | --- | --- | --- |
  | mentions | 234 (314 citations) | 38, on 37 places | 8 |
  | clues | 134 | 14 reworded or re-cited, 5 split off (139 now) | 0 |
  | figures | 60 | 0 | 4 |
  | halts | 24 | 0 | 1 |

  - **Fixed.** Details the text contradicts or does not contain (the King's Ditch's
    breadth given as its depth, the Trapezus games called funeral games, date wine
    called dates), 11 citation lists, 4 kinds, 3 persons and 4 `ref_note`s; the
    Gorgion mention at Halisarna is Procles, as Waves 1 to 3 suspected. No detail
    repeats more than five words of Dakyns.
  - **The line did not change.** Two reworded clues are the attested clues of legs 39
    and 55, which `route.json` copies into `attested_by` and the sentence, so
    `infer_route.py` was re-run; checked locally before the merge: every leg's points,
    every stage marker and every diagnostic identical to the previous file.
  - **A quirk of the source.** The Gutenberg file sometimes prints a section number on
    the line after the one where the section begins, so the mark-in-force rule lands a
    section early (Thapsacus cited 1.4.8 for 1.4.11); 5 confirmed cases, the mentions
    and clues among them fixed, the rest a proposal.
  - **Owner checkpoint: proposals P1 to P11** in `docs/MENTION_AUDIT.md` (an unnamed
    person on a `person_origin`, ethnics the text does not give, an unsupported Aeolis
    mention, Hellespontine Phrygia, three figure and halt citations a section early, the
    Zapatas figure's span, the Mossynoeci's stage count).
- Wave 10, side task B: the research for Phase 8 (2026-10-16, cloud session, PR #8).
  Both parts of Phase 8 written up as proposals in `docs/CORRECTIONS.md`, each with
  what stands now, the sources with page or passage, the confidence, the effect on the
  line from a scratch run of `infer_route.py`, and one line: approve, decline or needs
  a source. No data changed.

  | | approve | needs a source | decline |
  | --- | --- | --- | --- |
  | (a) alternatives | 4 (Theches, Certonus, the Centrites, the Armenian Phasis) | 0 | 2 (the Teleboas, the Colchian Phasis) |
  | (b) deficiencies | 8 | 4 | 1 |

  - **Method.** A fresh environment first reproduced the committed `route.json`
    exactly (apart from run time and versions, on Python 3.13 and newer packages);
    then eleven full runs, one per scenario, no march path on water, no leg
    unroutable.
  - **Recommended (b).** The Zapatas to the Great Zab's mouth (the Caenae leg then
    reads 10.5 km a parasang and disagrees with the text, because the dataset's Caenae
    and villages of Parysatis sit about 90 km south of both authors'; that knock-on
    needs a source); the Mossynoeci and Tibareni labels to their Pleiades points; the
    Centrites to Paradeisopoulos' crossing; Dakyns' single stage put on Psarus to
    Pyramus (leg 15 becomes inferred); Antandrus, the Carsus and Phoenicia's label off
    the water; corridor markers at the run's midpoint.
  - **Open (b).** The Chalybes label has no source on the dataset's route; Perinthus
    and Selymbria need a finer coast than any source the cloud could reach; the Greek's
    second Pyramus figure needs the owner's ruling; the Delta of Thrace is declined.
  - If every approval is taken: legs 14/12/47 instead of 14/11/48, three snapped
    endpoints instead of five, 27 flagged figures instead of 26. **Owner checkpoint:
    approve or decline each proposal; Phase 8 then makes the approved ones and re-runs
    the line once.**
- Wave 10, Phase 7: the name report (2026-10-16). Every capitalised word the index
  did not link is now linked, set aside as not a place, or an open question with a
  note; the report lists only the open questions.

  | | before | after |
  | --- | --- | --- |
  | occurrences linked | 911 | 920 |
  | surface forms linked | 238 | 249 |
  | forms in the index | 387 | 398 |
  | words ignored | 0 | 195 |
  | open questions, each with a note | 0 | 42 |
  | words matched by nothing | 248 | 0 |

  - **How.** The 248 words were classified in five batches by readers who read each
    word's occurrences in the text, each batch re-checked by a second reader (13
    verdicts changed), the 49 that were not plainly ignorable reviewed again by hand
    against the text, and the whole verified once more by an independent reader, who
    changed three: "Asiatics" is Dakyns' word for the Greek *barbaroi*, not an ethnic
    of Asia, and is ignored; "European" occurs only in "European Thracians", now a form
    of Thrace; "Euodean" is a place-ethnic Dakyns' note calls doubtful, now open. A word goes into `IGNORE` only when no occurrence names a
    place: people, gods and heroes, festivals and dances, transliterated Greek,
    misprinted personal names and sentence-initial words.
  - **Forms added** (`EXTRA`): the Gutenberg misprints Archaeans, Asniaean,
    Lacedeamonians, Ochomenian, Pesians and Thapascus, which name Achaea, Asine,
    Lacedaemon, Orchomenus, Persia and Thapsacus; Colchis for the Colchians' country;
    Dakyns' Salmudesian and Salmydesian; and "Western Armenia" and "European
    Thracians" as one form each, so that "Western" and "European" are not linked or
    reported on their own.
  - **Not linked, and why.** The Chaldaeans are not made a form of the Chalybes: the
    text uses both names, and the identification is a commentator's. Hellas, Asia and
    Europe and their ethnics wait on whether a continent-scale label belongs on the map.
  - **New in the index: `OPEN`.** The roadmap foresaw only `IGNORE` and `EXTRA`; a word
    that may name a place the index cannot link needed a third answer, so the seeder
    has an `OPEN` table (word to note), the index an `open` key, and the report an
    "Open questions" section with each word's count, first citations and note. The
    build checks that a word is at most one of a form, ignored or open and that each
    open word has a note, and the report names ignore and open entries that no longer
    occur.
  - **Found.** 30 of the open words are places Xenophon names that the dataset lacks,
    four of them on or beside the march (Atarneus, the Carcasus, Ophrynium, Parium):
    listed under "To do" for the owner's choice, with the Pleiades ids looked up for
    the four. And the text parser's handling of Dakyns' note 4 to VII.5, also under
    "To do".
  - Docs: DATA (`name_index.json`: `ignore`, `open`, the checks), CLAUDE.md (the four
    tables), this file. No new dependency.
- Wave 10, Phase 3: episodes on the maps (2026-10-16). At the checkpoint the owner took
  all 183 candidates and changed the rule: highlights on the overall map, every episode
  with a high location on zooming in, a book menu, the rest listed until located.
  `data/episodes.json` (curated by hand, never seeded) holds them, numbered as in
  `docs/EPISODES.md`, with the `highlights` list to tweak.

  | | count |
  | --- | --- |
  | episodes | 183 (I 39, II 24, III 19, IV 26, V 24, VI 21, VII 30) |
  | located at a place, on a leg, in a region, nowhere | 116, 51, 12, 4 |
  | location high, medium, low | 101, 44, 38 |
  | drawn (high, at a place) | 101 |
  | highlights | 24: the owner's 8 in Book I, then 3, 2, 4, 2, 2, 3 |

  - **Interactive map.** A diamond per place (token `--episode`) above and to the left
    of the place's marker: the highlights at every zoom, every drawn episode above the
    labels' zoom (1.9) or when its book is chosen. The book menu (All, I to VII) fits the
    book's stretch of the march, the one control that sets the zoom, and moves the stage
    slider on if needed. A Places/Episodes tab over the list: the episodes by book,
    highlights in heavier type, the undrawn muted with the reason on hover. The panel
    lists every episode drawn at a place, each with its passages; a place's own panel
    lists its episodes; `#ep-<id>` selects one. Rendered headless and checked at the
    overall view, Book IV, zoomed in at Tarsus and on an undrawn episode.
  - **SVG.** The 24 highlights with their tooltip and a legend row; the build fails if a
    diamond lies under either legend box.
  - **Text page.** A diamond note beside the paragraph where each episode's first
    citation lands, linked to it on the map (183 notes).
  - **Provenance page.** An "Episodes" section, one entry per episode (where, how
    surely, why, passages, whether drawn), and each place's entry lists its episodes;
    the page grows from 448 to 617 KB.
  - **Validation** (`common.validate_episodes`): ids and numbers, the number's book that
    of the first citation, citations resolving, places, legs and regions existing, the
    200-character cap, a note on each, every highlight drawn. Counts in `meta.counts`.
  - Dropped from the plan: `kind` and the tiers (one symbol; the highlights do their
    work). Three location notes rid of file names. Sizes: `anabasis_map.html` 3,760 KB,
    `anabasis_map.svg` 4,181 KB.
  - Docs: DATA (`episodes.json`), DECISIONS (the rule, the highlights, the book menu's
    zoom), CLAUDE.md, README, ROADMAP (the owner's revision), EPISODES.md (now the Phase
    2 record). No new dependency.
- Wave 10, Phase 5: divided marches, the line (2026-10-16). The owner approved D1 to
  D4 and ruled that the body Xenophon was with is the main line; Q2 read as the first
  option, Q3 answered by that rule (`docs/DECISIONS.md`, "The owner's answers").

  | | count |
  | --- | --- |
  | branches | 5 over 4 cases: 2 march, 3 sail; 1 attested, 3 inferred, 1 uncertain |
  | legs divided | 6 (10, 11, 12, 49, 50, 55) |
  | legs by confidence | 13 attested, 11 inferred, 49 uncertain (leg 55 from attested to uncertain) |
  | leg 55 | 22 km by ship to Ainsworth's landing at the Elaeus, 120 km inland by the Düzce plain; was 116 km along the coast |

  - **Data.** `branches[]` in `data/legs.json` from a `BRANCHES` table in
    `seed_legs.py`, cited like legs; a `voyage` on leg 55, the landing argued with its
    source; two new constraint forms, `inland` (min_km from the sea, ends excepted:
    "the heart of the country") and `avoid` `around` a place (Menon clear of the
    Cilician Gates by 15 km); Menon's lost companies moved from leg 12's clues to his
    branch; leg 55's coast corridors moved to Cheirisophus' branch. `also_by_sea` is
    gone from the data and the code (the validators reject it). Ainsworth's road
    through the Düzce plain became a waypoint (Pleiades 845049); Rennell's Sangarius
    landing stays a note, named in the leg's.
  - **Inference.** The march runs factored into one function for legs and branches;
    leg 55 runs as a water path to the landing and a march from it, joined at
    `landing_vertex`; every branch runs as a leg (a march four times); a branch never
    takes a leg's waypoints, only its ends' and regions'. Water check over the march
    branches and the march part of leg 55: no failure. Deterministic twice (the second
    run identical but for timings). Every leg outside the divided ones unchanged; the
    stages' km along the line shift by 26 km after Calpe.
  - **Maps.** Branches thin under the line (1.4 px, dotted by sea), shown by the slider
    in step with the main line between their ends (`reveal`, from the build); leg 55
    dotted to the landing; a legend row on both maps; the leg sentence names the other
    bodies. Rendered headless at Cilicia and at Heraclea.
  - **Provenance page.** Each branch under the last leg it spans, with its body,
    leader, size, path, constraints, sentence, notes, clues and passages; leg 55's entry
    gives the voyage and the landing's source.
  - Docs: DATA (branches, voyage, the constraint forms, route.json's new fields),
    DECISIONS (the answers, the table of branches, the sea rule), CLAUDE.md (the sea
    rule rewritten for branches), README, ROADMAP. No new dependency.
- Wave 10, Phase 6: provenance cards for the legs (2026-10-16). The line-of-march
  section of `provenance.html` is now a method summary and 73 leg cards, with the 5
  branch cards each after the last leg it spans.
  - **Summary.** The counts of the line, the pointers to `scripts/infer_route.py` and
    `docs/DECISIONS.md` (by path and by GitHub link), and the 19 terms the cards use,
    each a `<dfn>` with an anchor `#term-<key>`: least-cost path, walking time, chord,
    water impassable, river barrier, extent, constraint, attractor, snapped, parasang
    diagnostic, flagged, attested, inferred, uncertain, sail cited, sail must have been,
    voyage, branch, divided. An index of the legs and the branches.
  - **A leg card** (`#leg-N`): the stages and regions; the mode (a sail leg's or a
    voyage's citation, the landing's source); Xenophon's figures and halts, cited;
    path, chord, detour and walking time; the parasang diagnostic per figure; what the
    roads and the reconstructions did, with the waypoints considered; the constraints
    applied and dropped; snapped ends; each region's extent with its source and marker;
    the branches; the clues and notes beside, with their passages; the confidence and
    its sentence at the head; links to the two place cards and to the map. **A branch
    card** (`#branch-<id>`): the body, leader and size, where it parted and rejoined,
    the legs it spans, mode, path, influences, constraints, clues and notes.
  - **Checks.** A card links every term it uses; the build fails on a term the summary
    does not define (`TERMS` in `build_provenance.py`), and `check_links` resolves every
    `#term-`, `#leg-` and `#branch-` anchor. The page is 707 KiB (626 before), under the
    megabyte.
  - Also: the reconstruction sources are named "Ainsworth 1844" rather than "W. F.
    Ainsworth" on the place cards too; the map's sidebar links each leg to its card;
    Menon's avoid constraint names the Cilician Gates (the inference re-run, that
    string the only change). Docs: DECISIONS, CLAUDE.md, the landing page's sentence.

- Wave 10, side task D: locating the episodes not drawn (2026-10-16, cloud session,
  PR #9, merged as 7ee28cb). `docs/EPISODE_LOCATIONS.md` takes each of the 82 episodes
  whose location is not high: what the text says of where it happened, whether a place
  of the dataset or the text's own figures place it better, what Ainsworth, Rennell,
  Paradeisopoulos and the gazetteers give, and a proposal ending in approve, decline or
  needs a source. No data changed.

  | | count |
  | --- | --- |
  | examined | 82 (I 8, II 11, III 11, IV 20, V 10, VI 8, VII 14) |
  | approve, decline, needs a source | 44, 38, 0 |
  | approvals with a new `at` | 25 (22 new fractions on the same leg, 3 new kinds of location) |
  | confidences raised | 7: five to high (III.7, IV.11, IV.13, IV.15, VI.14), two to medium |
  | drawn if all approved | 106 of 183 (101 now) |

  - The owner's examples: IV.3 (the Carduchian pass, D15) moves from 0.88 to 0.90 of
    leg 39, IV.25 (the mad honey) from 0.78 to 0.67 of leg 48, IV.18 (the Taochian
    stronghold) from 0.44 to 0.60; none becomes high, for want of a point any source
    gives.
  - Six questions for the owner (E1 to E6), among them whether `at` should gain a
    point form (recommended: not now) and an `at` on a branch, which Phase 5 now makes
    possible.
  - Found beyond the episodes: the Fenik waypoint of `data/reconstructions.json` lies
    16.6 km off its Pleiades place (874648); stathmos counts of legs 39 and 48, Greek
    section numbers in notes and pages in the reconstructions to check (the list is in
    the document). Under "To do".
- Wave 10, side task C: the places Xenophon names that the dataset lacks (2026-10-16,
  cloud session, PR #10, merged as 9e5fce9). `docs/MISSING_PLACES.md` takes the 30
  places of the `OPEN` table, C1 to C30, the four on the march first: every occurrence
  cited, whether the army was there, a Pleiades match from the GitHub mirror, a
  proposed `places.json` entry, the `OPEN` words it would make forms, and for the four
  on the march what would change. No data changed.

  | | count |
  | --- | --- |
  | proposals | 30: 26 approve, 3 need a source (C11 the Mardians, C16 the Ephesian Selinus, C27 Locris), 1 decline (C30 the Lyceum) |
  | if all are taken | 195 named places (169 now), 51 peoples, 265 mentions (234), 16 open questions (42), about 36 more occurrences linked |

  - Only C3, Ophrynium, touches the line: a new point stage between Lampsacus and the
    Troad (7.8.1), splitting leg 63 (98 stages, 74 legs, episodes VII.23 and VII.27
    re-placed, the inference re-run). C1 Atarneus is beside the march with no
    constraint; C2 the Carcasus is a route place whose Pleiades stream leg 70 as drawn
    never crosses, a diagnostic only; C4 Parium is Xenophon's alone (D24).
  - Seven new river places would each warn "no river line" until `fetch_geo.py`'s
    `NAMED_RIVERS` takes them; "Selinus" names both rivers in one sentence and stays
    unlinked.
- The owner's answers to the mention audit's Gutenberg question and to E1–E6 of the
  episode locations (2026-10-16, local).
  - **Gutenberg quirks do not show in the outputs** (the owner's answer on the mention
    audit, settling P8 and P9). Checked against Brownson's Loeb translation (Perseus),
    196 of the 274 marginal section numbers stand a line or more after the words their
    section begins with; `scripts/fetch_text.py` places every one there
    (`SECTION_STARTS`), corrects 33 transcription misprints (`ERRATA`), drops the
    orphan "(3)" after Cleanor and attaches the continuation of note 4 to VII.5 (421
    paragraphs now). The text page sets the transliterated Greek in italics and the
    quotes curly. Every citation re-read against its new window: 13 mention citations
    and those of 5 episodes moved, 3 mentions gained one, and the re-seeded legs moved
    their own (legs 2, 21, 30, 38, 49, the Arcadians' branch; P9's three among them).
    The inference re-run changed those citations and the two new stage names, no line.
    The name index lost the misprints it had kept as forms or ignore words (and gained
    Neon, whose lower-case "neon" had been the Aeschylus line in the body).
  - **Episode locations** (`docs/EPISODE_LOCATIONS.md`): E1 yes, with heuristic names
    for the stages the text describes but does not name ("Snowy plain near Erzurum",
    "Underground villages near Erzurum", after Paradeisopoulos; since 2026-12-31 "in Armenia"); E2–E6 as recommended;
    all 44 approvals taken. 106 episodes drawn (101 before). New `at` form
    `{"branch": id, "fraction": f}` (I.13 on Menon's branch at the Taurus crest, 0.69);
    VI.9 re-measured on the redrawn leg 55 (0.91); VI.5 on leg 51, its citation kept.
  - Docs: DECISIONS (the text without the file's quirks; the episode answers), DATA,
    ROADMAP (conventions), SOURCES, CLAUDE.md, the two proposal documents.
- Wave 10, Phase 8, and the owner's answers to the three proposal documents
  (2026-10-21, local). The owner took every recommendation of `docs/MENTION_AUDIT.md`,
  `docs/CORRECTIONS.md` and `docs/MISSING_PLACES.md`, and ruled that every decision stays
  revisable once a first version is on the web and external feedback comes in.
  - **Mention audit:** P1 widens `person_origin` to a named or singled-out individual;
    P2, P3 drop Artagerses and Polynicus; P4, P5 delete two unsupported mentions; P6 a
    `ref_note` (Book VI's Phrygia is Hellespontine); P10 the four desert stages one
    figure over 42–44; P11 the Mossynoeci's eight stages from their marker.
  - **Missing places:** 26 added at their Pleiades points, pinned in
    `fetch_pleiades.py` with the reasons; five citations moved to the re-anchored marks;
    26 words out of `OPEN`. Ophrynium is stage 86 (98 stages, 74 legs) and VII.23 is
    drawn at it. Seven new river places: six stems in `fetch_geo.py` (the Iris traced
    to the sea past the Kelkit by a new `to_mouth` option), the Selinus none.
  - **Phase 8:** alternatives for Theches, Certonus and the Armenian Phasis (a `HAND`
    table in `seed_alternatives.py`); the Zapatas to the Great Zab's mouth, its stem
    re-anchored; the Centrites to the Botan's mouth; the Mossynoeci, Tibareni and
    Phoenicia labels and Antandrus to Pleiades' points; the Carsus to the Gates; Dakyns'
    five parasangs on the Pyramus stage; every region marker at its run's midpoint.
    Each moved point keeps its old position in its provenance `reasoning`; the
    reconstructions' distances recomputed.
  - **The line:** one run of `infer_route.py`. Only the expected legs changed: the
    Pyramus leg to Issus no longer uncertain, the Carsus leg zero-length, the Zapatas
    legs (the Caenae stretch now 10.5 km a parasang, flagged and disagreeing, the cost
    b1 named), the Carduchian and Armenian legs, the split at Ophrynium, Antandrus'
    two legs; six region markers moved. The episodes measured along legs 37, 39 and 40
    re-measured by the rules their notes give. The diagnostics table in
    `docs/DECISIONS.md` regenerated.

  | | before | after |
  | --- | --- | --- |
  | named places, stages, legs | 169, 97, 73 | 195, 98, 74 |
  | peoples (encountered + mentioned) | 50 (24 + 26) | 51 (25 + 26) |
  | mentions | 234 | 263 |
  | open name questions; occurrences linked | 41; 917 | 15; 952 |
  | legs attested, inferred, uncertain | 13, 11, 49 | 13, 13, 48 |
  | parasang figures flagged | 26 of 39 | 27 of 39 |
  | stages snapped from the sea; places in the sea | 5; 6 | 3; 3 |
  | named rivers drawn, without a line | 15, 5 | 21, 6 |
  | places with alternatives; episodes drawn | 6; 106 | 8; 107 |

  - Open, each needing a source: Caenae and the villages of Parysatis (b1′), the
    Chalybes (b2c), a finer coast for Perinthus and Selymbria (b5a), the Mardians
    (C11), the Selinus at Ephesus (C16), Locris (C27). Two build warnings are new and
    honest: the Halys and the Iris stand 92 and 20 km off their drawn rivers, Pleiades'
    point for each being the centre of a box over the whole course.
  - Found in the browser check and fixed: the map's sidebar and the provenance page's
    place cards named a leg's ends by their ids ("theches to trapezus", "mount ida");
    they now give the names.
  - Docs: DECISIONS (the answers, the river table, the markers rule, the extents, the
    Pontic labels and the Zab), CLAUDE.md, README, DATA, the three proposal documents.
- The side findings of `docs/EPISODE_LOCATIONS.md` checked against their sources
  (2026-10-21, local), and what was wrong fixed:
  - **Waypoints:** the Fenik waypoint moved to Pleiades 874648 Pinaka/Phaenica
    (Barrington: "formerly Fenek"), pages 153–155 (Ainsworth's tabled latitude meets the
    Tigris twice and the wrong reach had been taken, 16.6 km off); the Ilıca spring to
    Pleiades 874410 Calcidava (Barrington: Ilıca) instead of 15 km from Erzurum, and the
    underground villages 15 km west of it, as Paradeisopoulos (p. 658) chains them.
    Rennell's pages corrected against the OCR: Lycaonia p. 36; Harmene and Sinope
    p. 261, Heraclea p. 262, Calpe and Chrysopolis p. 265; the Colchian mountain
    pp. 245–247, the Drilae p. 260, Asiatic Thrace and the landing p. 264.
  - **Legs:** leg 48 counted the Macrones' three days of escort (4.8.8) as three more
    stages; all three commentators read them as the three of 4.8.1, so the figure spans
    Theches to the Colchian border (8 stages became 5; 10 parasangs at 4.2 km instead of
    2.1, no longer disagreeing). Notes added where the integer stage model cannot say it:
    leg 27 (the trench met mid-march, so half that stage lies on leg 28) and leg 39 (six
    marching days Xenophon does not count as stages). The notes' stray Greek section
    numbers and a misreading corrected: 4.1.1 for 4.1.5, 5.2.27 for 5.2.32, Medosades,
    not Xenophon, visiting at Selybria (7.2.28); in DECISIONS 4.1.1 and 4.3.1.
  - **Mentions and episodes:** the snow plain's mention gave it the next day's
    frostbite and snow-blindness (4.5.12), now on the underground villages' mention; the
    notes of III.12, VI.8 and VI.16 corrected (the opening sixth of the stretch to
    Zakho; the thirty stades are the villages' only; the seven miles are the way back
    from the later battle); the leg 39 episodes set to the values the document gives
    under b3, on exactly the line drawn now.
  - One more run of `infer_route.py`: no line moved; only leg 48's diagnostic changed.
  - Recorded, not changed: the Pleiades traps (`docs/SOURCE_REVIEW.md`); Charmande, the
    Delta and the Drilae, below under "To do".
- Wave 11, the first web version, prepared (2026-10-21, local; `docs/RELEASE.md`). Steps
  2 to 5 of the owner's outline are done; step 1, the owner's review, decides whether to
  publish, and nothing is published until then.
  - **Version:** `data/release.json` (1.0, a pre-release, dated 21 October 2026 then and 25
    December 2026 now); every page
    states it (the map's sidebar, the text's contents, the provenance header, the
    index's foot, the SVG's description and credits). `docs/CHANGES.md` logs revisions.
  - **Licences:** `LICENSE` (MIT, the code) and `LICENSE-DATA.md` (CC BY-SA 4.0, the data,
    the docs and the pages' content, the share-alike inherited from the satrapy
    polygons; what is not ours listed with its terms). The landing page's "Credits and
    licences" lists thirteen sources, each with its licence.
  - **Corrections:** the landing page's "Corrections and questions" and a link on every
    page to the repository's issues, with a template asking for the source; the
    provenance page's "Open questions" (`data/questions.json`, ten, validated: legs named
    by their stages, citations that must be printed marks).
  - **Hosting:** `.github/workflows/pages.yml` rebuilds from `data/`, refuses to deploy a
    difference from the committed `dist/`, and runs only once the repository is public.
  - Found and fixed on the way: the index and the README gave `#4.7.21` for the sea
    sighted, a section Dakyns does not print (now `#4.7.24`); the pages still said that
    no point had ever been moved.
  - To decide before publishing: the commit history carries two of the owner's e-mail
    addresses, which a public repository shows (`docs/RELEASE.md`).

## In progress

Wave 11, the first web version (`docs/RELEASE.md`): steps 2 to 5 prepared; waiting on
the owner's review of the four pages (step 1), and on the go before the repository is
made public, Pages switched on and v1.0 tagged.

Everything done since October, Wave 12 and the reading after it, is part of 1.0 (the owner,
2026-12-25; `docs/CHANGES.md`): there is one version to publish.

Nothing else in progress. Wave 12 is done (above, under Done); no cloud task is running,
and the owner has asked that none be started for now (2026-11-05).

## To do (not blockers)

- **Get the studies listed in `docs/SOURCES_WANTED.md`** (2026-12-31): six behind a paywall, five books,
  and five free ones still to be read, which come first.
- **A static SVG of the map**, a possible follow-up (the owner, 2026-12-31): set aside, neither
  built nor linked; `scripts/build_svg.py OUT.svg` makes it as it stood on that day.
- Left by Wave 12 (2026-11-05): the owner's answers to Koch's proposals K1 (seven alternatives) and K2 (the Chalybes); whether any of the 182 cuts the
  Gutenberg preparer made in Dakyns' notes should come back (`docs/COLLATION.md`; the
  Greek would have to be read from the scan, not the OCR); Mitford's paper on
  Theches (*Anatolian Studies* 50, 2000), in copyright, so far reported at second hand.
- Needing a source before anything can be done, each recorded where it was found:
  a source that names the villages of Parysatis' spot consistently with Ainsworth's
  distances (Lynch's survey sheet of the Tigris; b1′ is answered by the distances); the
  Chalybes on the route (b2c; Koch's country is a note, not a point); a finer open coast that could replace the drawn one, not
  the mask alone (b5a; GSHHG declined for the mask); Thapsacus at Dibsi Faraj; the
  Mardians (`docs/MISSING_PLACES.md`, C11), the Selinus at Ephesus (C16), Locris (C27).
- Questions for the owner that no proposal put: whether the place `chalybes` should be
  split into the Chalybes of Book IV and the Pontic Chalybes of 5.5.1 (found under b2c);
  whether the Gates and the Carsus
  should move to Pleiades' Kilikiai Pylai (b5c's option); whether the mouths of the
  Halys and the Iris may be taken from the river lines (yes, 2026-12-31); the
  Lyceum as a form of Athens (C30; the text now reads "Lyceum", as the print does); Hellas, Asia and Europe as labels, the Chaldaeans
  as the Chalybes, Jason's beach (`docs/MISSING_PLACES.md`, "Not among the 30").

Planned on 2026-10-14 as Wave 10 in `docs/ROADMAP.md` and done by 2026-10-21: the items
below in eight phases, run locally, with the owner's checkpoints after the episode
candidates, the divided-march cases and the proposed corrections. The items stay here
as the specifications the phases referred to.

- Places Xenophon names that the dataset lacks (found in Wave 10, Phase 7; the open
  questions of `docs/NAME_REPORT.md`, each with its note): on or beside the march,
  Atarneus, the Carcasus, Ophrynium and Parium; the Pontic rivers of Hecatonymus'
  speech and the voyage (Halys, Iris, Thermodon, Parthenius) and the Lycus and the
  Mariandynians at Heraclea; referenced places (Abydos, Cyzicus, Bisanthe, Ganos,
  Neontichos, Soli, Tralles, Pholoe, the two Selinus rivers, the Lyceum at Athens);
  the cities of soldiers' and persons' ethnics (Argos, Aspendus, Locris, Macistus,
  Oeta, Pellene, Phocaea, Thurii) and the Mardian contingent; and two broad questions,
  whether Hellas and Asia (with Europe) belong on the map as labels at all, and whether
  the Chaldaeans are the Chalybes. The owner chooses which to add; each addition is a
  place with its mentions cited and, for a point, a Pleiades coordinate, and its word
  moves from `OPEN` to a form. The proposals, C1 to C30, are in
  `docs/MISSING_PLACES.md` (side task C).
- Alternatives beyond Pleiades for the disputed points (Theches, the Armenian rivers,
  Certonus), once each candidate has a citable coordinate.
- Episodes of interest (asked 2026-10-01): the memorable incidents of the book, each
  with its own entry in a list, a location and a map symbol of its own, distinct from
  the places and the stages. The example given: the mad honey, the soldiers poisoned by
  the honey of the Colchian hills above Trapezus (4.8.20–21; Wikipedia, "Mad honey").
  First step: a list of candidates read from the text, each with its citation, the
  place or leg it belongs to, how surely it can be located, and one line of what
  happens; the owner chooses from it. Then a data file (`data/episodes.json`: id,
  title, refs, the place id or a point on a leg, a short paraphrase, never a long
  quotation), validated by the build; a symbol on both maps with its own legend entry,
  a section in the sidebar and on the SVG, each entry linking to the passage in the
  text and to the place's provenance; the location rule as for places (a cited point,
  or the stage the text puts it at, with its confidence).
- Divided marches (asked 2026-10-01): research the parts of the journey where the army
  moved as two or three large units on different routes, and render every unit's route,
  the divided stretches drawn slightly differently from the stretches where the army
  was one body (same token, a lighter or doubled stroke; the legend says so). Starting
  points from the text, to be verified and completed by reading it through: Menon's
  division crossing into Cilicia by the mountain route while Cyrus took the Gates
  (1.2.20–25); the fleet along the Cilician and Syrian coast beside the march (1.4);
  the sick by sea from Trapezus while the rest marched (5.3); the three-way division
  from Heraclea to Calpe, the Arcadians and Achaeans by sea, Cheirisophus along the
  coast, Xenophon inland (6.2–6.3), which matters most for the Black Sea legs; and
  whatever the Thracian books hold (7.2–7.6). Each case is a leg with parallel
  branches in `data/legs.json`, one per unit with its name, size where the text gives
  it, mode and citations, inferred and drawn like any leg; the stage slider and the
  intro line-draw follow all branches of a divided leg together. Today the detachments
  by sea are recorded as `also_by_sea` and drawn thin on the interactive map only;
  this item replaces that with branches.
- Provenance cards for the legs (asked 2026-10-01): the provenance page gives every
  place a card; every leg of the line of march gets one too, in the same form, and the
  card is where the leg's uncertainty is said, concisely. Today the page's "The line
  of march" section lists the 73 legs with their numbers after one sentence of method;
  this item reshapes it: a **method summary** at the top of the section, which
  defines once the terms the cards then use without re-explaining them (least-cost
  path and walking time on the slope; water impassable; river barrier priced by
  discharge; extent of a region stage; attractor, with and without; snapped endpoint;
  the parasang diagnostic and its flag; attested, inferred, uncertain; cited and
  must-have-been sail legs), so that a card can say "inferred; roads moved it 23 km;
  parasang flagged at 8.6" and be understood. A card holds: the two stages and the
  regions passed; Xenophon's figures with the citations; mode and, for a sail leg,
  its citation; the extent used per region and its source; path and chord length; what
  the roads and the reconstructions did, with the reconstructions considered; the
  confidence and, in one or two sentences, why; links to the passages and to the two
  stages' place cards; an anchor `#leg-N` the maps link to. Algorithmic detail stays out
  of the page: the summary refers to `scripts/infer_route.py` and `docs/DECISIONS.md`
  on GitHub by link (the repository is private today, so the link serves the owner
  until it is opened; the path is given in words as well).

## Skipped

(nothing yet)

## Blockers

None in Wave 9: the sources were in `data/raw/`, the GitHub mirrors of Natural Earth
and Pleiades answered for the gazetteer lookups, and nothing else needed the network.
Two limits worth knowing, neither a blocker: the copyrighted reconstructions (Lendle,
Manfredi, Mitford, Brennan, the Landmark edition, Reade) stay uncited, as the roadmap
foresaw; and the two allowed gazetteers lack the eastern Anatolian villages the
readable sources name, so those identifications are notes, not waypoints.

None in Waves 7 and 8: the data was in `data/raw/`, the Natural Earth mirror answered,
and nothing else needed the network.

- **Wave 6, the Anatolia map.** `commons_Map_Anatolia_ancient_regions-en.svg` holds no
  region geometry: every path is a modern country outline (ISO-coded) or the inset, and
  the regions are text labels. The roadmap assigned it Mysia, the Troad, the Aeolis,
  Lydia, Ionia, Greater Phrygia, Lycaonia, Pisidia, Cilicia, Cappadocia, Paphlagonia
  and Bithynian Thrace. Tried: every path and clip path parsed with cumulative
  transforms and bounded; the file rendered. Outcome: the Greek map bounds the Troad,
  the Aeolis and Ionia, the satrapy map bounds Greater Phrygia, Lydia, Cilicia and
  Cappadocia as satrapies, and Mysia, Lycaonia, Pisidia, Paphlagonia and Bithynian
  Thrace stay labels. The map's labels were used for the sanity check the roadmap's
  Turkey-outline affine allows.
- **Wave 6, the satrapy map's minor borders.** The borders are raster; the great- and
  main-satrapy lines (pink, 6 to 8 px wide) are recovered, the minor-satrapy lines are
  black dots about 15 px apart with no pink and cannot be joined into a line (tried:
  dilation of the dots by 4, 7 and 9 px, which either leaves gaps or begins to swallow
  the roads). Paphlagonia, Pontus and Sittakene therefore lie inside Cappadocia and
  Media, said so in their notes, and Paphlagonia has no polygon.
- **Wave 6, unnamed pieces on the satrapy map.** The map draws pieces it does not name
  (east of Armenia between the Araxes and Lesser Media; along the Taurus between
  Cappadocia, Cilicia and the Euphrates). A polygon is only ever the labelled piece, so
  Armenia is its western half. Resolving this needs a reading of Jacobs' article, which
  the session could not reach (encyclopaedia copyright; no network beyond the mirrors).
- **Wave 5, sources for conventional extents** (closed by Wave 6 for 22 regions): the
  Barrington Atlas is not online and the session's network reaches only
  raw.githubusercontent.com. What remains without a source is listed under Wave 6's
  "did not map".

None otherwise. Two things were refused by the network policy in Waves 1 to 3 but did not block: pleiades.stoa.org
and atlantides.org (the GitHub mirror of the Pleiades dump served instead, see Wave 1b),
and the Google Fonts stylesheet when pages were screenshotted (the pages fall back to
system faces, as designed).
