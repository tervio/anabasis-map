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

**The relief is one greyscale image, blended, and the water in it comes from vectors.**
Under the lines lies ETOPO 2022 at its own 15 arc-seconds (7200 × 4080 cells), because
it fits the budget: the WebP for the interactive map is 2.0 MB (2.6 MB as base64, the
page 3.5 MB against a budget of 8), the JPEG for the SVG 2.8 MB (3.7 MB as base64, the
file 4.1 MB against 6), so the 30-arc-second fallback the roadmap allows was not needed.
The image is a hillshade lit from the north-west at 45°, vertical exaggeration 2, with a
slope shade taken off steep ground, written around a neutral mid-grey (128): flat land
and every water cell are 128, lit slopes above it, shaded ones below. Both pages place
it as one `<image>` by the projection (the image is equirectangular in lon/lat, as the
page is) under the water and every line, and blend it onto the theme's ground colour
with `mix-blend-mode: hard-light` at an opacity each theme sets (0.6 dark, 0.55 light).
Hard-light was chosen over overlay and soft-light because those two do almost nothing
on a dark base, while hard-light lightens the lit slopes of the dark theme and darkens
the shaded ones of the light theme with the same image; mid-grey is neutral under all
three, which is what keeps the water the theme's colour. A hypsometric tint would need
a second channel or a second image and is not drawn. The water mask is Natural Earth
land, minus the ancient water of the Gulf head, minus the lakes the basemap draws, and
never elevation, because the Caspian and the Dead Sea lie below sea level and the
delta near zero. The ancient water is derived, not digitised: the coast replace box is
split by the coast the build draws there (the reconstruction joined to the modern
coast), and the face holding most of the modern sea is taken as water, any other face
mostly modern sea too; the result and each face's share are in `terrain.json`. The
SVG's relief is a JPEG so that viewers other than browsers still render it; a viewer
that ignores `mix-blend-mode` shows it as a grey hillshade over the ground, which is
legible if not pretty.

**Six places lie in the sea on the land mask, and stay there.** The validation asks
every place that is not a sea, harbour, coast or strait to sit on a land cell within one
cell. Perinthus and Selymbria (both `high`) are 0.9 and 0.8 km off the 1:10m coast,
which rounds their peninsulas away; the Delta of Thrace's `low` point 0.9 km; the Carsus
2.8 km, Phoenicia's centroid 3.8 km and Antandrus 4.5 km out. The build lists them as
warnings and fails only for a `high` point more than three cells from any land, which
none is. Nothing was moved: the mask is a derived product of a 1:10m coast, the points
are the dataset.

**Two levels of basemap, switched by zoom.** The coarse layers (0.015°) are what a
reader sees at the scale of the march; above zoom 3.5 the interactive map shows the fine
level (coasts and lakes at 0.003° from the same Natural Earth layers, and rivers of at
least 10 m³/s from HydroRIVERS), which is where a leg is read. The SVG cannot switch and
draws the fine coasts and lakes with the coarse rivers. HydroRIVERS rather than a finer
Natural Earth scale for the rivers because Natural Earth has nothing finer than 1:10m
and lacks most of the rivers the text names; HydroRIVERS is a drainage network, so its
lines are consistent with the DEM the route inference walks on. The reconstruction of
the Gulf head is applied to both levels by the same function.

**The rivers Xenophon names are drawn as HydroRIVERS main stems, by a curated table.**
Each river place is anchored to a reach of the intended river chosen by hand
(`NAMED_RIVERS` in `scripts/fetch_geo.py`), because the reach nearest a point is often a
side stream and because HydroRIVERS' `MAIN_RIV` is the outlet of the whole system, not
the tributary. The stem runs upstream from the anchor along the greatest discharge and
downstream until the river joins a larger one. The identifications, and how far the
dataset's point stands from the line (recorded, never corrected; the build warns above
5 km):

