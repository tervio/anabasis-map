# Status

Recovery point for the roadmap session (`docs/ROADMAP.md`). Updated at every step that
finishes, skips or blocks something.

Waves 1 to 3: branch `claude/loving-dijkstra-961un9`, PR tervio/anabasis-map#2, merged.
Waves 4 and 5: branch `claude/amazing-hawking-e5d2cd`, PR (number filled in once opened) against `master`.

## Done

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

## In progress

Nothing. Waves 4 and 5 are complete.

## To do (not blockers)

- Prune `docs/NAME_REPORT.md`: read the 248 unlinked capitalised words once, move the
  non-places into `ignore` in `data/name_index.json` and any place into `forms`.
- Alternatives beyond Pleiades for the disputed points (Theches, the Armenian rivers,
  Certonus), once each candidate has a citable coordinate.

## Skipped

(nothing yet)

## Blockers

- **Wave 5, sources for conventional extents.** The Barrington Atlas is not online and
  the session's network reaches only raw.githubusercontent.com (pleiades.stoa.org and
  the GitHub API were refused, as in Wave 1b). Tried: the Pleiades region entries via
  the mirror already used (representative points only, no polygons) and the AWMC
  geodata repository (no classical-period regional polygons known there). Result: the
  provinces and Greek regions are labels alone; polygons were drawn only where the text
  and the basemap argue an extent. Not a blocker for the wave, which the roadmap
  designed for exactly this, but the reason `data/areas.json` has three entries.

None otherwise. Two things were refused by the network policy in Waves 1 to 3 but did not block: pleiades.stoa.org
and atlantides.org (the GitHub mirror of the Pleiades dump served instead, see Wave 1b),
and the Google Fonts stylesheet when pages were screenshotted (the pages fall back to
system faces, as designed).
