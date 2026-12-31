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
on every draw rather than inheriting the zoom transform. The route path, grid and
water do inherit the transform, with `vector-effect="non-scaling-stroke"`.

**Markers and labels grow a little with the zoom (the owner, 2026-12-31).** They held one
size on the screen until then. `overlaySize()` now scales every marker, diamond and label
of the overlay by the zoom to the power 0.14: 1 at the fitted march, 1.16 where every
place has its label, 1.6 at the closest view. The sea names, the scale bar and the lines
keep their size.

**A label goes where there is room (the owner, 2026-12-31).** A place's label used to
stand to the right of its marker whatever was there: with every place labelled, 32 pairs
of labels ran into each other, Abydos and the Hellespont at most zooms. Now
`layoutLabels()` gives each the best of eight spots about its marker, right first, clear
of the labels placed before it, of every marker and diamond and of the map's edge, and
crossing the line of march as little as it can. A label with no room asks the one in its way to move. Failing
that it is left out until the zoom makes room and is shown while its marker is hovered or
selected, and leaving out was preferred to overprinting. The peoples' labels, then the context
labels, take the nearest clear offset from their own point; a marker under the name of a people met on
the march counts against it but does not forbid it, since a people's name far from its country misleads more
than a covered dot. The layout depends on the zoom and on what is shown, never on the pan,
so nothing jumps while the map is dragged. The SVG applies the same rules once, in
`build_svg.py`; its two boxes count as taken, and the context labels of Gambrium, Plataea
and Salamis find no room there and are left out.

**Every label with room shows at every zoom (the owner, 2026-12-31).** Until then only ten
places (`ANCHORS`) were named below a zoom of 1.9, though most of the wide view was empty.
Now one order holds at every zoom: the anchors, the peoples met, the other stages, the
peoples only mentioned, the places he only mentions, the context labels. The fitted view
names about 65 of the 140 places, and all of them from about fourteen times that zoom. Two
names on one line keep nine pixels apart, or they read as one; a people only mentioned and
a context label wait rather than cover a marker. The hover no longer has a name to reveal
in most places, so it says instead that there is more to open: the label is underlined, the
marker ringed, the pointer a hand, and the label is as good a target as its marker. The
context labels have no record and do none of this. The SVG names 51 places the same way,
with all the peoples placed before the stages: a people has no marker there, so its name
must be drawn for its tooltip to be reached.

**All type about 30% larger (the owner, 2026-12-31).** Every font size on every
page, on both maps and in their legends, scale bars and tooltips is 1.3 times what it was,
rounded to half a pixel; markers, lines and `--measure` are unchanged. What had to give:
the map's side column is 340 to 404 px wide (320 before) and drops its introduction in a
low window; the record panel is up to 396 px but never over 46% of the map, so that one
side or the other always clears the place chosen; the text page puts the notes under their
paragraph below 1300 px instead of squeezing the column; the SVG's legend and scale boxes
are larger, the second moved west to 35.5 E, "Mediterranean Sea" there stands on two lines,
and a tooltip too tall for the picture is set in two columns.

**Places off the march in terracotta (the owner, 2026-12-31).** `--pt-other` was a
blue-green close to the coastline's. It is now a red-brown beside the march's brown
(orange beside brass in the dark theme), and the dots are a little larger.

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

**The text is Dakyns, without the Gutenberg file's quirks.** The owner's rule
(2026-10-16): Gutenberg quirks do not show in the outputs. Dakyns' words, spelling and
punctuation are kept, his own inconsistencies included (Aristonymus and Aristonymous
both stand); what the transcription added is corrected in `scripts/fetch_text.py`,
never in the data by hand:

- *Section numbers.* The file prints each of its 274 numbers beside a line near where
  the section begins, often a line or several after it (that of 1.4.11 two lines below
  "Thence he marched", that of 2.5.39 seven lines below Cleanor's answer), and the "mark
  in force" rule then sent a citation a page early. Read against Brownson's Loeb
  translation, which prints the standard sections (Perseus, `canonical-greekLit`
  `tlg0032.tlg006.perseus-eng2.xml`, commit 7042732), 196 numbers were moved to the
  words their section begins with, often a clause, since Dakyns joins and splits
  Xenophon's sentences; the parser's `SECTION_STARTS` holds each by its opening words
  and fails on one it cannot place between its neighbours. The audit's P8 and P9 are
  resolved by it. Every citation was then re-read against its new window: 13 mention
  citations, those of 5 episodes and, through the seeder, those of legs 2, 21, 30, 38
  and 49 and of the Arcadians' branch moved to the section that now holds the passage
  (Parrhasia and Methydrium to 4.1.27, the Tigris to 2.4.13, Mespila to 3.4.10, the
  Cerasus halt to 5.3.3), and three mentions gained a citation the move uncovered (the
  barley wine at 4.5.26, the Mossynoecian customs at 5.4.30, the Arcadian split at
  6.2.16). The route re-run changed those citations and nothing else.
- *Misprints.* 33 slips of the transcription, each a word or name Dakyns spells right
  elsewhere ("enojoying", "Syenesis", "Helleens", "Thapascus"), are corrected by the
  parser's `ERRATA`, which fails unless each occurs exactly once.
- *Notes.* The marker "(3)" after Cleanor in II.5, whose note the Gutenberg text lost,
  is dropped (no note is invented); the Aeschylus lines of note 4 to VII.5, unindented
  in the file, are attached to the note instead of standing as three body paragraphs.
- *Typography.* The page shows the hyphen pair as a dash, the straight quotes as curly
  ones, and the transcriber's transliterated Greek, in braces in the file, in italics.

Footnotes are his, numbered by chapter as he numbered them.

**Provenance records, it does not correct.** `data/provenance.json` says for every
place what Pleiades has and how far away it is. The rules that decide a match are in
`scripts/fetch_pleiades.py` and `docs/SOURCES.md`; nineteen matches that the rules
could not reach are listed there by Pleiades id with a note each. A discrepancy stays a
number on the provenance page until a person decides what to do with it.

**The SVG is framed to the basemap box, not to the march.** The interactive map opens
fitted to the route and lets the viewer zoom out; a static picture has to choose once.
19–49°E, 29–46°N shows the march at about half the width and keeps the Greek cities and
Mesopotamia in the picture, which is where most of the off-route places are. Six
places fall outside the box (Syracuse, Leontini, Thurii, the Lotus-eaters, Persia,
Hyrcania); the SVG names them in its `<desc>` and does not draw them, and the interactive
map lists them and says in their record that they lie beyond its edge. Marker and label
sizes are in the SVG's own pixel space, so the picture scales as a whole.

**The map ends at its edge (the owner, 2026-12-31).** The interactive map used to zoom and
pan out into empty ground, where six places and Egypt floated. Now the basemap box always
covers the window: the lowest zoom is the one at which it still does, and a zoom out near an
edge slides over the ground that is left inside. Only a window so wide or tall that the
march would not fit at that zoom goes lower. Egypt's label moved from the middle of the
modern country (26.8 N, 30.8 E) into the Delta (30.6 N, 31.0 E), the part of Egypt the map
shows. Persia (Fars) and Hyrcania lie wholly east of 49 E and the four western places west
of 19 E, so no point inside the box would be true of them, and they are not drawn.

**The right margin (the owner, 2026-12-31).** Ragged setting is the web's usual standard,
because justified lines in a narrow column open gaps. Measured over the whole text at 17 px
without hyphens, the gaps exceed twice the normal space on 9% of the lines at 643 px, 18% at
500 and 36% at 340. So the text, the provenance and the About page are justified, with
hyphens, only where the column is about 600 px or wider (560 px before the type grew), and
ragged with hyphens below that. On the provenance page that is the prose, the leg and
episode lists and the glossary; its two-column entries, citations and figures stay ragged.

**The map is the landing page (the owner, 2026-12-31).** The map is `index.html`; the page that
was the index is `about.html`. Nothing had been published, so no address outside breaks and no
redirect is kept. A first visit now loads some 4 MB (2.4 MB compressed) instead of 13 KB, so the
map page carries a message, shown after a moment and taken away once the map is drawn, for a slow
connection and for a browser without the script: it links the text (and, until the SVG was set aside, the SVG). On a phone-sized screen a line says that the map is made for a larger one.

**Ancient names, modern names (the owner, 2026-12-31).** On the maps and in our own prose a
place has its ancient name, as the humanities write it, or its modern one, never a
nineteenth-century spelling: Trapezus or Trabzon, not Trebizond. A place's line says where it is
today, with "modern" before the first name that differs from that of 400 BC. The country is
Turkey; its towns keep their Turkish letters, except where English has its own form (Istanbul,
Izmir). A sea has its ancient name first, the modern in parentheses: Euxine (Black Sea), The Sea (Mediterranean); a Greek of 400 BC called
the Mediterranean "the sea" and had no name for it. The Propontis (Marmara Sea; Herodotus 4.85) is
small for its name, so that label (`room` in `SEAS`) waits until its water holds the name. A lake likewise (below). A
traveller's own spelling stays where the traveller is the subject ("Ainsworth calls it the Kapan
Tagh"), so that a citation can be found in the book; so do Dakyns' text and notes, and titles.

**The SVG map is set aside (the owner, 2026-12-31).** It repeated every change to the interactive
map at the cost of its own placement rules, for a picture the interactive map already gives. It is
no longer built, published or linked (the About, text and provenance pages, and the message for a
browser without script, which now offers the text alone). `scripts/build_svg.py` stays, runnable by
hand (`build_svg.py OUT.svg`), with its relief, `data/relief.jpg`, as a possible follow-up; what
this file says of the SVG holds for that script as it stood on this day.

**A selected river is lit from end to end (the owner, 2026-12-31).** While a river is selected its
whole line is drawn wider in `--river-sel`, a darker blue on the light map and a brighter one on
the dark, where darker would vanish; a click on the line selects it, as one on its marker does. The
reconstructed Euphrates and Tigris to the Gulf, and what is left of Natural Earth's line, carry the
river's id (`of`, set by `common.drop_doubled_rivers()`) and light with it. For this the Maeander's
stem was mended: it stopped where a larger tributary joins, 86 km from the sea, and its upper
course was the Banaz, which carries a little more water; it now runs to the sea (`to_mouth`) from
the branch by Işıklı (`head`), the side of Celaenae, where Xenophon has the river rise. The six
rivers with no line have nothing to light.

**The SVG's people labels are placed together (the owner, 2026-12-31).** Taken one after another
from 21 spots, the last on the crowded Pontic coast went far: the Mossynoeci stood 123 px west of
their point. `place_people()` now tries a fine grid of spots, its cost grows with the square of the
distance, and a label may take the spot of up to two others where the whole gets better. The
furthest is now 64 px (Teuthrania and the Tranipsae), the mean 23 for 36. No label crosses the
edge. A context label goes 45 px at most and is otherwise left out (Larisa in Thessaly, Salamis,
Gambrium: on the interactive map); the Taurus, a range, may go further along it, on land.

**Three rivers moved, and each river drawn once (the owner, 2026-12-31).** All 26 river places
were checked against the drawn rivers. The Halys and the Iris stood at Pleiades' points, the
centres of boxes over the whole course, 92 and 20 km from the water; they now stand at their
mouths, where the HydroRIVERS line meets the drawn coast, because the mouths are what the fleet
passed (6.2.1). This is the new rule left open on 2026-10-21, and it holds for these two. Arrian's
160 stadia from Amisus to the Iris agree (28 km). The deltas have probably grown since, which is an
open question on the provenance page. The Armenian Phasis stood 19 km from the Aras by the stage
counts, so the march never met it; it is now at Chesney's ford (1850, II 229-230) near Köprüköy, by
GeoNames' point, 1.6 km from the river, still `low`. Leg 44 grew from 27 to 50 km and leg 45 from
107 to 120, which brings leg 45 from 1.04 to 1.18 km a parasang: nearer the text, still far short.
Rennell's bridge stays as an alternative, 9 km off. The others stay: 17 within 6 km of their line
and six with no line. Below the close zoom the Halys, Euphrates, Tigris, Pyramus, Maeander and Aras
were drawn twice, by Natural Earth and by HydroRIVERS, up to a few kilometres apart;
`common.drop_doubled_rivers()` keeps the HydroRIVERS line and what Natural Earth has beyond it.

**"Snowy plain in Armenia" (the owner, 2026-12-31).** The two stages the text describes but does
not name were "near Erzurum", the only stages with a modern name in theirs. They are now
"Snowy plain in Armenia" and "Underground villages in Armenia": the headman of the villages,
asked what country it is, says Armenia (4.5.34), which holds wherever the villages lay (Ainsworth
puts them at Hınıs). The runner-up was Karenitis, the district about Erzurum (Strabo 11.14.5;
Pleiades 874542), not attested before Strabo; it stands in the two place lines. Karin and
Theodosiopolis are later still. The ids stay.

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
markers in script, so `index.html#trapezus` has no static `id`. The link check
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
page is) under the water and every line, and blend it onto the theme's land colour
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

**Earth-coloured land, and one colour for all water (the owner, 2026-12-31).** Until then
sea and land shared the page's ground colour and only the lakes were filled. The sea now
has the lakes' colour (`--water`), the land its own (`--land`), and the page's ground
shows only beyond the basemap box, where there is no basemap. The basemap has coastlines
but no polygons, so the build closes the coasts round the edge of the box and fills them
even-odd (`common.sea_rings()`), the reconstructed Gulf head included; the water mask
says which side is the sea, and the build fails if fill and mask agree on fewer than 99%
of the cells sampled (99.7% at the coarse level, 99.9% at the fine one).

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
downstream until the river joins a larger one, or to the sea where the table says
`to_mouth` (the Iris, whose name the ancients kept below the Kelkit, their Lycus, which
carries about as much water, and since 2026-12-31 the Maeander). The identifications, and how far the
dataset's point stands from the line (recorded, never corrected; the build warns above
5 km):

