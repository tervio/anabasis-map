# Decisions, and what is shaky

Written so the next session doesn't relitigate settled questions or trust unsettled ones.

## Settled

**One self-contained HTML file.** No bundler, no framework, no runtime fetch. The page
is meant to survive being emailed, opened from a USB stick, or read in ten years. The
cost is that the dataset is inlined twice in the repo — once in `data/`, once in the
built `dist/` — and the build keeps them identical.

**The data is the project.** The page is a viewer. When the two conflict, fix the data.

**Equirectangular projection, standard parallel 38°N.** The theatre spans 27° of
longitude and 16° of latitude in the mid-latitudes; a conic would be more correct and
would complicate every coordinate transform in the file for a difference you cannot see
at this scale. The arrival of real basemap data was the moment to revisit this, and the
answer was to keep it: with the Natural Earth coast in place, every securely located
coastal city in the dataset (Sinope, Trapezus, Byzantium, Chalcedon, Heraclea and the
rest) lands within about 2 km of the shoreline, which is as good a check on the
projection as the data allows.

**The basemap is Natural Earth, fetched once and committed.** `scripts/fetch_geo.py`
downloads the 1:10m coastline, river and lake layers from a pinned release tag of the
Natural Earth GitHub mirror, clips them to 19–49°E, 29–46°N, simplifies them with
Douglas-Peucker at 0.015° (about 1.5 km, or 1.5 units of the page's coordinate space)
and writes `data/geo.json`. That file is committed, so `scripts/build.py` stays offline
and standard-library only; the fetch script is the one place a third-party package
(shapely) is allowed. The box is wider than the march because the text keeps naming the
Greek mainland, Cyprus, Egypt and the head of the Persian Gulf, and a viewer who zooms
out to find Athens should find a coast under it. Anything outside the box, Syracuse and
the far Persian places among them, floats without one. The 1:10m data was chosen over
1:50m because at 0.015° it simplifies to the same order of size while keeping the
Aegean islands and the Cilician and Pontic coasts recognisable; the whole basemap is
about 4,500 vertices and 70 KB.

**Modern reservoirs and canals are dropped.** Natural Earth records the hydrography of
today. Keban, Atatürk, Assad, Tharthar and the other reservoirs on the Euphrates and
Tigris, and the Suez, Ismailiya and Gharraf canals, are excluded in `fetch_geo.py` by
feature class and by name. The river centrelines that run through the excluded
reservoirs are kept, so the rivers stay continuous.

**Markers live in an untransformed overlay.** Their screen positions are computed in JS
on every draw rather than inheriting the zoom transform. This keeps dots and labels a
constant size at all zooms without counter-scaling each one. The route path, grid and
water do inherit the transform, with `vector-effect="non-scaling-stroke"`.

**Zoom belongs to the viewer.** Selecting a place never changes `k`. An earlier version
forced a minimum zoom of 3.2× on list clicks and it was wrong: it threw away a view the
person had deliberately set. `bringIntoView()` pans only when the target is off-screen or
would land under the detail panel.

**Confidence is encoded, not smoothed.** Hollow rings for `low` and `region`. It would
look tidier to draw every place the same way. It would also be a lie.

**Every marginal section number is an anchor, not just paragraph starts.** The roadmap
assumed the Gutenberg text prints the section number at the head of each paragraph. It
prints it on the line where the section begins, which is a paragraph's first line for
79 of 424 paragraphs; 167 carry one or more numbers mid-paragraph and 177 carry none.
Anchoring only paragraph starts would have sent a citation to the wrong paragraph
whenever the number sat mid-way, so `anabasis.html` anchors every number where it
prints (`<span class="sec" id="1.1.5">`) and gives unnumbered paragraphs a suffixed id
(`1.1.5b`). Resolution goes to the nearest mark not above the citation. The cost is that
an anchor can land mid-paragraph, which is what the printed edition does too.

**The text is Dakyns, unaltered.** Spelling, punctuation and the ASCII double hyphen of
the Gutenberg file are kept in the data; the page shows the hyphen pair as a dash and
does nothing else. Footnotes are his, numbered by chapter as he numbered them.

**Provenance records, it does not correct.** `data/provenance.json` says for every
place what Pleiades has and how far away it is. The rules that decide a match are in
`scripts/fetch_pleiades.py` and `docs/SOURCES.md`; nineteen matches that the rules
could not reach are listed there by Pleiades id with a note each. A discrepancy stays a
number on the provenance page until a person decides what to do with it.

**The SVG is framed to the basemap box, not to the march.** The interactive map opens
fitted to the route and lets the viewer zoom out; a static picture has to choose once.
19–49°E, 29–46°N shows the march at about half the width and keeps the Greek cities and
Mesopotamia in the picture, which is where most of the off-route places are. Six
places fall outside the box (Syracuse, Leontini, the Lotus-eaters, Egypt, Persia,
Hyrcania); the SVG names them in its `<desc>` and does not draw them. Marker and label
sizes are in the SVG's own pixel space, so the picture scales as a whole.

**One theme, read from the map template.** The text, provenance and SVG pages take
their colour tokens from the `:root` blocks of `src/map.template.html` at build time
(`common.theme_css`), so there is one place to change a colour.

**Places Xenophon never names are background, not data.** Seven places in the dataset
turned out to have no name in the text: Marathon, Salamis and Plataea (the victories
are recalled at 3.2.11-13, the battlefields never named), Gambrium (from the
*Hellenica*), Zacynthus (no Zacynthian anywhere), Larisa of Aristippus (Dakyns'
footnote) and the Taurus (Xenophon says "the mountains"). They matter for reading the
map, the way the coastline of Attica does, so they stay, as `context: true`: drawn on
both maps as muted italic labels with their explanation as a tooltip, never listed,
selected or counted among the places he names, with no mentions and no route stage.
The Taurus was stage 14 of the march; the stages after it are renumbered, so the march
now has 98 stages, and the line from Dana to the Cilician Gates no longer bends through
the range's centroid. No coordinate changed.

**The sea is not a stage.** The Euxine had been a stage of the march between Mount
Theches and the Macrones, with a point out in the water north of Sinope, so the brass
line ran out to sea and back. The place the army reached on that day is the high ground
of Theches, from which they first saw the sea and still had days of marching to the
shore. The Euxine stays on the map as a place the text names (`route_nearby`: sighted,
then coasted along and sailed), with no `route_sequence`; the march has 97 stages.

**A disputed location shows its rival.** Where a settlement-like place has a Pleiades
match 15 km or more from our point, that point is carried as an `alternative` with its
source and a sentence of explanation, and both maps light it up, dashed and joined to
our point, while the place is hovered or selected; the explanation is on the point.
Six places qualify (Gymnias, Theches, Sittace, Opis, the Wall of Media, Parthenium).
Alternatives from other sources can be added by hand in the same shape; nothing is
invented, so the candidates for Theches along the Pontic range that the literature
argues over are not drawn until someone supplies a citable coordinate for each. The
map's own point stays the usual reading; the alternative is a question, not a
correction.

**Place names in the text are linked by a curated index, not by guessing.**
`data/name_index.json` says which surface forms are which place; the text page links
exactly those, longest form first, case-sensitively, and resolves an ambiguous form
("Phasis") by which candidate has a mention in that book, else leaves it unlinked and
says so in `docs/NAME_REPORT.md`. Demonyms count as the place ("Trapezuntines",
"Carduchians", "Kurds"); people do not, even when named for a place (Asidates is not
his tower, Parysatis is not her villages). Fourteen places have no linked occurrence
because the text never names them as such: the unnamed battlefield, the snow plain,
Marathon and the rest of the `ref_note` list in `docs/STATUS.md`.

**A link's target may be a hash the page handles.** The interactive map draws its
markers in script, so `anabasis_map.html#trapezus` has no static `id`. The link check
treats the dataset's place ids as that page's fragments and checks every other link
against a real `id`. Six places lie outside the SVG's frame, so nothing links to them
there; the provenance page says "outside the frame" instead.

**The head of the Persian Gulf is drawn as it was about 400 BC, not as it is.** The
bottom-right corner of the map is where the geography has changed most since the march,
and a modern shoreline there would put the sea a hundred kilometres from where
Xenophon's contemporaries found it. The reconstructions disagree, and the map takes a
side. The classic account (de Morgan 1900, reproduced in Hansman 1978) has the Gulf
reaching Amara and Ahwaz in the seventh century BC and, by the fourth, a great tidal
lake at the confluence: on the map that line would run well over a hundred kilometres
further north-west than the one drawn, with the Tigris and Euphrates ending in a lagoon
around Qurnah and Amara. Sanlaville 1989 rejects that on core evidence and puts the
Hellenistic coast near today's line at the Shatt al-Arab, with a lake at the confluence
and a broad embayment on the Iranian side; Heyvaert and Baeteman 2007 show tidal flats
and an embayment well north of Abadan on the Iranian side around 2500 cal BP; Geyer and
Sauvage 2020 synthesise these into a coast some tens of kilometres north of the modern
Faw peninsula, a Chaldaean lake south of Al-Qurnah and an embayment at Khor Musa. The
AWMC/Barrington shoreline is period-coded, and its Classical line is essentially the
modern coast: its northern embayment is Late Antique only. **The map follows Geyer and
Sauvage, their coastline for 700–300 BC** (the owner's decision, 2026-09-30), as
digitised by A. de Graauw. The classic line is described here and not drawn.

How it is done: `data/paleo.json` holds the reconstructed lines in layers (`coast`,
`rivers`, `lake`), each layer with a `replace_box`; `common.substitute_paleo` drops the
modern Natural Earth geometry inside the box, draws the reconstruction in its place,
joins it to the modern line at the box edge within a stated tolerance (the 700–300 BC
shore ends 2 km from the modern Kuwait coast at the Khor Subiya mouth; the east edge of
every box is the map's own edge at 49°E), and keeps the dropped modern coast and lake
outlines aside so both maps draw them as a thin dotted line. The reconstructed coast
draws exactly like every other coast: same token, same weight, no overlay. Bubiyan and
Warbah, recent deltaic islands, and the whole Shatt al-Arab fall inside the box and go.
The Tigris reaches the sea at the head of the bay (the file labels that last reach
"Pasitigris"); the Euphrates keeps to the source's course south of the Hammar to a
separate mouth on the bay's west shore near Teredon, where Nearchus found it in 325 BC
(Arrian, *Indica* 41), a line the file labels 3000 BC for its upper reach and which
is carried at `low` confidence; the Karun on its course K2 (the Eulaeus) and the Karkheh
(Choaspes) are drawn to join the Tigris just above the bay head, since Natural Earth has
no Karun in this box and routes the Karkheh through modern marshes. Lake Hammar is
dropped: the source's Euphrates runs through its modern outline, and the lake the
source records there, the Chaldaean lake, is a point in the file and not an extent, so
nothing is drawn in its place. The Dez (Coprates) is not drawn because it would start
at the box edge with nothing to join. The three earlier coastlines in the file are not
drawn. The map box is unchanged, so the Khor Musa embayment lies almost wholly outside
the frame.

**Peoples and nations are labels, not points, and their prominence is derived, not
declared.** Xenophon's geography is as much peoples as places, and a hollow ring at a
"regional centroid" told a reader nothing true: there is no point at which Armenia is.
The 50 places of feature type `people/territory`, `region` or `district` are now drawn
on both maps as a label in spaced capitals, in the spirit of the sea labels and unlike
the settlement labels, and the label is the thing you hover, select and link to. Which
are prominent is read off the mentions: a people with a `route` or `route_nearby`
mention was encountered on its own ground (24) and is labelled at full weight and always
shown; the rest were only mentioned (26), and get a smaller, muted label under the
"show places he only mentions" toggle. The interactive map places the labels at every
draw so that they collide neither with settlement labels nor with each other, offsetting
a label a little and, failing that, hiding it until the zoom makes room (the selected
and the hovered are always shown); the SVG is placed once by the build with the same
offsets. The sidebar lists them in their own section, encountered ones in route order
and then the mentioned ones by name, with the same keyboard path as the rest.

**A territory is drawn only where a cited map draws it or an extent can be argued from
a citable source.** `data/areas.json` has 23 polygons and could easily have had fifty. It
does not, because a boundary nobody has argued for is an invention, and the roadmap's
rule is that the label alone is the honest rendering everywhere else. Wave 5 drew three
from the text; Wave 6 replaced two of them with the outline of an open-licence map and
added twenty more, each the region as that map draws it, every one with its map, licence
and fit residual in the file. The provenance, one line each:

From the Greek regions map (Commons, UndercoverClassicist, CC BY 4.0; fit: an affine on
twelve Pleiades control points, then iterative closest point of the map's own coast
against Natural Earth, median 2.3 km, p90 11.1 km over 9,247 coast vertices; a conic
was tested and gains nothing the map's drawing error does not swallow): the map's
borders snapped to the Natural Earth coast and polygonised, a region being the face or
faces that hold its label, the sea sides Natural Earth's.

- **Arcadia**, **Boeotia**, **Achaea**, **Acarnania**, **Magnesia**: the map's face.
- **Thessaly**: the map's THESSALIA face, the four tetrads with Perrhaebia, which the
  map does not separate; Magnesia, Dolopia, Ainis and Malis are drawn apart.
- **Aenis**: the map draws Ainis and Oitaia as one face; both are inside.
- **Dolopia**: the map writes LOLOPIA, a typo in the source; the face is Dolopia's.
- **The Troad**, **the Aeolis**, **Ionia**: the map's coastal faces, their inland limit
  the map's border; the map's Dardania along the Hellespont is a separate face, left out.
- **The Peloponnese** (`conventional`, replacing the Wave 5 ring): the union of the map's
  nine Peloponnesian regions; Korinthia's face carries the map's limit at the Isthmus
  with Megaris. The Wave 5 ring, the basemap coast closed across the Isthmus, is kept as
  the alternative.

From the satrapy map (Commons, Cattette, CC BY-SA 4.0, after Jacobs 2006; fit: a Lambert
conformal conic with the map's vertical 50E meridian, seeded from fourteen city labels
and refined on the graticule raster, median 0.6 km, p90 1.1 km, max 1.6 km over 23,183
graticule pixels, and 40 city markers matched to Pleiades check it at median 3.0 km, p90
7.6 km): the borders are raster, so the empire fill is split by the pink border pixels,
each piece labelled by the map's own text, and a satrapy's polygon is the piece that
holds its label and nothing else; the sea sides are Natural Earth's. The map is
administrative and of the empire at its greatest extent, not ethnic; each note says
where Xenophon's people and the satrapy differ.

- **Armenia**: the labelled piece, western Armenia from the upper Euphrates to the
  Erebuni-Tushpa line (Tiribazus' half, 4.4.4). The map draws an unnamed piece east of
  it, the Araxes valley and Lake Van up to Lesser Media, behind a thinner line (4.5 px
  against 8 px on the Cappadocia side); not included, because the map does not name it.
- **Media**: the labelled piece, clipped at the map box's eastern edge (49E), which cuts
  off two fifths of it; Sittakene, a minor satrapy drawn with dots alone, is inside.
- **Cappadocia**: the labelled piece with the minor satrapies Paphlagonia and Pontus
  inside, their dotted borders being too sparse to recover; the unnamed piece along the
  Taurus south of it is left out.
- **Assyria**, **Babylonia** (Babylon), **Syria** (Eber-Nari, Phoenicia inside it),
  **Greater Phrygia** (Phrygia, Hellespontine Phrygia apart), **Lydia** (Sparda, Ionia's
  coast apart), **Thrace** (Skudra, with the Macedonian coast): the labelled piece.
- **Cilicia** (`conventional`, replacing the Wave 5 ring): the map draws it as a vassal
  kingdom from the Taurus to the Amanus, Rough Cilicia included. The Wave 5 argument from
  the text, the plain between the two Gates, is kept as the alternative.

Argued from the text (Wave 5, unchanged):

- **The Carduchi** (`argued`): the mountain block between the Tigris, which the army
  left below the mountains near Cizre (4.1.2–3), and the Centrites, "the frontier river
  between Armenia and the country of the Carduchians" (4.3.1), seven days of marching
  apart (4.3.2); the Tigris side is the basemap river, the north side runs through the
  dataset's Centrites crossing and up the Botan valley, the south side is the mountain
  front above the plain. The east side is not in the text and is closed at the upper
  Great Zab, the conventional limit of Gordyene, and the note says that side is a
  convention. The dataset's centroid at Hakkari lies inside. No map in the source
  review bounds the Carduchi.

**The cross-checks, and where they disagree.** Each sourced polygon was compared with
the convex hull of the places Pleiades connects to the region and with the Barrington
Atlas label arc from the AWMC linework (consulted; its geometry is ODbL and is not
copied); the numbers are on each entry under `checks`. They agree where one would hope:
Boeotia holds 10 of 14 Pleiades members and 98% of their hull, Thessaly 30 of 33 and
94%, the Peloponnese 6 of 7, Achaea 4 of 5; the AWMC arcs of Acarnania, Achaea, Ainis,
Arcadia, Magnesia, Babylonia, Cilicia and Thracia lie wholly inside, those of Boeotia,
Ionia, the Troad, Aeolis and Phrygia within 10 km. The disagreements, all explicable:
- The Troad holds 27 of 41 Pleiades members and only 34% of their hull, because
  Pleiades' Troas reaches east along the Hellespont to Lampsacus and beyond, which the
  map gives to Dardania; the AWMC arc agrees with the map (6 of 7 vertices inside).
- Ionia holds 3 of 7 members, 63% of the hull: Pleiades counts the islands (Chios,
  Samos) and inland Magnesia, which the map's coastal strip does not; Aeolis likewise
  (Lesbos). Magnesia holds 9 of 13, 62%: Pleiades' members stray north of Pelion.
- Armenia holds none of the six Pleiades members and 20% of their hull, and the AWMC
  arc runs 290 km past it to the east: both describe the whole Armenia, the map's
  labelled piece is its western half. Media likewise (hull 28%, arc 260 km beyond the
  map box's edge). Assyria's Pleiades members include Nineveh's far neighbours 450 km
  off; its AWMC arc fits (8 of 9 vertices inside, 21 km).
- Cappadocia's AWMC arc lies wholly outside, 130 km to the south: the Barrington
  Cappadocia reaches the Taurus, where the map draws its unnamed southern piece.
- The Anatolia map, which could source nothing, puts its region labels within the size
  of each region from our centroids (Cilicia 6 km, Ionia 20, Aeolis 25, Paphlagonia 40,
  Troad 44, Pisidia 69, Mysia 78, Lycaonia 80, Thrace 93, Cappadocia 111, Lydia 117,
  Phrygia 139); a label is placed where it fits, so this is a sanity check, not a fit.

What is deliberately not drawn: the peoples of the Pontus and Armenia (Macrones,
Colchians, Drilae, Mossynoeci, Tibareni, Chalybes, Scythini, Taochi, Phasiani) and the
Thracians of Books VI and VII, for whom the text gives an extent along the route (so
many stages, from this river to that mountain, "from the mouth of the Euxine all the
way to Heraclea" for Asiatic Thrace at 6.4.1) and nothing across it, and no map in the
source review bounds; the map's Colchis is the Achaemenid vassal on the Rioni, 200 km
from Xenophon's Colchians. Mysia, Lydia, Phrygia, Karia, Bithynia and Thrace have no
inland border on the Greek map (open to its edge), and Lydia, Phrygia and Thrace are
taken from the satrapy map instead; Mysia and Bithynia are covered there by the
Hellespontine satrapy, which is not the people, so they stay labels. Lycaonia and
Pisidia are on no usable map. Paphlagonia is a minor satrapy whose dotted border the
raster does not give. Phoenicia lies inside Eber-Nari, which is Syria's polygon. Egypt,
Persia and Hyrcania lie outside the map box, as do their centroids. Xenophon's Arabia,
the steppe along the Euphrates, is 500 km from the map's Arabia. The Delta of Thrace is
a label alone: Dakyns' note at 7.1.33 says the exact locality is not known. Each of
these can gain a polygon the day someone can cite a map for it.

## Shaky, and knowingly so

**The desert leg.** Corsote, Pylae, Charmande, the King's Ditch and the Wall of Media are
placed from Xenophon's stage counts and little else. The line the map draws between them
looks as confident as the line through Cilicia and is worth far less.

**The Armenian rivers.** The Teleboas, the "Phasis" of Book IV (almost certainly the
Aras, not the Colchian Phasis), and the Harpasus are all identified differently by
different editors. The points here follow the common reading and should be treated as
one reading among several.

**Gymnias and Mount Theches.** The sighting of the sea is the most famous moment in the
book and nobody knows where it happened. Candidates for Theches run along the Pontic
range from Madur Dağı eastward. The point here is indicative.

**The basemap is modern geography, except at the head of the Gulf.** Natural Earth
draws the shoreline and river courses of today, and in this theatre they have moved
since 401 BC. The Maeander and Cayster have silted their gulfs: Miletus and Ephesus,
harbours in Xenophon's time, sit 6–7 km inland of the drawn coast. The Cilician deltas
have grown and the lower Euphrates and Tigris have shifted their beds. None of this is
corrected for; it is a background, not a reconstruction. The one exception is the head
of the Persian Gulf, which is a reconstruction (above), and a reconstruction at atlas
scale: the coast there is one published synthesis among several, its Euphrates is the
weakest line on the map, and none of it should be measured against.

**Rivers Natural Earth does not have.** The 1:10m river layer carries the Maeander,
Euphrates (as Fırat and Al Furat), Tigris (as Dicle), Murat, Aras, Kızılırmak, Sakarya,
Kelkit, Ceyhan and Jordan in this box, and not much else that Xenophon names. The
Cydnus, Sarus (Psarus), Carsus, Chalus, Great Zab (Zapatas), Centrites, Teleboas,
Harpasus and Colchian Phasis are absent, and the river places for them stand on their
own, with no line under them. The nearest drawn line to each is a different river
(Ceyhan, Al Furat, Tigris, Dicle, Murat, Fırat, Kuban), between 12 and 130 km away, and that is
what a viewer at high zoom will see. The points were not moved: the coordinates are
the crossing points argued from the text, and the basemap's gaps are the basemap's.

**River places that sit off their line.** Where Natural Earth does carry the river, the
dataset's point is within a few km of it: Maeander 2 km, Marsyas 2 km, Pyramus 1 km,
Euphrates at Thapsacus 2 km, Araxes 3 km, Mascas 2 km, Tigris 4 km, Physcus 5 km,
Dardas 6 km. The three furthest are tributary mouths against the main stream, which is
the expected geometry. Two look wrong at zoom and are recorded rather than fixed:
`euphrates_sources` is 26 km from the Murat line, and `phasis_river_armenia` is 24 km
from the Fırat with the Aras (its usual identification) nowhere nearby, because both are
`low` confidence points on a stretch where the identification itself is disputed. Nudging
either onto a line would be lending a guess the authority of the basemap.

**Cunaxa.** Xenophon never names the battlefield. The name comes from Plutarch,
*Artaxerxes* 8. The dataset uses it as a label with a note, because "the battlefield" is
unhelpful in a list.

**Stage granularity is uneven.** Some `route_sequence` entries are a single named city,
others a whole region crossed over many days (Lycaonia, the Carduchian mountains). The
sequence is an ordering, not a measure of distance or time. A future version might carry
Xenophon's own stage-and-parasang figures as separate fields, which would let the slider
move in days rather than in names.

## Open questions worth a future session

- Pruning `docs/NAME_REPORT.md`: the 248 capitalised words the name index does not link
  are people, gods, Hellas and Hellenes, and sentence-initial words, with possibly a
  place or a spelling among them. Someone should read the list once, move the
  non-places into the index's `ignore` list and any place into `forms`. Not a blocker.
- Alternative locations beyond Pleiades: the disputed points (Theches, the Armenian
  rivers, Certonus, Corsote) have candidates in the commentaries that could go into
  `alternatives` once each has a citable coordinate.
- Whether to carry the parasang and stage counts as structured fields.
- Whether `referenced` mentions should record the speaker, since many occur inside
  speeches and belong to the speaker's rhetoric rather than to Xenophon's narration.
- Whether to distinguish places named only in Book V.3 (Xenophon's later digression on
  Scillus) as a separate temporal layer. They are the author's present, not the march.
- A second dataset of persons, keyed to these place ids, is the natural next step: the
  origin mentions already carry the names, but unstructured, in the `person` field.
