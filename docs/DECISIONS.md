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
at this scale. Revisit only if the map gains real basemap data.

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

**Coastlines and rivers.** Hand-drawn `[lon, lat]` arrays in the template, written from
memory because the build environment had no network access. Accurate enough to orient
by, not to measure against. Replacing them with Natural Earth 1:50m coastline data,
clipped to the theatre and simplified, is the obvious improvement — fetched at build
time and baked in, so the page stays self-contained.

**Cunaxa.** Xenophon never names the battlefield. The name comes from Plutarch,
*Artaxerxes* 8. The dataset uses it as a label with a note, because "the battlefield" is
unhelpful in a list.

**Stage granularity is uneven.** Some `route_sequence` entries are a single named city,
others a whole region crossed over many days (Lycaonia, the Carduchian mountains). The
sequence is an ordering, not a measure of distance or time. A future version might carry
Xenophon's own stage-and-parasang figures as separate fields, which would let the slider
move in days rather than in names.

## Open questions worth a future session

- Whether to carry the parasang and stage counts as structured fields.
- Whether `referenced` mentions should record the speaker, since many occur inside
  speeches and belong to the speaker's rhetoric rather than to Xenophon's narration.
- Whether to distinguish places named only in Book V.3 (Xenophon's later digression on
  Scillus) as a separate temporal layer. They are the author's present, not the march.
- A second dataset of persons, keyed to these place ids, is the natural next step: the
  origin mentions already carry the names, but unstructured, in the `person` field.