- Secure: the Maeander (Büyük Menderes, 1 km), the Cydnus (Berdan, 2 km), the Sarus
  (Seyhan, 2 km), the Pyramus (Ceyhan, 1 km), the Chalus (Quwayq, 0.3 km), the
  Euphrates at Thapsacus (2 km), the Araxes of Book I (Khabur, 1 km), the Tigris (3 km),
  the Zapatas (Great Zab, 0 km: the point is the river's mouth since the owner's answer
  to b1 of `docs/CORRECTIONS.md`; until then point and stem stood on the Lesser Zab), the
  Centrites (Botan, 1.5 km: the crossing at the Botan's mouth since b3; until then the
  point sat in the Carduchian mountains 40 km south of the river), the Colchian Phasis
  (Rioni, 6 km); and, added with the missing places on 2026-10-21, the Thermodon (Terme,
  1 km), the Iris (Yeşilırmak from Tokat by Amasya to the sea) and the Halys
  (Kızılırmak), both at their mouths since 2026-12-31 (until then 20 and 92 km off, at
  Pleiades' centres of boxes over the whole course), and the Parthenius (Bartın, 1 km).
- Conventional, the usual reading among several: the Teleboas as the Karasu of Muş
  (5 km), the Harpasus as the Çoruh (3 km), Book IV's Phasis as the upper Aras in the
  Pasinler plain (2 km since 2026-12-31, until then 20 km west of the stem), the sources of the Euphrates as the Murat
  headwater stem nearest the point (3 km); and since 2026-10-21 the Carcasus as
  Barrington's Ilyas Çayı (0.1 km) and the Lycus at Heraclea as the Gülüç (1 km).
- Not drawn: the Marsyas (the spring stream at Dinar is below the data's 1 m³/s cut;
  the nearest reach is 32 km away and another stream), the Carsus (the Merkez Su between
  the walls of the Gates, below the cut), the Selinus at Scillus (below the cut; the
  nearest reach is the Alpheus),
  the Dardas (a stream or spring by Belesys' park; nothing but the Euphrates within
  15 km), the Mascas (read as a channel of the Euphrates, whose stem passes 1 km off),
  the Physcus (the Adhaim by some, the Diyala by others, the point 24 km from either:
  neither is drawn as the Physcus).

**Peoples and nations are labels, not points, and their prominence is derived, not
declared.** Xenophon's geography is as much peoples as places, and a hollow ring at a
"regional centroid" told a reader nothing true: there is no point at which Armenia is.
The 51 places of feature type `people/territory`, `region` or `district` are now drawn
on both maps as a label in spaced capitals, in the spirit of the sea labels and unlike
the settlement labels, and the label is the thing you hover, select and link to. Which
are prominent is read off the mentions: a people with a `route` or `route_nearby`
mention was encountered on its own ground (25, the Mariandyni since 2026-10-21) and is labelled at full weight and always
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
  left below the mountains near Cizre (4.1.1), and the Centrites, "the frontier river
  between Armenia and the country of the Carduchians" (4.3.1), seven days of marching
  apart (4.3.1); the Tigris side is the basemap river, the north side runs through the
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
raster does not give. Phoenicia lies inside Eber-Nari, which is Syria's polygon. Persia
and Hyrcania lie outside the map box, as do their centroids, and Egypt all but its Delta. Xenophon's Arabia,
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

**Stages are points or regions, and the line runs between the points (Wave 9).** Wave 8
drew the line through the representative centroids of 23 region stages, and 77 of its 96
legs came out uncertain for it: Media's centroid pulled the march 260 km east of the
Tigris, Armenia's to Erzurum, the Carduchi's to Hakkari. The owner's decision
(2026-10-01): a stage is a point or a region, derived from the feature type
(`common.stage_kind`); a leg runs between consecutive point stages (73 between 74
points then, 74 between 75 since Ophrynium became a stage) and the regions between them are constraints the path must enter, in order,
never places it visits. A region's coordinates stay its label's position and are never
an endpoint, a via point or a snapped point. The search chains the regions by dynamic
programming: a first Dijkstra from the start gives the cost to every cell; the cells of
the first region, each at that cost, are joined to a virtual source and a second search
from it gives the cost of reaching every cell through the region; and so to the end, so
that the best entry cell of every region is chosen jointly. Via points from the text
stay hard and take their place in the order (every waypoint ordered along the leg's
chord). Every stage then gets a marker on the line (`route.json` `stages[]`): a point
stage its own coordinate; a region stage the midpoint of the path's run inside its
extent after the previous marker, even when the run is the whole leg (until the owner's
answer to b6 of `docs/CORRECTIONS.md` that case took the entry, the leg's start); an
excursion the point of the line nearest its label; an unknown extent the midpoint
between its neighbours. Xenophon's figures are measured between the markers their span
names, and figures that share a span are summed first (two figures of fifteen parasangs
over one stretch are thirty, not two rates), a group in which a figure has stages but no
count being partial and getting no rate.

**The extent used for every region stage, and why.** A region's extent is the
`areas.json` polygon where one exists and the text does not contradict it; else an
argued disc, corridor or polygon with its sources (`seed_legs.py`'s `REGIONS` table,
`legs.json` `through`); else unknown. All 23, with the leg numbers and marker distances
of the Wave 9 run (since 2026-10-21 the legs after Lampsacus are numbered one higher,
and the Carduchi and Armenia markers moved with the Centrites crossing):

- **Lycaonia** (leg 10, Iconium to Dana): argued, a disc of 40 km about the label on the
  Konya plateau; no map bounds it. Xenophon has Iconium as the last city of Phrygia and
  five stages through Lycaonia beyond it (1.2.19); Rennell (p. 32–33) ends the thirty
  parasangs opposite Ereğli. The direct road from Iconium to Dana crosses the disc.
- **Cappadocia** (leg 10): argued, a rectangle 34.0–35.4 E, 37.5–38.7 N, the plain of
  Tyana between the Lycaonian steppe and the Taurus. The satrapy map's labelled piece
  (Jacobs' Cappadocia) stops 90 km north of Dana, which the text puts inside Cappadocia
  (1.2.20, "through Cappadocia four stages to Dana"; Dana is Tyana at Kemerhisar in
  Rennell, Ainsworth and Pleiades), so the polygon is not used and the file says why.
- **Cilicia** (leg 12, the Gates to Tarsus): the satrapy map's polygon; the Gates and
  Tarsus both lie inside it, so the run is the whole leg (the marker was at the Gates,
  the leg's start, until b6 put it at the run's midpoint).
- **Syria** (leg 23, Thapsacus to the Araxes): argued, the Euphrates corridor within
  25 km of the river between the two; the satrapy map's Eber-Nari stops 40 km west of
  Thapsacus and 180 km west of the Araxes, while the nine stages "through Syria"
  (1.4.19) run along the river to the Khabur mouth. Rennell's definition agrees
  (p. 100–102: the fertile Mesopotamia north of the Khabour). Marker at Thapsacus until
  b6, at the run's midpoint since.
- **Arabia** (leg 24, the Araxes to the Mascas): argued, the Euphrates corridor within
  20 km, the bank the army kept (1.5.1); no map has Xenophon's Arabia (the satrapy map's
  is 500 km away). Rennell agrees (the desert between the Araxes and the Pylae).
- **Babylonia** (leg 27, Pylae to the Ditch): argued since 2026-12-31, the Euphrates corridor
  within 20 km between the two, because the army marches "through Babylonia" from the Gates
  on (1.7.1). The satrapy map's Babylon polygon, used before, begins 10 km beyond the Ditch
  where that now stands. The leg's two figures are measured together, Pylae to the Ditch.
- **Media** (leg 34, Opis to the villages of Parysatis): argued, the left-bank corridor
  of the Tigris within 20 km between the two; Jacobs' Media lies east of the Zagros
  foothills, 150 km from the river the army never left (2.4.25, 2.4.27–28: Caenae
  across the river). Rennell reads Xenophon's Media the same way (p. 122–125).
- **The Carduchi** (leg 39, Mespila to the Centrites): the Wave 5 argued polygon, the
  mountains between the Tigris and the Centrites, its north side. Marker 129 km from
  Mespila, where the path enters the mountains.
- **Armenia** (leg 40, the Centrites to the Teleboas): argued, a rectangle 40.8–43.5 E,
  37.6–39.0 N, the country from the Centrites north to the Teleboas and the Murat. The
  satrapy map's labelled piece begins 15 km north of the Teleboas and 110 km north of
  the Centrites, where the text has the army in Armenia from the ford (4.3.1, 4.4.1–4);
  the two together are Jacobs' western Armenia down to the river. Marker 85 km from
  the ford, the midpoint of a run that is nearly the whole leg.
- **The Phasiani, Taochi, Chalybes** (leg 45, the Phasis to the Harpasus): argued discs
  of 25, 30 and 30 km about the labels (4.6.5, 4.7.1, 4.7.15). The dataset places the
  Chalybes west of the Harpasus it then reaches, so the path loops west and back; the
  three counts come to 1.1, 1.8 and 0.6 km a parasang, which is what the labels cost and
  is recorded, not corrected.
- **The Scythini** (leg 46): a disc of 25 km, 7 km from Gymnias (4.7.18).
- **The Macrones and Colchians** (leg 48, Theches to Trapezus): discs of 20 km on the
  way down to the sea (4.8.1, 4.8.8–22); their markers 21 km apart.
- **The Drilae** (leg 49, Trapezus to Cerasus): an excursion (5.2), a sortie from the
  city and back; constrains nothing; a disc of 25 km records how far the raid went, and
  the marker is the point of the line nearest the label, which is Trapezus itself.
- **The Mossynoeci and Tibareni** (leg 50, Cerasus to Cotyora): argued coast corridors
  within 15 km of the sea, the Mossynoeci from Cerasus to a point 15 km short of Cotyora
  (5.4.2, 5.5.1), the Tibareni from there to Cotyora, which the text puts in their land
  (5.5.3). The dataset's labels lay 23 and 57 km west of Cotyora, beyond the leg's end;
  since the owner's answers to b2a and b2b they stand at Pleiades' points, between
  Cerasus and Cotyora and 28 km west of Cotyora. The extents follow the text's order
  either way.
- **Bithynian Thrace** (leg 55, Heraclea to Calpe): argued, the coast corridor within
  30 km from Heraclea to Calpe, the Thrace of 6.4.1 that Cheirisophus marched along the
  seaboard; marker at the leg's start until b6, at the run's midpoint since.
- **The Thynians** (leg 60, Perinthus to Salmydessus): a disc of 30 km about the label in
  inland Thrace (7.2.21, 7.4.1); Rennell puts them on the coastal plains towards
  Thynias (İğneada), 45 km north, which is a waypoint, not the extent.
- **The Delta of Thrace** (leg 60): unknown. Dakyns' note at 7.1.33 says the locality is
  not known; Rennell (p. 268) reads it as the triangle between the Euxine, the Propontis
  and the Bosporus, one view, recorded as a note. The region constrains nothing and its
  marker is placed midway along the line between the Thynian and Melinophagi markers.
- **The Melinophagi** (leg 60): argued, the Black Sea coast within 15 km from the
  latitude of the Delta's indicative point north to Salmydessus (7.5.12, "the Pontus on
  the right"); the leg's coast corridor applies only after their coast is reached.
- **The Troad** (leg 63, Lampsacus to Mount Ida): the Greek map's polygon, the coastal
  face west of Dardania, which the path crosses between Lampsacus (in Dardania) and Ida
  (on its edge).

The two constraints Wave 8 applied to a whole leg and Wave 9 limits: the Tigris corridor
of the Carduchi leg applies `until` the mountains are entered (the text's four stages up
the plain), the Pontic coast corridor of the Melinophagi `after` their coast is reached.

**The sea rule.** `mode` is `march` or `sail`; Wave 8's `mixed` is gone. A leg is by sea
only where the text says the body whose line is drawn went by ship, cited, or where no
land path joins its ends. The six: Cotyora to Sinope (6.1.14, a day and a night with a
fair wind), Sinope to Harmene (6.1.15, the moorings), Harmene to Heraclea (6.2.1, two
days along the coast), Heraclea to the Acherusian Chersonese (6.2.2, the anchorage),
Chrysopolis to Byzantium (7.1.7, the whole body crossed) and Selymbria to Lampsacus
(7.8.1, "sailed across"). Every one is `cited`; none needed `must have been`, though the
two straits would have qualified. Where the army split, the line is the main body's,
Xenophon's own where he was with a unit, and the other bodies are branches (Wave 10,
Phase 5, below): Trapezus to Cerasus and Cerasus to Cotyora are marches with the sea
party as sail branches (5.3.1, 5.4.1); Heraclea to Calpe is Xenophon's own way, by ship
to the border of the Heracleotid and then on foot (a `voyage` and a march, leg 55), with
the Arcadians' voyage and Cheirisophus' march along the seaboard as branches. Wave 9's
`also_by_sea` is retired.
A march path never touches a water cell: the fetch script samples every 100 m and fails
on two consecutive samples on water (none in the run; two corners grazed by a diagonal
step, on legs 49 and 60, counted). Five stages lie in the sea on the mask and are routed
from the nearest land cell, the distance recorded: the Carsus 2.8 km, Perinthus 0.9,
Selymbria 0.8, Salmydessus 0.6, Antandrus 4.5. No leg was unroutable. Since the
owner's answers to b5b and b5c of `docs/CORRECTIONS.md` Antandrus stands at Pleiades'
point on land and the Carsus at the Gates, so three remain: Perinthus, Selymbria and
Salmydessus.

**The Thracian order, corrected.** The dataset had the army at Selymbria before the
Thynians, so Wave 8 sailed to Lampsacus from Salmydessus on the Black Sea through the
Bosporus. The text has Selybria after Salmydessus: from Perinthus (7.2.10) the army
marched with Seuthes by night to the Thynian lowland (7.3.40, 7.4.1), crossed towards
the Thracians above Byzantium to the Delta (7.5.1), passed with the Pontus on its right
through the Melinophagi to Salmydessus (7.5.12), turned back and quartered on the flat
country above Selybria three miles from the sea (7.5.15), stayed in Medosades' villages
on the road to the sea (7.7.1) and sailed from there to Lampsacus (7.8.1). Xenophon's
earlier visit to Seuthes at Selybria (7.2.28) was his own, not the army's.
`route_sequence` now runs Byzantium 77, the Thracian villages 78, Perinthus 79, the
Thynians 80, the Delta 81, the Melinophagi 82, Salmydessus 83, Selymbria 84, Lampsacus
85: a data correction, the only edit to `places.json` in Wave 9, no coordinate moved.

**The reconstructions: what was read, and what was followed.** `data/reconstructions.json`
holds 114 waypoints and 88 notes from Ainsworth 1844 (51 and 29), Rennell 1816 (41 and
44) and Paradeisopoulos 2013 and 2014 (22 and 15), each with its page, a paraphrase of
at most a sentence, and a coordinate from the author's own figures (20: Ainsworth's
observed positions, Rennell's and Paradeisopoulos' distances and bearings, points on a
river) or a gazetteer (94: Pleiades and Natural Earth populated places, three
confluences off HydroRIVERS). A waypoint attracts and never forces: cells within 3 km of
one multiply the time by 0.8 per agreeing source, never below 0.5, and every leg is run
with and without. Of the 114, 142 waypoint-leg pairings fell within a leg's window and
53 of the 65 land legs had one in reach; the reconstructions moved 11 of those paths by
more than a kilometre, the largest moves Dana to the Gates (7.0 km, towards Ainsworth's
and Rennell's Tyana road), Pylae to the Ditch (3.1 km, towards Ainsworth's Nahr Malik),
Issus to the Gates (2.2 km, the shore at the Merkez-su), the Centrites to the Teleboas
(2.1 km, Siirt), and seven more by one to two kilometres (Corsote to Pylae, Celaenae to
Peltae, Iconium to Dana, the Zab to Larisa, the Maeander to Colossae, Sittace to the
Physcus and the Physcus to Opis); the roads moved 26 of 65. Where the sources disagree with the dataset the disagreement is
recorded (`km_from_our_point`, the provenance page) and nothing follows it: Thapsacus
(Ainsworth at Sura 25 km upstream, Rennell at Deir ez-Zor 160 km downstream), Cunaxa
(Rennell below Anbar, 50 km), Sittace (Ainsworth at Ukbara, 75 km), Caenae (both at
al-Sinn, 90 km), the Zab (both the Great Zab near its mouth, 80 km north of the
dataset's point), the Euphrates sources (Ainsworth at Malazgirt, 110 km), Gymnias
(Ainsworth at Erzurum, Paradeisopoulos at Gyumri), the whole Harpasus–Theches stretch
(all three far to the east of the dataset's Çoruh and Pontic points), Cerasus
(Ainsworth 70 km east of Giresun), Cotyora (Ainsworth at Perşembe). Waypoints beyond a
leg's window attract nothing and are listed as considered. Identifications that the two
allowed gazetteers cannot coordinate (Hınıs, Pasinler, Kağızman, Aydıntepe, Sandıklı,
Kop Dağı, the Çaldıran plain) are notes with the reason, never guessed points.

**Confidence is the roadmap's vocabulary, and the line is solid.** `attested` where the
text names the road, pass, valley or crossing the path follows; `inferred` where the
least-cost path meets no contradiction; `uncertain` where an endpoint's
`coord_confidence` is `low`, or a figure's implied kilometres per parasang fall outside
2.5–8, or no path was found. Wave 8's addition, that a region centroid as endpoint makes
a leg uncertain, is moot: regions are no longer endpoints. The counts: Wave 8 had 9
attested, 10 inferred, 77 uncertain of 96; Wave 9 has 14 attested, 11 inferred, 48
uncertain of 73, the uncertain ones almost all for a `low` endpoint (45 of 48) and
eleven of them for a parasang count, eight for both. Both maps draw every march leg solid whatever
its confidence (the owner's decision: the most likely route is a reader's aid, not a
survey), the sail legs in the sea dash, and say the uncertainty in words: `route.json`
carries `why_uncertain` and one `sentence` per leg, the sidebar shows it for the stage,
the provenance page for the leg; the interactive map's "show uncertainty" toggle dashes
the uncertain legs, off by default; the SVG, which cannot toggle, is solid.

**What the diagnostics found, and left alone.** The inference moved no point. The
parasang diagnostic flags 26 of 39 counts: the Lydian and Phrygian stages of Book I sit
at 4.5–5.4 km a parasang, Myriandus to the Chalus at 5.9, Issus to the Gates at 6.2, the
Syrian stretch at 4.1, the Tigris to the Physcus at 5.2, Caenae to the Zab at 6.2, Larisa
to Mespila at 5.5, and the whole Armenian leg from the Centrites to the Teleboas, thirty
parasangs over 158 km, at 5.3; the desert stages at 3.1 (Corsote to Pylae) and 3.0
(Arabia), Paradeisopoulos' pattern; the Armenian and Pontic counts beyond the Teleboas at
0.6–3.2, which say either that the dataset's points stand too close together or that the
parasang there was an hour's march, and the map says neither. The absurd values are gone
with the centroids: the worst now are the Psarus to Issus (16.8, where Dakyns' text has
lost a stage) and the Chalybes (0.6, the label west of the river). The Roman-road
attractor moved 26 of the 65 land paths, all in Anatolia, Syria, Thrace, Mysia and along
the Pontic coast, the largest Iconium to Dana (36 km, the path swinging onto the Roman
road through Lycaonia), Tyriaeum to Iconium (23), Myriandus to the Chalus (22), Colossae
to Celaenae (15) and Calpe to Chrysopolis (11); none in Mesopotamia, Armenia or the
Carduchian mountains. The per-leg table follows.

<!-- route-table-start -->
The per-leg table, from `data/route.json` (run 2026-12-25, after Wave 12, the owner's answers to it, and Koch 1850, the Theches papers and the remaining travellers of P6 read locally, and the two points moved in Phrygia): the regions passed (`through`); path and chord in km; Xenophon's stages and parasangs with the span of stage numbers a figure covers (a region's marker counts as a stage) and the implied km per parasang over that span (⚑ outside 4.5–6.5; "part" where a count covers only some of the stages); how far the Roman-road attractor moved the path and how far the reconstructions did (the larger of the two one-way nearest-vertex distances; – where no waypoint lay within the leg's window); the share of the path within a kilometre of a road. Totals: 5,285 km of path against 4,801 km of chords; the roads moved 27 of 65 land paths by more than 1 km, the reconstructions 15 of the 59 with a waypoint in reach; 25 of 40 counts flagged; 13 legs attested, 13 inferred, 48 uncertain, all drawn solid.

| leg | from → to | through | mode | confidence | path km | chord km | Xenophon (span) | km/parasang | roads moved (km) | reconstructions moved (km) | on road |
| --- | --- | --- | --- | --- | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| 1 | Sardis → River Maeander |  | march | uncertain | 99 | 93 | 3 st 22 p [1–2] | 4.5 | 7.5 | 0.0 | 95% |
| 2 | River Maeander → Colossae |  | march | uncertain | 43 | 40 | 1 st 8 p [2–3] | 5.3 | 5.2 | 1.2 | 75% |
| 3 | Colossae → Celaenae |  | march | inferred | 90 | 85 | 3 st 20 p [3–4] | 4.5 | 15.1 | 0.6 | 100% |
| 4 | Celaenae → Peltae |  | march | uncertain | 51 | 46 | 2 st 10 p [4–5] | 5.1 | 7.6 | 12.0 | 94% |
| 5 | Peltae → Ceramon Agora |  | march | uncertain | 50 | 49 | 2 st 12 p [5–6] | 4.2 ⚑ | 2.2 | 0.5 | 82% |
| 6 | Ceramon Agora → Plain of the Cayster |  | march | uncertain | 124 | 112 | 3 st 30 p [6–7] | 4.1 ⚑ | 6.5 | 0.0 | 95% |
| 7 | Plain of the Cayster → Thymbrium |  | march | uncertain | 45 | 43 | 2 st 10 p [7–8] | 4.5 | 0.6 | 0.6 | 100% |
| 8 | Thymbrium → Tyriaeum |  | march | uncertain | 45 | 44 | 2 st 10 p [8–9] | 4.5 | 1.4 | 0.5 | 100% |
| 9 | Tyriaeum → Iconium |  | march | inferred | 86 | 68 | 3 st 20 p [9–10] | 4.3 ⚑ | 23.1 | 0.5 | 99% |
| 10 | Iconium → Dana | Lycaonia, Cappadocia | march | uncertain | 218 | 186 | 5 st 30 p [10–11]; 4 st 25 p [11–13] | 2.4 ⚑; 5.8 | 35.7 | 1.4 | 96% |
| 11 | Dana → Cilician Gates |  | march | attested | 74 | 62 |  |  | 7.0 | 7.0 | 88% |
| 12 | Cilician Gates → Tarsus | Cilicia | march | uncertain | 43 | 42 | 4 st 25 p [14–16] | 1.7 ⚑ | 0.9 | 0.6 | 55% |
| 13 | Tarsus → River Psarus |  | march | inferred | 40 | 39 | 2 st 10 p [16–17] | 4.0 ⚑ | 1.6 | 0.5 | 100% |
| 14 | River Psarus → River Pyramus |  | march | inferred | 28 | 28 | 1 st 5 p [17–18] | 5.7 | 1.4 | 0.9 | 99% |
| 15 | River Pyramus → Issus |  | march | inferred | 56 | 52 | 2 st 15 p [18–19] | 3.7 ⚑ | 5.7 | 0.5 | 90% |
| 16 | Issus → Gates of Cilicia and Syria |  | march | uncertain | 31 | 30 | 1 st 5 p [19–20] | 6.2 | 0.7 | 2.2 | 88% |
| 17 | Gates of Cilicia and Syria → River Carsus |  | march | uncertain | 0 | 0 |  |  |  |  |  |
| 18 | River Carsus → Myriandus |  | march | uncertain | 7 | 7 | 1 st 5 p [21–22] | 1.4 ⚑ | 0.9 | 0.0 | 100% |
| 19 | Myriandus → River Chalus |  | march | uncertain | 117 | 98 | 4 st 20 p [22–23] | 5.8 | 22.3 | 0.5 | 88% |
| 20 | River Chalus → River Dardas |  | march | uncertain | 105 | 100 | 5 st 30 p [23–24] | 3.5 ⚑ | 3.3 | 1.2 | 72% |
| 21 | River Dardas → Thapsacus |  | march | uncertain | 106 | 76 | 3 st 15 p [24–25] | 7.1 ⚑ | 4.2 | 0.0 | 88% |
| 22 | Thapsacus → River Euphrates |  | march | uncertain | 0 | 0 |  |  |  |  |  |
| 23 | River Euphrates → River Araxes (Syrian) | Syria | march | uncertain | 207 | 188 | 9 st 50 p [26–28] | 4.2 ⚑ | 0.6 | 0.5 | 1% |
| 24 | River Araxes (Syrian) → River Mascas | Arabia | march | uncertain | 106 | 91 | 5 st 35 p [28–30] | 3.0 ⚑ | 1.5 | 0.6 | 21% |
| 25 | River Mascas → Corsote |  | march | uncertain | 0 | 0 |  |  |  |  |  |
| 26 | Corsote → Pylae |  | march | uncertain | 276 | 252 | 13 st 90 p [31–32] | 3.1 ⚑ | 0.0 | 1.6 | 0% |
| 27 | Pylae → The King's Ditch | Babylonia | march | uncertain | 99 | 97 | 3 st 12 p [32–33]; 1 st 3 p [33–34] | 6.7 ⚑; 6.3 | 0.0 | 3.7 | 0% |
| 28 | The King's Ditch → Battlefield (Cunaxa) |  | march | uncertain | 18 | 17 | 2 st [34–35] |  | 0.0 | 0.0 | 0% |
| 29 | Battlefield (Cunaxa) → Wall of Media |  | march | uncertain | 30 | 29 | 3 st [35–36] |  | 0.0 | 0.0 | 0% |
| 30 | Wall of Media → River Tigris |  | march | uncertain | 14 | 12 | 2 st 8 p [36–37] | 1.8 ⚑ | 0.0 | – | 0% |
| 31 | River Tigris → Sittace |  | march | uncertain | 24 | 24 |  |  | 0.0 | 1.7 | 0% |
| 32 | Sittace → River Physcus |  | march | uncertain | 80 | 78 | 4 st 20 p [37–39] | 5.2 | 0.0 | 1.1 | 0% |
| 33 | River Physcus → Opis |  | march | uncertain | 27 | 27 |  |  | 0.0 | 1.1 | 0% |
| 34 | Opis → Villages of Parysatis | Media | march | uncertain | 175 | 172 | 6 st 30 p [40–42] | 5.8 | 0.0 | 0.6 | 0% |
| 35 | Villages of Parysatis → Caenae |  | march | uncertain | 43 | 31 |  |  | 0.0 | 4.0 | 0% |
| 36 | Caenae → River Zapatas |  | march | uncertain | 87 | 85 | 4 st 20 p [42–44] | 6.5 | 0.0 | 0.9 | 0% |
| 37 | River Zapatas → Larisa (Assyrian) |  | march | inferred | 12 | 12 | 2 st [44–45] |  | 0.0 | 0.0 | 0% |
| 38 | Larisa (Assyrian) → Mespila |  | march | inferred | 33 | 33 | 1 st 6 p [45–46] | 5.6 | 0.0 | 0.7 | 0% |
| 39 | Mespila → River Centrites | Carduchi | march | attested | 207 | 197 | 5 st 4 p (part) [46–47]; 7 st [47–48] |  | 0.0 | 15.1 | 0% |
| 40 | River Centrites → River Teleboas | Armenia | march | uncertain | 116 | 112 | 6 st 30 p [48–50] | 3.9 ⚑ | 0.0 | 0.5 | 0% |
| 41 | River Teleboas → Sources of the Euphrates |  | march | uncertain | 59 | 55 | 6 st 30 p [50–51] | 2.0 ⚑ | 0.0 | 0.5 | 0% |
| 42 | Sources of the Euphrates → Snowy plain near Erzurum |  | march | uncertain | 67 | 66 | 3 st 15 p [51–52] | 4.5 ⚑ | 0.0 | 0.0 | 0% |
| 43 | Snowy plain near Erzurum → Underground villages near Erzurum |  | march | uncertain | 31 | 31 | 1 st [52–53] |  | 0.0 | 0.9 | 0% |
| 44 | Underground villages near Erzurum → River Phasis (Armenian) |  | march | uncertain | 27 (50 since 2026-12-31) | 26 (49) | 10 st 35 p (part) [53–54] |  | 0.0 | 0.0 | 0% |
| 45 | River Phasis (Armenian) → River Harpasus | Phasiani, Taochi, Chalybes | march | uncertain | 107 | 68 | 2 st 10 p [54–55]; 5 st 30 p [55–56]; 7 st 50 p [56–57] | 1.1 ⚑; 1.8 ⚑; 0.6 ⚑ | 0.0 | 0.0 | 0% |
| 46 | River Harpasus → Gymnias | Scythini | march | uncertain | 77 | 67 | 4 st 20 p [58–59]; 4 st 20 p [59–60] | 3.1 ⚑; 0.7 ⚑ | 0.0 | 0.0 | 0% |
| 47 | Gymnias → Mount Theches |  | march | uncertain | 40 | 39 | 5 st [60–61] |  | 0.0 | 2.2 | 0% |
| 48 | Mount Theches → Trapezus | Macrones, Colchians | march | uncertain | 63 | 55 | 3 st 10 p [61–63]; 2 st 7 p [63–64] | 4.2 ⚑; 3.0 ⚑ | 0.4 | 0.9 | 35% |
| 49 | Trapezus → Cerasus | Drilae | march | attested | 123 | 112 | 3 st [64–66] |  | 5.2 | 0.5 | 94% |
| 50 | Cerasus → Cotyora | Mossynoeci, Tibareni | march | inferred | 46 | 44 | 8 st [67–68]; 2 st [68–69] |  | 0.4 | 0.5 | 98% |
| 51 | Cotyora → Sinope |  | sail | attested | 283 | 254 | 1 st [69–70] |  |  |  |  |
| 52 | Sinope → Harmene |  | sail | inferred | 21 | 6 |  |  |  |  |  |
| 53 | Harmene → Heraclea |  | sail | attested | 353 | 315 | 2 st [71–72] |  |  |  |  |
| 54 | Heraclea → Acherusian Chersonese |  | sail | inferred | 1 | 1 |  |  |  |  |  |
| 55 | Acherusian Chersonese → Calpe Harbour | Bithynian Thrace | march | uncertain | 142 | 101 |  |  | 0.4 | 2.9 | 3% |
| 56 | Calpe Harbour → Chrysopolis |  | march | attested | 107 | 103 | 6 st [75–76] |  | 10.5 | 0.4 | 64% |
| 57 | Chrysopolis → Byzantium |  | sail | attested | 4 | 4 |  |  |  |  |  |
| 58 | Byzantium → Thracian villages above Byzantium |  | march | uncertain | 62 | 58 |  |  | 8.8 | – | 62% |
| 59 | Thracian villages above Byzantium → Perinthus |  | march | uncertain | 54 | 52 |  |  | 1.7 | 0.5 | 64% |
| 60 | Perinthus → Salmydessus | Thynians, Delta of Thrace, Melinophagi | march | attested | 76 | 75 |  |  | 1.2 | 0.5 | 21% |
| 61 | Salmydessus → Selymbria |  | march | inferred | 65 | 63 |  |  | 4.8 | 0.5 | 32% |
| 62 | Selymbria → Lampsacus |  | sail | inferred | 159 | 154 |  |  |  |  |  |
| 63 | Lampsacus → Ophrynium |  | march | inferred | 47 | 46 |  |  | 2.6 | 0.4 | 81% |
| 64 | Ophrynium → Mount Ida | Troad | march | attested | 60 | 60 |  |  | 1.2 | – | 27% |
| 65 | Mount Ida → Antandrus |  | march | attested | 18 | 17 |  |  | 0.6 | 0.6 | 11% |
| 66 | Antandrus → Plain of Thebe |  | march | attested | 17 | 14 |  |  | 0.0 | 0.5 | 80% |
| 67 | Plain of Thebe → Adramyttium |  | march | attested | 8 | 8 |  |  | 0.9 | 0.0 | 75% |
| 68 | Adramyttium → Certonus |  | march | uncertain | 31 | 31 |  |  | 0.5 | 0.0 | 9% |
| 69 | Certonus → Plain of the Caicus |  | march | uncertain | 31 | 29 |  |  | 2.6 | 0.0 | 26% |
| 70 | Plain of the Caicus → Pergamum |  | march | attested | 11 | 11 |  |  | 0.5 | 0.5 | 96% |
<!-- route-table-end -->

**The scale bar: a parasang of 30 stadia at 5.63 km, true at 38°N.** Both maps carry a
scale bar (Wave 10, Phase 1) in kilometres and in the book's units, parasangs and stadia
(Dakyns' "furlongs"). The projection is equirectangular with its standard parallel at
38°N, so a kilometre is the same length north–south everywhere and east–west only along
that parallel, where a degree of longitude is 111.32 km × cos 38° = 87.7 km; the bar is
true there and its caption says so. The parasang is the conventional 30 stadia
(Herodotus 2.6 and 5.53), and its length is Dakyns' own: his note 2 to Book I chapter 2,
on the twenty-two parasangs to the Maeander (anchored at 1.2.1), gives "30 stades,
nearly 1 league, 3 1/2 statute miles, though not of uniform value in all parts of Asia",
so 5.63 km and a stadion of 188 m. The template fixes them as `PARASANG_KM` and
`STADIA_PER_PARASANG` beside the projection constants, and `build_svg.py` reads them out
of it so the two maps cannot drift. The alternatives in use run from 177 m to the Attic
185 m a stadion, 5.3 to 5.55 km a parasang; Dakyns' round Victorian figure sits a little
above the top of that range, within two per cent of the Attic value. What the parasang
diagnostic of `data/route.json` finds about Xenophon's own parasang: over the 32 legs
with a full count the implied kilometres per parasang have a median of 4.4 (quartiles
2.9 and 5.5, mean 4.6; the whole spread 1.0 to 16.8, the extremes being the dataset's
points and Dakyns' lost stage rather than the march), and 23 of the 32 fall below
5.3 km; so the caption says "Xenophon's is sometimes shorter" rather than pretending a
fixed length. The interactive bar (`scaleBar()` in the overlay, from `draw()`) takes
each unit's length as the largest value of its ladder no longer than a third of the
viewport, kilometres over the baseline and parasangs with their stadia under it
(stadia alone above the zoom where a parasang no longer fits), and hides itself under
420 px. The kilometre ladder is 1, 1.5, 2, 3, 5 and 7.5 times a power of ten: no step is
more than 5/3, the ratio of a third to a fifth, so the kilometre bar always lies between
a fifth and a third of the viewport (checked over the whole zoom range at four widths:
20.0 to 33.3 per cent). A 1-2-5 ladder cannot promise that, since its steps of 2 and 2.5
let the bar fall to a sixth or 2/15. Parasangs and stadia are counted in whole numbers,
1, 2, 3 and 5 times a power of ten. The SVG's bar is fixed, 400 km and 60 parasangs
(1,800 stadia), in a box of its own right of the legend with the source credits under
it, so that the legend did not grow over the Peloponnese; its length is computed from
`common.px`, `K` and the frame's scale, never written in. `build_svg.py` fails the build
if either box covers a place's marker. Plethra,
fathoms and cubits appear in the text for widths and depths only and are not on the bar.

**Episodes: the highlights first, every placed one as you zoom in (Wave 10, Phase 3).**
Phase 2 offered 183 candidates read from the text. The owner took them all rather than
choosing rows (2026-10-16), and set the rule: a few highlights on the overall map, every
episode with a high location as you zoom in, and a book menu that zooms to each book's
stretch of the march and shows all its episodes. The Book I highlights are the owner's
(I.4, I.8, I.16, I.19, I.22, I.25, I.31, I.37): episodes that matter to the story or
whose place matters to the event, and I.22 for its novelty. Those of the other books were
picked by the same rule, one place each (II.15, II.18, II.22; III.10, III.11; IV.5,
IV.10, IV.22, IV.26; V.8, V.19; VI.7, VI.11; VII.2, VII.18, VII.29), 24 in all. They
sit in `highlights` in `data/episodes.json`, to be tweaked there. An episode is drawn
where its location is high, at a place the text names for it: 101 of the 183. None on a
leg is high, since a share along an inferred leg is no better than the leg. The place's
own confidence is the place marker's business: an episode surely at Corsote is drawn at
Corsote's reconstructed point, whose hollow ring says how far to trust it. The 82 others
stay in the list and on the provenance page with their note. The diamond sits above and
to the left of the place's marker so that neither hides the other; one diamond per place,
its panel listing every episode drawn there. All drawn episodes appear at the labels'
zoom (1.9), so the two arrive together. The book menu sets the zoom, the one control that
does: the viewer asked for it, which is what "zoom belongs to the viewer" protects. It
fits the box of the legs the book tells (a leg running from one book into the next counts
for both, a box at least two degrees each way) and moves the stage slider on to the
book's last stage if it has not reached it. The readers' kinds (51 of them 'other', 16
'diplomacy') were dropped with the tiers: one symbol and no kind legend, since the
highlights now do what the tiers and kinds were for. The SVG draws the highlights only,
with their tooltip; the text page notes each episode beside the paragraph where its first
citation lands, linked to the map; the provenance page has an entry for every episode.

**Episode locations: the owner's answers (2026-10-16).** Side task D
(`docs/EPISODE_LOCATIONS.md`) examined the 82 episodes not drawn and asked six
questions. The owner answered E1 yes: a stage the text describes but does not name
counts as named for the episode it is the halt of, so the night of fires (IV.11), the
village at dusk (IV.13) and the underground villages (IV.15) are drawn, as are the
Zapatas crossing (III.7, the text names the river for it) and the death of Cheirisophus
at Calpe (VI.14): 106 drawn. With it the owner asked that such a stage carry a heuristic
name, after a commentator where one names the spot, "Snowy plain near <place>" being
fine: the snow plain is now "Snowy plain near Erzurum" (Paradeisopoulos 2013, p. 659,
the plain of Erzurum) and the underground villages "Underground villages near Erzurum"
(his p. 658, the Karasu valley between Erzurum and Askale), each source in the
provenance entry; the ids stay (renamed on 2026-12-31, "Snowy plain in Armenia" above). E2 to E6 as recommended: no point form for now (the
candidate points are in the notes); fractions measured on the drawn line and re-measured
when it changes; an episode of a body that went its own way sits on its branch, the new
form `{"branch": id, "fraction": f}` (I.13, Menon's crossing, at the crest of the Taurus
on his branch, 0.69, still low and not drawn); VI.5 moved to leg 51 at Yasun Burnu,
medium, its citation still 6.2.1 so that its text links to the passage that tells it;
IV.19 medium like the other peoples' episodes. All 44 per-episode approvals were taken,
the 38 declines left as they were; VI.9 was re-measured on leg 55 as Phase 5 redrew it,
Xenophon's own way inland: seventy stades from Calpe is 0.91 along.

**The leg cards: a method summary, then one card per leg (Wave 10, Phase 6).** The
provenance page's line-of-march section was a list of the legs after one sentence of
method; each leg now has a card in the form of the place cards (`#leg-N`, which the
maps, the place cards and the episodes link to), and each branch one after the last leg
it spans (`#branch-<id>`). A card says what the text gives (the stages and regions,
Xenophon's figures and halts with their citations, the clues and the notes), how the
line was drawn (mode, path and chord, walking time, what the roads and the
reconstructions did and which waypoints were considered, the constraints applied or
dropped, snapped ends, each region's extent with its source and marker, the branches),
and the confidence with its sentence, the one the map's sidebar shows. The algorithm
stays out of the page: a summary at the head of the section defines once the terms the
cards use (19 of them, from least-cost path and walking time to branch and divided), and
points to `scripts/infer_route.py` and this file by path and by link to GitHub (the
repository is private, so the links serve the owner until it is opened). The terms are
a fixed vocabulary in `build_provenance.py` (`TERMS`); a card links every term it uses,
and the build fails on one the summary does not define. The page grew from 626 to about
710 KB, under the megabyte the roadmap allows.

**Provisional, all of it (the owner, 2026-10-21).** Answering the three proposal
documents at once, the owner took every recommendation and added that all decisions
are subject to revision once a first version is on the web and external feedback comes
in. The entries in this file record what was decided and why so that a decision can be
reopened without archaeology; none of them is meant as final.

**The mention audit: the owner's answers (2026-10-21).** `docs/MENTION_AUDIT.md` P8 and
P9 were settled by the rule on Gutenberg quirks; the rest as recommended. Where a
proposal offered two ways without choosing, the session chose and the owner approved
the outline that named the choice. P1: `person_origin` means a named *or singled-out*
individual, so the Armenian headman and the Milesian concubine stay as they are (the
definition in `docs/DATA.md` and `places.json` `meta`). P2: Artagerses dropped from the
Persians of Book I, the text never calling him one. P3: Polynicus dropped from the
Lacedaemonians of Book VII, Aristarchus kept with a `ref_note` that his office implies
it. P4: the Aeolis' Book VII mention deleted (the Aeolis keeps Book V). P5: Assyria's
Book III mention deleted (Assyria keeps its Book VII contingent). P6: a `ref_note` on
Phrygia's Book VI mention, that it is Hellespontine Phrygia; no second Phrygia. P7: the
Cilician mention kept as the audit re-pointed it. P10: the four desert stages and
twenty parasangs after the villages of Parysatis are one figure, 4 stages over the
markers 42 to 44, on the leg to the Zapatas; the leg to Caenae, which lay opposite the
first of them, has no count of its own (it had one stage, counted twice in the totals).
P11: the Mossynoeci's eight stages span their marker to the Tibareni's (67 to 68), not
from Cerasus, since the march to their frontier is not counted.

**The places the dataset lacked: the owner's answers (2026-10-21).** All the
recommendations of `docs/MISSING_PLACES.md` were taken: 26 places added, each at its
Pleiades record's own point (pinned in `fetch_pleiades.py`'s `EXTRA_CANDIDATES` with the
reason, so that no homonym wins on a re-run), its mentions cited and re-read against the
text as re-anchored (five citations moved: Abydos to 1.1.9, the Pontic rivers to 5.6.9,
Bisanthe, Ganos and Neontichos to 7.5.8), and its words moved from `OPEN` to forms (41
open questions became 15). Ophrynium (C3) is a stage: Xenophon goes on to it from
Lampsacus and "from that place they marched through the Troad" (7.8.1), so the army is
taken to have been with him, and the leg from Lampsacus to Mount Ida became two; the
stages after it are numbered one higher (98 stages, 74 legs), and the episode of the
holocaust there (VII.23) is drawn at it. The Mariandyni (C23) are a people met on their
own ground, a label with no polygon. Seven rivers came with them: the Thermodon, Iris,
Halys and Parthenius of Hecatonymus' speech and the voyage, the Lycus at Heraclea and
the Carcasus each got a HydroRIVERS stem, the Selinus at Scillus none (too small for the
data); the Iris and the Halys stand 20 and 92 km off their lines, because Pleiades' point
for each is the centre of a box over the whole course, the only coordinate the allowed
methods give (the alternative, the mouth from the river line, would be a new rule; the owner took it on 2026-12-31). The
Selinus is linked in the text nowhere, one sentence naming both rivers. Thurii lies
outside the frame and is named in the SVG's description. Still needing a source: the
Mardians (C11), the Selinus at Ephesus (C16), Locris (C27); declined: the Lyceum (C30).

**The disputed points and the flagged corrections: the owner's answers (Wave 10, Phase 8,
2026-10-21).** All the recommendations of `docs/CORRECTIONS.md` were taken; each moved
point keeps its old position and its sources in its provenance `reasoning`. Part (a),
alternatives beyond Pleiades, through a new `HAND` table in `seed_alternatives.py`:
Theches after Paradeisopoulos (8 km north of Hart, p. 667), Certonus after Ainsworth
(Karene, p. 230), the Armenian Phasis after Rennell (by Koban-kupri, pp. 225, 232); the
Centrites' alternative (a3) became its point under b3; none for the Teleboas or the
Colchian Phasis. Part (b), each a sourced edit, never an inference moving a point: the
Zapatas to the Great Zab's mouth, its stem re-anchored on the Great Zab (b1), which
makes the four desert stages from the villages of Parysatis run at 10.5 km a parasang,
flagged and disagreeing, because the dataset's villages and Caenae stand about 90 km
south of where both commentators put them (b1′, needing a source); the Mossynoeci and
Tibareni labels to Pleiades' points (b2a, b2b), the Chalybes left (b2c, needing a
source); the Centrites crossing to the Botan's mouth after Paradeisopoulos (b3), so the
seven Carduchian days run over 70 km of the drawn line instead of 30 and the Armenian
leg at 3.9 km a parasang; Dakyns' single stage of five parasangs put on the Psarus to
Pyramus stage, where the Greek has it (b4, option A; the Greek's two stages to Issus not
recorded, every figure being Dakyns' words), so the leg to Issus is no longer uncertain;
Antandrus to Pleiades' point on land (b5b); the Carsus to the Gates' own point, the
river flowing between the walls, its leg zero-length (b5c); Phoenicia's label to
Pleiades' point on land (b5d); every region's marker at the midpoint of its run, the
five whole-leg corridors (Cilicia, Syria, Arabia, Media, Bithynian Thrace) and Armenia
included (b6). A finer coast for Perinthus and Selymbria (b5a) needs a source; the Delta
of Thrace (b5e) is left. One run of `infer_route.py` on all of it: 74 legs, 13 attested,
13 inferred, 48 uncertain; 27 of 39 parasang figures flagged; three stages snapped from
the sea (Perinthus, Selymbria, Salmydessus). The episodes measured along the redrawn legs
(37, 39, 40) were re-measured by the rule each note states.

**GeoNames is the third gazetteer** (the owner, 2026-11-04). Wave 9 coordinated the
commentators' identifications from Natural Earth populated places and Pleiades only, so
the villages neither has (Hınıs, Pasinler, Aydıntepe, Tel Kunus and some thirty more)
stayed notes in `data/reconstructions.json`. GeoNames (CC BY 4.0) has them: its country
dumps, cut to the map box and to the feature codes a commentator locates a stage by, are
committed as `data/raw/geonames_box.tsv.gz` so that a lookup needs no network, and a
waypoint coordinated from it says `gazetteer` and the geonameid. The rule against a
wrong match is the one Wave 10 learnt from Pleiades' traps: a name is taken only where
the record's province and its distance from the place the author describes agree with
him, and a name that recurs nearby without a way to choose stays a note. The credit is on
the index page; OpenStreetMap stays out, since its ODbL would bind the file.

**Wave 12: the research folded in, and the owner's answers** (2026-11-05; the reports are
`docs/GREEK_CHECK.md` (E), `docs/SOURCES_FOUND.md` (F), `docs/TRAVELLERS.md` (G) and
`docs/COLLATION.md` (I); the owner took every recommendation, all of it revisable after
the first version's feedback).

- *The text is the 1890 print's.* The Gutenberg file proved a careless copy of Dakyns'
  printed *Works*, vol. I (Macmillan 1890), whose OCR is committed: ten clauses skipped
  between like phrases (the Pyramus clause of 1.4.1 among them), some 200 places where words were dropped,
  misread or added in the body, slips in the notes, and a lost note (after Cleanor,
  2.5.37). All are restored by the parser (`ERRATA`, 243 entries; `LOST_NOTES`), under the
  rule that Gutenberg quirks do not show; the volume's own printed errata, which the
  transcriber applied, stand. Three restorations changed words `seed_legs.py` cites, and
  its find phrases follow the print. The transcription also abridges Dakyns' notes (158
  of about 315 kept, some 4,000 words cut from those); that is listed in the collation
  and left for now.
- *Issus has its figure.* The restored clause makes the two stages and fifteen parasangs
  from the Pyramus to Issi Dakyns' own words, so b4's option B needs no rule for figures
  from the Greek: leg 15 runs at 3.71 km a parasang, flagged, still `inferred`.
- *b1′, Caenae and the villages of Parysatis, are moved.* Caenae to Senn (Pleiades
  894088), where Rennell (pp. 129–131) and Ainsworth (p. 118) put it. The villages to
  Ainsworth's figures, a long march of eighteen to twenty miles below the point opposite
  Senn (pp. 118, 119): the Tigris stem 30.6 km in a straight line below Senn, 34.9674 N,
  43.5364 E. Task F's GeoNames match for Ainsworth's Tel Geloos (Tall ‘Allūs) is not
  taken: Rich's own narrative (1836, vol. II, pp. 136–140, committed) has Tel Geloos by
  Qayyarah, above Assur and the Lesser Zab, so Ainsworth's names contradict his distances.
  Grote's villages on the Lesser Zab (pp. 68–69) were run against them: Grote's leave
  both figures flagged (6.90 and 4.45 km a parasang), Ainsworth's bring both into the band
  (5.84 and 6.46), and Grote's point is an alternative. Both stay `low`.
- *Charmande to Hit* (Pleiades 894008), Ainsworth's (p. 84) and Rennell's (p. 107)
  identification; not a stage, so no line moves.
- *Declined:* the GSHHG coast for the land mask (b5a, F3): it would put Perinthus and
  Selymbria on land, but the mask would then disagree with the drawn Natural Earth coast,
  the Thebe plain would fall in the sea instead, and the derived mask would carry the
  LGPL. Task G's moves of Pylae, the King's Ditch and the battlefield (Grote), the
  Teleboas (Layard) and Gymnias (Grote) are declined as moves and kept as alternatives;
  Thapsacus at Dibsi Faraj needs a source.
- *Recorded, no point moved:* sourced alternatives for Thapsacus (Ainsworth's Sura,
  Rennell's El Dar), Gymnias (Ainsworth, Rennell, Grote, Paradeisopoulos), the villages,
  the Teleboas, Pylae and Cunaxa; Thapsacus' description corrected (the point is not at
  Dibsi Faraj); Pleiades' unlocated records for nine places; Plutarch's 500 stadia for
  Cunaxa and Arrian's Cerasus in their provenance; Pellene and Atarneus noted as Dakyns'
  readings; the Greek's 18,600 stades in the Cotyora tally; Diodorus' different days as
  notes on three legs; the Psarus' three plethra beside Dakyns' two hundred feet. Three
  notes of `data/reconstructions.json` became GeoNames waypoints (Rennell's Comasour,
  Paradeisopoulos' Zivin, Ainsworth's distances for the villages).
- *A marker rule mended.* The line from Opis to the new villages cuts across a bend of
  the Tigris, outside Media's corridor, and comes back, so the middle of its first and
  last points inside fell outside: where that happens, the marker is at the middle of
  the length inside (`infer_route.py`, `place_markers`). No other marker moved.
- *Not decided:* splitting the Chalybes into those of Book IV and the Pontic Chalybes of
  5.5.1 (F2b), which no one put to the owner. H, the georeferenced maps, was not run.

After all of it: 74 legs, 13 attested, 13 inferred, 48 uncertain; 26 of 40 parasang
figures flagged (28 before b1′); 158 waypoints and 102 notes.

**Two points moved in Phrygia, and five alternatives** (2026-12-25, the owner's answers to
T1 and T2 of `docs/TRAVELLERS.md`).

- *The Ceramon Agora to İslamköy* (GeoNames 322051, Banaz, with İslamköy among its names;
  38.7371 N, 29.7519 E), Ramsay's site (1890, pp. 41–42, 138), 22 km west of the old point.
  Hamilton's and Chesney's, by Uşak, is the alternative. *The plain of Caystrus to Çay*
  (GeoNames 319104; 38.5917 N, 31.0286 E), Hamilton's (II 202–203) and Chesney's (II 206), in
  the plain Ramsay names (pp. 140, 435), 37 km east of the old point. Both old points were
  reconstructed from the stage counts. Both stay `low`.
- *What it does.* Kilometres a parasang: Peltae to the Ceramon Agora 4.4 → 4.2, the thirty to
  the plain 1.8 → 4.1, the ten to Thymbrium 8.6 → 4.5. Only the last enters the band: 25 of
  40 figures flagged, 26 before. Hamilton measured Çay from Xenophon's own ten parasangs, so
  that fit is no independent proof. No other leg changes and no confidence does.
- *Alternatives:* the Ceramon Agora by Uşak (Hamilton), Thymbrium at Doğanhisar (Ramsay), the
  Dardas at El Bab and Sittace north-west of Baghdad (Chesney), Cerasus on the Kerasun Dere
  (Hamilton, Ainsworth, Chesney).

## The mountains by the names of 400 BC (2026-12-31)

Theches (4.7.21), Ida (7.8.7) and Pholoe (5.3.10) are Xenophon's own names; Oeta is in Herodotus (7.176) and in
Xenophon's "Oetaean" (4.6.20). *Taurus* was not: it is not used of a mountain in Herodotus, Thucydides or any of
Xenophon's *Anabasis*, *Hellenica* or *Cyropaedia*, and RE (Tauros 5) finds it first in Theophrastus. The label
reads "Mountains of Cilicia", descriptive like the snowy plain in Armenia, after Xenophon's "the mountains"
(1.2.21-25) and Herodotus' mountainous Cilicia (2.34.2); the id stays `taurus`, the modern name is in the
record. Notes in running prose keep the usual Taurus and Amanus.

## The King's Ditch before the battlefield (2026-12-31)

The Ditch stood at 33.0, 44.25, beyond the battlefield, so that the march went down to it and
turned back; the ancient Euphrates, once drawn, also left it on the wrong bank. The text has the
trench first and two more days of advance before the battle (1.7.14-1.8.1).

- **Which point was wrong.** The Ditch. Our battlefield is 72 km from Babylon in a straight line, between
  the 360 stadia of 2.2.6 (about 68 km) and Plutarch's 500 (about 94). The Ditch was 13.5 parasangs
  from Pylae by the text and 100 km on the map, 6.7 km a parasang against 3.0 and 3.1 on the
  two counted legs before it.
- **Where it went.** 33.28, 43.818, on the left bank a few kilometres below Falluja: the river between our
  Pylae and our battlefield divided as the text divides the march, 13.5 parasangs before the trench
  and some nine after it (the rest of that stage, a day without a figure taken as three or four
  parasangs, and the four of 1.10.1). The leg is now 48 km, 3.2 km a parasang, and the battlefield 40 km on.
- **What the researchers say.** All put the trench upstream of the battlefield: Grote about twenty-two
  miles (p. 42), Barnett about twenty-eight (*JHS* 83, 1963, p. 17), Chesney above the Isa canal near Falluja
  (II, p. 216). Barnett finds it in the wall and trench at Umm Raus, opposite Habbaniyah (pp. 7-8), 25 km
  upstream of our point: an alternative, not adopted, because his Pylae are further upstream too.
- **Cunaxa was not moved.** It is 9 km from the ancient river, though the Greek right stood on the bank
  (1.8.4). The customary site is Tell Kuneise, 57 miles north of Babylon; Barnett argues for al-Nasiffiyat, 50 miles
  (p. 16-17). Neither is in GeoNames or Pleiades, so neither has a coordinate here.
- **Not read:** J. Reade, "Xenophon's route through Babylonia and Assyria", *Iraq* 77 (2015), closed;
  O. Lendle, *RhM* 129 (1986), whose server did not answer; both are in
  `docs/SOURCES_WANTED.md`.

## The march ends at Pergamum (2026-12-31)

The dataset had four stages after Pergamum: the Tower of Asidates, Halisarna, Parthenium and Apollonia, joined
by legs 71 to 74. The text has no such march. The army reached Pergamum (7.8.8); Xenophon went out by night with
picked men against the tower and came back; the next day he led out the whole army, took Asidates in the villages under
Parthenium and "returned again to Pergamus", where Thibron took the army over (7.8.20). Procles came from Halisarna to help, and
Apollonia sent troops against them: the army was at neither. So (the owner's decision):

- The march ends at stage 94, Pergamum, after 70 legs. Nothing before it is renumbered, and legs 1 to 70 are unchanged.
- The raid (D29) is a sortie: one thin line from Pergamum by the tower and Parthenium and back, two outings merged into
  one, as its card says. It is the only sortie drawn, because it is the only one with places of its own that
  would otherwise hang in the air after the last stage; the others stay episodes.
- The tower and Parthenium have no number and stand after Pergamum in the lists under the raid's name. Halisarna and
  Apollonia are places he only mentions, with Comania; their mentions are now "home of" and "troops from here".
- The retreat across the Carcasus (VII.27), a placeholder midway along the old leg 71, is on the raid's line at the same spot.

## One licence, by tervio (2026-12-31)

Everything of the project's own is under CC BY-SA 4.0, credited to "tervio", the owner's choice; the code had been
under MIT. No copyright notice is stated beside it: the licence asks for credit, not for a notice, and
allows a pseudonym. Creative Commons advises a software licence for code, chiefly because CC licences say nothing of patents or
source code; for scripts that serve one dataset the owner prefers a single licence. Third parties' parts keep
their own terms (`LICENSE-DATA.md`).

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

**The basemap is modern geography, except at the head of the Gulf and at Miletus and Ephesus.** Natural Earth
draws the shoreline and river courses of today, and in this theatre they have moved
since 401 BC. The gulfs the Maeander and
the Cayster have silted are restored (next); the Cilician deltas and the plains of the Euphrates
and the Tigris are not. It is a background, not a reconstruction. The head of the Persian Gulf is
one (above), at atlas scale: the coast there is one published synthesis among several, its Euphrates is the
weakest line on the map, and none of it should be measured against.

**Lakes: names, and those the map lacked (the owner, 2026-12-31).** Asked for the names of the large
lakes, whether their extent has changed, and whether any are missing, "eg near Thebes":

- *Missing.* Natural Earth's 1:10m lakes leave out every lake drained since, Copais by Thebes first
  of all, and several that exist. Seventeen are added (`scripts/seed_paleo_lakes.py`,
  `data/paleo_lakes.json`), those over about 90 km² and two smaller ones that Herodotus (Gygaea) and
  Thucydides (Bolbe) name, with the outlines of AWMC's `inland_water` (Barrington Atlas, ODbL).
- *Copais* is not drawn from the atlas, whose 342 km² outline climbs the hills round the basin, but
  from the committed elevation data at 95 m: 208 km². The recorded levels run from 92 to 97 m
  (Mamassis et al., after Constantinidis 1984). The Bronze Age drainage had failed long before.
- *The Dead Sea* is drawn whole, in place of today's shrunken lake and the salt works south of it, at
  low confidence: its level in antiquity varied, and the southern basin may have been dry.
- *The lake of Antioch* is not drawn, though the atlas has it and the army passed close by: farms of
  the late third century BC stood on its bed, so it was very small or absent then, and it grew under
  Rome (El Ouahabi et al., *The Holocene*, 2017, after Casana and Wilkinson). A small body of
  water by the fault at its northern end is possible.
- *No other extent is dated to 400 BC.* For Van, Urmia, Tuz, Sevan and the Phrygian lakes the search
  found nothing that shows a clearly different shore then; that is a gap, not a finding that they
  were the same. Urmia is drawn at its high stand of before 1995. Moeris was far larger for
  Herodotus (2.149), but its shore then is unsettled and it is left out, with the lagoons of the
  Nile and the Danube and Loudias (table `NOT_DRAWN`).
- *The names* are in `data/lakes.json`, each with its earliest witness looked up (`first`). By 400 BC
  Copais, Boebeis, Prasias, Gygaea and Anaua (Herodotus), Bolbe (Thucydides), Ascania (Scylax, in
  Strabo 12.4.8) and Dascylitis (Hecataeus, in Strabo 12.3.22) are attested, and the Salt Sea and the Sea
  of Chinnereth are the Hebrew Bible's names; the Armenian and Anatolian names are Strabo's or the atlas's, kept
  because the rule is the ancient name humanities use. Where there is no certain ancient name the
  modern one stands in parentheses, as with the seas (the owner): (Lake Akşehir). Jabbul is drawn
  but not named, being small and off the march (the owner). The *Anabasis* mentions no lake, so they are labels, not places.
- *On the map* a lake's name appears once the lake is about 9 px wide and there is room, after
  every place's label. The mask is cut with the new lakes; no leg's path changed.

**Rivers and coasts that have moved since 400 BC (the owner, 2026-12-31).** Asked whether the map
shows them, we found:

- *Miletus and Ephesus.* Both were harbours and stood 7 and 6 km inland on the map. Their gulfs are
  now drawn from the Ancient World Mapping Center's open water, its base united with its Classical
  layer, in the style of the Gulf head: the ancient shore solid, the modern one dotted. Miletus
  stands 0.4 km from the water and Ephesus 1.2. The rule that AWMC geometry is not copied gives way
  here with the owner's consent to its share-alike licence; the lines live in a file of their own,
  `data/paleo_aegean.json` (ODbL). The atlas's Thermaic Gulf and Achelous mouth are left out: far
  from the march, and not asked for.
- *A river ends at the ancient sea.* The Maeander stops at the head of its gulf; its modern course
  across it is dotted. The same now holds at the head of the Persian Gulf: the modern course of the
  Euphrates and the Tigris is dotted there wherever it runs over 2 km from the reconstructed one.
- *The Tigris between Samarra and Baghdad* ran west of its present bed until the thirteenth century
  AD (Jotheri 2016, Durham thesis, ch. 4.1, Fig. 4.4). Drawn from O. Pedersén's *ANE Waters* (Zenodo
  6384045, CC BY 4.0), a schematic line of seven points, within about 6 km of the thesis's map by
  eye; the thesis allows no reuse without the author's consent and is not traced. Up to 14 km from
  the modern bed, which is dotted. Below Baghdad Pedersén's Tigris has no second witness and the
  modern bed stays.
- *The Euphrates by Babylon.* The main river of the first millennium BC, the Arahtu, left the present
  one above Sippar and ran through Babylon (ibid. ch. 3.1.2, Fig. 3.3); the present main river, the
  Hindiya, is 15 km further west. Drawn from Pedersén to Babylon; below it no course is known, and
  the Hilla branch stands in for it to where it rejoins the river. The lines are spliced into the
  rivers' own (`data/paleo_rivers.json`, layer `courses`), so the inference reads its bank and
  corridor clues against them. No leg's path changed; the marker of Media moved 37 km up the line,
  because its corridor is measured from the Tigris.
- *The Adhaim* still ends at the modern Tigris, some 10 km short of the ancient one: its old lower
  course is not known.
- *Lake Razazah* west of Karbala is a basin filled with the Euphrates' surplus in modern times: gone
  from the map, like the reservoirs. The Hilla branch, on which Babylon stood, is now kept at the
  fine level too.
- *Cilicia is left as it is.* The Pyramus is said to have reached the sea at Mallus, but the one open
  study (Rutishauser et al. 2017, *Geosciences* 7, 109, CC BY 4.0) calls the avulsions of the lower
  Seyhan and Ceyhan unresolved and dates the shift it finds to the Neolithic or Chalcolithic.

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
others a whole region crossed over many days (Lycaonia, the Carduchian mountains). Since
Wave 9 the regions are passed through rather than visited, each with a marker on the
line at the middle of the path's run inside its extent, so the sequence is an ordering of points and
regions, not a measure of distance or time. Xenophon's own stage-and-parasang figures
are carried per leg in `data/legs.json`, each with the span of markers it is measured
between, which would let the slider move in days rather than in names; it does not yet.

**The Pontic labels and the Zab.** The dataset's labels for the Chalybes, the Mossynoeci
and the Tibareni stand beyond the legs that pass them (west of the Harpasus; 23 and
57 km west of Cotyora), and its Zapatas point, with the stem drawn for it in Wave 7,
lies on the Lesser Zab, 80 km south of the Great Zab that Rennell and Ainsworth read
and HydroRIVERS' discharges confirm. The extents follow the text's order, the
reconstructions record the Great Zab's mouth, and nothing is moved: these are the
owner's calls. The owner made them on 2026-10-21 (b1, b2a, b2b of
`docs/CORRECTIONS.md`): the Zapatas now stands at the Great Zab's mouth and the
Mossynoeci and Tibareni labels at Pleiades' points; the Chalybes stay where they are
until a source places them on the route (b2c).

## Divided marches: the cases, for the owner's approval (Wave 10, Phase 4)

Phase 4 of Wave 10 (`docs/ROADMAP.md`) draws every stretch where the army moved as two
or more large units on different routes. These are the cases, read from the whole text;
nothing is built until the owner approves them and answers questions Q1 to Q3 below.
Every case has a number, D1 to D67, to answer by.

**How they were read.** One reader per book listed every separate movement it found,
the borderline ones included (65 cases); one judge per book then read each case's
passages, gave a verdict, corrected the units, places and citations, and looked for
what its reader had missed (2 more). Of the 67: **4 divisions** (D1–D4),
25 borderline (D5–D29), 38 not divisions (D30–D67). A division is large units of the army
on different routes between a parting and a rejoining point, each worth its own line;
borderline is a real separate movement that is small, a sortie back to its base, or
one whose way the text does not give.

### The four divisions

**D1. Menon's division escorts Epyaxa into Cilicia by the quickest road while Cyrus goes by Dana and the Cilician Gates** (Book I; 1.2.6, 1.2.10, 1.2.15, 1.2.21, 1.2.26). Parted at Iconium (the last point stage before the parting; the text puts the parting 'at this point' in Lycaonia (region stage 11) on leg 10, at no named place, possibly at the end of the five Lycaonian stages); rejoined at Tarsus; legs 10, 11, 12 of `data/legs.json`. The main line: Cyrus with the rest of the army, the larger body; Xenophon is not placed in Book 1 before the battle (1.8.10) and nothing puts him with Menon.

| unit | led by | size | mode | the way, as the text gives it |
| --- | --- | --- | --- | --- |
| Menon's division, escorting Epyaxa | Menon the Thessalian | 1,000 hoplites and 500 peltasts, Dolopians, Aenianians and Olynthians, when they joined at Colossae (1.2.6); two companies, 100 hoplites, lost on the way (1.2.21) | march | Sent from Lycaonia, after Iconium, with the queen to her own country by 'the quickest route' (1.2.15). Crossed 'over the mountains into the plain' and was already in Cilicia, on Syennesis's own side of the mountains, while Cyrus waited in the plain below the pass, which made Syennesis abandon it (1.2.21). The road is not named and no stages, parasangs or days are given for it; the one measure of time is that Epyaxa reached Tarsus five days before Cyrus. Two companies, 100 hoplites, were lost in the mountains, cut down by the Cilicians while plundering or left behind and lost; the rest reached Tarsus and sacked the city and the palace (1.2.21). |
| Cyrus with the rest of the army | Cyrus | not given for the rest; the Celaenae review counted 11,000 hoplites and about 2,000 peltasts of Hellenes with Menon's included (1.2.6), and the Asiatic army besides | march | From Iconium through Lycaonia five stages, thirty parasangs, plundering (1.2.15); 'with the rest of the troops' through Cappadocia four stages, twenty-five parasangs, to Dana, a three days' halt (1.2.15); from Dana to the exceedingly steep cart-road into Cilicia, a day's halt in the plain below it, then up into the hills unopposed, in sight of the Cilician guards' tents, and down into the plain walled by mountains from sea to sea, four stages, twenty-five parasangs, to Tarsus (1.2.21), where he entered the city (1.2.26). |

Two large bodies on different roads between a parting and a rejoining on the line: in Lycaonia Cyrus sent Menon and his men (1,000 hoplites and 500 peltasts when they joined, 1.2.6) to take the Cilician queen home by the quickest road, while he went four stages through Cappadocia to Dana and over the Gates (1.2.15, 1.2.21). Menon was in Cilicia on Syennesis's side of the mountains before Cyrus crossed, lost two companies in the mountains and came to Tarsus ahead of him, where Cyrus joined him (1.2.21, 1.2.26). It is the roadmap's branch from Iconium to Tarsus.

**D2. Trapezus to Cerasus: the sick, the men over forty, the boys and women and the baggage by ship, the rest by the new road** (Book V; 5.1.10, 5.1.16, 5.3.1, 5.3.3, 5.4.1, 5.7.11). Parted at Trapezus; rejoined at Cerasus; leg 49 of `data/legs.json`. The main line: the marching body (the larger body; Xenophon with it by inference from 3.2.37).

| unit | led by | size | mode | the way, as the text gives it |
| --- | --- | --- | --- | --- |
| The marching body: the rest of the army under arms | the generals other than Philesius and Sophaenetus; Cheirisophus away, Neon of Asine acting for him (5.3.3). Xenophon is not named for this leg, but he was one of the two youngest generals (3.2.37), so he was not of the party of the eldest and the over-forties | not given (the 8,600 under arms reviewed at Cerasus, 5.3.3, are the army reunited and size neither body) | march | From Trapezus by the road that Xenophon had proposed the seaboard cities make passable, and which he persuaded them to build so that the army would be gone the sooner (5.1.10). It was finished by the time of departure (5.3.1). The march took that day and the next and reached Cerasus on the third (5.3.1), a Greek city on the sea and Sinope's colony in Colchian country. No place between is named and no distance is given. The Drilae raid (seq 65) went out from Trapezus earlier and is not on this way. |
| The sea party: the sick, the men over forty, the boys and women, the spare baggage | Philesius and Sophaenetus, the two eldest generals (5.3.1) | not given | sail | Embarked at Trapezus on the vessels gathered there, which were too few for the whole army (5.3.1). These were warships borrowed from Trapezus and ships stopped as they sailed past, their crews kept from a common fund (5.1.10), and the vessels Polycrates' thirty-oared galley brought into the camp's harbour, which were then used to carry people along the coast (5.1.16). No days, landfalls or distance are given. The party was at Cerasus when the march went on (5.4.1), and part of it was still there on the day the marchers left (5.7.11). |

Two large bodies went different ways between two point stages. The sick, the men over forty, the boys and women and the spare baggage embarked under the two eldest generals, Philesius and Sophaenetus, and the rest marched three days by the road the seaboard cities had built (5.3.1). The landing is not narrated, but the sea party is at Cerasus when the march goes on (5.4.1, 5.7.11), so the two bodies rejoined there for the ten days' halt and the review.

**D3. Cerasus to Cotyora: the same party by ship, the rest on foot through the Mossynoeci, the Pontic Chalybes and the Tibareni** (Book V; 5.4.1, 5.4.10, 5.4.16, 5.4.23, 5.4.30, 5.5.1, 5.5.2, 5.5.10, 5.5.18, 5.7.11, 5.7.17). Parted at Cerasus; rejoined at Cotyora; leg 50 of `data/legs.json`. The main line: the marching body, Xenophon with it.

| unit | led by | size | mode | the way, as the text gives it |
| --- | --- | --- | --- | --- |
| The marching body, Xenophon with it | the generals, Xenophon among them ('the day on which we started to come hither on foot', 5.7.11); Cheirisophus still away, Neon acting for him (5.6.30); Timesitheus of Trapezus, proxenos of the Mossynoeci, as go-between, and Trapezuntines as guides (5.4.1, 5.5.10) | not given | march | From Cerasus by land to the frontier of the Mossynoeci; the days are not given (5.4.1). Halt there of two or three days: Timesitheus negotiated, the allied Mossynoeci of the far side came in 300 dugouts, and their attack on the fort before the mother city failed (5.4.1-5.4.16). Then, with the allies on the left, the army marched to the place of that rout and took the mother city and burnt it (5.4.16-5.4.23). It went on past strongholds that were deserted or surrendered, the towns about ten miles apart in high country cut by deep clefts (5.4.23-5.4.30). Eight stages in all through the Mossynoeci, friendly and hostile, brought it to the Pontic Chalybes, few, subject to the Mossynoeci, living by ironwork (5.5.1). Thence to the Tibareni, far more level country, their forts on the shore (5.5.1). After the omens forbade an attack, two days through friendly country brought it to Cotyora, Sinope's colony in Tibarenian land (5.5.2). Ids on the way: mossynoeci (67), tibareni (68), cotyora (69). The Pontic Chalybes have no id of their own: the dataset's chalybes (seq 57) is the Armenian people, though it carries the 5.5.1 mention. |
| The sea party: the same part of the army as before | not named; 'the same portion ... as before' (5.4.1), so by implication under Philesius and Sophaenetus (5.3.1) | not given | sail | By ship from Cerasus (5.4.1). Some of the party had not yet put out on the day the land body left (5.7.11), and Hellenes were still at Cerasus when the hill village's three elders came and were stoned (5.7.17). At Cotyora the townsmen would not take the sick inside their walls, and the army quartered them in houses with a guard at the gate (5.5.2, 5.5.18). No days, landfalls or distance are given, and when the ships reached Cotyora is not said. |

The text says outright that two large bodies went different ways (5.4.1), and Xenophon says he came on foot (5.7.11), so the land body is the main line. The sea party left Cerasus after the marchers. It was at Cotyora, with its sick quartered inside the walls, when the Sinopean envoys came (5.5.2, 5.5.18), and the army was one body there for the forty-five days' halt.

**D4. The three-way division from Heraclea to Calpe Haven** (Book VI; 6.2.4, 6.2.10, 6.2.16, 6.3.1, 6.3.5, 6.3.10, 6.3.17, 6.3.23, 6.4.1, 6.4.9). Parted at Acherusian Chersonese; rejoined at Calpe Harbour; leg 55 of `data/legs.json`. The main line: Xenophon's division: by ship to the confines of Thrace and the Heracleotid, then overland through the middle of the country past the Arcadians' knoll and by the road to Calpe (Xenophon's own unit, though the Arcadians were the larger body).

| unit | led by | size | mode | the way, as the text gives it |
| --- | --- | --- | --- | --- |
| The Arcadians and Achaeans | ten generals of their own choosing (6.2.10); Callimachus the Parrhasian and Lycon the Achaean led the secession (6.2.4); Smicres (6.3.1) and Hegesander (6.3.5) are named among the ten | over four thousand five hundred men, all heavy infantry (6.2.10-6.2.16); not a bowman, javelin-man or horseman among them (6.3.5) | sail | Bargained with the Heracleots for vessels and were the first to sail, straight from Heraclea to Calpe Haven, 'pretty nearly at the middle point in Thrace', meaning to fall suddenly on the Bithynians (6.2.16); landed there by night (6.3.1). The voyage's length is not given; the text puts Calpe at the midpoint of a long day's trireme voyage from Byzantium to Heraclea (6.4.1). Ashore, their raid on the villages about thirty stades inland, the siege on the knoll and the return by the road to Calpe (6.3.1-6.3.23) are judged below as a separate borderline sortie out of Calpe and back; the sail branch ends at the landing. |
| Cheirisophus' division (his hoplites and Clearchus' Thracian peltasts) | Cheirisophus, who left it to his subordinate Neon the Asinaean to do as he liked (6.2.10) | one thousand four hundred heavy infantry and the seven hundred peltasts, Clearchus' Thracians (6.2.16) | march | Set off straight from Heraclea on a land march through the country; once he had entered Thrace he kept to the seaboard, his health failing (6.2.16); marched along the seaboard and reached Calpe Haven without check (6.3.10), evidently first of the three, since Xenophon supposes him already there (6.3.10). No days, distances or places on the way; the text does not say whether his first stretch through the Heracleotid kept to the coast. |
| Xenophon's division, first segment: by ship to the border | Xenophon | one thousand seven hundred heavy infantry and three hundred peltasts, with the army's only cavalry, about forty troopers (6.2.16) | sail | Took vessels at Heraclea and landed on the confines of Thrace and the Heracleotid (6.2.16). The landing place, the ships and the time are not given. Commentators' identifications, for notes only, never clues: Ainsworth 1844 p. 217, the river of Alabli (Elaeus); Rennell 1816 p. 264, the mouth of the Sakarya (both already notes in data/reconstructions.json). |
| Xenophon's division, second segment: overland through the interior | Xenophon; Timasion leading the cavalry in front (6.3.10) | one thousand seven hundred heavy infantry and three hundred peltasts, with the army's only cavalry, about forty troopers (6.2.16) | march | From the landing pushed through the middle of the country (6.2.16, 6.3.10). His cavalry met old men on the road who told him the Arcadians were besieged on a knoll; he kept them as guides (6.3.10). Reckoning Heraclea a long way back, Chrysopolis a long leap across and Calpe the shortest road (6.3.10), he marched on till supper-time, cavalry ahead, light troops on the flanks and the high tops burning everything, and camped on a knoll with the enemy's watch-fires about forty stades off (6.3.17). At daybreak he marched in order of battle; the cavalry with the guides reached the Arcadians' knoll and found it empty (6.3.17). After breakfast the division marched for Calpe, came on the Arcadians' track along the road to Calpe and reached the same place, bivouacking on the beach by the harbour that day (6.3.23, 6.4.1). Days from the landing to the meeting with the old men are not given; from there it is the rest of that day and the next. The Arcadians' knoll lies by the villages about thirty stades from the sea at Calpe (6.3.1), within a day's round trip of Calpe (6.4.9), so the line comes in to Calpe from inland. |

Three large bodies (over 4,500; 2,100; about 2,040) left Heraclea by different ways and met again at Calpe Haven: the Arcadians and Achaeans by ship straight to Calpe, Cheirisophus by land and then along the seaboard of Thrace, Xenophon by ship to the border of the Heracleotid and then inland through the middle of the country. Each way is told well enough to draw (Calpe and the villages thirty stades inland; the seaboard; the inland road past the Arcadians' knoll onto the road to Calpe), and the parting and the rejoining are point stages, the anchorage off Heraclea and Calpe. It is the only division in Book 6; inside Xenophon's division the cavalry ahead and the light troops on the heights were tactical screens on one march and are not units.

### How each would be drawn (the model of Phase 5)

A `branches[]` list in `data/legs.json`, seeded from a `BRANCHES` table in
`scripts/seed_legs.py`, one branch per unit that leaves the main line, cited like a
leg and inferred like one; `also_by_sea` is retired. Per case:

- **D1, Menon into Cilicia.** One march branch from Iconium to Tarsus, over legs 10 to 12.
  The text gives no road, stage or distance: only that Menon crossed the mountains into
  the plain and was on Syennesis' side before Cyrus reached the pass, and that Epyaxa
  came to Tarsus five days ahead of Cyrus. A least-cost path from Iconium to Tarsus
  would itself use the Cilician Gates, which the text rules out for Menon, so the
  branch needs an argued constraint. Rennell 1816 (pp. 44-46, a note in
  `data/reconstructions.json`) gives the Gülek pass to Menon and puts Cyrus's pass
  near Tyana, against the dataset's Cilician Gates at Gülek.
- **D2 and D3, Trapezus to Cerasus, Cerasus to Cotyora.** One sail branch each for the sea party
  (the sick, the men over forty, the boys and women and the baggage, under Philesius
  and Sophaenetus), along the coast by the sea graph, cited at 5.3.1 and 5.4.1. The
  main line stays the marching body's. These replace legs 49's and 50's `also_by_sea`.
- **D4, Heraclea to Calpe.** Three ways from the anchorage off the Acherusian Chersonese
  (stage 73) to Calpe Haven (75): the Arcadians and Achaeans by sea straight to Calpe;
  Cheirisophus by land, along the seaboard once in Thrace; Xenophon by sea to the
  border of the Heracleotid and Thrace, then inland past the Arcadians' knoll to
  Calpe. The rule of Wave 9 makes Xenophon's way the main line, which today is drawn
  as a march by land (leg 55, with the Arcadians' voyage as `also_by_sea`). His landing
  place is unnamed: Ainsworth 1844 (p. 217) reads the river of Alabli (the Elaeus),
  Rennell 1816 (p. 264) the mouth of the Sakarya; both are notes in
  `data/reconstructions.json`.

**Questions for the owner.**

- **Q1.** Are these four (D1–D4) the divided stretches to draw, and none of the
  borderline cases below (D5–D29)? The strongest borderline candidates are the
  Carduchian pass turned by the 2,000 volunteers (D15; 4.1-4.2) and the fleet beside
  the march from Issus to Myriandus (D5; 1.4), whose voyage is likely but not narrated.
- **Q2.** Menon's branch (D1): draw it with the constraint that it does not use the
  Cilician Gates (inferred from the text), and with Rennell's Gülek attribution as a
  note; or draw it only as far as the text allows, from Iconium into Cilicia without a
  pass, marked as a schematic line.
- **Q3.** Heraclea to Calpe (D4): make Xenophon's way the main line (a voyage to a
  landing, then a march), which needs an argued landing point (the Sakarya mouth or the
  Alabli river), or keep the land line as the main line and draw Xenophon's as a branch.

**The owner's answers (2026-10-16), and what Phase 5 built.**

- **Q1.** The four divisions are approved and none of the borderline cases is a branch.
  The owner's rule: a branch is a large body on its own way, not a small group straying
  from the line for a while, even with Xenophon in it (as in D13); some of those may be
  episodes where they can be located (D15, the Carduchian pass, is episode IV.3; D13 is
  III.16; the Drilae raid, D19, is V.6; the Arcadians' siege, D21, is VI.8). And the
  body Xenophon was with is the main line in the way it is drawn.
- **Q2**, Menon's branch, was not answered separately; "proposals ok" was read as the
  first option. The branch keeps 15 km from the dataset's Cilician Gates, the pass Cyrus
  waited below, since Menon was in Cilicia before Cyrus crossed (1.2.21). Rennell's
  reading, the Gülek pass for Menon and a pass near Tyana for Cyrus, is in its note.
  It is uncertain, because the text names no road at all.
- **Q3.** Xenophon's way is the main line of leg 55. The landing needed an argued
  point, and Ainsworth's reading is drawn: "very probably" the river of Alabli, the
  ancient Elaeus (1844, p. 217; Pleiades 844914, Elaios, the river). Rennell's Sangarius
  mouth (1816, pp. 260–265) is the alternative, in the leg's note. Three things favour
  Ainsworth: Xenophon puts the start of Asiatic Thrace close to Heraclea (6.4.1);
  Ainsworth knew the ground and gives a road through the interior; and a long inland
  march fits Xenophon reaching Calpe after Cheirisophus. Pleiades puts the river at
  Alaplı itself as the Kales (844962), 12 km east of its Elaios; that disagreement is in
  the note. "Through the heart of the country" (6.2.17, 6.3.10) is the constraint
  `inland`: at least 15 km from the sea, except within 15 km of the landing and of
  Calpe. Ainsworth's plain of Prusa ad Hypium, now Düzce (Pleiades 845049), was a note
  while his division was a detachment; it is now a waypoint of the leg. The leg is
  uncertain because the text does not name the landing. The two coast corridors that
  leg 55 carried were Cheirisophus' and moved to his branch.

| case | branch | body | mode | path (chord) | confidence |
| --- | --- | --- | --- | --- | --- |
| D1 | `menon-into-cilicia`, Iconium to Tarsus over legs 10–12, through Lycaonia | Menon's division with the Cilician queen | march, 15 km clear of the Gates | 255 km (237) | uncertain: no road given |
| D2 | `sea-party-to-cerasus`, leg 49 | the sick, the men over forty, the boys and women, the baggage, under Philesius and Sophaenetus | sail, near the coast | 124 km (112) | inferred |
| D3 | `sea-party-to-cotyora`, leg 50 | the same party | sail, near the coast | 47 km (44) | inferred |
| D4 | `arcadians-to-calpe`, leg 55 | the Arcadians and Achaeans | sail | 110 km (101) | inferred |
| D4 | `cheirisophus-to-calpe`, leg 55, through Bithynian Thrace | Cheirisophus' division | march, within 25 km of the coast | 116 km (101) | attested: along the seaboard (6.3.10) |

Leg 55 itself is now 22 km by ship to the landing and 120 km on foot, 142 km in all,
against the 116 km of the coastal line it replaces. The roads moved Menon's branch by up
to 34 km. The reconstructions moved the inland march by up to 3 km. Every other leg
of the line is unchanged; the only differences are the `divided` mark and the sentence
on legs 10–12, 49 and 50. Legs by confidence go from 14, 11 and 48 to 13, 11 and 49,
leg 55 having been attested by Cheirisophus' clue. Both maps draw the branches thin under
the line, dotted by sea; the stage slider shows of each branch the share of the main
line between its ends that it shows of the line; the provenance page lists each branch
under the last leg it spans.

### Borderline, not proposed as branches

- **D5. The fleet beside the march from Issus past the Gates of Cilicia and Syria to Myriandus** (Book I). A sea movement beside two coastal stages is likely but not narrated: Cyrus had sent for the fleet to land hoplites inside and outside the Gates of Cilicia and Syria (1.4.3), a landing never needed because Abrocomas had gone, and at Myriandus he says he has men-of-war to catch Xenias's and Pasion's ship (1.4.8). The text never says the ships sailed from Issus to Myriandus, where they lay, or whether Cheirisophus's 700 stayed aboard, so a sail branch would rest on inference rather than a citation, and its line would run within a few kilometres of the coastal march over ten parasangs.
- **D6. The provisioning crossing to Charmande** (Book I). Soldiers rafted across the Euphrates on stuffed tent-skins to Charmande on the far bank, bought date wine and millet and came back to the same camp (1.5.8): a real movement off the line, but a market trip at one halt by an unnumbered party, a sortie returning to its base. Nothing to draw as a branch; Clearchus's ride to the crossing and the clash with Menon's men (1.5.8, 1.5.12) are a camp affair.
- **D7. Cunaxa: the Hellenes' pursuit, the guard at the camp, and Ariaeus's flight to the previous halting-place** (Book I). At the battle the army split into two large bodies for about a day and a half: the Hellenes pursued, routed the king a second time and returned to their plundered camp at supper time (1.10.3, 1.10.8), while Ariaeus and the barbarians fled four parasangs back to the previous night's halting-place (1.9.28, 1.10.1), where the Hellenes came up with them at midnight of the next day (2.2.3). The separation is real but neither body took a route of its own: the pursuit is a battlefield sortie returning to its base, and Ariaeus's flight runs back down the road the main line already draws at the start of leg 29.
- **D8. The guard sent to hold the Tigris bridge by Sittace overnight (2.4)** (Book II). A real detachment sent ahead of the army, but small and for one night, over the short way between the camp by Sittace and the bridge, the army's own road; it was absorbed when the army crossed in the morning. Nothing to draw beyond the main line.
- **D9. Cheirisophus away in a village gathering provisions (2.5)** (Book II). A foraging sortie from the halt at the Zapatas that came back to its base the same day; the village, the distance and the party's size are not given. Borderline by kind, with nothing to draw.
- **D10. Xenophon's rearguard charge against Mithridates beyond the Zapatas** (Book III). A real separate movement but a sortie returning to its base: Xenophon with some of the rearguard's heavy and light infantry charged the skirmishers, caught no one, and fought his way back over the same ground to the rear of the column. Same day, same road, no distance given, inside leg 37; its consequence is the enrolment of slingers and horse (3.3.18), not a route.
- **D11. The ordered pursuit back to the ravine, the day the army reached the Tigris at Larisa** (Book III). A planned sortie returning to its base: named infantry and the new cavalry turned on Mithridates, drove him back to the ravine about a mile behind the column and took eighteen horsemen, and the march went on the same day. The detachment covered the army's own road out and back, inside leg 37; there is no second route.
- **D12. Two divisions over the hillocks: the road and the mountain range above it** (Book III). The text itself says the army moved the rest of the day in two divisions, one on the road by the hillocks and one along the mountains above, parting at the third hillock and meeting at the villages, so it is a real separate movement. But the upper body is a flanking squadron of light infantry, the whole lies in one afternoon inside leg 39 with no stage, place, or distance, and at the map's scale its line would lie on top of the main line.
- **D13. Xenophon's detachment races the enemy to the summit above the descent** (Book III). A real separate movement with Xenophon in it, parting in the low ground below the occupied spur and rejoining at a village in the plain the same afternoon. But it is a detachment sent to take a height beside the road (the front light infantry and three hundred picked men), not a large unit on a route of its own; it lies inside leg 39 with no stage, place or distance, and the climb and descent are not a line between places that could be drawn apart from the main one.
- **D14. Foraging parties and Cheirisophus' relief sally from the village camp in the Tigris plain** (Book III). Cheirisophus' sally is a sortie returning to its base: out from the village camp to the help of the scattered foragers and back the same afternoon. The foraging parties are not a unit with a way at all, and the next day's turn back toward Babylon was the whole army as one body.
- **D15. The Carduchian pass turned by the 2,000 volunteers; the army over the ridge by the visible road and by the guide's path** (Book IV). Large and real: 2,000 volunteers went round by the captured guide's road and spent the night apart above the pass, and next morning the army crossed by two ways, Cheirisophus up the visible road (the other divisions scrambling up pathless slopes beside it) and Xenophon's rearguard with the baggage by the guide's path. But the parting (the halting-place below the pass) and the rejoining (the level and the villages beyond it) are the two sides of one unidentified pass inside leg 39, a night and a morning apart, and the text gives no distance or place for either way; a separate line would be invented, and a Phase 4 branch runs between point stages, which this does not.
- **D16. Sortie over the hills to Tiribazus' camp, Sophaenetus holding the base; Democrates' night reconnaissance** (Book IV). A real separate movement of a large part of the army: on the prisoner's report the generals led the troops over the hills, light infantry ahead, routed Tiribazus' camp and came back to their own the same day, while Sophaenetus held the camp with those left behind. But it is a sortie returning to its base inside leg 41, its target placed only 'over the hills' towards the pass, and the line of march is untouched; Democrates' night patrol before it is smaller still.
- **D17. The pass beyond the Armenian Phasis turned by the volunteers over the heights** (Book IV). A real separate way: a volunteer body of hoplites and light troops went up onto the mountain by night and at dawn advanced along the heights abreast of the main body on the road, the two meeting at the summit of the pass. But the text gives no size (Xenophon offered to take the rear division; Cheirisophus sent volunteers instead), and the parting is a camp a few miles short of an unidentified pass and the rejoining its summit, inside leg 45 and within one night and morning, so there is no separate line to draw between stages.
- **D18. Cheirisophus sails to Anaxibius for ships, away from Trapezus to Harmene (Book 5's part)** (Book V). This is judged for Book 5's part only, from the vote at Trapezus to his continued absence at Cotyora; he rejoins at Harmene in Book 6 (6.1.11). It is a real separate journey, but one general made it with no unit under him, and Book 5 says nothing of his way: not where Anaxibius was, nor the ship, nor any landfall.
- **D19. The Drilae raid: half the army under Xenophon into the mountains and back to Trapezus** (Book V). A real separate movement of a large unit with a named people as its goal: half the army under Xenophon. But it was a sortie of about two days that went out from Trapezus and came back to it while the other half held the camp.
- **D20. Cheirisophus' separate voyage for ships, rejoining at Harmene (Book 6's part only)** (Book VI). A real separate movement, but of one general who came back with a single warship: Cheirisophus went from Trapezus to Anaxibius the admiral for ships and met the army again in the harbour of Harmene. The text gives neither his route nor his days, and Book 6 holds only his return (6.1.11); judged here for this book's part only, the parting being 5.1.4.
- **D21. The Arcadians' village raids and the siege on the knoll, from Calpe and back** (Book VI). A large body (over 4,500 hoplites) on its own way, but out of Calpe and back: from the landing to villages about thirty stades inland, a knoll, and back by the road to Calpe, while the other two divisions were still on the march. It is the Arcadians' doing after their sail branch ends at Calpe, too short and unlocated for a line of its own; the Arcadian branch should end at the landing (6.3.1), which is the same point as the rejoining.
- **D22. Neon's foraging party and Xenophon's rescue** (Book VI). A real separate movement of a large party, Neon's two thousand foragers, and then of Xenophon's rescue column of all the men under thirty, but both out of the camp at Calpe and back the same day, to villages close by that the text does not name. A sortie returning to its base, with no line of its own.
- **D23. The expedition against Spithridates and Rhathines, with a guard left in camp** (Book VI). The army under arms marched out of its fortified camp at Calpe, buried Neon's dead along the road, foraged at the villages, crossed a wooded gully and beat the force of Pharnabazus' commanders and the Bithynians, and came back to the sea at sunset, about seven miles from camp, while the men over forty-five guarded the camp. A sortie out and back in one day with a static guard: one body on one way, with nothing to fix its far end.
- **D24. Xenophon's absence by sea: from Byzantium to Parium and back to the army before Perinthus** (Book VII). A real separate movement, but one man's: Xenophon left the army at Byzantium to sail home, went with Anaxibius' coasting voyage as far as Parium, and came back across the Propontis in a thirty-oared galley to rejoin it, with nothing but a boy and his travel money (7.3.16). The army meanwhile marched out to the Thracian villages facing Byzantium, losing men as it went.
- **D25. Neon's eight hundred encamp apart at Perinthus and stay behind** (Book VII). A large unit, about eight hundred men under Neon (7.2.10), left the army at Perinthus and stayed behind when the rest marched off to Seuthes (7.3.1, 7.3.3). But the text never says where it went or that it rejoined, and Neon is not named again in the book.
- **D26. The night deputation from Perinthus to Seuthes' tower and back** (Book VII). A real separate movement, but a handful of men out and back to camp in one night. Xenophon took Phryniscus, Polycrates, a trusted man from each of the other generals except Neon, and the interpreter sixty furlongs to Seuthes' tower, and they were back before day (7.2.15, 7.3.1).
- **D27. The night raid on the villages at the foot of the hills with the youngest hoplites, the rest following** (Book VII). A real separate movement, but short and inside one region. Seuthes took Xenophon and the youngest hoplites by night from the camp in the Thynian lowland to the villages at the foot of the hills, reached by daybreak (7.4.5).
- **D28. Xenophon's errands from Medosades' villages: to the Lacedaemonians and Medosades, then to Seuthes' camp** (Book VII). A small party out and back. From the army's quarters in Medosades' villages, Xenophon went with picked men to the Lacedaemonians and with them to Medosades.
- **D29. The raid on Asidates' tower from Pergamum and back** (Book VII). A sortie that returned to its base; drawn since 2026-12-31 ("The march ends at Pergamum"). Xenophon and the officers who had been his staunchest friends went by night from Pergamum to Asidates' tower, failed to take it, and fought their way back across the Carcasus to Pergamum with about two hundred captives (7.8.8-7.8.14), while the army stayed at Pergamum.

### Not divisions of the march

- **D30.** The contingents' separate approaches to the muster (Sardis, Colossae, Celaenae, Issus) (Book I). No body parted from the army: each contingent came in from its own base to join a column it had never belonged to, and the text gives none of their roads or days (1.2.1, 1.2.6); only Cheirisophus's 700 have a stated mode, by sea with the fleet (1.4.1).
- **D31.** The pillage of Lycaonia (Book I). Xenophon says only that Cyrus gave hostile Lycaonia over to the Hellenes to plunder during the five stages from Iconium (1.2.15); no party, leader, road or return is named.
- **D32.** The fleet's voyage round from Ionia to Issus (Book I). The fleet was never with the army before Issus: the Peloponnesian ships were piloted from Ephesus and joined Cyrus there (1.4.1), so there is no parting on the line, only an approach like the contingents'.
- **D33.** Proposals at Tarsus to send a detachment to seize the pass, or to go home by ship (never carried out) (Book I). Nothing moved: a speaker at Clearchus's assembly proposed asking Cyrus for ships to sail home, or for a guide, or else sending a detachment ahead to seize the pass (1.3.11); a second speaker mocked all three, fearing Cyrus's men-of-war (1.3.15); a deputation went to Cyrus and the army followed him on (1.3.15, 1.3.20).
- **D34.** Xenias and Pasion sail home from Myriandus (Book I). Two generals, whose men had gone over to Clearchus at Tarsus (1.3.5), boarded a merchant ship at Myriandus with their valuables and sailed for home, and Cyrus let them go (1.4.3, 1.4.8).
- **D35.** Menon's division fords the Euphrates ahead of the rest at Thapsacus (Book I). One river, one direction: Menon's men crossed the Euphrates at Thapsacus before the rest had answered Cyrus, and Cyrus and the rest of the armament crossed after them (1.4.11, 1.4.16).
- **D36.** Orontas's proposed cavalry detachment against the enemy horse (never set out) (Book I). Cyrus authorised Orontas to take a detachment from each of the generals against the enemy horse burning the country ahead, but Orontas's letter to the king was handed to Cyrus and he was arrested and condemned before the detachment moved (1.6.1).
- **D37.** The Greeks and Ariaeus's Asiatics apart after the battle, rejoined by the night march (1.10, 2.1-2.2) (Book II). The two parts of Cyrus's army were apart for about a day and a half after the battle, but on one road: Ariaeus's Asiatics fled four parasangs back to the previous night's halt (Book 1) and stood there, and the Greeks came to them by night along the same road.
- **D38.** The Greeks and the Persian column with Ariaeus's Asiatics marching apart on one road, from the villages of the truce to the Zapatas (2.4-2.5) (Book II). Two forces on one road, not the army on two routes: the Persian column led and supplied the market, the Greeks followed with its guides over the same bridges and halts, camping a parasang or less apart.
- **D39.** Cheirisophus and Menon sent to Ariaeus; Menon stays with him (2.1-2.2) (Book II). Two generals on an errand with Ariaeus's messengers, no troops with them, over the four parasangs the whole army marched that night.
- **D40.** Miltocythes deserts to the king with his Thracians (2.2) (Book II). A defection: the unit left the army for good as the night march began and the text gives no way.
- **D41.** Vanguard and rear on the march to the villages in Babylonia (2.2) (Book II). One column on one road: the vanguard took quarters in the nearest villages at sunset and the rear came in after dark, bivouacking detachment by detachment.
- **D42.** Clearchus's visit to Tissaphernes with an overnight stay (2.5) (Book II). One man's visit to the neighbouring camp during the three days' halt at the Zapatas; no movement of the army.
- **D43.** The five generals, twenty captains and about two hundred soldiers to Tissaphernes's quarters (2.5) (Book II). A party going from the camp to the Persian quarters near it during the halt and destroyed there.
- **D44.** Xenophon's own voyage to join Cyrus at Sardis (told in retrospect) (Book III). One man's journey to the starting point, told in retrospect, before the expedition left Sardis; Xenophon was not yet part of the army and nothing of the army moved.
- **D45.** Nicarchus deserts by night from the camp at the Zapatas (Book III). A desertion of about twenty men from the standing camp on the Zapatas, mentioned in passing as proof of the enemy's tampering; where they went is not said (the context implies to the enemy) and they never rejoin.
- **D46.** The Centrites crossed in two halves at one ford (Book IV). The army crossed at one ford about four furlongs from its camp, in two halves on one day: Cheirisophus' half first to clear the far bank, the baggage and camp followers between, Xenophon's half holding the Carduchians off the near bank and crossing last.
- **D47.** Quartered by regiments in the villages round the palace beyond the Teleboas (Book IV). A halt, not a march: snowed in at the palace villages, the army was billeted by regiments through the surrounding villages, drawn back into one camp on the stragglers' report of watch-fires, and billeted again after the second snowfall.
- **D48.** The snow march strung out: Cheirisophus in the village, the rest out in the snow (Book IV). One column on one road, divided only by pace: Cheirisophus and those able to keep up reached the stockaded village at dusk, the rest of the army lay out in the snow short of it with Xenophon's rearguard last, and all came in next morning within twenty furlongs.
- **D49.** A week billeted through the Armenian underground villages (Book IV). A halt in quarters, not a march: after the snow march the regiments drew lots for the villages in sight and spent seven days in them, Cheirisophus in his and Xenophon in the headman's, Xenophon making one round of the villages to Cheirisophus and back.
- **D50.** Ravaging Colchis from the base at Trapezus (Book 4's part only) (Book IV). One summary sentence: during the thirty days at Trapezus the army, quartered in the Colchian villages, used them as a base to plunder the Colchian country.
- **D51.** Tactical separations on the one road, weighed and excluded (Book IV). Each is a separation within one column or at a halt: the turn-about detours of van and rear through Carduchia, the seventy at the Taochian fort with the whole army looking on, Xenophon's gallop from the rear to the front at Theches, and the battle in company columns on the Colchian mountain.
- **D52.** Dexippus deserts with the Trapezuntine fifty-oared galley (Book 5's part) (Book V). This is a desertion.
- **D53.** Polycrates' thirty-oared galley brings passing vessels into Trapezus (Book V). A ship's errand off the camp, not a movement of the army: Polycrates brought passing vessels into the harbour at Trapezus (5.1.16), and the text names no place or direction.
- **D54.** Forays from the camp at Trapezus; Cleanetus killed (Book 5's part) (Book V). These are day forays from the fixed camp at Trapezus, the same activity Book 4 ends with (judged there as not a division).
- **D55.** Greek plunderers follow the allied Mossynoeci's attack without orders (Book V). Some Greeks rushed out without orders behind the allied attack, from the halted camp to the fort before the mother city, and were routed back (5.4.10-5.4.16).
- **D56.** Clearetus' night raid from Cerasus, meant to end in desertion by sea (Book V). A captain and the men he could persuade made a private raid on an unnamed hill village friendly to Cerasus, the night the land body left.
- **D57.** The embassy of three sent from Cotyora to arrange ships (Book V). Three envoys were sent at the Sinopeans' bidding to secure ships for the whole army (5.6.9).
- **D58.** Deserters by ship: Dexippus from Trapezus, Silanus from Heraclea (Book 6's part only) (Book VI). Two men leaving the army for good by ship, neither as a unit of the march nor to rejoin it: Dexippus with the Trapezuntine fifty-oared galley (5.1.10, Book 5's part) and Silanus the Ambraciot, who chartered a vessel at Heraclea.
- **D59.** Raids into Paphlagonia from the camp at Cotyora (Book VI). Raiding for supplies out of the camp at Cotyora by parties of no stated size, leader or direction, which came back to the camp; Paphlagonia is not a stage and nothing gives a way.
- **D60.** The burial and provisioning march from Calpe (Book VI). The reunited army went out from Calpe the day after the reunion to look for provisions and bury the Arcadian dead where they fell, and came back to camp the same day.
- **D61.** Daily foraging and pillaging parties from Calpe while waiting for Cleander (Book VI). Daily foraging with the baggage animals and slaves, and pillaging parties on rest days, out of the camp at Calpe and back, of no stated size, leader or direction; the party in the hills on the day Cleander came was one of them.
- **D62.** The whole army's turn-about on the march from Calpe to Chrysopolis (Book VI). One body throughout: from Calpe through the Bithynians' country by the main road, then a sharp turn and a day and a night in the opposite direction for booty, and Chrysopolis in Chalcedonia on the sixth day.
- **D63.** Men left behind in Byzantium: the sick, the wounded and the stragglers, four hundred of them sold (Book VII). No movement and no route.
- **D64.** The night march with Seuthes over the mountains: cavalry ahead, infantry on its trail (Book VII). One column on one road.
- **D65.** Heracleides takes the booty to Perinthus and meets the army at the Delta (Book VII). Not a unit of the army.
- **D66.** Xenophon on to Ophrynium the day after the landing at Lampsacus (Book VII). The day after the crossing to Lampsacus, Xenophon 'went on to Ophrynium' to sacrifice, and 'from that place they marched through the Troad' (7.8.1).
- **D67.** The army breaking up at the Thracian villages facing Byzantium (Book VII). While the army lay at the Thracian villages, many men sold their arms and sailed off as best they could, and others settled in the cities (7.2.1-7.2.3).

## Open questions worth a future session

- The open questions of `docs/NAME_REPORT.md` (Wave 10, Phase 7 read the 248 unlinked
  words: 195 are not places, ten were forms, and the rest are open, each with its note):
  which of the 30 places Xenophon names that the dataset lacks to add, whether Hellas
  and Asia belong on the map as labels, and whether the Chaldaeans are the Chalybes.
- Alternative locations beyond Pleiades: the disputed points (Theches, the Armenian
  rivers, Certonus, Corsote) have candidates in the commentaries that could go into
  `alternatives` once each has a citable coordinate.
- Whether to admit a gazetteer for the eastern Anatolian villages the reconstructions
  name (Hınıs, Pasinler, Kağızman, Aydıntepe), which Natural Earth and Pleiades lack,
  so that their identifications can become waypoints; and whether to move the Zapatas
  point to the Great Zab and the Pontic labels into the legs that pass them.
- Whether the slider should move in Xenophon's stages, which `data/legs.json` now
  carries.
- Whether `referenced` mentions should record the speaker, since many occur inside
  speeches and belong to the speaker's rhetoric rather than to Xenophon's narration.
- Whether to distinguish places named only in Book V.3 (Xenophon's later digression on
  Scillus) as a separate temporal layer. They are the author's present, not the march.
- A second dataset of persons, keyed to these place ids, is the natural next step: the
  origin mentions already carry the names, but unstructured, in the `person` field.