- Secure: the Maeander (Büyük Menderes, 1 km), the Cydnus (Berdan, 2 km), the Sarus
  (Seyhan, 2 km), the Pyramus (Ceyhan, 1 km), the Chalus (Quwayq, 0.3 km), the
  Euphrates at Thapsacus (2 km), the Araxes of Book I (Khabur, 1 km), the Tigris (3 km),
  the Zapatas (Great Zab, 8 km: the point is east of the river), the Centrites (Botan,
  40 km: the dataset's point sits in the Carduchian mountains south of the river's
  course, which is a discrepancy for a human, not a line to move), the Colchian Phasis
  (Rioni, 6 km).
- Conventional, the usual reading among several: the Teleboas as the Karasu of Muş
  (5 km), the Harpasus as the Çoruh (3 km), Book IV's Phasis as the upper Aras in the
  Pasinler plain (20 km west of the stem), the sources of the Euphrates as the Murat
  headwater stem nearest the point (3 km).
- Not drawn: the Marsyas (the spring stream at Dinar is below the data's 1 m³/s cut;
  the nearest reach is 32 km away and another stream), the Carsus (uncertain and tiny),
  the Dardas (a stream or spring by Belesys' park; nothing but the Euphrates within
  15 km), the Mascas (read as a channel of the Euphrates, whose stem passes 1 km off),
  the Physcus (the Adhaim by some, the Diyala by others, the point 24 km from either:
  neither is drawn as the Physcus).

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

**The line of march is inferred, leg by leg, and drawn as what it is.** Until Wave 8
the brass line was 96 chords between the 97 stages. It is now a least-cost path per leg
over the ETOPO DEM, written to `data/route.json` by `scripts/infer_route.py`, and both
maps draw that file and nothing else (`build.py --chords` draws the chords instead, for
comparison). The method, in enough detail to reproduce it (the parameters are all in
the file's `meta`, with the package versions):

- *The window.* The bounding box of the leg's endpoints and via points, padded by 40 %
  and at least 30 km (100 % and 60 km for a sea leg, which has to go round headlands
  and through straits), at the DEM's own 15 arc-seconds; a window above 1.5 M cells
  would be coarsened to 30 arc-seconds and say so, and none was (the largest, Corsote
  to Pylae, is 1073 × 412 cells).
- *The graph.* Every cell is a node with directed edges to its 16 neighbours (the 8
  adjacent and the 8 knight's moves, so the path can take 22.5° headings); the cost of
  an edge is walking time in hours by Tobler's hiking function on the signed slope in
  the direction of travel, v = 6 exp(−3.5 |s + 0.05|) km/h, over the horizontal
  distance between the cell centres. Water cells have no edges (the Wave 7 mask, which
  is vector-derived, so the reconstructed Gulf head is water and the Caspian too).
- *Rivers.* Every HydroRIVERS reach of at least 10 m³/s is drawn one cell wide with its
  mean discharge; entering its cells costs 1 h + Q/100 h, and at 300 m³/s or more it
  cannot be entered at all except within 3 km of a via point, of an endpoint that is a
  river place (a river place is a crossing by construction) or of an endpoint that
  itself sits on such a reach (Thapsacus, Corsote). The Euphrates
  (700 m³/s and more), the Tigris and the lower Sakarya are thus walls, the Great Zab
  (139), the Çoruh (288), the Ceyhan (254) and the Seyhan (124) are crossings that cost
  two to four hours.
- *Roads.* Cells within 1 km of an Itiner-e segment multiply the time by 0.60 (Certain
  main road), 0.70 (Certain secondary), 0.80 (Conjectured main), 0.85 (Conjectured
  secondary) or 0.95 (Hypothetical). Every leg is run with and without this attractor
  and the file records how far the two paths lie apart (the larger of the two one-way
  nearest-vertex distances, and their mean) and the share of each path on a road. The
  network is that of c. AD 150, five centuries after the march: this is the test the
  roadmap asks for, not an assumption.
- *Constraints from the text* (`data/legs.json`, every one derived from a cited clue):
  `bank` masks the cells on the wrong side of a named river, the river oriented along
  the leg so that "the Euphrates on the right" is the left side of the oriented line,
  cells within 2 km of the line exempt; `corridor` multiplies the time by 1 + 4 (d −
  w)/w beyond a width w from the river or the coast; `via` chains the search through
  the points named; `avoid` masks a polygon. A constraint the endpoints themselves
  violate is dropped and the file says so: the Arabia centroid lies on the far bank, so
  the bank constraint goes on the leg from the Araxes to it, and on the King's Ditch
  and Cunaxa legs, whose points sit on the far side of the HydroRIVERS Euphrates, whose
  course below Hit has shifted since antiquity.
- *The search.* Dijkstra on the window's sparse directed graph (scipy), exact and
  deterministic; via points by chaining. An endpoint on a water cell (Perinthus,
  Selymbria, the Carsus, Antandrus, the Delta) is routed from the nearest land cell
  within 6 km and the drawn line keeps the exact stage coordinate at its end. Sea legs
  are the shortest water path between the water cells nearest the two stages, the
  distance multiplied by the coast corridor factor where the text implies coasting; a
  mixed leg gets both paths.
- *Output.* The path simplified to 0.003° (the basemap's fine tolerance), with any
  simplified segment that would cut across water put back as the cell path it
  replaced, the exact stage coordinates at both ends. The whole run takes about a
  minute and a half on four cores.

**Confidence is the roadmap's vocabulary, with one addition.** `attested` where the
text names the road, pass, valley or crossing the path follows (the Cilician Gates, the
coast road to the Syrian Gates and Myriandus, the Euphrates bank, the Tigris bank, the
Centrites ford, the Macrones' road, the coasting voyages, the seaboard of Mysia);
`inferred` where the least-cost path meets no contradiction; `uncertain` where an
endpoint's `coord_confidence` is `low`, or the implied kilometres per parasang fall
outside 2.5–8, or no path was found. The addition: an endpoint that is a region's
representative centroid (`coord_confidence: region`) makes the leg uncertain too. The
roadmap names only `low`, but its own definition of `region` is "not a settlement", and
a centroid is not a point the army is known to have reached; several lie far off the
line (Media's 260 km east of the Tigris, Armenia's near Erzurum, the Carduchi's at
Hakkari, the Scythini's 7 km from Gymnias), and the path the stage sequence forces
through them is an artefact that a solid line would dignify. Uncertain legs are drawn
dashed and the counts say what that costs: 77 of 96 legs are uncertain, 9 attested,
10 inferred. Precedence: uncertain, then attested, then inferred.

**What the diagnostics found, and left alone.** The inference moved no point; these are
the numbers for a human. The Roman-road attractor moved 38 of the 88 land paths by more
than a kilometre, all of them in Anatolia, Syria, Thrace, Mysia and along the Pontic
coast, and none of the Mesopotamian, Armenian or Carduchian ones, where Itiner-e has
no road near the line or the river corridor decides the path: the largest moves are
Lycaonia to Cappadocia (25 km), Tyriaeum to Iconium (23 km, the path swinging onto the
Roman road), Myriandus to the Chalus (22 km), Colossae to Celaenae (15 km) and Calpe to
Chrysopolis (11 km). The parasang diagnostic flags 28 of the 40 counts: the figures
that sit in 4.5–6.5 km are the Lydian and Phrygian stages of Book I (4.5–5.4),
Myriandus to the Chalus (5.9), Issus to the Gates (6.0), the Syrian stretch (6.3),
Babylonia to the Ditch (6.0), the Tigris to the Physcus (5.2), Caenae to the Zab (6.2)
and Larisa to Mespila (5.6); the desert stages come to 3.1 km a parasang from Corsote
to Pylae and 4.5 through Arabia, which is Paradeisopoulos' pattern; the Armenian and
Pontic counts run at 1.8–2.2 km a parasang (the Teleboas to the Euphrates 2.0, the
Taochi 2.1, the Chalybes 1.8, the Macrones 2.0), which says either that the points are
too close together or that the parasang there was an hour's march, and the map says
neither. The absurd values are the stage
sequence's: 41 km a parasang from the Centrites to the Armenia centroid, 20 through
Media, 11 from Lycaonia to Dana through the Cappadocia centroid, 17 from the Psarus to
Issus through the Pyramus, where Dakyns' text has lost a stage and fifteen parasangs,
and 0.3 from the Scythini to Gymnias, whose points are 7 km apart over four stages.
The Arabia centroid lies on the far bank of the Euphrates from the army. All of it is
in `data/route.json` and on the provenance page, and the per-leg table follows.

<!-- route-table-start -->
The per-leg table, from `data/route.json` (run 2026-10-01, 89 s): path and chord in km; Xenophon's stages and parasangs, with the span a figure covers where it is wider than the leg; the implied km per parasang over that span (⚑ outside 4.5–6.5); how far the Roman-road attractor moved the path; the share of the path within a kilometre of a road. Totals: 6,842 km of path against 6,179 km of chords; 38 of 88 land paths moved by more than 1 km; 28 of 40 counts flagged.

| leg | from → to | mode | confidence | path km | chord km | stages | parasangs | km/parasang | roads moved (km) | on road |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | Sardis → River Maeander | march | uncertain | 99 | 93 | 3 | 22 | 4.5 | 7.5 | 95% |
| 2 | River Maeander → Colossae | march | uncertain | 43 | 40 | 1 | 8 | 5.3 | 4.5 | 75% |
| 3 | Colossae → Celaenae | march | inferred | 90 | 85 | 3 | 20 | 4.5 | 15.1 | 100% |
| 4 | Celaenae → Peltae | march | uncertain | 48 | 46 | 2 | 10 | 4.8 | 4.7 | 93% |
| 5 | Peltae → Ceramon Agora | march | uncertain | 52 | 50 | 2 | 12 | 4.3 ⚑ | 4.1 | 38% |
| 6 | Ceramon Agora → Plain of the Cayster | march | uncertain | 55 | 53 | 3 | 30 | 1.8 ⚑ | 2.8 | 11% |
| 7 | Plain of the Cayster → Thymbrium | march | uncertain | 86 | 77 | 2 | 10 | 8.6 ⚑ | 9.0 | 94% |
| 8 | Thymbrium → Tyriaeum | march | uncertain | 45 | 44 | 2 | 10 | 4.5 | 2.8 | 100% |
| 9 | Tyriaeum → Iconium | march | inferred | 86 | 68 | 3 | 20 | 4.3 ⚑ | 23.1 | 99% |
| 10 | Iconium → Lycaonia | march | uncertain | 80 | 74 | 5 | 30 | 2.7 ⚑ | 5.6 | 40% |
| 11 | Lycaonia → Cappadocia | march | uncertain | 179 | 165 |  |  |  | 25.1 | 74% |
| 12 | Cappadocia → Dana | march | uncertain | 94 | 88 | 4 | 25 [11–13] | 10.9 ⚑ | 7.7 | 91% |
| 13 | Dana → Cilician Gates | march | attested | 69 | 62 |  |  |  | 1.9 | 76% |
| 14 | Cilician Gates → Cilicia | march | uncertain | 59 | 56 |  |  |  | 3.0 | 53% |
| 15 | Cilicia → Tarsus | march | uncertain | 38 | 37 | 4 | 25 [14–16] | 3.9 ⚑ | 2.0 | 100% |
| 16 | Tarsus → River Psarus | march | inferred | 40 | 39 | 2 | 10 | 4.0 ⚑ | 1.8 | 100% |
| 17 | River Psarus → River Pyramus | march | inferred | 28 | 28 |  |  |  | 0.9 | 99% |
| 18 | River Pyramus → Issus | march | uncertain | 56 | 52 | 1 | 5 [17–19] | 16.8 ⚑ | 5.7 | 90% |
| 19 | Issus → Gates of Cilicia and Syria | march | uncertain | 30 | 30 | 1 | 5 | 6.0 | 0.5 | 79% |
| 20 | Gates of Cilicia and Syria → River Carsus | march | uncertain | 5 | 4 |  |  |  | 0.5 | 50% |
| 21 | River Carsus → Myriandus | march | uncertain | 9 | 8 | 1 | 5 | 1.7 ⚑ | 0.0 | 88% |
| 22 | Myriandus → River Chalus | march | uncertain | 117 | 98 | 4 | 20 | 5.8 | 22.3 | 88% |
| 23 | River Chalus → River Dardas | march | uncertain | 104 | 100 | 5 | 30 | 3.5 ⚑ | 3.3 | 72% |
| 24 | River Dardas → Thapsacus | march | uncertain | 106 | 76 | 3 | 15 | 7.1 ⚑ | 4.2 | 88% |
| 25 | Thapsacus → River Euphrates | march | uncertain | 0 | 0 |  |  |  |  |  |
| 26 | River Euphrates → Syria | march | uncertain | 66 | 65 |  |  |  | 0.9 | 3% |
| 27 | Syria → River Araxes (Syrian) | march | uncertain | 247 | 224 | 9 | 50 [26–28] | 6.3 | 8.0 | 44% |
| 28 | River Araxes (Syrian) → Arabia | march | uncertain | 128 | 119 |  |  |  | 2.7 | 41% |
| 29 | Arabia → River Mascas | march | uncertain | 29 | 29 | 5 | 35 [28–30] | 4.5 ⚑ | 0.0 | 0% |
| 30 | River Mascas → Corsote | march | uncertain | 0 | 0 |  |  |  |  |  |
| 31 | Corsote → Pylae | march | uncertain | 276 | 252 | 13 | 90 | 3.1 ⚑ | 0.0 | 0% |
| 32 | Pylae → Babylonia | march | uncertain | 117 | 114 | 3 | 12 | 9.8 ⚑ | 0.0 | 0% |
| 33 | Babylonia → The King's Ditch | march | uncertain | 18 | 18 | 1 | 3 | 6.0 | 0.0 | 0% |
| 34 | The King's Ditch → Battlefield (Cunaxa) | march | uncertain | 18 | 17 | 2 |  |  | 0.0 | 0% |
| 35 | Battlefield (Cunaxa) → Wall of Media | march | uncertain | 30 | 29 | 3 |  |  | 0.0 | 0% |
| 36 | Wall of Media → River Tigris | march | uncertain | 14 | 12 | 2 | 8 | 1.8 ⚑ | 0.0 | 0% |
| 37 | River Tigris → Sittace | march | uncertain | 24 | 24 |  |  |  | 0.0 | 0% |
| 38 | Sittace → River Physcus | march | uncertain | 80 | 78 | 4 | 20 [37–39] | 5.2 | 0.0 | 0% |
| 39 | River Physcus → Opis | march | uncertain | 27 | 27 |  |  |  | 0.0 | 0% |
| 40 | Opis → Media | march | uncertain | 293 | 271 |  |  |  | 0.0 | 0% |
| 41 | Media → Villages of Parysatis | march | uncertain | 302 | 289 | 6 | 30 [40–42] | 19.8 ⚑ | 0.0 | 0% |
| 42 | Villages of Parysatis → Caenae | march | uncertain | 35 | 35 | 1 |  |  | 0.0 | 0% |
| 43 | Caenae → River Zapatas | march | uncertain | 88 | 87 | 3 | 20 [42–44] | 6.2 | 0.0 | 0% |
| 44 | River Zapatas → Larisa (Assyrian) | march | inferred | 100 | 98 | 2 |  |  | 0.0 | 0% |
| 45 | Larisa (Assyrian) → Mespila | march | inferred | 33 | 33 | 1 | 6 | 5.5 | 0.0 | 0% |
| 46 | Mespila → Country of the Carduchi | march | uncertain | 111 | 107 | 5 | 4 (part) |  | 0.0 | 0% |
| 47 | Country of the Carduchi → River Centrites | march | uncertain | 113 | 108 | 7 |  |  | 0.0 | 0% |
| 48 | River Centrites → Armenia | march | uncertain | 205 | 194 | 1 | 5 | 41.1 ⚑ | 0.0 | 0% |
| 49 | Armenia → River Teleboas | march | uncertain | 54 | 52 | 5 | 25 | 2.2 ⚑ | 0.0 | 0% |
| 50 | River Teleboas → Sources of the Euphrates | march | uncertain | 59 | 55 | 6 | 30 | 2.0 ⚑ | 0.0 | 0% |
| 51 | Sources of the Euphrates → The snow plain of Armenia | march | uncertain | 67 | 66 | 3 | 15 | 4.5 ⚑ | 0.0 | 0% |
| 52 | The snow plain of Armenia → Armenian underground villages | march | uncertain | 31 | 31 | 1 |  |  | 0.0 | 0% |
| 53 | Armenian underground villages → River Phasis (Armenian) | march | uncertain | 27 | 26 | 10 | 35 (part) |  | 0.0 | 0% |
| 54 | River Phasis (Armenian) → Country of the Phasiani | march | uncertain | 19 | 19 | 2 | 10 | 1.9 ⚑ | 0.0 | 0% |
| 55 | Country of the Phasiani → Country of the Taochi | march | uncertain | 64 | 61 | 5 | 30 | 2.1 ⚑ | 0.0 | 0% |
| 56 | Country of the Taochi → Country of the Chalybes | march | uncertain | 90 | 83 | 7 | 50 | 1.8 ⚑ | 0.0 | 0% |
| 57 | Country of the Chalybes → River Harpasus | march | uncertain | 46 | 43 |  |  |  | 0.0 | 0% |
| 58 | River Harpasus → Country of the Scythini | march | uncertain | 75 | 70 | 4 | 20 | 3.8 ⚑ | 0.0 | 0% |
| 59 | Country of the Scythini → Gymnias | march | uncertain | 7 | 7 | 4 | 20 | 0.3 ⚑ | 0.0 | 0% |
| 60 | Gymnias → Mount Theches | march | uncertain | 40 | 39 | 5 |  |  | 0.0 | 0% |
| 61 | Mount Theches → Country of the Macrones | march | uncertain | 20 | 19 | 3 | 10 | 2.0 ⚑ | 0.0 | 0% |
| 62 | Country of the Macrones → Country of the Colchians | march | uncertain | 20 | 19 | 3 |  |  | 0.0 | 0% |
| 63 | Country of the Colchians → Trapezus | march | uncertain | 21 | 19 | 2 | 7 | 3.0 ⚑ | 1.8 | 80% |
| 64 | Trapezus → Country of the Drilae | march | uncertain | 25 | 23 |  |  |  | 1.7 | 61% |
| 65 | Country of the Drilae → Cerasus | mixed | uncertain | 150 + 152 by sea | 127 | 3 |  |  | 5.2 | 90% |
| 66 | Cerasus → Country of the Mossynoeci | mixed | uncertain | 73 + 87 by sea | 67 |  |  |  | 4.1 | 91% |
| 67 | Country of the Mossynoeci → Country of the Tibareni | mixed | uncertain | 39 + 40 by sea | 37 | 8 |  [66–68] |  | 0.6 | 88% |
| 68 | Country of the Tibareni → Cotyora | mixed | uncertain | 64 + 70 by sea | 60 | 2 |  |  | 3.4 | 95% |
| 69 | Cotyora → Sinope | sail | attested | 283 | 254 | 1 |  |  |  |  |
| 70 | Sinope → Harmene | sail | inferred | 21 | 6 |  |  |  |  |  |
| 71 | Harmene → Heraclea | sail | attested | 353 | 315 | 2 |  |  |  |  |
| 72 | Heraclea → Acherusian Chersonese | sail | inferred | 1 | 1 |  |  |  |  |  |
| 73 | Acherusian Chersonese → Bithynian Thrace | mixed | uncertain | 114 + 129 by sea | 99 |  |  |  | 1.4 | 81% |
| 74 | Bithynian Thrace → Calpe Harbour | mixed | uncertain | 16 + 28 by sea | 16 |  |  |  | 0.0 | 0% |
| 75 | Calpe Harbour → Chrysopolis | march | attested | 107 | 103 | 6 |  |  | 10.5 | 64% |
| 76 | Chrysopolis → Byzantium | sail | attested | 4 | 4 |  |  |  |  |  |
| 77 | Byzantium → Thracian villages above Byzantium | march | uncertain | 62 | 58 |  |  |  | 8.8 | 62% |
| 78 | Thracian villages above Byzantium → Perinthus | march | uncertain | 54 | 52 |  |  |  | 1.7 | 64% |
| 79 | Perinthus → Selymbria | march | inferred | 32 | 27 |  |  |  | 0.5 | 60% |
| 80 | Selymbria → Country of the Thynians | march | uncertain | 62 | 60 |  |  |  | 4.0 | 15% |
| 81 | Country of the Thynians → The Delta of Thrace | march | uncertain | 54 | 50 |  |  |  | 8.3 | 52% |
| 82 | The Delta of Thrace → Country of the Melinophagi | march | uncertain | 39 | 37 |  |  |  | 1.6 | 60% |
| 83 | Country of the Melinophagi → Salmydessus | march | uncertain | 10 | 9 |  |  |  | 0.9 | 89% |
| 84 | Salmydessus → Lampsacus | sail | inferred | 366 | 186 |  |  |  |  |  |
| 85 | Lampsacus → The Troad | march | uncertain | 59 | 57 |  |  |  | 7.5 | 35% |
| 86 | The Troad → Mount Ida | march | uncertain | 39 | 38 |  |  |  | 3.2 | 28% |
| 87 | Mount Ida → Antandrus | march | attested | 21 | 19 |  |  |  | 0.6 | 13% |
| 88 | Antandrus → Plain of Thebe | march | attested | 17 | 6 |  |  |  | 0.0 | 57% |
| 89 | Plain of Thebe → Adramyttium | march | attested | 8 | 8 |  |  |  | 0.9 | 75% |
| 90 | Adramyttium → Certonus | march | uncertain | 31 | 31 |  |  |  | 0.5 | 9% |
| 91 | Certonus → Plain of the Caicus | march | uncertain | 31 | 29 |  |  |  | 2.6 | 26% |
| 92 | Plain of the Caicus → Pergamum | march | attested | 11 | 11 |  |  |  | 0.5 | 96% |
| 93 | Pergamum → Tower of Asidates | march | uncertain | 18 | 17 |  |  |  | 1.8 | 84% |
| 94 | Tower of Asidates → Halisarna | march | uncertain | 17 | 17 |  |  |  | 0.4 | 25% |
| 95 | Halisarna → Parthenium | march | uncertain | 20 | 18 |  |  |  | 0.0 | 16% |
| 96 | Parthenium → Apollonia (Mysian) | march | uncertain | 29 | 28 |  |  |  | 0.5 | 15% |
<!-- route-table-end -->

## Shaky, and knowingly so

**The desert leg.** Corsote, Pylae, Charmande, the King's Ditch and the Wall of Media are
placed from Xenophon's stage counts and little else. The inferred line between them
follows the left bank of the Euphrates because the text says so, and is drawn dashed
because the points it joins are reconstructions; it is worth far less than the line
through Cilicia, and looks it.

**The Armenian rivers.** The Teleboas, the "Phasis" of Book IV (almost certainly the
Aras, not the Colchian Phasis), and the Harpasus are all identified differently by
different editors. The points here follow the common reading and should be treated as
one reading among several.

**Gymnias and Mount Theches.** The sighting of the sea is the most famous moment in the
book and nobody knows where it happened. Candidates for Theches run along the Pontic
range from Madur Dağı eastward. The point here is indicative, and the inferred path
from Gymnias to it is one least-cost path between two indicative points, dashed.

**The basemap is modern geography, except at the head of the Gulf.** Natural Earth
draws the shoreline and river courses of today, and in this theatre they have moved
since 401 BC. The Maeander and Cayster have silted their gulfs: Miletus and Ephesus,
harbours in Xenophon's time, sit 6–7 km inland of the drawn coast. The Cilician deltas
have grown and the lower Euphrates and Tigris have shifted their beds. None of this is
corrected for; it is a background, not a reconstruction. The one exception is the head
of the Persian Gulf, which is a reconstruction (above), and a reconstruction at atlas
scale: the coast there is one published synthesis among several, its Euphrates is the
weakest line on the map, and none of it should be measured against.

**Rivers Natural Earth does not have, now drawn from HydroRIVERS.** The 1:10m river
layer carries the Maeander, Euphrates (as Fırat and Al Furat), Tigris (as Dicle), Murat,
Aras, Kızılırmak, Sakarya, Kelkit, Ceyhan and Jordan in this box, and not much else that
Xenophon names. Since Wave 7 the Cydnus, Sarus (Psarus), Chalus, Great Zab (Zapatas),
Centrites, Teleboas, Harpasus and both Phasis rivers are drawn as HydroRIVERS stems at
every zoom (above), and the fine level draws every river of 10 m³/s. Four river places
still stand on no line (the Marsyas, Carsus, Dardas and Mascas) and the Physcus is left
undrawn on purpose; the Centrites, the Armenian Phasis and the Zab stand off their
lines by 40, 20 and 8 km. The points were not moved: the coordinates are the crossing
points argued from the text, and the lines are the data's.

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
sequence is an ordering, not a measure of distance or time. Xenophon's own
stage-and-parasang figures are now carried per leg in `data/legs.json`, which would let
the slider move in days rather than in names; it does not yet.

## Open questions worth a future session

- Pruning `docs/NAME_REPORT.md`: the 248 capitalised words the name index does not link
  are people, gods, Hellas and Hellenes, and sentence-initial words, with possibly a
  place or a spelling among them. Someone should read the list once, move the
  non-places into the index's `ignore` list and any place into `forms`. Not a blocker.
- Alternative locations beyond Pleiades: the disputed points (Theches, the Armenian
  rivers, Certonus, Corsote) have candidates in the commentaries that could go into
  `alternatives` once each has a citable coordinate.
- Whether the region stages (Media, Armenia, the Carduchi above all) should stay
  stages, now that the inferred line shows what passing through their centroids costs.
- Whether the slider should move in Xenophon's stages, which `data/legs.json` now
  carries.
- Whether `referenced` mentions should record the speaker, since many occur inside
  speeches and belong to the speaker's rhetoric rather than to Xenophon's narration.
- Whether to distinguish places named only in Book V.3 (Xenophon's later digression on
  Scillus) as a separate temporal layer. They are the author's present, not the march.
- A second dataset of persons, keyed to these place ids, is the natural next step: the
  origin mentions already carry the names, but unstructured, in the `person` field.
