# Locating the episodes not drawn

Wave 10, side task D (`docs/ROADMAP.md`, "Two more side tasks"). `data/episodes.json`
holds 183 episodes. The 82 whose location is not `high` are listed on the maps but not
drawn (`docs/DECISIONS.md`, "Episodes: the highlights first"). This document takes each
of the 82 in turn and asks four questions:

- What does the text say about where it happened: the passages, the day counts, the
  landmarks?
- Is a place already in the dataset the right `at` after all?
- Do the text's own figures put it at a share along its leg more surely than now?
- Does a commentator readable in `data/raw/`, or a gazetteer entry, identify the spot,
  with a page and a coordinate by an allowed method?

Each entry proposes a new `at`, `confidence` and `location_note`, or says the episode
stays as it is and why. Each ends with one line for the owner: **approve**, **decline**
or **needs a source**. As in the other proposal documents, "decline" means the
recommendation is to leave the episode as it is.

**This document changes nothing in `data/`, `scripts/`, `src/`, `dist/` or any other
doc.** It is the only file in its PR. Compiled 2026-10-16 in a cloud session, for the
owner to decide on and the local session to carry out.

**The owner's answers (2026-10-16), carried out.** E1 yes, with a heuristic name for a
stage the text describes but does not name, after a commentator where one names the
spot ("Snowy plain near <place>" would do): the snow plain is now "Snowy plain near
Erzurum" and the underground villages "Underground villages near Erzurum", after
Paradeisopoulos. E2 to E6 as recommended; on E5 the owner notes that the episode's text
still links to the passage that tells it (6.2.1). All 44 approvals were taken and the 38
declines left alone; 106 episodes are now drawn. Two entries changed in the carrying
out, because Phase 5 had already landed: VI.9 is 0.91 along leg 55 as redrawn (seventy
stades from Calpe on Xenophon's own way), not 0.89; and I.13 sits on Menon's branch in
the new `{"branch": id, "fraction": f}` form E4 asked for, at the crest of the Taurus
(0.69), still low. The section marks were re-anchored the same day (the mention audit's
P8 and P9), which moved the citations of II.16 (2.4.13), III.11 (3.4.10), V.15 (5.5.2)
and V.19 (from 5.6.15) and added 3.1.7 to III.1; no fraction depends on them.
`docs/DECISIONS.md` records it.

## The sources, and the rules applied

- **The text.** `data/anabasis_dakyns.json`, Dakyns' translation with his notes. A
  citation is the section mark in force in Dakyns, which often covers several of the
  standard sections. The mad honey, standard 4.8.20-21, falls under the 16 mark here.
- **The commentators in `data/raw/`.**
  - Ainsworth 1844 and Rennell 1816: the archive.org OCR texts, paged from the running
    heads. A range such as "pp. 157-158" means the passage runs across the head, or that
    the head was lost.
  - Paradeisopoulos 2013 (GRBS 53, 645-686) and 2014 (GRBS 54, 220-254): the PDFs,
    paged as printed.

  Nothing else is cited: no other commentator, and no recollection without a page.
- **The gazetteers.** Pleiades `places.csv` and `names.csv` from the GitHub mirror
  `isawnyu/pleiades-datasets`, and Natural Earth 10m populated places v5.1.2 from
  `nvkelso/natural-earth-vector`. Both were read on 2026-10-16. A Pleiades entry is given
  with its id, title, representative point and precision.
- **Coordinate methods.** Every coordinate uses one of the methods in
  `data/reconstructions.json`: `author` (the author's own figures), `gazetteer` (a name
  the author gives, looked up) or `georeferenced` (none exist). Many of the
  identifications below are already waypoints or notes in that file. They are cited as
  such and re-read at the page.
- **How a fraction is measured.** A fraction is a share of the leg's **drawn line** in
  `data/route.json` (`docs/DATA.md`), not of its stathmoi. Where the text's figures give
  a share, the entry says how it maps onto the drawn line. It uses the line's own region
  markers where the text counts to them, and the nearest point of the line where a
  sourced coordinate exists, with how far that point is off the line.
- **The drawing rule.** An episode is drawn where its `confidence` is `high`, and in
  practice only at a place the text names for it. No episode on a leg is `high`: "a
  share along an inferred leg is no better than the leg". This document keeps that rule.
  A better fraction keeps `medium` or `low`, and **no confidence is raised without a
  source**. The text naming the place counts as a source, as does a commentator with a
  page.
- **What a proposal never does.** It never moves a coordinate. Where a sourced point
  disagrees with the drawn line or a place of the dataset, that is recorded as an
  observation, not acted on.
- **Interactions with other proposals.** Where an approved proposal from
  `docs/CORRECTIONS.md` would move a fraction, the entry gives the value under it. This
  covers b1 (the Zapatas to the Great Zab, legs 36-37) and b3 (the Centrites to the Botan
  mouth, legs 39-40). It applies equally if Phase 5 redraws a leg (55, Heraclea to
  Calpe).

The reading was split by book among six readers working to one brief. I then spot-checked
the readers' work against the sources: Ainsworth pp. 155-160 and 229, Rennell pp. 109
and 265, the Pleiades ids cited, Dakyns' notes at 6.2.1 and the passages at 1.7.9,
4.1.13 and 7.2.28, and the fractions recomputed on the drawn line. I also cross-read
the entries for consistency, for example that the leg 39 fractions of Books III and IV
keep the text's order.

## Summary

| | count |
| --- | --- |
| episodes examined | 82 (I 8, II 11, III 11, IV 20, V 10, VI 8, VII 14) |
| approve / decline / needs a source | 44 / 38 / 0 |
| of the approvals: a new `at` | 25: a new fraction on the same leg 22, a region to a leg 1 (IV.4), a leg to another leg 1 (VI.5), a leg to a place 1 (III.7) |
| of the approvals: the same `at`, the confidence raised | 5 (IV.11, IV.13, IV.15, VI.14 to `high`; IV.19 to `medium`) |
| of the approvals: the note only | 14 |
| confidences raised in all | 7: to `high` III.7, IV.11, IV.13, IV.15, VI.14; to `medium` IV.19, VI.5 |
| drawn if all are approved | 106 of 183 (101 today) |
| confidence lowered | none |

**Needs a source: none, and why.** No change was found that would be right but lacks a
source. The spots nobody can place are declined, with the gap said in the entry. They
are:

- Menon's pass
- the clay of the desert road
- the villages of the truce
- the Drilae metropolis and the Mossynoecian capital
- the knoll, the gorge and the battlefield inland of Calpe
- Seuthes' tower and Asidates' tower
- the Delta

**What changes on the maps if every approval is taken.** Five more episodes are drawn:

| episode | drawn at |
| --- | --- |
| III.7, the Zapatas crossing | the Zapatas |
| IV.11, the night of fires | the snow plain |
| IV.13, Cheirisophus' village | the underground villages |
| IV.15, the underground villages | the underground villages |
| VI.14, the death of Cheirisophus | Calpe |

Each joins a diamond that already stands at that place. Nothing else changes on the maps,
since the other approvals move undrawn episodes or rewrite their notes. Those notes are
read in the map's list, in the panel and on the provenance page, so they matter even
where nothing is drawn.

## All 82 at a glance

"now" and "proposed" give `at` and `confidence`; "note" means only the
`location_note` changes; ▲ marks a raised confidence. The number links to the entry.

| # | episode | now | proposed | for the owner |
| --- | --- | --- | --- | --- |
| I.1 | [Cyrus accused and spared at the king's court](#i1) | null, low | stays | decline |
| I.12 | [Lycaonia given over to plunder](#i12) | region lycaonia, low | stays | decline |
| I.13 | [Menon's division over the mountains into Cilicia](#i13) | region cilicia, low | note | approve |
| I.27 | [Hunting wild asses and ostriches in the Arabian desert](#i27) | leg 24, 0.5, medium | stays | decline |
| I.29 | [Famine on the thirteen desert stages](#i29) | leg 26, 0.5, medium | stays | decline |
| I.30 | [The Persian nobles haul the wagons out of the mud](#i30) | leg 26, 0.5, low | stays | decline |
| I.33 | [The trial and disappearance of Orontas](#i33) | place pylae, medium | note | approve |
| I.34 | [The midnight review and the council of war](#i34) | leg 27, 0.8, medium | leg 27, 0.89, medium | approve |
| I.38 | [Xenophon's portrait of Cyrus](#i38) | null, low | stays | decline |
| II.7 | [Junction with Ariaeus: the oaths over the shield](#ii7) | leg 28, 0.5, medium | leg 28, 0.6, medium | approve |
| II.8 | [The false alarm, the sacked villages and the ass](#ii8) | place cunaxa, low | note | approve |
| II.9 | [No truce before breakfast](#ii9) | place cunaxa, low | stays | decline |
| II.10 | [Flooded trenches bridged with palm trunks](#ii10) | leg 29, 0.05, low | stays | decline |
| II.11 | [The date villages and the palm's brain](#ii11) | leg 29, 0.1, low | stays | decline |
| II.12 | [Tissaphernes's embassy and the truce oaths](#ii12) | leg 29, 0.1, low | stays | decline |
| II.13 | [Twenty days waiting for Tissaphernes](#ii13) | leg 29, 0.1, low | stays | decline |
| II.14 | [The march north begins, camps a parasang apart](#ii14) | leg 29, 0.5, medium | stays | decline |
| II.16 | [The Tigris canals and the bridge of seven boats](#ii16) | leg 30, 0.5, medium | note | approve |
| II.24 | [The generals beheaded, and Xenophon's portraits of them](#ii24) | null, low | stays | decline |
| III.7 | [The crossing of the Zapatas and Mithridates' first attack](#iii7) | leg 37, 0.03, medium | place zapatas_river, high ▲ | approve |
| III.8 | [The Rhodian slingers and the fifty horse](#iii8) | leg 37, 0.05, medium | stays | decline |
| III.9 | [Mithridates routed at the ravine](#iii9) | leg 37, 0.2, low | leg 37, 0.1, low | approve |
| III.12 | [Tissaphernes' host outranged by the Rhodian slingers](#iii12) | leg 39, 0.08, medium | stays | decline |
| III.13 | [The marching square reformed with six companies](#iii13) | leg 39, 0.3, low | leg 39, 0.23, low | approve |
| III.14 | [The fight on the hillocks below the mountains](#iii14) | leg 39, 0.5, medium | leg 39, 0.56, medium | approve |
| III.15 | [The stand in the village and the night march](#iii15) | leg 39, 0.58, medium | leg 39, 0.63, medium | approve |
| III.16 | [The race for the summit and Soteridas' shield](#iii16) | leg 39, 0.72, medium | leg 39, 0.78, medium | approve |
| III.17 | [Tissaphernes burns the villages of the plain](#iii17) | leg 39, 0.75, medium | leg 39, 0.8, medium | approve |
| III.18 | [The Rhodian's bridge of inflated skins](#iii18) | leg 39, 0.75, medium | leg 39, 0.8, medium | approve |
| III.19 | [The prisoners questioned and the Carduchian road chosen](#iii19) | leg 39, 0.7, medium | leg 39, 0.79, medium | approve |
| IV.1 | [Night ascent into the Carduchian mountains](#iv1) | leg 39, 0.82, low | leg 39, 0.84, low | approve |
| IV.2 | [The storm day: two men lost and a guide extracted](#iv2) | leg 39, 0.85, low | leg 39, 0.88, low | approve |
| IV.3 | [The col taken by night; Xenophon's shield on the ridges](#iv3) | leg 39, 0.88, low | leg 39, 0.9, low | approve |
| IV.4 | [The last days in Carduchia: leapfrog and the great bows](#iv4) | region carduchia, low | leg 39, 0.96, low | approve |
| IV.6 | [Past the sources of the Tigris](#iv6) | leg 40, 0.5, low | leg 40, 0.62, low | approve |
| IV.8 | [The first snow and Xenophon splitting wood](#iv8) | leg 41, 0.5, medium | stays | decline |
| IV.9 | [Tiribazus' camp taken and the high pass crossed](#iv9) | leg 41, 0.55, low | stays | decline |
| IV.11 | [The north wind, the sacrifice to Boreas and the night of fires](#iv11) | place armenian_snow_plain, medium | place armenian_snow_plain, high ▲ | approve |
| IV.12 | [Bulimia on the snow march](#iv12) | leg 43, 0.5, medium | stays | decline |
| IV.13 | [Cheirisophus reaches the village at dusk](#iv13) | place armenian_villages, medium | place armenian_villages, high ▲ | approve |
| IV.14 | [Snow-blindness, frostbite and the men at the hot spring](#iv14) | leg 43, 0.8, medium | leg 43, 0.85, medium | approve |
| IV.15 | [The underground villages and the barley wine](#iv15) | place armenian_villages, medium | place armenian_villages, high ▲ | approve |
| IV.16 | [The headman guide struck and lost](#iv16) | leg 44, 0.3, medium | note | approve |
| IV.17 | [The pass beyond the Phasis stolen by night](#iv17) | leg 45, 0.11, medium | note | approve |
| IV.18 | [The Taochian stronghold on the crag](#iv18) | leg 45, 0.44, medium | leg 45, 0.6, medium | approve |
| IV.19 | [Seven days through the Chalybes](#iv19) | region chalybes, low | region chalybes, medium ▲ | approve |
| IV.21 | [The hostile district burned on the way to Theches](#iv21) | leg 47, 0.5, low | note | approve |
| IV.23 | [The Macrones' pledges at the frontier river](#iv23) | leg 48, 0.12, medium | leg 48, 0.11, medium | approve |
| IV.24 | [The Colchians' mountain carried in columns](#iv24) | leg 48, 0.75, medium | leg 48, 0.66, medium | approve |
| IV.25 | [The mad honey](#iv25) | leg 48, 0.78, medium | leg 48, 0.67, medium | approve |
| V.2 | [The coast cities made to build a road](#v2) | leg 49, 0.5, medium | stays | decline |
| V.5 | [Forays from Trapezus; Cleanetus killed](#v5) | place trapezus, medium | stays | decline |
| V.6 | [Expedition against the Drilae: the stronghold stormed and burnt](#v6) | region drilae, low | stays | decline |
| V.11 | [The Mossynoecian allies: three hundred canoes and the war array](#v11) | leg 50, 0.1, medium | stays | decline |
| V.12 | [The Mossynoecian capital stormed; the king burnt in his tower](#v12) | leg 50, 0.15, medium | stays | decline |
| V.13 | [The Mossynoecian customs: fattened tattooed children, coupling in public](#v13) | region mossynoeci, medium | stays | decline |
| V.14 | [The Pontic Chalybes, iron miners and smiths](#v14) | leg 50, 0.8, medium | note | approve |
| V.15 | [The Tibareni spared: the omens refuse war](#v15) | region tibareni, medium | stays | decline |
| V.22 | [The riot against the market clerks; the army purified](#v22) | place cotyora, low | stays | decline |
| V.24 | [The sick man nearly buried alive in the snow](#v24) | leg 43, 0.5, low | note | approve |
| VI.5 | [Coasting past Jason's beach and the river mouths](#vi5) | leg 53, 0.5, low | leg 51, 0.09, medium ▲ | approve |
| VI.8 | [The Arcadian disaster: the gorge and the siege on the knoll](#vi8) | place calpe, medium | stays | decline |
| VI.9 | [Xenophon's march to the rescue, the country set ablaze](#vi9) | leg 55, 0.7, low | leg 55, 0.89, low | approve |
| VI.12 | [Burial of the dead and the cenotaph](#vi12) | place calpe, medium | stays | decline |
| VI.14 | [The death of Cheirisophus](#vi14) | place calpe, medium | place calpe, high ▲ | approve |
| VI.16 | [Neon's foragers cut down; the night alarm at the camp](#vi16) | place calpe, medium | stays | decline |
| VI.18 | [The battle against Spithridates and Rhathines](#vi18) | place calpe, medium | stays | decline |
| VI.20 | [The booty march through Bithynia](#vi20) | leg 56, 0.5, low | stays | decline |
| VII.7 | [Anaxibius sends Xenophon back to the army](#vii7) | leg 59, 0.5, medium | leg 59, 0.47, medium | approve |
| VII.9 | [The night ride to Seuthes and the pact in the tower](#vii9) | leg 60, 0.15, medium | note | approve |
| VII.11 | [Seuthes meets the army; it votes to serve him](#vii11) | leg 60, 0.25, low | stays | decline |
| VII.12 | [Seuthes' Thracian banquet](#vii12) | leg 60, 0.25, low | stays | decline |
| VII.13 | [The night march over the pass and the sack of the villages](#vii13) | region thynians, low | stays | decline |
| VII.14 | [Frozen wine and frost-bitten ears](#vii14) | region thynians, low | stays | decline |
| VII.15 | [Episthenes offers his life for a captive boy](#vii15) | region thynians, low | stays | decline |
| VII.16 | [The Thynians' night attack on Xenophon's quarters](#vii16) | region thynians, low | stays | decline |
| VII.17 | [The pay quarrel at the Delta](#vii17) | region delta_of_thrace, low | note | approve |
| VII.21 | [Medosades' warning and the arrears won from Seuthes](#vii21) | place selymbria, medium | note | approve |
| VII.23 | [The holocaust at Ophrynium and the horse returned](#vii23) | leg 63, 0.3, low | leg 63, 0.35, low | approve |
| VII.24 | [Over Mount Ida and down the Mysian coast to Pergamum](#vii24) | place mount_ida, medium | stays | decline |
| VII.27 | [The fighting retreat across the Carcasus](#vii27) | leg 70, 0.5, low | note | approve |
| VII.30 | [The manuscripts' tally of the whole journey](#vii30) | null, low | note | approve |

## Questions for the owner

These are structural. The per-episode lines below assume the answers recommended here.

- **E1. Does a stage the text describes, but does not name, count as "a place the text
  names for it"?** IV.11 (the snow plain), IV.13 and IV.15 (the underground villages)
  are proposed `high` on the precedent of two episodes already drawn: IV.10 at
  `euphrates_sources` and VII.5 at `thracian_villages_byzantium`. Both are descriptive
  stages that the text defines by the very halt the episode happens at. III.7 (the
  Zapatas crossing) is proposed `high` on the precedent of II.18 at the Tigris and IV.5
  at the Centrites, where the text names the river for the crossing. VI.14 (the death of
  Cheirisophus at Calpe) rests on Rennell p. 265 as well as the text.
  *Recommended: yes.* If no, decline those four and keep VI.14.
- **E2. A `{"point": ...}` form for `at`?** Five candidate points turned up. Each is
  either already caught by a fraction or would contradict the drawn line:

  | episode | candidate point | where it falls |
  | --- | --- | --- |
  | IV.1 | Pleiades 874648 Pinaka/Phaenica, Ainsworth's Fenik | 18 km off leg 39, past the col |
  | III.17, III.18 | Pleiades 874296, Cizre, Ainsworth's Jezireh | 11 km off, past the Carduchi marker |
  | IV.14 | Paradeisopoulos' Ilıca | on a march he runs the other way from the dataset's |
  | VI.5 | Pleiades 857168 Iasonion, Yasun Burnu | 6 km off leg 51 |
  | VII.23 | Pleiades 550787 Ophryneion | 36 km off leg 63 |

  *Recommended: not now.* Use the nearest fraction, as proposed below, and record the
  point in the note. If Ophrynium is added as a place (side task C, Pleiades 550787),
  VII.23 becomes `{"place": "ophrynium"}`, `high`, since the text names it for the
  sacrifice.
- **E3. Fractions on leg 39 measured from a region marker.**
  - **What is fixed today.** The thirteen episodes of leg 39 (III.12 to IV.4) are fixed
    against today's line. That line has Zakho, Ainsworth's and Rennell's palace villages,
    at 0.603 and the Carduchi marker at 0.81. Because of the marker, the seven Carduchian
    days fall in the line's last 30 km, a seventh being 0.027 of the leg.
  - **When they must be re-measured.** A re-run that moves the marker, or approval of b3,
    would strand them; each entry gives its value under b3. They must then be re-measured,
    and the leg 37 episodes likewise under b1.
  - **Choice A.** Keep plain fractions and re-measure on any change to legs 37 or 39.
  - **Choice B.** Add a marker-relative form to `episodes.json`, such as
    `{"leg": 39, "after": "carduchia", "day": 3.4, "of": 7}`, which the build resolves.
  - *Recommended: A for now, since B is new code while Phase 5 is rewriting the legs.*
- **E4. Episodes on a divided stretch.**
  - **I.13, Menon's crossing into Cilicia.** It belongs on Menon's branch if Q2 (D1) is
    drawn.
  - **VI.9, Xenophon's march to the rescue.** It belongs on Xenophon's way if Q3 (D4) is
    taken.
  - **Phase 5's form.** Either needs an `at` of a branch, `{"branch": id, "fraction": f}`,
    in Phase 5's schema.
  - *Recommended:* add it with Phase 5, and keep both episodes as proposed here until
    then (I.13 in its region, VI.9 at 0.89 of leg 55, re-measured when leg 55 is
    redrawn).
- **E5. VI.5, Jason's beach: the passage or the geography?** The text tells it on the
  voyage from Harmene to Heraclea (6.2.1). Jason's beach and the first three rivers lie
  between Cotyora and Sinope; Dakyns' note, Ainsworth p. 213 and Rennell pp. 261-262 all
  say so. The proposal moves the episode to the leg where the geography puts it, leg 51
  at Yasun Burnu, and raises it to `medium` on those sources. *Recommended: approve;*
  the alternative is to keep it on leg 53 at the Parthenius (0.77), `low`.
- **E6. The confidence of an episode in a region.** V.13 and V.15 are `medium` in the
  people the text names for them; IV.19 (seven days through the Chalybes) is `low`
  though the text names the Chalybes for exactly those stages. *Recommended: `medium`
  for IV.19,* for consistency. This does not draw it, since a region is never `high`.

## The owner's examples first

The roadmap asks for these three first: the Carduchian pass turned by the volunteers
(IV.3, case D15 of the divided marches), the mad honey (IV.25) and the Taochian
stronghold (IV.18). The rest follow by book.

### <a id="iv3"></a>IV.3 The col taken by night; Xenophon's shield on the ridges (`carduchia-col-stormed-by-night`)

**Now:** `at` {"leg": 39, "fraction": 0.88}, `low`. The note calls it "the third day in the mountains, one day beyond the storm-day halt".

**What the text says.**
- **Day 3, at the storm-day halt.** Cheirisophus points from the halt to the one visible road going straight up to the pass (4.1.19). The surviving prisoner offers a road practicable for beasts that has one col, which must be seized first. Aristonymus, Agasias, Callimachus and Aristeas volunteer (4.1.19, 4.1.27). The 2,000 leave in the late afternoon in heavy rain. Meanwhile Xenophon's rearguard feints toward the visible pass, is stopped at a ravine by boulders "each a wagon load", and goes back to supper at dark (4.2.1).
- **Night of day 3.** The volunteers circle round, rout a guard at its fire and think they hold the height. A "breast-like hill" (mamelon) still stands above them (4.2.6).
- **Day 4, dawn.** In mist they rout the enemy on the pass. At the trumpet Cheirisophus comes up the visible road and the other generals climb pathless slopes. Xenophon takes the guide's path with the baggage, because the animals could go no other way, and has to storm three crests, the third being the mamelon (4.2.6, 4.2.13). The first crest is retaken and Cephisodorus and Amphicrates are killed. On the descent Xenophon loses his shield-bearer and Eurylochus covers him (4.2.13-20). The army reunites at the level and quarters in fine houses where wine is kept in cemented cisterns (4.2.20).

So the episode spans the end of day 3, the night, and the morning of day 4. The col is just above the storm-day halt, not a day beyond it.

**A place of the dataset?** No. This is case D15 of the divided marches. The two ways part at the storm-day halt and rejoin at the level beyond the mamelon the next morning: one unnamed pass inside leg 39, with no distance given. D15 rightly declined a branch. For the episode, a single fraction at the pass is the right form, since both ways fit inside about one day, roughly 4 km of the drawn line.

**The text's figures.** The halt is at the end of day 3 (0.891). The wine-cistern villages are at the end of day 4 (0.918). Ainsworth gives that day as about 3 miles to the fort at the pass entrance out of a day's 8 geographical miles (pp. 163-164), which puts the col 3/8 into day 4: 0.891 + 0.375 × 0.0271 = **0.901**. Counting the ascent separately (eighths) gives 0.890. The current 0.88 is mid-day 3, before the halt. Under b3 (marker 0.655, 0.0493 a day) the col would be at **0.82**. Under b3 the current 0.82-0.88 would fall on days 4 and 5, so these fractions must be re-measured if b3 is approved.

**Commentators and gazetteers.**
- **Ainsworth** p. 160: the rearguard's feint was "at the entrance of the pass of Chelek, where a rivulet of very clear water flows into Tigris, by a narrow ravine", with steps cut up the cliff to a ruined castle. p. 161: the hill that commanded the baggage road lies between Baravan and the fort at the pass entrance, to the right. p. 163: the wine-cistern villages lay beyond the pass, not far off but not at the crests. pp. 163-164: two goodly Kurd villages stand in the pass today, on the opposite (right) bank. p. 164: the day's total was eight geographical miles, "leaving ten geographical miles for the next day's march to the Centrites".
- Chelek, Baravan and Kuwarro are in no gazetteer, so this is a note, not a coordinate. I tested the author method as a check only. Summing Ainsworth's days from Fenik (7½ + 7 + 3 geographical miles) puts the col about 32 km up the Tigris stem from Pleiades' Phaenica, at about 37.52 N, 41.84 E. That point is 33.7 km off the drawn leg 39. Ainsworth's Fenik-to-Centrites total (about 32½ geographical miles, 60 km) agrees with the stem length from Phaenica to Til (67.8 km), so his sequence is coherent. The drawn line simply does not follow it.
- **Rennell** p. 194: "Xenophon reckons in the aggregate, 7 marches ... we cannot make out more than 5 marches, and 2 halts". p. 196-198: names no pass for the col. pp. 195, 201 and 305: takes a valley in the quarter of Cochakan, from Cartwright, for the valley the Greeks came down into "one day's march short of the eminence" over the Centrites (Lib. IV c. 9-10). That is the wine-cistern villages, the end of this episode. Cochakan is in no gazetteer, and Rennell gives only caravan stages east of Seert. Note only.
- **Paradeisopoulos** 2013 Tables 5-6, pp. 682-683, and 2014 Table 3, p. 245: count the passage as the ascent day plus seven days and give no individual days and no col. His chronology is aggregate here.

**Proposal.** `at` {"leg": 39, "fraction": 0.90}, `low`. `location_note`: "From the storm-day halt below the pass the volunteers leave in the late afternoon by the prisoner's road and take the height at dawn, while the rearguard feints at the pass under rolling boulders (4.1.19-4.2.6); the army crosses by both ways, Xenophon's rearguard takes three crests and loses the first, and Eurylochus shields him on the way down to the wine-cistern villages (4.2.6-20). Early in the fourth of the seven days of 4.3.1, from the Carduchi marker (0.81). Ainsworth reads the col as the pass of Chelek on the Tigris, in no gazetteer."

Questions for the owner:
- **(a) A marker-relative form.** Fractions measured from a region marker break whenever the line is re-inferred or b3 is approved. A form such as `{"leg": 39, "after": "carduchia", "day": 3.4, "of": 7}`, or a build step that computes marker + (1 − marker) × day/7, would keep IV.1-IV.4 right automatically.
- **(b) A point for Chelek.** No gazetteer has the pass of Chelek, so a point is not possible today. If b3 is approved and the line comes to run up the Tigris toward the Botan mouth, Ainsworth's sequence (Fenik, Konakti, Finduk/Kuwarro, Chelek, the pass beyond Chelek, Til, which is Pleiades 874778 "Tili", 37.7302 N 41.7786 E) could be measured onto the line instead of sevenths.

**For the owner:** approve. The col moves from mid-day 3 to the start of day 4, and the "one day beyond the storm-day halt" error is fixed. The structural questions (a) and (b) are open.

### <a id="iv25"></a>IV.25 The mad honey (`mad-honey`)

**Now:** `at` {"leg": 48, "fraction": 0.78}, `medium`. In the villages over the mountain, two stages and seven parasangs before Trapezus.

**What the text says.** After the summit "the Hellenes scaled the hill and found quarters in numerous villages" full of supplies. The beehives are astonishing, the honey sends the men off their heads, and hundreds lie "as if there had been a great defeat". None die, and they are on their feet by the third or fourth day (4.8.16). "From this place" come two stages, seven parasangs, to Trapezus (4.8.22). Dakyns' note (Grote) names Azalea pontica. In the standard sectioning the episode is at 4.8.20-21; in this edition it falls under the 16 mark.

**A place of the dataset?** No. The villages are unnamed. `trapezus` is two stages on, and `colchis` is a region (never drawn). The leg form stays.

**The text's figures.** The villages lie just over the Colchian summit, so a hair past the end of the escort count and the start of the final 2 stages and 7 parasangs. On the drawn line the Colchis marker is 0.664 and the last two stages run 0.664-1.0 (21.1 km). The villages therefore belong at about **0.67** (km 42.1, 40.933 N 39.937 E). The current 0.78 (6.25/8 stathmoi) puts them 7 km down the march to the sea. By the commentators' count the share of stages is 3/5 = 0.6, by parasangs 10/17 = 0.59, and by days 4/6 = 0.67 (Paradeisopoulos 2014 p. 247 counts one day for the Colchian ascent). In every reading the honey comes right after the mountain.

**Commentators and gazetteers.**
- *Paradeisopoulos 2013 p. 668*: after the ascent, "The 'mad honey' episode happened, therefore, to the south of Maçka". After four days they go on along the old caravan route to Trapezus, arriving on 25 May. p. 667 puts the mountain at the Zigana Pass (above). 2014 p. 221 dates the honey to 20 May, and the p. 247 table has the Colchian day plus 4 days' rest.
- *Maçka in the gazetteers*: Natural Earth has no Maçka (only Gümüşhane and Trabzon nearby). Pleiades has it under its ancient name: **857012 Ad Vincesimum/Magnana**, whose Barrington note reads "Maçka", 40.8100 N, 39.6176 E, precise (names Ad Vincesimum, Magnana, AD 300-640). It is 22.9 km off leg 48, nearest at Trapezus (fraction 1.0). The Zigana Pass (Pleiades 857386) is 31.5 km south-west of Maçka. "South of Maçka" carries no distance, so neither the author method nor the gazetteer method yields a point. The villages lie somewhere on the road between the two, which the drawn line (coming from the dataset's Theches in the south-east) never approaches.
- *Ainsworth p. 190*: having gained the ascent of the maritime chain (Kara Kapan or Kolat Tagh) the Greeks "encamped in many villages", with the honey there. He names no village. p. 191: from the villages, two days' march of twenty-one miles to Trebizond, plus the bitter honey of his own day and Tournefort's Azalea and Rhododendron.
- *Rennell p. 248*: the army "encamped in the villages above the ascent, (where the honey was found)". p. 253: the Colchian villages on the summit, where Tournefort saw the purple and yellow Rhododendron after climbing the mountains beyond Trebizond. p. 237: Tournefort's foot of those mountains lies 26-27 geographical miles direct from Trebizond, the honey camp near the top, "three ordinary marches" rather than two (citing Diodorus). pp. 248-249: 38 British miles by road to the western foot and 4 more to the brow. He gives no bearing beyond Tournefort's road east out of Trebizond, so there is no point.
- No one gives a coordinate for the villages. Every commentator puts them about 35-70 km by road from Trapezus, more than the 21 km the drawn line leaves after its Colchis marker. That is the leg's problem (its Theches), not the episode's.

**Proposal.** `at`: {"leg": 48, "fraction": 0.67}, `confidence`: `medium`, `location_note`: "In the villages the army quarters in once over the Colchian mountain, two stages and seven parasangs before Trapezus (4.8.16-22): the beehives, the honey that sends the soldiers off their heads, hundreds lying as after a defeat, recovery by the third or fourth day; just past the line's Colchian marker. Paradeisopoulos puts it south of Maçka below the Zigana Pass, Ainsworth and Rennell in the villages on the summit of the coast range; none gives a point. Standard sectioning 4.8.20-21."

**Question for the owner.** A `{point}` form does not help here. Maçka (Pleiades 857012) is a reference town, not the episode's spot, and pinning the diamond there would draw it 23 km off the line, on a route the dataset does not follow. If the owner ever adopts the Zigana road for leg 48, the episode follows its leg automatically.

**For the owner:** approve. The fraction moves from a stathmos share to the drawn line's marker, and the note gains the commentators. `high` would need a named place, and there is none.

### <a id="iv18"></a>IV.18 The Taochian stronghold on the crag (`taochian-stronghold`)

**Now:** `at` {"leg": 45, "fraction": 0.44}, `medium`. Forty of the leg's ninety parasangs.

**What the text says.** Five stages, thirty parasangs, into the Taochi, and provisions fail. The army comes before "one of these strong places", ringed by a river with a single approach under a crag (4.7.1). Callimachus baits the stones, Agasias, Aristonymus and Eurylochus race in (4.7.6), and the defenders throw their children and themselves down the cliff (4.7.13). "From this place" come seven stages through the Chalybes (4.7.13). The fort is therefore at the end of the five Taochian stages.

**A place of the dataset?** No. The `taochi` region stage (56) is the end of the five stages in legs.json (the span [55, 56], 4.7.1), so its marker is the fort's position on the drawn line.

**The text's figures.** By parasangs the share is (10+30)/90 = 0.444, by stathmoi (2+5)/14 = 0.5. Those are shares of the text's figures. The drawn line spends them very unevenly (1.12, 1.75 and 0.59 km a parasang), and its Taochi marker, where the five stages are counted to, is at 0.597 (km 63.8 of 106.8). The current 0.44 falls at km 47, 17 km short of that marker and inside the Taochian stretch. **Proposed 0.60**, on the marker.

**Commentators and gazetteers.** Ainsworth p. 182 compares the fort to the stronghold the Russians call Tzalka, "about fifty miles from Tiflis". It gives no direction, and Tzalka is in neither gazetteer (a note, 250 km east of our Taochi). On p. 183 he equates it with Struve's "Tzarskies Kolodzi", which his table of positions (p. 238) lists as "Tsarskie (Taochir)". The OCR column order does not let me pair its figures safely, and it lies far east of any leg anyway. Rennell pp. 230-231: the Taochi are D'Anville's Tahoskari, adjoining the Phasiani on the north-east; he does not place the fort. Paradeisopoulos 2013 p. 662: the Taochi held the Oltu, Narman and Tortum valleys. On p. 663 he says that some of the area's castles (Micingirt, Zivin, Oltu and others, n. 72) were those Xenophon meant, but he names none for this fort. Pleiades 857343 Taochoi (40.5785, 41.6692, a people) lies 46.7 km off leg 45 at 0.596. No one gives a coordinate for the fort.

**Proposal.** `at`: {"leg": 45, "fraction": 0.6}, `confidence`: `medium`, `location_note`: "Five stages, thirty parasangs, into the Taochi, the fort ringed by a river with its single approach under a stone-throwing crag; Callimachus' trick draws the stones, the rival captains race in, and the defenders throw their children and themselves from the cliff (4.7.1-13). The seven Chalybian stages are counted from this place, so it stands where the line's Taochian count ends, at the Taochi marker. Ainsworth likens the fort to Tzalka in Georgia, far east of this line; no one else names it."

**For the owner:** approve. The fraction now matches the drawn line's own marker instead of a parasang share.

## Book I

### <a id="i1"></a>I.1 Cyrus accused and spared at the king's court (`cyrus-accused-at-court`)

**Now:** `at` null, `low`. The court of the new king; the text names no city.

**What the text says.** At 1.1.1 Darius sends for Cyrus from his satrapy. After Darius dies, Tissaphernes slanders Cyrus to Artaxerxes, who seizes him. Parysatis's plea sends him back to his province. No city, palace or region is named.

**A place of the dataset?** None. Babylon is a place of the dataset, but nothing in the text puts the court there.

**The text's figures.** None.

**Commentators and gazetteers.** Ainsworth p. 4 paraphrases the passage (Darius sick, Cyrus sent for from his satrapy) and names no place. Rennell discusses Darius only in other contexts (Issus, Alexander) and has nothing on the court. Paradeisopoulos 2013 and 2014 say nothing about it. No gazetteer entry applies.

**Proposal.** Stays as it is.

**For the owner:** decline. No source places the court.

### <a id="i12"></a>I.12 Lycaonia given over to plunder (`lycaonia-pillaged`)

**Now:** `at` {"region": "lycaonia"}, `low`. Five hostile stages through Lycaonia; no place named.

**What the text says.** At 1.2.15 the army goes from Iconium through Lycaonia, five stages and thirty parasangs. The country is hostile and is given to the Greeks to plunder. "At this point" Cyrus sends Epyaxa home by the quickest route, with Menon's division as escort. Then the march goes on through Cappadocia to Dana.

**A place of the dataset?** The region is right. The plundering runs across all five stages and no town is named.

**The text's figures.** The Lycaonian stages are 30 of leg 10's 55 parasangs (0.55 by parasangs, 0.56 by stages). The plunder spans 0 to 0.55. On the drawn line the Lycaonia marker sits at 0.333 and Cappadocia's at 0.851. A single share would misrepresent an episode that lasts five stages.

**Commentators and gazetteers.** Ainsworth pp. 39-41: the thirty parasangs end at the entrance of the central Taurus pass. He reads the plunder as the rich Lycaonian towns (Lystra, Derbe, Laranda), with no spot named. Rennell p. 33 identifies Lycaonia with the Kuniyah valley. On p. 36 he puts the end of the five marches nearly opposite Erekli (NE 'Ereğli', Turkey, 37.506 N 34.052 E; already a waypoint). That point lies 57 km off leg 10's drawn line, at fraction 0.886. It locates the parting with Menon, not the plundering.

**Proposal.** Stays as it is.

**For the owner:** decline. Region is the honest rendering of a stretch of five stages.

### <a id="i13"></a>I.13 Menon's division over the mountains into Cilicia (`menon-mountain-route`)

**Now:** `at` {"region": "cilicia"}, `low`. The pass is not named.

**What the text says.** At 1.2.15 Menon's men escort Epyaxa from Lycaonia "by the quickest route". At 1.2.21 the pass is abandoned because Menon is already in Cilicia on Syennesis's side of the mountains. Two companies, a hundred hoplites, are lost "during their passage over the mountains into the plain". The rest reach Tarsus and sack it, Epyaxa five days ahead of Cyrus. The text gives no road, stage or distance.

**A place of the dataset?** No. The dataset's `cilician_gates` is the Gülek Boğazı, and the dataset uses it as Cyrus's pass. The text keeps Menon off Cyrus's pass.

**The text's figures.** None for Menon's road.

**Commentators and gazetteers.** The two commentators disagree.
- Rennell pp. 36-37 and 43-44: Menon took the direct road from near Erekli across a mountain belt of 25 hours. It descends into Cilicia by the pass of "Geulek", 24-25 Roman miles from Tarsus. Rennell puts Cyrus's pass near Tyana (pp. 44-46). The dataset follows Ainsworth p. 44 in putting Cyrus at Gülek, so Rennell's Menon pass is the dataset's Cyrus pass.
- Ainsworth pp. 39-41: Menon went by the central pass, via Kizil Chesmeh, 'Alan Buzuk, Karahisar and Mezetli, to Soli and Tarsus. Soli is Pleiades 648781 Soloi/Pompeiopolis, 36.740 N 34.539 E, precise.

Neither locates the loss of the two companies. Paradeisopoulos 2013 (Table 5, p. 681) lists only the "Cilicia Pass" on Cyrus's road.

**Proposal.** `at` and `confidence` unchanged. `location_note`: "Menon escorts Epyaxa from Lycaonia by the quickest route, is in Cilicia before Cyrus reaches the pass, and loses two companies crossing the mountains into the plain; the text names no road. Rennell gives him the direct road from near Ereğli down the Gülek pass, which this map takes for Cyrus's; Ainsworth the central pass by Kızılçeşme to Soli. Neither places the loss, so the region stands."

**For the owner:** approve. Note only. If Menon's branch (Q2) is drawn, re-place the episode on it.

### <a id="i27"></a>I.27 Hunting wild asses and ostriches in the Arabian desert (`arabian-desert-hunt`)

**Now:** `at` {"leg": 24, "fraction": 0.5}, `medium`. The hunting goes on across all five stages; the midpoint stands for it.

**What the text says.** At 1.5.1 (the ostrich running on under 1.5.3) the army crosses a level, wormwood plain through Arabia, five desert stages and thirty-five parasangs, with the Euphrates on the right. The cavalry hunt wild asses in relays, fail to catch an ostrich and take bustards. This is a description of the whole stretch, not one day's event.

**A place of the dataset?** No.

**The text's figures.** None single out a day. The midpoint of five stages is 0.5.

**Commentators and gazetteers.** Ainsworth pp. 76-78 vouches for the description of the country south of the Khabur and discusses the species. He names no spot. Rennell pp. 100-101 says the tract is of one character "from river to river". Nothing in a gazetteer applies.

**Proposal.** Stays as it is.

**For the owner:** decline. An episode spread over the whole leg; the midpoint is right.

### <a id="i29"></a>I.29 Famine on the thirteen desert stages (`desert-famine`)

**Now:** `at` {"leg": 26, "fraction": 0.5}, `medium`. The hunger lasts the whole stretch.

**What the text says.** At 1.5.3 the army makes thirteen desert stages and ninety parasangs to the Gates. The baggage animals starve. The natives quarry millstones and sell them in Babylon for corn. Corn is had only in the Lydian market, at a famine price, so the men live on meat. Some stages are very long.

**A place of the dataset?** No.

**The text's figures.** None single out a day.

**Commentators and gazetteers.** Ainsworth p. 83 repeats the famine. On pp. 82-83 he puts the millstone rock only south of 'Anah, near Haddisa. That locates the quarrying remark, not the famine. Haditha is not in NE populated places. Rennell p. 106 calls the desert sterile throughout.

**Proposal.** Stays as it is.

**For the owner:** decline.

### <a id="i30"></a>I.30 The Persian nobles haul the wagons out of the mud (`wagons-in-the-clay`)

**Now:** `at` {"leg": 26, "fraction": 0.5}, `low`. Once, somewhere on the desert stages, at a narrow place of deep clay.

**What the text says.** Between 1.5.3 and 1.5.8 the wagons stick in deep clay at a narrow place, and the nobles run "down a steep hill side" into the mire to free them. The text gives no day or stage, and the order of the narrative is not the order of the march.

**A place of the dataset?** No.

**The text's figures.** None.

**Commentators and gazetteers.** Ainsworth p. 83 retells the episode with no spot. On p. 81 he describes the Corsote–Pylae country as "full of hills and narrow valleys", with difficulties for an army that the text records. Rennell p. 106 notes that Xenophon marks the change from level to hilly country after Corsote only through this steep hillside. Both place the clay generally in the hilly stretch below Corsote and name no point. No gazetteer entry applies.

**Proposal.** Stays as it is.

**For the owner:** decline. Both commentators confirm the terrain, but neither places the clay.

### <a id="i33"></a>I.33 The trial and disappearance of Orontas (`orontas-trial`)

**Now:** `at` {"place": "pylae"}, `medium`. The trial falls at or just before Pylae, since 1.7.1 counts the Babylonian stages from this place.

**What the text says.** 1.6.1 begins "As they advanced from this point (opposite Charmande)", so the cavalry trail, Orontas's offer and the betrayed letter all come after Charmande. The trial in Cyrus's tent is at 1.6.6 and the disappearance at 1.6.10. Then 1.7.1 reads "From this place Cyrus marched through Babylonia", and the 1.5 itinerary had ended at the Gates.

**A place of the dataset?** Pylae, as now. The text implies it, which is `medium` on the scale.

**The text's figures.** None between Charmande and the Gates. On the drawn line the dataset's Charmande projects to 0.625 of leg 26 (25 km off), and Ainsworth's and Rennell's Hit to 0.83. Either way the affair lies late on the leg.

**Commentators and gazetteers.** Rennell pp. 109-110: the treason was detected "a short time before they arrived at the Pylae". Xenophon goes back to tell the events of the thirteen marches before he resumes the chain of distances. Ainsworth p. 85 tells it after the army was opposite Carmande, while marching forward, and before the Babylonian stages.

**Proposal.** `at` and `confidence` unchanged. `location_note`: "Told after the army has passed Charmande (the chapter opens there) and before the three Babylonian stages that 1.7.1 counts from this place; the itinerary had ended at the Gates. Rennell puts the detection a short time before the Pylae, Ainsworth between Charmande and the march into Babylonia; neither names a spot, so the trial is placed at the Gates."

**For the owner:** approve. Note only, adding two commentators who agree.

### <a id="i34"></a>I.34 The midnight review and the council of war (`midnight-review-and-council`)

**Now:** `at` {"leg": 27, "fraction": 0.8}, `medium`. 12/15, with one more stage of three parasangs to the trench.

**What the text says.** At 1.7.1 the army marches three stages, twelve parasangs, through Babylonia from the Gates. "On the third stage, about midnight", Cyrus holds the review, and the council follows at first light. At 1.7.9 the army marches one stage of three parasangs, and "in the middle of this day's march" the trench is reached.

**A place of the dataset?** No. The review is in the plain at the night's camp.

**The text's figures.** Leg 27 ends at the King's Ditch, which the text puts in the middle of the fourth stage. The leg is therefore 12 + 1.5 = 13.5 parasangs, and the camp of the third night is 12/13.5 = 0.89 of the way (by stages, 3/3.5 = 0.86). The drawn line is nearly straight (99.0 km against a chord of 96.6), so the share by figures is close to the drawn share. Fraction 0.89 is at 33.075 N 44.174 E, after the Babylonia marker at 0.810.

**Commentators and gazetteers.** Rennell p. 87 and p. 110: the review comes after three marches into the plain, and the trench is passed on the fourth day. Rennell p. 94 says "about half way" on that day, 13 to 14 parasangs from the Pylae. Ainsworth pp. 85-86 gives the same twelve parasangs and three days. Neither names a spot.

**Proposal.** `at` {"leg": 27, "fraction": 0.89}, `confidence` `medium`. `location_note`: "At the camp of the third of three stages (twelve parasangs) through Babylonia from the Gates, about midnight; the next stage, of three parasangs, met the trench in the middle of its march, so the ditch lies 13.5 parasangs from the Gates and the review 12/13.5 of the way. Rennell reads the trench the same way, half way through the fourth march."

**For the owner:** approve. The current arithmetic ignores the mid-march trench.

### <a id="i38"></a>I.38 Xenophon's portrait of Cyrus (`portrait-of-cyrus`)

**Now:** `at` null, `low`. Chapter 1.9 is an obituary of Cyrus's whole life, with no place.

**What the text says.** 1.9.1 to 1.9.28 cover his upbringing at the king's gates, the bear, justice on the roads of his satrapy, his gifts to friends, and how beloved he was. Only the closing proof touches Cunaxa, and that is already placed in death-of-cyrus.

**A place of the dataset?** None fits a sketch of a whole life.

**The text's figures.** None.

**Commentators and gazetteers.** Not searched beyond a check: the commentators treat the chapter as character, not geography.

**Proposal.** Stays as it is.

**For the owner:** decline. A portrait, not an event.

## Book II

### <a id="ii7"></a>II.7 Junction with Ariaeus: the oaths over the shield (`oaths-with-ariaeus`)

**Now:** `at` {"leg": 28, "fraction": 0.5}, `medium`. Ariaeus waits at the previous halting-place, taken as the end of the first of two stages, halfway.

**What the text says.** At 2.1.1 Ariaeus has fallen back to "the halting-place whence they had started at dawn on the previous day". At 1.10.1 that place is four parasangs from the field "it was said". At 2.2.3 the Greeks march at nightfall and reach it about midnight, and the oaths are sworn over a shield. Ariaeus's counsel follows at 2.2.10. Under 1.7.9 the trench was met mid-way through a stage of three parasangs. Then came "next day" and the battle "on the third day", near the planned halting-place (1.8.1).

**A place of the dataset?** No. It is the army's camp of the night before the battle, unnamed.

**The text's figures.** From the ditch, the march is the rest of the trench day (1.5 parasangs), then the next day's stage (not given), then about 4 parasangs on the day of battle. With the middle stage at 3 to 5 parasangs, the camp falls at (1.5 + s)/(5.5 + s) = 0.53 to 0.62. Rennell's own assumption of 4 parasangs gives 5.5/9.5 = 0.58. Proposed 0.6, at 33.091 N 44.227 E. The leg is only 17.6 km, so the move is 1.8 km. It mainly corrects the reasoning.

**Commentators and gazetteers.** Rennell pp. 87-88 makes the camp 4 parasangs above the field (19 and 23 parasangs below the Pylae), taking the day-before march at about 4. Paradeisopoulos 2014 p. 245 (table) gives "With Ariaeos" 4 parasangs, 1 day, citing 2.2.8 and 1.10.1. Ainsworth p. 103 retells the oath and places nothing. No coordinate exists: Rennell gives only distances from points that are not in a gazetteer.

**Proposal.** `at` {"leg": 28, "fraction": 0.6}, `confidence` `medium`. `location_note`: "Ariaeus fell back to the halting-place of the night before the battle, four parasangs from the field, and the Greeks joined him there at midnight. From the trench, met half way through a stage of three parasangs, the army marched half a stage, a full stage of unstated length and about four parasangs to the field: with that stage at three to five parasangs, about 0.6 of the leg. Rennell and Paradeisopoulos use the same four parasangs."

**For the owner:** approve. Small, but the current arithmetic omits the 1.10.1 figure and the mid-march trench.

### <a id="ii8"></a>II.8 The false alarm, the sacked villages and the ass (`night-panic-and-the-ass`)

**Now:** `at` {"place": "cunaxa"}, `low`. In the sacked villages of the night after the junction with Ariaeus.

**What the text says.** At 2.2.10 the army leaves Ariaeus's camp at daybreak, keeping the sun on its right, and grazing animals are taken for cavalry. At 2.2.16 it marches "straight as an arrow" and at sunset takes up quarters in villages the king's army has stripped. The night panic and Tolmides' proclamation about the ass follow.

**A place of the dataset?** No place is the villages. The battlefield is only the nearest stage to them. They are a full day's march from Ariaeus's camp, which lay four parasangs short of the field.

**The text's figures.** One day's march of unstated length and direction (the sun on the right).

**Commentators and gazetteers.** Rennell pp. 88-91 takes the march as about 6 parasangs north, a little east, of the pre-battle camp to the camp where the truce was made. That is his supposition, with no coordinate. Ainsworth pp. 103-104 says "marching northwards" and names no village. Paradeisopoulos 2014 p. 245 has "To the plundered villages", 1 day, with no place.

**Proposal.** `at` and `confidence` unchanged. `location_note`: "The villages the king's army had sacked, a day's march with the sun on the right from Ariaeus's camp, four parasangs short of the field; scene of the false alarm and the night panic. Rennell supposes about six parasangs north of that camp; nobody names the villages, so the battlefield, the nearest stage, stands in for them."

**For the owner:** approve. Note only; it says why the battlefield is used.

### <a id="ii9"></a>II.9 No truce before breakfast (`breakfast-before-truce`)

**Now:** `at` {"place": "cunaxa"}, `low`. At sunrise in the same villages; the king or his deputy is close by.

**What the text says.** At 2.3.1 to 2.3.3 the heralds come at sunrise to the advanced guard. They ride off and return "in no time", and the truce and guides to provisions are agreed.

**A place of the dataset?** The same villages as II.8, with the same stand-in.

**The text's figures.** None.

**Commentators and gazetteers.** Ainsworth p. 104 retells it with no place. Rennell p. 89 has the truce agreed "the following morning" at the same camp. Paradeisopoulos 2014 p. 245 groups it under "Truce. To the Babylonian villages".

**Proposal.** Stays as it is. If II.8's note is taken, this note could say "the same sacked villages" to match.

**For the owner:** decline.

### <a id="ii10"></a>II.10 Flooded trenches bridged with palm trunks (`palm-trunk-bridges`)

**Now:** `at` {"leg": 29, "fraction": 0.05}, `low`. The march behind the guides lies at the very start of the leg.

**What the text says.** At 2.3.3 and 2.3.10 the army follows the king's guides from the sacked villages. Over and over it meets trenches and conduits too full to cross, and bridges them with palm trunks while Clearchus wades in. He suspects the water was let in on purpose, since it was not the irrigating season. The text gives no direction or length.

**A place of the dataset?** No.

**The text's figures.** None. Leg 29's three stages run from the provision villages, so this march precedes them and lies off the counted line.

**Commentators and gazetteers.**
- Ainsworth pp. 104-105: the direction of this march is not given, and he takes it to lead into the interior of Babylonia.
- Rennell p. 95: these canals were crossed "on the short march of the second day" to the provision villages, and their nature "cannot be known". Rennell p. 90 makes that march short, about 2 parasangs south-east. The OCR loses the digit, but his table total of 28 on p. 91 implies 2.
- Paradeisopoulos 2014 p. 245: one day's march.

Nobody names a place.

**Proposal.** Stays as it is.

**For the owner:** decline. The fraction is a convention for an off-line march, and no source does better.

### <a id="ii11"></a>II.11 The date villages and the palm's brain (`date-villages-palm-brain`)

**Now:** `at` {"leg": 29, "fraction": 0.1}, `low`. The provision villages, three stages short of the wall.

**What the text says.** At 2.3.10 the villages have corn, date wine and date vinegar. The men find the choice dates like amber and eat the palm's crown, and both give headaches.

**A place of the dataset?** No.

**The text's figures.** Three stages from here to the wall of Media (2.4.7). These villages are the start of those stages, so 0 on the counted stages. The leg as drawn starts at the battlefield, and the current 0.1 marks "near the start".

**Commentators and gazetteers.** Ainsworth p. 105 discusses palm wine and the pith with no place. Rennell pp. 90 and 117-118 calls them the "provision villages" and discusses palm wine, with no place. In his chain on p. 91 they lie 12 parasangs north-west of the wall: north of the battle camp, not on the dataset's leg. There is no gazetteer entry.

**Proposal.** Stays as it is.

**For the owner:** decline.

### <a id="ii12"></a>II.12 Tissaphernes's embassy and the truce oaths (`tissaphernes-embassy-truce`)

**Now:** `at` {"leg": 29, "fraction": 0.1}, `low`. In the provision villages, during the three-day halt.

**What the text says.** At 2.3.17 the army stays three days in these villages. Tissaphernes comes with the king's brother-in-law, speaks, and Clearchus answers. At 2.3.23 Tissaphernes returns on the third day and oaths are sworn for a market and safe passage.

**A place of the dataset?** No. It is the same villages as II.11.

**The text's figures.** A halt, so no share.

**Commentators and gazetteers.** Ainsworth p. 106 says "in the date-grove" at these villages. Rennell p. 90 has the same villages. Neither names them.

**Proposal.** Stays as it is.

**For the owner:** decline.

### <a id="ii13"></a>II.13 Twenty days waiting for Tissaphernes (`twenty-days-waiting`)

**Now:** `at` {"leg": 29, "fraction": 0.1}, `low`. The same villages; the Greeks and Ariaeus camp side by side for more than twenty days.

**What the text says.** From 2.4.1 to Clearchus's speech ending under 2.4.7, the Greeks and Ariaeus wait more than twenty days, "encamped close to one another". The text does not say they moved.

**A place of the dataset?** No.

**The text's figures.** A halt.

**Commentators and gazetteers.** Rennell p. 90: "In and about these villages they were detained 26 days". Ainsworth pp. 106-107 also keeps them at the villages. Paradeisopoulos 2014 p. 245 counts the twenty days with no place.

**Proposal.** Stays as it is. Rennell confirms the note's "same villages".

**For the owner:** decline.

### <a id="ii14"></a>II.14 The march north begins, camps a parasang apart (`march-begins-a-parasang-apart`)

**Now:** `at` {"leg": 29, "fraction": 0.5}, `medium`. Three stages from the villages of the truce to the wall; the separate camps continue.

**What the text says.** Under 2.4.7 Tissaphernes returns with Orontas and his bride, and the journey begins. The Greeks march apart with guides and camp "a parasang apart, or rather less", with brawls over wood and grass. Three stages bring them to the wall of Media.

**A place of the dataset?** No.

**The text's figures.** The episode covers the three stages. Measured from the villages (0.1) to the wall (1.0), its middle is about 0.55, which makes no real difference to 0.5.

**Commentators and gazetteers.** Ainsworth p. 107 gives the camps as "three miles or less" apart. On p. 108 he believes Tissaphernes led them three days, about 36 miles, by Sifeirah and then turned through the wall. Sifeirah is his Sipphara of Ptolemy (p. 82). The obvious gazetteer match is Pleiades 894089 Sippar (name Sipphara, less-certain), 33.060 N 44.254 E, precise. But Ainsworth puts his Sifeirah at the wall's south-western end, 4 miles below Pylae, which he sets 14 miles above Falluja (pp. 81-82). The lookup would contradict his own geography, so it cannot be used. Rennell p. 90 counts the march as 3 × 4 parasangs, south-east.

**Proposal.** Stays as it is.

**For the owner:** decline.

### <a id="ii16"></a>II.16 The Tigris canals and the bridge of seven boats (`canals-and-the-boat-bridge`)

**Now:** `at` {"leg": 30, "fraction": 0.5}, `medium`. "The two canals are crossed in the two stages between the wall and the Tigris, one on each day's march."

**What the text says.** Under 2.4.7, from the wall the army marches two stages, eight parasangs, and crosses two canals: the first by a bridge, the other by seven boats. Both issue from the Tigris and feed trenches that dwindle to runnels. Then the army reaches the Tigris. The text does not say which day each canal was crossed.

**A place of the dataset?** No.

**The text's figures.** Two canals in two stages, with no order by day. The midpoint stands for both. The note's "one on each day's march" is not in the text.

**Commentators and gazetteers.** Ainsworth pp. 110-111 lists the old canals drawn from the Tigris above Sitace: the Nahr Dijeil, the Shat Eidha (the old bed of the Tigris) and the Ishakli. He does not say which two the army crossed. Rennell pp. 95-96 says the two canals were drawn from the Tigris for irrigation, with a third at Sitace itself. On p. 97 he identifies the canal below Sitace with the Sarsar of the caliphs, which is not one of these two. No gazetteer entry: Pleiades' Nahrawān Canal (895436) is east of the Tigris and rough.

**Proposal.** `at` and `confidence` unchanged. `location_note`: "In the two stages, eight parasangs, between the wall of Media and the Tigris the army crossed two canals drawn from the Tigris, one by a bridge, one by seven boats; the text does not say on which day, so the midpoint stands for both. Ainsworth lists the old Tigris canals above Sitace (Dujail, the Shatt Eidha, the Ishakli) without choosing; nobody places the crossings."

**For the owner:** approve. It corrects a claim the text does not make.

### <a id="ii24"></a>II.24 The generals beheaded, and Xenophon's portraits of them (`obituaries-of-the-generals`)

**Now:** `at` null, `low`. Character sketches, not events of the march.

**What the text says.** At 2.6.1 the seized generals are "taken up to the king and there decapitated". Portraits of Clearchus, Proxenus, Menon, Agias and Socrates follow (2.6.1 to 2.6.29). The text does not name where the king was.

**A place of the dataset?** Possibly the region Babylonia, but only on Ainsworth's word (below).

**The text's figures.** None.

**Commentators and gazetteers.** Ainsworth p. 122 says the generals "were taken to Babylonia to the king", which is his gloss with no argument. Paradeisopoulos 2013 p. 646 n. 4 mentions, in passing and after Ctesias, Clearchus's imprisonment at Susa. The two disagree, and neither is an identification of the place of execution.

**Proposal.** Stays as it is. An owner who wants it could have `{"region": "babylonia"}`, `low`, on Ainsworth p. 122. I do not recommend it: the episode is mostly portraits, and the one source is a passing gloss contradicted by another.

**For the owner:** decline.

## Book III

### <a id="iii7"></a>III.7 The crossing of the Zapatas and Mithridates' first attack (`zapatas-crossing-first-skirmish`)

**Now:** `at` {"leg": 37, "fraction": 0.03}, `medium`. The note says: crossed in square, attacked before going far, about three miles to the villages, and the leg is long because the Zapatas stands on the Lesser Zab.

**What the text says.** Under 3.3.3, after breakfast the army crosses the Zapatas in order, with the baggage in the middle. It "had not advanced far" when Mithridates comes with about 200 horse and twice as many archers and slingers. The rearguard cannot reply, and Xenophon's charge catches no one. Under 3.3.10, the army makes "not much more than three miles" that day and reaches the villages late in the afternoon. This is the first of the two marching days of leg 37; the second follows a day of rest (3.4.1, 3.4.3).

**A place of the dataset?** Yes. The text names the Zapatas for the crossing, and the whole skirmish happens inside the day's short advance. The project already places river crossings at the river and rates them high: II.18 at the Tigris, IV.5 at the Centrites. Six episodes already stand at `zapatas_river` (II.22, II.23, III.2 to III.6).

**The text's figures.** The day was 25 stadia (Ainsworth p. 135, Rennell p. 141), or 4.7 km at 188 m a stadion. That is 0.047 of the 99.6 km leg, so the attack lies between 0 and 0.05, and 0.03 is fair if the episode stays on the leg. Under b1 the leg is 12.3 km, and 4.7 km becomes 0.38 of it, so the attack would sit near 0.2. The place form needs no change: it follows the point.

**Commentators and gazetteers.** Ainsworth p. 134 says the crossing was a ford, the only one being above the ferry at Kelek, which is in no gazetteer. Rennell p. 141 puts the crossing at the camp near the confluence, fordable in late October. The confluence that both readings use as a waypoint falls at 0.878 of the drawn leg 37, 0.9 km off the line. That is the b1 conflict, not a matter for this episode.

**Proposal.** `at`: {"place": "zapatas_river"}, `confidence`: `high`, `location_note`: "The text names the Zapatas for the crossing, made in square with the baggage in the middle, and Mithridates attacks before the army has gone far. The whole skirmish lies within the twenty-five stadia (a little over three miles) made that day to the villages, so at the map's scale the episode stands at the river. The dataset's Zapatas point is on the Lesser Zab, where both commentators read the Great Zab; the place marker's own confidence says how far to trust it."

**For the owner:** approve. The text names the river for the crossing, and II.18 and IV.5 are the precedent. If you read the episode as the attack rather than the crossing, it stays at 0.03 `medium` (about 0.2 under b1).

### <a id="iii8"></a>III.8 The Rhodian slingers and the fifty horse (`rhodian-slingers-and-cavalry-raised`)

**Now:** `at` {"leg": 37, "fraction": 0.05}, `medium`. The note puts it that evening in the villages a little over three miles beyond the Zapatas.

**What the text says.** Under 3.3.10, in the villages reached late that afternoon, Cheirisophus and the eldest generals blame Xenophon's sally. He accepts the blame and proposes slingers and cavalry. Under 3.3.18, 200 slingers are enrolled that night and 50 horse pass muster the next day, under Lycius. The next day is the halt of 3.4.1, in the same villages.

**A place of the dataset?** No. The villages are not named.

**The text's figures.** 25 stadia is 4.7 km, and 4.7 / 99.6 = 0.047, so 0.05 is right. Under b1 it would be 4.7 / 12.3 = 0.38.

**Commentators and gazetteers.** Ainsworth p. 135 puts the villages two and a half miles from the ferry, between it and the Khazir (Gomar-su). He gives no coordinate, and Kelek is in no gazetteer. Rennell p. 141 gives the same 25 stadia and says the villages were chosen for provisions; p. 144 has the new corps formed during the halt. Paradeisopoulos 2014 p. 245 (Table 3) and 2013 p. 681 (Table 5) give one day of march (one parasang) and one of rest, and no place.

**Proposal.** Stays as it is. The fraction is the text's figure. Under b1 it becomes 0.38, and the note's wording still holds.

**For the owner:** decline. The current fraction already equals the text's 25 stadia.

### <a id="iii9"></a>III.9 Mithridates routed at the ravine (`ravine-fight-mithridates-routed`)

**Now:** `at` {"leg": 37, "fraction": 0.2}, `low`. The note: early on the second marching day, but the Lesser-Zab leg makes the fraction rough.

**What the text says.** Under 3.4.1, after the day's halt the army starts earlier than usual because it has a ravine to cross. Once across, Mithridates appears with a thousand horse and four thousand archers and slingers. When the Greeks are "about a mile" beyond the ravine, he crosses too. Under 3.4.3, at the bugle the detailed troops and the new cavalry charge, the enemy flees to the ravine, and eighteen horsemen are taken there. The rest of the day brings the army to the Tigris at Larisa.

**A place of the dataset?** No. Larisa is where that day ends, not where the fight was.

**The text's figures.** The first day was 25 stadia (0.047). The ravine is the first obstacle of the second day, and the fight is 8 stadia (1.5 km; Ainsworth p. 136) beyond it. On the drawn line the second day holds 94.9 km, which no army marches in a day; that is the Lesser-Zab artefact. So "early" can only mean a short step past the villages, about 0.08 to 0.1. The current 0.2 is 15 km into the day. Under b1 it would be 0.38 plus a few kilometres, about 0.5.

**Commentators and gazetteers.** Ainsworth pp. 135-136 identifies the ravine as the Khazir (Gomar-su), the Bumadus. On p. 137 he says the Bumadus is nowhere less than 12 miles from the Tigris, about 10 miles from Nimrud. Pleiades 874406, "Boumelos? (river)" (names Bumodus, Boumelos), has its representative point at 36.5385 N 43.5768 E, `precise`. That is a point on the river, not a crossing, and it lies 42.8 km from the drawn line (leg 38). Ainsworth's 10 miles cannot be carried onto leg 37, either now or under b1, because the b1 leg is 12.3 km long and his ford is 40 miles up the Great Zab. Rennell pp. 144-145 does not give the second march's length (perhaps 4 parasangs, he thinks) and names no ravine. Paradeisopoulos 2014 p. 245 gives one day.

**Proposal.** `at`: {"leg": 37, "fraction": 0.1}, `confidence`: `low`, `location_note`: "After a day's halt in the villages the army sets out early because of a ravine, the first obstacle of the second march; Mithridates attacks about eight stadia beyond it and is routed back into it, and the rest of the day brings the army to the Tigris at Larisa. The first day was twenty-five stadia, so the fight lies just past the villages, early on the second day. The dataset's Zapatas on the Lesser Zab makes that day far too long, so the share is rough. Ainsworth reads the ravine as the Khazir (Bumadus)."

**For the owner:** approve. The text says "early", and 0.2 is not early.

### <a id="iii12"></a>III.12 Tissaphernes' host outranged by the Rhodian slingers (`tissaphernes-outranged`)

**Now:** `at` {"leg": 39, "fraction": 0.08}, `medium`. The note: the single four-parasang stage beyond Mespila, as the leg's opening tenth.

**What the text says.** Under 3.4.10, the army marches one stage of four parasangs. While still on it, Tissaphernes appears with his own cavalry, Orontas' force, Cyrus's Asiatics and the king's brother's troops. He only skirmishes, the Rhodians and archers outrange his men, and they follow at a distance for the rest of the day. Under 3.4.16, the Cretans reuse the Persian arrows, bowstrings and lead are found in the villages, and the army camps there.

The days of leg 39, which this entry and the ones after it use, with the section in force for each:

| Day | What happens | Section |
| --- | --- | --- |
| D1 | one stage of 4 parasangs | 3.4.10 |
| D2 | halt | 3.4.16 |
| D3-D6 | four stages through the plain | 3.4.16, 3.4.21 |
| D7 | the fifth stage after the halt, not completed: the hillocks and the palace villages | 3.4.21, 3.4.26 |
| D8-D10 | halt | 3.4.26 |
| D11 | the first village, then 60 stadia by night | 3.4.26, 3.4.34 |
| D12-D13 | the enemy not seen | 3.4.34 |
| D14 | the spur, then the plain villages | 3.4.34 to 3.5.1 |
| D15 | back to the unburnt villages | 3.5.12 |
| night D15-D16 | across the plain to the mountains | 4.1.1 |

Paradeisopoulos 2013 pp. 681-682 (Table 5) counts the same days, but adds a rest day after the village stand that I do not find in the text.

**A place of the dataset?** No.

**The text's figures.** Four parasangs at 5.63 km is 22.5 km, so the stage runs from 0 to 0.142. Tissaphernes comes mid-stage, about 0.07. The current 0.08 (the middle of the first of five stathmoi up to the marker at 0.81) agrees.

**Commentators and gazetteers.** Ainsworth p. 141 says the stage ended at villages now represented by Tel Keif, which is in neither Natural Earth nor Pleiades. Rennell p. 145 describes the same day (his fourth from the Zabatus) and the Rhodians' leaden bullets, and names no place. Paradeisopoulos 2014 p. 245 gives 4 parasangs and one day.

**Proposal.** Stays as it is. Under b3 it is about 0.06.

**For the owner:** decline. The current fraction already sits in the middle of the text's stage.

### <a id="iii13"></a>III.13 The marching square reformed with six companies (`square-reformed-six-companies`)

**Now:** `at` {"leg": 39, "fraction": 0.3}, `low`. The note: somewhere in the four stages through the plain, with no single point.

**What the text says.** Under 3.4.16, there is a day of rest, and on the day after the march goes on through the plain with Tissaphernes following. "And now" the Greeks find the defect of the square at bridges, narrows and hills. The generals form six companies of a hundred, and under 3.4.21 the companies drill. "In this way they advanced four stages." So the defect is met, and the cure made, on D3, the first of the four stages. The six companies then serve through all four.

**A place of the dataset?** No.

**The text's figures.** The anchors on the drawn line are three. D1 ends at 0.142 (the text's four parasangs). The palace villages (Zakho, see III.14) stand at 0.603. That leaves 73.4 km for D3 to D7, about 14.7 km a day; Ainsworth p. 143 also makes Tel Keif to Zakhu five days. So the four stages run from 0.142 to 0.511, and the current 0.3 is near their middle (0.33). D3 runs from 0.142 to 0.234. The moment the text narrates falls on D3, and its camp is at 0.23.

**Commentators and gazetteers.** Rennell pp. 146-147 puts the remedy "in this camp", the camp of the first march after the halt. He suspects that camp was Nineveh, through a transposition he argues, which is not the dataset's order, so he supports the day and not a place. Ainsworth p. 142 describes the formation and the four marches, with no place. Paradeisopoulos gives days only.

**Proposal.** `at`: {"leg": 39, "fraction": 0.23}, `confidence`: `low`, `location_note`: "The defect of the square is met on the first march after the day of rest, the first of the four stages through the plain of the Tigris, and the six companies are formed then and used for all four (Rennell too puts the remedy in that day's camp). By the text's four parasangs for the first stage, and five days from its villages to the palace villages, that camp falls about a quarter of the way along the drawn line. The text names no place." Under b3 it is about 0.18.

**For the owner:** approve. The text dates the episode to D3. `medium` would be defensible on Rennell p. 147, but I kept `low`.

### <a id="iii14"></a>III.14 The fight on the hillocks below the mountains (`fight-on-the-hillocks`)

**Now:** `at` {"leg": 39, "fraction": 0.5}, `medium`. The note: the fifth stage from Mespila, about the middle of the stretch.

**What the text says.** Under 3.4.21, after four stages and before the fifth is complete, the army sees a palace with villages. The road crosses high hillocks, a spur of the range, under which the village lies. On the first crest the enemy shoots down on them and drives the light troops in. Under 3.4.26, pursuit is useless, and the same happens at the second hill. At the third, peltasts from the right flank take the mountain, and the army moves on in two divisions to the villages. Eight surgeons are appointed, and there is a three days' halt. The day is the fifth stage after the halt, the sixth from Mespila.

**A place of the dataset?** No. The palace is not named.

**The text's figures.** Day 7 runs from 0.511 to 0.603 on the drawn line. Rennell (pp. 150, 164) allows two parasangs to the foot of the hills and two after them. Ainsworth p. 143 gives four to five hours over three ranges, with Zakhu immediately beyond. So the fight sits in the second half of D7, at about 0.56.

**Commentators and gazetteers.** Ainsworth pp. 143-144: the hillocks are the Cha Spi (Jebel Abyadh), the "white hills", in three ranges. The palace is Zakhu, a castle on a rock island in the Khabur with villages round it, and the three days are spent there (pp. 144-145). Rennell pp. 149-158: the hills of Zaco, a ridge thrown out from the Carduchian mountains. The village under it is Assee, at its southern foot (p. 155 note, p. 157 note), and the halt villages are on the slope over Zaco (p. 158). Natural Earth's "Zakho" (Iraq), at 37.1445 N 42.6872 E, is already a waypoint for both authors (gazetteer method). It falls at 0.603, 6.0 km off the line. The hills have no coordinate; on the line they lie just before it.

**Proposal.** `at`: {"leg": 39, "fraction": 0.56}, `confidence`: `medium`, `location_note`: "On the fifth stage after the day of rest (the sixth from Mespila) the road leaves the plain over hillocks, a spur of the range, before the palace and its villages. Ainsworth and Rennell both read the hills as the ridge just south of Zakho and the palace villages as Zakho, which stands about 0.6 of the way along the drawn line. The fight on the three hillocks fills the second half of that day's march, a little short of it. The wounded then rest three days in the villages." Under b3 it is about 0.44.

**For the owner:** approve. Two commentators name Zakho, and the gazetteer point lies 6 km from the line.

### <a id="iii15"></a>III.15 The stand in the village and the night march (`village-stand-and-night-march`)

**Now:** `at` {"leg": 39, "fraction": 0.58}, `medium`. That is before Zakho (0.603), the palace villages the army has just left, so it is out of order.

**What the text says.** Under 3.4.26, after three days' halt (wheat, wine and barley of the satrap), on the fourth day the army descends into the plain. When Tissaphernes overtakes it, it camps in the first village and fights better from a fixed base. Under 3.4.34, the Persians always camp far off for fear of a night attack, with their horses hobbled. When they leave at dusk, the Greeks march off "seven and a half miles" (60 stadia, Ainsworth p. 145), and the enemy is not seen the next day or the third.

**A place of the dataset?** No.

**The text's figures.** For the stretch from Zakho to the plain villages (D11 to D14) the text gives only the 60 stadia. Ainsworth (pp. 145-146) has about 12 miles on D11, of which the night march is six, and about 9 miles on each of D12 and D13. Rennell (p. 164) has 5 parasangs on D11 with the night march, 9 for D12 and D13 together, and 4 on D14. The first village comes at about 0.15 of that stretch and the night camp at about 0.3. Mapped from Zakho (0.603) to the plain villages (0.80), the village falls at about 0.63 and the night camp at about 0.66.

**Commentators and gazetteers.** Ainsworth p. 145 says "descended upon the plain" does not quite fit Zakhu but there is no other site. On p. 146 he puts the night camp about 12 miles on, short of the Chaldean village of Tel Kobbin, which is in no gazetteer. Rennell pp. 160-161 describes a short eleventh march to the first villages of the plain, then the stolen march of about 6 miles. Paradeisopoulos 2013 p. 681 gives one day.

**Proposal.** `at`: {"leg": 39, "fraction": 0.63}, `confidence`: `medium`, `location_note`: "After three days in the palace villages (Zakho for Ainsworth and Rennell) the army goes down into the plain, and when Tissaphernes overtakes it, it holds the first village it reaches. When the Persians draw off for the night it marches on sixty stadia in the dark. Both commentators put the village a short way beyond Zakho on the plain toward the Tigris, and the night camp about twelve miles from it. The share is a day count between Zakho and the plain villages below the Carduchian mountains." Under b3 it is about 0.50.

**For the owner:** approve. It fixes the order: the stand comes after the palace villages.

### <a id="iii16"></a>III.16 The race for the summit and Soteridas' shield (`race-for-the-summit`)

**Now:** `at` {"leg": 39, "fraction": 0.72}, `medium`. The note: on the fourth day after the night march, the last fight before the plain where the Carduchian road is chosen.

**What the text says.** Under 3.4.34, the enemy does not appear the next day or the third. On the fourth day (D14, counting the day of the stand) it holds, after a night march, a narrow spur on the right above the descent into the plain. Under 3.4.39, Xenophon sees the peak above the army with an approach to that crest, and takes the front light troops and Cheirisophus' three hundred. Under 3.4.47, he takes Soteridas' shield, and they win the summit first. Under 3.5.1, the enemy flees, Tissaphernes and Ariaeus turn off by another road, and the main body goes down into the plain villages in the afternoon.

**A place of the dataset?** No.

**The text's figures.** D14 is the last forward march, and the summit comes late in it, just before the plain villages. By either commentator's day lengths that is about 0.9 of the stretch from Zakho, which gives 0.78.

**Commentators and gazetteers.** Ainsworth p. 146: the eminence is the last of a series of hills beginning at the castle of Rabdhi, and it overlooks villages along the Tigris south of Jezireh. Pleiades 874663 Rhabdion (Hatem Tai Kale, 37.2221 N 41.6091 E) and 874665 Romaion Agros (the plain beneath it) both lie west of the Tigris, 63 km from the line, while the army marched on the east bank, so neither is usable. Rennell pp. 166-167: the eminence is another projection of the great mountains, and the plain beyond it lies just below where they close on the Tigris. On p. 304 he says this hill, together with the overhanging cliffs, marks the place of ascent, which he puts about 11 geographical miles above Jezirah. That point is already a waypoint (37.4216 N 42.032 E, from his own figures). It falls at 0.952 on leg 39, 20.5 km off the line, past the Carduchi marker, so it cannot be carried as a fraction before 0.81 (the structural point).

**Proposal.** `at`: {"leg": 39, "fraction": 0.78}, `confidence`: `medium`, `location_note`: "On the fourth day from the village stand the enemy holds a spur above the descent into the plain of the Tigris. Xenophon's picked men win the peak above it, and the army goes down to the plain villages that afternoon. Ainsworth puts the spur south of Jezireh (Cizre) and Rennell next to the cliffs where the ascent began, both further up the river than the drawn line goes before it enters the Carduchian mountains. So the share is a day count: the end of the last forward march, just short of the plain villages." Under b3 it is about 0.62.

**For the owner:** approve. It keeps the episode just before the plain villages; the text's order puts it after the two unseen days.

### <a id="iii17"></a>III.17 Tissaphernes burns the villages of the plain (`burning-of-the-tigris-villages`)

**Now:** `at` {"leg": 39, "fraction": 0.75}, `medium`. The note: in the rich plain of the Tigris below the spur, on the afternoon of the summit race.

**What the text says.** Under 3.5.1, the main body camps in a village full of goods, one of many in "this plain of the Tigris". In the afternoon the enemy cuts down scattered foragers, herds are caught while being taken across the river, and Tissaphernes begins burning the villages. Under 3.5.4, Xenophon says the burning admits the land is the Greeks', and Cheirisophus would burn too.

**A place of the dataset?** No. The `tigris` place is the river's point at the Sittace crossing, not this plain.

**The text's figures.** This is the end of D14, the last forward camp. The retraced day and the night crossing of a plain "of no great breadth" (Rennell p. 171) follow before the mountains (the marker at 0.81), so 0.80.

**Commentators and gazetteers.** Ainsworth p. 148 says the plain is the district around Jezireh ibn 'Omar, the Romans' Bezabde. Pleiades 874296, "Ad flumen Tigrim" (its Barrington note and associated modern name: Cizre), lies at 37.3251 N 42.1910 E, `precise` (gazetteer, the modern name Ainsworth gives). It falls at 0.878 on leg 39, 11.0 km off the line. Pleiades 874402 Bezabde/Zabdaion Chorion, at 37.4023 N 42.0659 E, falls at 0.933, 18.5 km off; the gazetteer separates it from Cizre. Rennell (pp. 164-167) puts the thirteenth camp nearly opposite Jezirah and the fourteenth about 9 geographical miles above it, below the cliffs. Both readings fall past the marker on the drawn line.

**Proposal.** `at`: {"leg": 39, "fraction": 0.80}, `confidence`: `medium`, `location_note`: "In the villages of the plain of the Tigris where the army camps after the summit race, the last camp before the ascent into the Carduchian mountains. Ainsworth puts the plain around Jezireh (Cizre); Rennell puts it a few miles above. Both are further up the river than the drawn line goes before it turns into the mountains, so the share is the last forward camp, just short of the Carduchian entry." Under b3 it is about 0.64.

Question for the owner: III.17 and III.18 could instead carry {"point": [42.191, 37.3251], "source": "Ainsworth 1844", "page": "148", "gazetteer": "Pleiades 874296 (modern Cizre)"}. I recommend against it. Ainsworth gives a district, not a point; Rennell puts the camp further up; and the point would sit beyond the line's Carduchian entry.

**For the owner:** approve.

### <a id="iii18"></a>III.18 The Rhodian's bridge of inflated skins (`rhodian-skin-bridge`)

**Now:** `at` {"leg": 39, "fraction": 0.75}, `medium`. The note: the same villages, between high mountains and a river too deep to sound.

**What the text says.** Under 3.5.4, back at the villages the generals and officers meet in despondency, with very high mountains on one side and on the other a river they cannot sound with their spears. A Rhodian offers to carry four thousand hoplites at a time on two thousand inflated skins, anchored with stones and covered with wood and earth, for a talent. Under 3.5.12, the plan is refused because masses of cavalry hold the far bank.

**A place of the dataset?** No. It happens in the same villages as III.17.

**The text's figures.** The same camp as III.17, at the end of D14: 0.80.

**Commentators and gazetteers.** Ainsworth p. 148 places it in the same plain near Jezireh and notes that inflated skins are still used for rafts on the Tigris and Euphrates. Rennell pp. 167-168 places it where the cliffs stopped the march. He calls the scheme practicable but unsafe with the enemy's horse on the far bank. The same gazetteer points and the same structural limits apply as in III.17.

**Proposal.** `at`: {"leg": 39, "fraction": 0.80}, `confidence`: `medium`, `location_note`: "In the same villages of the plain of the Tigris as the burning, the last camp before the ascent, where the army is hemmed between very high mountains and a river too deep to sound. Ainsworth puts the plain around Jezireh (Cizre); Rennell puts it a few miles above, where the cliffs close on the river. Both are beyond where the drawn line turns into the Carduchian mountains, so the share is the last forward camp, just short of the Carduchian entry." Under b3 it is about 0.64.

**For the owner:** approve.

### <a id="iii19"></a>III.19 The prisoners questioned and the Carduchian road chosen (`council-of-the-four-roads`)

**Now:** `at` {"leg": 39, "fraction": 0.7}, `medium`. The note says the army retraces "a day's march" toward Babylon, which puts the episode before the summit (0.72) on purpose.

**What the text says.** Under 3.5.12, the next day the army turns back toward Babylon to the unburnt villages and fires those it leaves, while the enemy watches. The prisoners are questioned: south lies the road to Babylon and Media, east to Susa and Ecbatana, west across the river to Lydia and Ionia, and north through the mountains to the Carduchians. Under 3.5.17, the generals choose the hills, aiming for Armenia under Orontas, sacrifice, and order all to be ready after supper. Under 4.1.1, in the last watch the army crosses the plain in darkness and reaches the mountains at daybreak.

**A place of the dataset?** No.

**The text's figures.** The text gives no length for the retrace. Rennell (p. 170 note) says it must have been "very short", by a track further inland. Ainsworth (pp. 148-149) has the army go a short way up the vale of Mar Yuhannah, by the Chaldean villages with Mansuriyeh on the Tigris; neither name is in a gazetteer. The night crossing to the mountains was short too (Rennell p. 171). So the unburnt villages are in the same plain, a little back from the plain villages and below the spur, not beyond it. That puts them at 0.79, still before III.17 and III.18, which keeps the retraced step. The current 0.70 is a full day back and behind the summit, which neither the text nor the commentators support.

**Commentators and gazetteers.** As above. Paradeisopoulos 2013 p. 682 and 2014 p. 245 give one day "in the plain near the Tigris" before the mountains, and no place.

**Proposal.** `at`: {"leg": 39, "fraction": 0.79}, `confidence`: `medium`, `location_note`: "The day after the burning the army turns back toward Babylon to unburnt villages in the same plain, firing those it leaves. There the prisoners are questioned and the road through the Carduchian mountains chosen, and that night the army crosses the plain to the mountains. The text gives no distance; Rennell calls the move very short and Ainsworth a short way up a side valley. So the share sits just behind the plain villages, below the spur." Under b3 it is about 0.63.

**For the owner:** approve. III.19 still sits before III.17 and III.18 for the retrace, but now after III.16.

## Book IV

IV.3, IV.25 and IV.18 are above, with the owner's examples.

### <a id="iv1"></a>IV.1 Night ascent into the Carduchian mountains (`carduchia-night-ascent`)

**Now:** `at` {"leg": 39, "fraction": 0.82}, `low`. The note calls this the start of the seven mountain days, "about the fifth of twelve stathmoi", and puts it after the marker at 0.81.

**What the text says.** The army crosses the valley in the last watch and reaches the mountains at daybreak. Cheirisophus takes the summit unseen, and the army goes down into villages "in the hollows and recesses". Because the road is narrow, the whole day goes on the ascent and descent, and the rearmost come in after dark under attack. The army bivouacs there. At dawn the generals decide, in the same villages, to shed baggage animals and captives, and enforce it at a narrow place on the march (4.1.1, 4.1.6, 4.1.13). This is day 1 of the seven (4.3.1).

**A place of the dataset?** No. The villages are unnamed.

**The text's figures.** Leg 39 has 12 stathmoi in the text (1 at 3.4.10, 4 at 3.4.21, 7 at 4.3.1). The ascent therefore begins the sixth stathmos, not "the fifth". As a share of the count that would be 5/12 = 0.42, but the drawn line does not follow the count: the five plain stathmoi take 0.81 of its length. On the drawn line the first villages, where most of this episode happens, stand at the end of day 1: 0.810 + 0.027 = **0.837**. If the ascent is counted separately from the seven days (Paradeisopoulos 2014, Table 3, p. 245: 1 day "on the mountains" plus 7 "in the land"), the figure is 0.834. Either way the answer is 0.84. Under b3 (leg 202.0 km, the seven days over 69.7 km, marker at 0.655) it would be **0.70**.

**Commentators and gazetteers.**
- **Ainsworth** pp. 152-153: the entry is where the Jebel Judi comes down to the Tigris. pp. 154-155: the villages in the recesses are Fenik and the glen of Keli, the Phoenica of Ammianus. p. 156: the first castle of Phoenica is 2½ hours' ride up the bank from Mansuriyeh.
- **Pleiades 874648 "Pinaka/Phaenica"**, 37.4453 N, 42.0525 E, `precise`, is the gazetteer entry for the name Ainsworth gives. it projects onto the drawn line at fraction 0.963 of leg 39, 17.9 km off the line. The drawn line climbs over the Judi massif east of Cizre: Pleiades 471828778 "Mount Judi" is at 0.849, 5.1 km off. It never passes Fenik.
- **Rennell** p. 304: the ascent is about 11 G. miles above Jezirah. That waypoint is 3 km from Pleiades' Phaenica, which lies 19.6 km up the Tigris stem from Cizre, so the two authors agree.
- **Paradeisopoulos** 2013 Table 6, p. 683: dates the ascent to 30 Jan 400 and names no spot.

**Proposal.** `at` {"leg": 39, "fraction": 0.84}, `low`. `location_note`: "The valley crossed in the last watch, the summit reached unseen at daybreak, and the first Carduchian villages in the hollows reached only at dark, the whole day spent going up and down; there the rearmost are attacked, and next morning baggage and captives are shed (4.1.1-13). The end of the first of the seven days of 4.3.1, measured from the Carduchi marker (0.81) to the river, a seventh each: 0.81 + 0.19/7. Ainsworth puts the entry where the Jebel Judi meets the Tigris and the villages at Fenik, Phoenica, which lies off the drawn line."

Question for the owner: if a point form is adopted, IV.1 is the one episode in this set with a gazetteer point for a commentator's identification (Pleiades 874648, Ainsworth pp. 154-155). On the present line that point is 18 km off, and its nearest point on the line comes after the col, so I would record it but not use it now.

**For the owner:** approve. The fraction moves from mid-ascent to the villages, and the "fifth of twelve" wording is corrected.

### <a id="iv2"></a>IV.2 The storm day: two men lost and a guide extracted (`carduchia-storm-day-prisoners`)

**Now:** `at` {"leg": 39, "fraction": 0.85}, `low`. The note calls it "the second marching day in the mountains ... a little past the midpoint of the leg's twelve stathmoi".

**What the text says.** The text counts three days. Day 1 is the ascent to the villages (4.1.6). On day 2, after the morning council, "they contrived to get along", fighting and resting (4.1.13). Then "on the next day", day 3, comes the great storm: the enemy presses at every narrow place, Cheirisophus hurries, and Cleonymus and Basias are killed (4.1.13). At the halting-place below a single visible road held by the enemy, Xenophon reproaches Cheirisophus and the two prisoners are questioned (4.1.19).

**A place of the dataset?** No.

**The text's figures.** The storm is the third day, the eighth of twelve stathmoi. The note's "second day" and "a little past the midpoint" are both a day early, and the figure-share would not match the drawn share in any case. On the drawn line the storm march and the halt fall late in day 3, between 0.81 + 2 × 0.0271 = 0.864 and 0.891. I propose **0.88**, which comes to 0.87 if the ascent is counted separately (eighths). The current 0.85 is mid-day 2, the quiet day. Under b3 it would be **0.78**.

**Commentators and gazetteers.**
- **Ainsworth** p. 157: day 2 ran 7-8 geographical miles beyond Fenik, to the slopes near the castle of Konakti, with the narrow place at the ravine of the Zawiyah rivulet. pp. 157-158: the storm was on the ascent to the highlands of Finduk, past Konakti. pp. 158-159: the halt was at the Syrian villages of Kuwarro and Baravan, about seven miles on, overlooking the Tigris where the pass of Chelek shuts it in.
- None of these names (Konakti, Zawiyah, Finduk, Kuwarro, Baravan, Chelek) is in Pleiades or Natural Earth. I searched names.csv and ne_pop.
- **Rennell** pp. 194-198: names no spot.

**Proposal.** `at` {"leg": 39, "fraction": 0.88}, `low`. `location_note`: "The third day in the mountains, after the day of the ascent and a day of fighting and resting (4.1.6-13): the storm march with the enemy at every narrow place, Cleonymus and Basias killed, and at the halt below the pass Xenophon's reproach and the two prisoners questioned (4.1.13-19). Late in the third of the seven days of 4.3.1, measured from the Carduchi marker (0.81) to the river. Ainsworth puts the storm on the ascent to Finduk and the halt at the villages of Kuwarro and Baravan above the Tigris, in no gazetteer."

**For the owner:** approve. This corrects the day count (third, not second) and moves the fraction a day later.

### <a id="iv4"></a>IV.4 The last days in Carduchia: leapfrog and the great bows (`carduchian-archers-leapfrog`)

**Now:** `at` {"region": "carduchia"}, `low`. The note says the text gives no stage for these days, only the seven-day total, "so the region is the honest location".

**What the text says.** The next day the army sets off without a guide. The enemy holds every narrow place, and Xenophon and Cheirisophus free each other by climbing above the barricades. The Carduchian bows are nearly three cubits long, drawn with the left foot, and their arrows pierce shield and cuirass; the Cretans are of service (4.2.20, 4.2.28). Then "during this day" they bivouac in the villages above the plain of the Centrites (4.3.1).

So the text does locate it: on the march that ends at the Centrites villages, the last part of leg 39. What it leaves open is whether that is one day (as narrated) or days 5-7 (as the total requires). Rennell p. 194 counts five marches.

**A place of the dataset?** No. The `carduchia` label stands at 37.3 N, 43.4 E, about 90 km east of the drawn line. If this episode were ever drawn at the region, it would sit far from the road it happened on.

**The text's figures.** Days 5-7 are the last three-sevenths of the mountain stretch, 0.919 to 1.0, middle **0.96**. Counting the ascent separately gives 0.953. On the five-march reading this is the final day, which is the same stretch. Under b3 it would be **0.93**.

**Commentators and gazetteers.**
- **Ainsworth** pp. 165-166: beyond Chelek the road follows the river and "soon enters another pass commanded on both sides by overhanging heights", which he identifies with the van and rear relieving each other. p. 166: then the villages above the plain of the Centrites (Buhtan-chai), with the junction at Til. Chelek is in no gazetteer. Til is Pleiades 874778 "Tili", 37.7302 N 41.7786 E, `precise`, but that is the river junction, not this pass.
- **Rennell** p. 305: puts the wine-cistern valley one day's march short of the Centrites, which places the leapfrog on that last day.

**Proposal.** `at` {"leg": 39, "fraction": 0.96}, `low`. `location_note`: "From the wine-cistern villages the march goes on without a guide, every narrow place held, van and rear freeing each other in turn, the great bows piercing shield and cuirass (4.2.20-28), and that day ends in the villages above the plain of the Centrites (4.3.1). The text tells one day where its total is seven: the fifth to seventh days, the last three-sevenths of the stretch from the Carduchi marker (0.81) to the river, so 0.96. Ainsworth puts this pass on the Tigris between Chelek and the Botan, in no gazetteer."

**For the owner:** approve. Region becomes leg, the same rule as IV.1-IV.3; the confidence is unchanged and it is still not drawn.

### <a id="iv6"></a>IV.6 Past the sources of the Tigris (`tigris-sources-passed`)

**Now:** `at` {"leg": 40, "fraction": 0.5}, `low`. The note says fifteen of the leg's thirty parasangs, with the source unknown.

**What the text says.** From the ford, not less than five parasangs over rolling plain to a large village with the satrap's palace. From it, two stages (ten parasangs) "until they had surmounted the sources of the river Tigris", then three stages (fifteen parasangs) to the Teleboas (4.4.1).

**A place of the dataset?** No.

**The text's figures.** The current arithmetic, (5 + 10)/30 = 0.5, is right as a share of the whole leg. But the drawn line spends 0.36 of its length reaching the palace village, more than the text's 5/30 = 0.17, because the dataset's ford is 40 km south of the Botan. The palace village is sourced (Siirt, below), and the line passes 2.9 km from Siirt at fraction 0.362. Measuring the text's remaining figures from there gives 0.362 + (10/25) × 0.638 = **0.617**. Under b3 (leg 40 becomes 115.6 km, Siirt about 31 km from the new ford) it would be about 0.56, to be re-measured.

**Commentators and gazetteers.**
- **Ainsworth** p. 171: the palace village "would correspond with the position of the present Se'rt" (already a waypoint). pp. 171-172: the army did not take the Se'rt-Betlis road but went "nearly north" towards the Ali Tagh (Niphates), and thirty miles carried it beyond the headwaters of the Tigris tributaries. Taking those as geographical miles due north of Natural Earth "Siirt" gives fraction 0.694, 15.5 km off the line. That is only the text's ten parasangs in his units, so I do not propose it. (Pleiades 874622 "Niphates" at 38.19 N, 43.02 E is a range label far to the east and is not his Ali Tagh point.)
- **Paradeisopoulos** 2013 p. 655: the army passed near the sources of the East Tigris after ten parasangs, and he notes the Siirt-Bitlis gap of 99 km against Xenophon's figure. Table 6, p. 683, labels the stop "Sources of East Tigris (Bitlis)". Natural Earth "Bitlis" (Turkey), 38.394 N 42.123 E, is already a waypoint; it projects onto the drawn line at fraction 0.621, 29.7 km off the line. 2014 p. 231 names Siirt and Muş as the populated places passed.
- **Rennell** pp. 203-204: the head meant is "the remote eastern one, named Arzen". No point.

**Proposal.** `at` {"leg": 40, "fraction": 0.62}, `low`. `location_note`: "Two stages, ten parasangs, beyond the village with the satrap's palace, itself five parasangs from the ford, the army surmounts the sources of the Tigris, then marches three stages of fifteen parasangs to the Teleboas (4.4.1). Ainsworth and Paradeisopoulos take the palace village for Siirt, which the drawn line passes at 0.36; ten of the twenty-five parasangs beyond it give 0.62. Which source is meant is disputed: Paradeisopoulos names Bitlis, 30 km off the line, Ainsworth a march due north from Siirt."

**For the owner:** approve. The text's figures are measured from a sourced point the line actually passes. The confidence stays `low`.

### <a id="iv8"></a>IV.8 The first snow and Xenophon splitting wood (`first-snow-xenophon-splits-wood`)

**Now:** `at` {"leg": 41, "fraction": 0.5}, `medium`. The note says three stages, fifteen parasangs, beyond the Teleboas, at a palace ringed by villages: half the leg's thirty parasangs.

**What the text says.** From the Teleboas: three stages, fifteen parasangs, over plain, with Tiribazus following. A palace with villages full of supplies. Snow falls in the first night; the army billets in the villages, then regroups after reports of watchfires. In a second night the snow buries the men until Xenophon gets up and splits wood (4.4.5, 4.4.12). After the episodes of IV.9 come three desert stages, fifteen parasangs, to the Euphrates (4.5.1).

**A place of the dataset?** No.

**The text's figures.** 15/30 = 0.5 is right. The pass day (4.5.1) has no figure. If it is counted, as Rennell does with "one short march" of about 2 parasangs (pp. 208-209) and Ainsworth with 5-6 miles (p. 175), the palace comes to 15/32 = 0.47. That is too small a difference to act on. The drawn leg is only 59.1 km for 30 parasangs (flagged at 1.97 km a parasang), so 0.5 is a figure share on a compressed leg.

**Commentators and gazetteers.**
- **Ainsworth** p. 173: north-east up the plain of Mush, towards Perak or Lis north of lake Nazuk (already a note). None of these is in a gazetteer; I searched Nazik, Perak and Lis.
- **Rennell** pp. 215-216 and 306: the palace villages are Yezidkoi, "19 leagues to the S.E. of Khanoos; 17 to the N.W. of Malazkerd" (from Niebuhr's route, given in hours on p. 306). His league is undefined, and 36 units between Hınıs and Malazgirt cannot be squared with Malazgirt (Pleiades 733857263) on any scale, so no coordinate is derivable. Yezidkoi is in no gazetteer.
- **Paradeisopoulos** 2013 p. 657: the area of Hınıs, 1,700 m up, 97 km from Muş; the first snow is 16-19 Feb 400 (Table 6, p. 683). 2014 p. 231 also names Hınıs.
- **Hınıs is in neither gazetteer.** Natural Earth has no Hınıs, Hinis or Khinis. Pleiades' only hit, 641191183 "Ḫinis" (romanized Khinis, 36.760 N 43.420 E, TAVO index), is in northern Iraq and is not this place.
- Paradeisopoulos' 97 km from Muş is longer than the whole drawn leg 41 (59 km to the dataset's Euphrates point). His palace would therefore lie beyond the leg's end and cannot be expressed as a fraction of it.

**Proposal.** Stays as it is. Optionally the owner could append to the note: "Ainsworth seeks it towards Perak and Lis, Rennell at Yezidkoi, Paradeisopoulos near Hınıs; none is in a gazetteer."

**For the owner:** decline. The text's figure is the best there is; the sources name places but give no usable coordinate.

### <a id="iv9"></a>IV.9 Tiribazus' camp taken and the high pass crossed (`tiribazus-camp-and-the-pass`)

**Now:** `at` {"leg": 41, "fraction": 0.55}, `low`. The note says the camp was within a day's sortie of the palace villages at the leg's midpoint, and the pass just beyond.

**What the text says.**
- From the palace villages, Democrates' night patrol brings back a Persian. He says Tiribazus, with Chalybian and Taochian mercenaries, means to attack at the high pass, in the only defile (4.4.12).
- The army marches out with him as guide. Crossing the hills, the light troops rush the camp and take twenty horses and the tent with its silver-footed couches. The army is back in camp the same day (4.4.19).
- The next day the army crosses the high pass in deep snow with several guides, and gets into quarters beyond it (4.5.1).

**A place of the dataset?** No.

**The text's figures.** The pass is one march beyond the palace villages, before the three desert stages. With Rennell's 2 parasangs for that march (p. 209), the pass falls at 17/32 = 0.53, and the camp between the villages and the pass. The current 0.55 is within rounding of that, about 1 km on this 59 km leg.

**Commentators and gazetteers.**
- **Ainsworth** p. 175: "the mountains herein noticed I cannot assign an exact geographical position". The day's march "may not have exceeded five or six miles". Seiban Tagh (Süphan) is in the district, but it is not in either gazetteer.
- **Rennell** p. 306: Teribazus' camp is "at the small pass", beyond Yezidkoi, all within 40-50 miles. pp. 208-209: one short march, about 2 parasangs.
- **Paradeisopoulos** 2013 p. 658: the pass is "20 km to the north of Hınıs", with Köprüköy 73 km beyond. 2014 Table 3, p. 245: one day, 4.4.8-4.5.1. Hınıs is in no gazetteer (see IV.8), and on the dataset's leg this would lie beyond its end.

**Proposal.** Stays as it is. 0.53 would be equally defensible and is not worth a change.

One inconsistency for the owner, not a proposal: IV.8 is `medium` while IV.9, placed relative to it by the text ("the next day"), is `low`. Raising IV.9 would follow the scale ("on a known leg"), but no new source supports it, so I leave it.

**For the owner:** decline.

### <a id="iv11"></a>IV.11 The north wind, the sacrifice to Boreas and the night of fires (`boreas-and-the-night-of-fires`)

**Now:** `at` {"place": "armenian_snow_plain"}, `medium`. The last of three snow stages; the night of fires at its halting place, which is the dataset's stage.

**What the text says.** After the Euphrates the army marches three stages, fifteen parasangs, "through deep snow over a flat country". The last march goes into the north wind, a seer has Boreas sacrificed to, and thirty men die in six feet of snow (4.5.1). The whole night at that halting-place goes on kindling fires, and latecomers trade food for a place by them (4.5.1, 4.5.5). The next day's march starts from "these quarters" (4.5.5).

**A place of the dataset?** Yes. Stage 52 is the end of leg 42 (3 stages, 15 parasangs, 4.5.1), and leg 43 starts from it ("Leaving these quarters", 4.5.5). So the stage is exactly the halting-place of the night of fires, and the Boreas sacrifice belongs to the march that ends there. The place's own mention already paraphrases this episode. By the rule in DECISIONS ("an episode surely at Corsote is drawn at Corsote's reconstructed point") and the precedents of IV.10 at `euphrates_sources` and VII.5 at `thracian_villages_byzantium`, both descriptive stages drawn `high`, this is `high`. The plain's disputed position is the place marker's business (`coord_confidence: low`).

**The text's figures.** Not needed: the episode ends at the stage.

**Commentators and gazetteers.** Ainsworth pp. 176-177 counts three days and forty-five miles over a snow plain, then a fourth day to the villages, with the sacrifice to the north wind and the fathom of snow. He puts the stretch between Malazgirt and Khanus (already a note). Rennell p. 216 counts four snow marches, the north wind "on the 3d day", and the villages reached on the fourth. Paradeisopoulos 2013 p. 658 has three days, 15 parasangs, over a plain, which probably ended north-east of Erzurum. On p. 659 he calls it the plain of Erzurum (already a waypoint, 31 km from our point). There is no gazetteer entry for a halting place.

**Proposal.** `at` unchanged, `confidence`: `high`, `location_note`: "The last of three stages over flat country in deep snow beyond the Euphrates, into the north wind: a seer has Boreas appeased, thirty men die in six feet of snow, and at the halting place the whole night goes in kindling fires and bartering food for a place by them (4.5.1-5). The dataset's snow-plain stage is that halting place, the quarters the next day's march leaves (4.5.5). Where the plain lay is disputed (towards Khanus for Ainsworth, the plain of Erzurum for Paradeisopoulos); that is the place's own uncertainty."

**For the owner:** approve. This is the same footing as IV.10. Decline it if a descriptive stage should not count as "named".

### <a id="iv12"></a>IV.12 Bulimia on the snow march (`bulimia-in-the-snow`)

**Now:** `at` {"leg": 43, "fraction": 0.5}, `medium`. The whole of the one-stage march, so its middle.

**What the text says.** "the whole of the next day" over snow, with many men struck by hunger-faintness. Xenophon, in the rear, has the baggage train searched for food and doles it out, and the men get up and march on (4.5.5). The episode spans the day.

**A place of the dataset?** No. It happens between the snow-plain stage and the villages.

**The text's figures.** Leg 43 is one stathmos (4.5.5), drawn 30.6 km. The text gives no time of day, only that the march went on until dusk, so the midpoint stands for it. Leg 43 has no region markers.

**Commentators and gazetteers.** Ainsworth p. 177 names the "bulimy" in the course of the four snow marches, with no spot. Rennell pp. 216-217 and Paradeisopoulos 2013 p. 658 describe the day without placing anything on it. No gazetteer entry applies.

**Proposal.** Stays as it is.

**For the owner:** decline. Nothing locates it more finely than the day.

### <a id="iv13"></a>IV.13 Cheirisophus reaches the village at dusk (`village-of-the-water-carriers`)

**Now:** `at` {"place": "armenian_villages"}, `medium`. The first village of the cluster, which is the dataset's stage.

**What the text says.** About dusk Cheirisophus reaches a village and surprises women and girls fetching water at the fountain outside the stockade. The interpreters say "from the king to the satrap", and he quarters there while the rest spend the night out (4.5.5). Next morning the rear reaches "the village in which Cheirisophus was quartered". Cheirisophus "remained where he was" while the rest drew lots "for the villages in sight" (4.5.19).

**A place of the dataset?** Yes. Cheirisophus' village is one of the cluster, which is what `armenian_villages` stands for (stage 53, the end of leg 43; its mention cites 4.5.19-4.6.1). The episode happens at the cluster beyond doubt, and the night out of the rest is the episode's coda. Is `high` warranted when the text names no village? The dataset's stage exists for these very villages, as `thracian_villages_byzantium` (VII.5, `high`) does for the villages of Thrace. Rennell p. 217 and Paradeisopoulos p. 658 dispute the point (107.8 and 30.9 km from ours), and Ainsworth p. 177 has the villages about Khanus castle. That is the place's `coord_confidence: low`, not the episode's: DECISIONS separates the two ("The place's own confidence is the place marker's business").

**The text's figures.** Not needed.

**Commentators and gazetteers.** Ainsworth pp. 176-177: Cheirisophus "arrived first at the villages", with the satrap's palace about three miles off (Khanus Kal'eh-si, not in the gazetteers). Rennell p. 217: between Khanoos and Deli-baba (already a waypoint). Paradeisopoulos 2013 p. 658: the first village lies about 4 km beyond the head of the bivouac, with the cluster's centre 15 km west of Ilıca (already a waypoint). On p. 659 n. 55 he puts the satrap "a parasang away" at Erzurum (Karin) or Aşkale (Sinara). Pleiades 874698 Sinara is Barrington's Aşkale, 39.9203, 40.6924, precise. Our point lies 2.2 km from Pleiades 874373 Erzurum.

**Proposal.** `at` unchanged, `confidence`: `high`, `location_note`: "At dusk Cheirisophus surprises women fetching water at the fountain outside a stockaded village, the interpreters claiming to be from the king to the satrap, and quarters there; the rest spend the night out without food or fire and some die (4.5.5). Cheirisophus stays in that village when the others draw lots for the villages in sight (4.5.19), the cluster the dataset's stage stands for. Where the cluster lay is disputed (Hinis for Rennell and Ainsworth, west of Erzurum for Paradeisopoulos); that is the place's own uncertainty."

**For the owner:** approve. The rule and the VII.5 precedent support `high`.

### <a id="iv14"></a>IV.14 Snow-blindness, frostbite and the men at the hot spring (`hot-spring-and-the-frostbitten`)

**Now:** `at` {"leg": 43, "fraction": 0.8}, `medium`. The rearguard's dusk, under twenty furlongs short of the village.

**What the text says.** The snow-blind and frostbitten are left in the track. A party turns aside to a black patch where a spring steams "in a dell close by" and refuses to move. At dusk the rearguard's sudden rush drives the pursuers into the dell (4.5.12). Then, "before they had gone half a mile", they find men asleep in the snow, the whole army lying ahead. At first light they reach Cheirisophus' village "ere twenty furlongs were past" (4.5.19).

**A place of the dataset?** No.

**The text's figures.** From the spring to the village is half a mile plus under twenty furlongs, about 4-5 km; Paradeisopoulos 2013 p. 658 makes the same reading, 4 km from the first sleepers to the village. On the 30.6 km one-stage leg that is 1 − 4.5/30.6 ≈ 0.85. The current 0.8 is a little short of this.

**Commentators and gazetteers.** Paradeisopoulos 2013 p. 658 puts the spring at Ilıca (Aziziye), 15 km west of Erzurum, the later thermal springs of Elegeia. That is already a waypoint, computed from Natural Earth's Erzurum as (39.9204, 41.1143); it projects onto the drawn line at 0.599 on leg 43, 10.3 km off the line. A gazetteer lookup gives Pleiades 874410 Calcidava, whose Barrington note reads "Ilıca", 39.9061 N, 41.0810 E, precise. It lies 3.3 km from the computed point, at 0.519 on leg 43 and 10.6 km off. Two cautions. Pleiades 874373 Erzurum also carries GANE name forms "Ilıca", and Pleiades 874461 Elegeia is at Pekeriç, far west, so a lookup of "Elegeia" would mislead. More important, his march runs east to west, from north-east of Erzurum past Ilıca to villages west of it. The dataset's leg runs from south-west to its villages at Erzurum. The spring projects to mid-leg only because the geometries disagree, so it cannot set the fraction. Ainsworth p. 177 has the men sitting where vapours from the earth had melted the snow, near Khanus, with no point. Rennell p. 217 n. mentions the valley, with no point.

**Proposal.** `at`: {"leg": 43, "fraction": 0.85}, `confidence`: `medium`, `location_note`: "The rearguard's dusk on the same day: the snow-blind and frostbitten left in the track, the party at a steaming spring in a dell who refuse to go on, the rearguard's rush that drives the pursuers into the dell, and the night in the open behind the strung-out army (4.5.12-19). Half a mile on lie the first sleepers, and next morning the village is reached within twenty furlongs: some 4-5 km short of it, near the end of the one-stage leg. Paradeisopoulos puts the spring at Ilıca west of Erzurum, on a march that runs the other way from the dataset's."

**For the owner:** approve. The fraction is recomputed from the text, and the note now names the identification. No `{point}` form: Ilıca would sit in the middle of a leg whose direction it contradicts.

### <a id="iv15"></a>IV.15 The underground villages and the barley wine (`underground-villages`)

**Now:** `at` {"place": "armenian_villages"}, `medium`. "The dataset's stage exists for these villages; the text names none."

**What the text says.** The regiments draw lots for "the villages in sight" (4.5.19). Polycrates seizes Xenophon's village with its headman, seventeen colts reared as tribute and the eight-day bride. The houses are entered by a well-like mouth and a ladder, with the beasts inside and barley wine drunk through reeds (4.5.19, 4.5.26). Xenophon tours the villages and the headman describes the road to the Chalybes (4.5.33). They stay a week (4.6.1).

**A place of the dataset?** Yes. This is the place itself: `armenian_villages` is named for these houses, and its mention cites 4.5.19, 4.5.33 and 4.6.1. The text names the villages as a cluster, and the dataset made that cluster its stage. As with IV.13 and VII.5, `high` is warranted. The dispute over the point (Rennell p. 217, Paradeisopoulos p. 658, Ainsworth p. 177) belongs to the place's `low` coordinate.

**The text's figures.** Not needed.

**Commentators and gazetteers.** Ainsworth p. 178: the houses as described still exist, semi-subterranean, on the uplands. Ainsworth p. 177: the cluster is the villages about Khanus castle (a note). Rennell p. 217: between Khanoos and Deli-baba (a waypoint). Rennell p. 218: Khanus' horses are famous (Hajy Kalifa). Paradeisopoulos 2013 pp. 658-659: the Karasu valley between Erzurum and Aşkale (a waypoint). 2014 p. 230: west of Ilıca, on one bank or the other of the Karasu. Gazetteers: Pleiades 874698 Sinara (Aşkale) and 874373 Erzurum; nothing for the villages.

**Proposal.** `at` unchanged, `confidence`: `high`, `location_note`: "The villages the regiments draw lots for after the two divisions reunite: Polycrates seizes Xenophon's with its headman, seventeen colts reared as tribute and an eight-day bride; the houses are entered by a well-like opening and a ladder, with the livestock inside and barley wine sucked through reeds; a week of feasting (4.5.19-4.6.1). The dataset's stage is this cluster. Where it lay is disputed (Hinis for Rennell and Ainsworth, the Karasu valley west of Erzurum for Paradeisopoulos); that is the place's own uncertainty."

**For the owner:** approve. Same reasoning as IV.13.

### <a id="iv16"></a>IV.16 The headman guide struck and lost (`headman-guide-struck-and-gone`)

**Now:** `at` {"leg": 44, "fraction": 0.3}, `medium`. At the third stage, the third of the leg's ten.

**What the text says.** The headman guides them through the snow. "When they had reached the third stage" Cheirisophus strikes him for finding no villages, leaves him unbound, and he flees in the night (4.6.2). Then come seven stages at five parasangs a day "to the banks of the river Phasis" (4.6.2).

**A place of the dataset?** No.

**The text's figures.** Three of ten stathmoi gives 0.3. Only the last seven carry parasangs (35). If the first three were also five a day, the share is 15/50, again 0.3. Leg 44 has no markers, and the drawn line is 27.1 km for ten stages (2.7 km a stage), so any share is notional.

**Commentators and gazetteers.** Rennell p. 225: the guide deserted about 36 geographical miles east of Erzurum, 8 south-east of the bridge of Kobankupri over the Aras. That is already a waypoint at (39.9204, 42.0713), which projects to the leg's end, 40.3 km off the line. Paradeisopoulos 2013 p. 662 has the escape about 40 km east of the villages, 15 km east of Erzurum. Computed from Natural Earth's Erzurum (author method), that is 39.9204 N, 41.4657 E, at 0.58 on leg 44, 3.5 km off. But on p. 661 n. 62 he reads the seven stages as along the Phasis, not to it, which is not the dataset's reading (Dakyns). Ainsworth p. 179 tells the episode with no spot. Pleiades 874299 Adconfluentes is Barrington's Köprüköy (39.9815, 41.8578); Rennell does not say his Kobankupri is that place.

**Proposal.** `at` and `confidence` unchanged. `location_note`: "At the third stage from the villages Cheirisophus strikes the guide for finding no villages, forgets to bind him, and he runs off in the night leaving his son with Episthenes (4.6.2): the third of the leg's ten stages. Rennell puts the spot about 36 geographical miles east of Erzurum, Paradeisopoulos about 15 km east of it, reading the seven stages after as along the Phasis rather than to it; neither fits the dataset's short leg, so the text's count stands."

**For the owner:** approve (note only). Decline if the note should not carry the commentators.

### <a id="iv17"></a>IV.17 The pass beyond the Phasis stolen by night (`phasis-pass-stolen-by-night`)

**Now:** `at` {"leg": 45, "fraction": 0.11}, `medium`. Ten of the leg's ninety parasangs.

**What the text says.** From the Phasis, "another couple of stages, ten parasangs". At the pass down into the plain stand Chalybes, Taochi and Phasiani (4.6.2). The council with its banter about thieving comes next (4.6.11, 4.6.17). Volunteers take the heights by night, and at dawn the pass falls and a trophy is set up on the summit (4.6.25).

**A place of the dataset?** No. The `phasiani` region stage (55) is the leg's first marker.

**The text's figures.** The share is 10/90 = 0.111 by parasangs, or 2/14 = 0.14 by stathmoi. On the drawn line, the span of these two stages (4.6.2, [54, 55]) ends at the Phasiani marker, fraction 0.105, km 11.2, so the current 0.11 already sits on it. Nothing to change.

**Commentators and gazetteers.** Ainsworth p. 181: the pass is over the Kapan Tagh, "the Coraxii of Pliny", reached in two marches of thirty geographical miles (a note). Pleiades 884166 "Kapan" is Kafan in Armenia, a different place. Rennell p. 232: if the Phasis was crossed near Koban-kupri, the post was the mountain on the great road from Erzurum to Kars that Tournefort feared for its bandits, a shoulder of the ridge; no name. Paradeisopoulos 2013 p. 662: a pass about 25 km (4.3 parasangs) north of the Araxes from Kağızman. Kağızman is in neither gazetteer (a note). So there is no coordinate.

**Proposal.** `at` and `confidence` unchanged. `location_note`: "Two stages, ten parasangs, beyond the Phasis, at the pass down into the plain held by Chalybes, Taochi and Phasiani (4.6.2): the council with its banter on Spartan thieving and Athenian embezzlement, the mountain seized by night, the pass won at dawn and a trophy on the summit (4.6.11-25); where the line passes the Phasiani, ten of the leg's ninety parasangs. Ainsworth calls it the Kapan Tagh, Rennell a mountain on the Erzurum-Kars road, Paradeisopoulos a pass 25 km beyond Kağızman; none gives a point."

**For the owner:** approve (note only).

### <a id="iv19"></a>IV.19 Seven days through the Chalybes (`chalybes-head-takers`)

**Now:** `at` {"region": "chalybes"}, `low`. Seven stages, fifty parasangs, with no stage within, so the region.

**What the text says.** "From this place they marched through the Chalybes seven stages, fifty parasangs", fighting all the way. The text describes the Chalybes' arms, the heads carried singing and dancing, and their forts; the army lives on the Taochian flocks, and then reaches the Harpasus (4.7.13).

**A place of the dataset?** The region `chalybes`, which the text names for exactly these seven stages. A leg form (the Chalybian span on leg 45 runs from 0.597 to 0.873, midpoint about 0.74) would say no more and would put a seven-day episode at one point. The region form is the honest one.

**The text's figures.** As above. Not drawn in either form.

**Commentators and gazetteers.** Ainsworth pp. 183-184: the Chalybes are in Georgia "immediately east of the Harpasus" (Arpa Çay). Rennell pp. 233-234: Chaldaeans, in the Chalderan plain between the Aras and the Arpa Çay. Paradeisopoulos 2013 p. 663: Diodorus' Khaldians, north of the Araxes; 2014 p. 239: the Urartian castles (notes). None is on the dataset's route (see CORRECTIONS b2c). Pleiades 857083 Chalybes is the Pontic people of Book V, and 877318 is unlocated.

**Proposal.** `at` unchanged, `confidence`: `medium`. The text names the people, as for V.13 and V.15, both `medium` at their regions. `location_note`: "Seven stages, fifty parasangs, from the Taochian fort towards the Harpasus, the Chalybes fighting at close quarters and following the column the whole way, living in forts the Greeks cannot take (4.7.13); no stage within, so the people the text names is the location. Rennell, Ainsworth and Paradeisopoulos all put them further east, about the Aras and the Arpa Çay, not on the dataset's route."

**For the owner:** approve. This aligns the confidence with the other named-region episodes and does not get it drawn. Decline if `low` is meant for every region form.

### <a id="iv21"></a>IV.21 The hostile district burned on the way to Theches (`hostile-land-burned-below-theches`)

**Now:** `at` {"leg": 47, "fraction": 0.5}, `low`. Somewhere along the five days.

**What the text says.** Once in the land hostile to him, the Gymnias guide urges burning and harrying (4.7.19). "On the fifth day" they reach Theches. The rear hears the shout, "for they were followed by the inhabitants of the country, which was all aflame", and the rearguard had ambushed them, taking prisoners and about twenty shields of shaggy ox-hide (4.7.19). The shields go onto the cairn at the summit (4.7.24, IV.22).

**A place of the dataset?** No. The burning runs from the first day in hostile country. The pursuit is placed on the fifth day, but the ambush is told in the pluperfect and not dated.

**The text's figures.** Five days, no parasangs. The pursuit at the fifth day would be 0.8-1.0, and the burning covers 0-1. The episode joins both, so the middle stays representative. Leg 47 has no markers.

**Commentators and gazetteers.** Paradeisopoulos 2013 p. 666 takes the enemies of the Scytheni for the Saspeirians (Xenophon's Hesperites, 7.8.25) about Sper/Ispir. He matches their ox-hide shields to Herodotus' description. His route runs fifteen days from Gyumri by Ispir (p. 667; a waypoint at Pleiades 857341 Syspiritis), which lies 77 km off leg 47. Ainsworth pp. 186-187 paraphrase the devastation with no spot. There is no gazetteer entry for the district.

**Proposal.** `at` and `confidence` unchanged. `location_note`: "Between Gymnias and the mountain the guide urges burning and harrying the hostile district; on the fifth day the country behind the column is all aflame and the pursuers have been ambushed, prisoners and twenty ox-hide shields taken (4.7.19); the burning runs the five days and the ambush is not dated, so the leg's middle. Paradeisopoulos takes the hostile people for the Saspeirians about Ispir, on a route from Gyumri the dataset's leg does not follow."

**For the owner:** approve (note only).

### <a id="iv23"></a>IV.23 The Macrones' pledges at the frontier river (`macrones-pledges`)

**Now:** `at` {"leg": 48, "fraction": 0.12}, `medium`. "one of the leg's eight stathmoi".

**What the text says.** Three stages, ten parasangs, through the Macrones, and "on the first day they reached the river" between the Macrones and the Scythini, with rugged country on the right and another river to cross on the left (4.8.1). The ex-slave peltast interprets, lances are exchanged, and the Macrones cut a road (4.8.1, 4.8.5).

**A place of the dataset?** No. The `macrones` region marker (stage 62) sits at 0.330 and is where the leg's Macronian count ([61, 62], 4.8.1) ends.

**The text's figures.** The river comes at the end of (or during) the first of three Macronian stages. On the drawn line that is a third of the run to the Macrones marker: 0.330/3 = 0.11 (km 6.9). The current 0.12 comes from 1/8 of the leg's stathmoi and is 0.6 km off. Under either count of the leg (see IV.24) the drawn-line share is 0.11.

**Commentators and gazetteers.** Ainsworth p. 188: the river comes on the march after the guide leaves. On p. 189 he takes it for a minor stream from the Kop Tagh east of Bayburt into the Çoruh, not yet mapped. Rennell p. 247: the boundary comes in the course of the first day's march, some way below the summit. Paradeisopoulos 2013 p. 667: the Macronians were met near the confluence of the Çoruh and the Gökçedere. Gökçedere is in neither gazetteer, and Bayburt (Pleiades 857322 Sinoria/Baiberdon, a waypoint) lies 39.7 km from the leg's start. Pleiades 857224 Makrones/Machelones (Barrington "behind Araklı and Of") lies 1.2 km off leg 48 at 0.29, but it is a people, not the river.

**Proposal.** `at`: {"leg": 48, "fraction": 0.11}, `confidence`: `medium`, `location_note`: "On the first day from Theches the army reaches the river dividing the Macrones from the Scythini, with rugged country on the right and another river to cross on the left; a peltast once a slave at Athens interprets, lances are exchanged as pledges, and the Macrones cut a road (4.8.1-5): the first of the three Macronian stages, a third of the line's run to the Macrones marker. Ainsworth takes the river for a stream east of Bayburt, Paradeisopoulos the Çoruh-Gökçedere confluence; neither lies near this line."

**For the owner:** approve. The fraction change is cosmetic (0.6 km); the note gains the commentators.

### <a id="iv24"></a>IV.24 The Colchians' mountain carried in columns (`colchian-mountain-columns`)

**Now:** `at` {"leg": 48, "fraction": 0.75}, `medium`. "six of the leg's eight stathmoi".

**What the text says.** The Macrones "for three days conducted them … to the confines of the Colchians". There a great but accessible mountain chain is held by the Colchians (4.8.5). Xenophon argues for columns by companies (4.8.11). Eighty companies advance, the enemy line pulls apart, and Aeschines' peltasts top the summit first (4.8.16). From the villages beyond, two stages and seven parasangs lead to Trapezus (4.8.22).

**A place of the dataset?** No. The `colchis` region marker (stage 63, 0.664) is where the escort's count ([62, 63], 4.8.5) ends, which is the Colchian border where the mountain stands.

**The text's figures.** legs.json reads 3 + 3 + 2 = 8 stathmoi, and 6/8 = 0.75 is a share of that count. On the drawn line, the escort count ends at the Colchis marker, 0.664 (km 41.7). At 0.75 the battle would sit 5 km down the final two stages, which the text puts after the villages. The commentators read the escort as the same three days: Ainsworth p. 190 ("conducted them through their country during three days"), Rennell p. 249 ("17 parasangas … for five marches"), and Paradeisopoulos 2014 pp. 245, 247 (Macronians 3 days, Colchians 1, Trapezus 2). Their shares are 3/5 = 0.6, 10/17 = 0.59 by parasangs, or about 3.5/6 for the day of the battle. Either reading puts the mountain at the end of the escort, which is the marker. **Proposed 0.66.**

**Commentators and gazetteers.** Ainsworth p. 190: the maritime chain, the Kara Kapan or Kolat Tagh. Paradeisopoulos 2013 p. 667: the Zigana Pass, 2030 m, about 40 km north of Gümüşhane. Both are already waypoints at Pleiades 857386 Zigana (40.5981, 39.3687, precise), which lies 53.6 km off leg 48 with its nearest point at Trapezus (fraction 1.0), so it cannot set a fraction. His "40 km north of Gümüşhane" taken as a straight line gives 40.824, 39.484, which is not the pass (it is a road figure). Rennell p. 245: the Mesjidi ridge, the "mountain of the Colchians". On p. 251 the pass is on Tournefort's road east out of Trebizond. Neither has a coordinate.

**Proposal.** `at`: {"leg": 48, "fraction": 0.66}, `confidence`: `medium`, `location_note`: "At the Colchian border, where the Macrones' three days' escort ends, the Colchians stand on an accessible mountain chain; Xenophon argues for columns by companies, eighty companies form with the peltasts in three divisions, and Aeschines' light troops top the summit first (4.8.5-16). The line's Colchian marker is that border, two stages and seven parasangs short of Trapezus. Ainsworth and Paradeisopoulos put the mountain at the Zigana range, Rennell on the ridge east of Trebizond."

**For the owner:** approve. The fraction is consistent with the drawn line's marker under either count of the leg.

## Book V

### <a id="v2"></a>V.2 The coast cities made to build a road (`pontic-coast-road`)

**Now:** `at` {"leg": 49, "fraction": 0.5}, `medium`. The road spans the Trapezus–Cerasus leg.

**What the text says.** At Trapezus Xenophon proposes making the seaboard cities mend
the impassable roads. The men shout the idea down, so he persuades the cities privately
(5.1.10). When the army leaves, the marching part goes by the road, "now completely
constructed", and reaches Cerasus on the third day (5.3.1). The text names neither the
cities nor any stretch of road.

**A place of the dataset?** Trapezus is where the proposal was made, but the episode is
the road, and the road is the leg.

**The text's figures.** Three days, Trapezus to Cerasus. The road covers the whole leg,
so its midpoint, 0.5, stands for it.

**Commentators and gazetteers.**
- Ainsworth p. 197 paraphrases the proposal. On p. 199 he judges that whatever the
  coast towns did to the road "must have been very trifling".
- Rennell pp. 257-258 discusses only the three marches.
- Paradeisopoulos 2013 p. 668 gives 134 km Trapezus–Giresun in three days.
- No commentator places any road works.

**Proposal.** Stays as it is.

**For the owner:** decline. The episode is a whole leg, and the midpoint is the honest rendering.

### <a id="v5"></a>V.5 Forays from Trapezus; Cleanetus killed (`trapezus-forays-cleanetus`)

**Now:** `at` {"place": "trapezus"}, `medium`. The forays go out from the camp at
Trapezus; the strong place where Cleanetus fell is unnamed.

**What the text says.** While they wait for ships, the Greeks forage and plunder with
mixed success. Cleanetus leads two companies against a strong position and dies there
with many of his men (5.1.16). Later, provisions can no longer be had "going and
returning to the camp in one day" (5.2.1). So the forays, Cleanetus's among them, stayed
within a day's round trip of the camp. No direction is given.

**A place of the dataset?** Trapezus is the base, not the spot.

**The text's figures.** None.

**Commentators and gazetteers.**
- Ainsworth p. 197: "a captain was slain with many of his company". No place.
- Nothing found in Rennell or Paradeisopoulos.
- No gazetteer entry applies.

**Proposal.** Stays as it is. `medium` at the base is consistent with the other sorties
out of a named camp (VI.16 at Calpe).

**For the owner:** decline. The text gives no spot.

### <a id="v6"></a>V.6 Expedition against the Drilae: the stronghold stormed and burnt (`drilae-stronghold-burnt`)

**Now:** `at` {"region": "drilae"}, `low`. A sortie into the mountains inland of Trapezus;
the metropolis is unnamed.

**What the text says.** Foraging within a day's round trip is exhausted (5.2.1), so
Xenophon takes half the army, with Trapezuntine guides, up into the Drilae's mountain
fastnesses. Their metropolis has a very deep ravine, a trench and stockade, and a
citadel (5.2.1, 5.2.5). Its lower town is taken and burnt (5.2.12, 5.2.19). "Next day"
the army descends the precipitous, narrow way down to Trapezus and reaches the camp
(5.2.27). The text gives no day count for the march out. The return seems to be a
single day.

**A place of the dataset?** Only the `drilae` region.

**The text's figures.** None. The site lay beyond a day's round trip but, it seems,
within a day's return.

**Commentators and gazetteers.**
- Ainsworth p. 198 declines to place the metropolis beyond "the mountains south of
  Trebizond": fixing it on the map would be "a mere hypothetical amusement". He reads
  the Drilae as Sanni (Macrones). This is already a note in the reconstructions.
- Rennell p. 260 calls the Drilians the mountaineers "at 3 marches from Trebisonde".
  He gives no point (already a note).
- Pleiades 857113 *Drilai*, 40.5695 N 39.3295 E, precise, "in Gümüşhane basin". This is
  a point for the people, not for the stronghold. It lies 58 km from Trapezus and 57 km
  from the dataset's `drilae` label, too far for the one-day return the text implies.

**Proposal.** Stays as it is. If the owner wants to revisit where the `drilae` label
stands, Pleiades 857113 is the candidate, but that is a question about the label, not
this episode.

**For the owner:** decline. No allowed source places the metropolis.

### <a id="v11"></a>V.11 The Mossynoecian allies: three hundred canoes and the war array (`mossynoeci-canoes-war-array`)

**Now:** `at` {"leg": 50, "fraction": 0.1}, `medium`. The allies arrive by sea at the
frontier camp.

**What the text says.**
- From Cerasus the army reaches the Mossynoecian frontier (5.4.1) after a time the text
  does not give.
- The near Mossynoeci refuse passage, so the far ones are invited and the pledges are
  exchanged.
- "The next day" three hundred dugouts come. The allies form rows and advance singing
  against the fort in front of the capital (5.4.10).

**A place of the dataset?** No.

**The text's figures.**
- The leg has eight stages through the Mossynoecian country (5.5.1) and two days to
  Cotyora (5.5.2). The approach from Cerasus is uncounted (Rennell p. 257: "without
  notice of time or distance").
- Paradeisopoulos 2014 p. 246 n. 94 counts it as one march. That gives 1 + 8 + 2 =
  11 stages, with the frontier at 1/11 = 0.09.
- The current 0.1 matches.

**Commentators and gazetteers.**
- Ainsworth p. 201 paraphrases the episode and names no place.
- Pleiades 857239 *Mossynoeci* (40.8112 N 38.1380 E, precise; the Barrington note reads
  "from Yasun Burnu to Giresun") falls at 0.42 of leg 50, 14.6 km off the line. That is
  a people's point, not the frontier. Correction b2a would move the label there; that
  changes nothing here.
- The drawn line's Mossynoeci marker sits at 0.438, after this episode. Because the
  frontier is the entry to their country, the owner may find the order odd on the
  slider.

**Proposal.** Stays as it is.

**For the owner:** decline. The fraction already fits the best-sourced count.

### <a id="v12"></a>V.12 The Mossynoecian capital stormed; the king burnt in his tower (`mossynoeci-capital-king-burnt`)

**Now:** `at` {"leg": 50, "fraction": 0.15}, `medium`. The capital lies early in the leg, no distance given.

**What the text says.**
- On the day the canoes arrive, the allies' rush on the fort in front of the
  mother-city fails, and some plundering Greeks die with them (5.4.10, 5.4.16).
- The army halts that day. The next day it marches in column to the position lost "two
  days back", routs the defenders, and takes the capital and its citadel. The king
  burns in his mossyn, and there are dolphin stores (5.4.23).
- So the capital is within an easy part-day's march of the frontier camp.

**A place of the dataset?** No.

**The text's figures.** On the 11-stage count (see V.11), the frontier is at 0.09 and
the capital within the next stage, about 0.09–0.18. The current 0.15 fits.

**Commentators and gazetteers.**
- Ainsworth p. 201: Xenophon does not name the metropolis, "so that it is difficult to
  venture an opinion as to its site, although so close to Kerasunt". His Kerasunt is
  Hamilton's valley about 20 miles from Trebizond, not the dataset's Giresun, so the
  remark cannot be carried over.
- Rennell pp. 259-260 argues that the 8 days included the fighting and the wait for the
  flotilla. He gives no site.
- Paradeisopoulos 2013 p. 668 summarises the episode and names no site.
- No gazetteer entry exists for the capital.

**Proposal.** Stays as it is.

**For the owner:** decline. No allowed source places the capital.

### <a id="v13"></a>V.13 The Mossynoecian customs (`mossynoeci-customs`)

**Now:** `at` {"region": "mossynoeci"}, `medium`. Observed across their country.

**What the text says.** The towns are about ten miles apart, yet within shouting
distance across the ravines. Friendly towns show off their fattened, tattooed
children. The army agreed they were the most barbarous people of the march (5.4.30).
This is a description of the whole stretch, not of one halt.

**A place of the dataset?** The `mossynoeci` region is right.

**The text's figures.** The eight stages (5.5.1). There is no single point.

**Commentators and gazetteers.**
- Ainsworth p. 202: the Mossynoeci held a coastal tract of 80–90 miles, from Coralla to
  Kerasun. That runs east of the dataset's Cerasus, against the text's order, and
  correction b2a does not follow it.
- Rennell p. 260: deep hollow valleys with forts on the heights.
- Pleiades 857239 is as under V.11. Correction b2a (the label to 857239) does not change
  a region `at`.

**Proposal.** Stays as it is.

**For the owner:** decline. A diffuse description belongs to the region.

### <a id="v14"></a>V.14 The Pontic Chalybes, iron miners and smiths (`pontic-chalybes-ironworkers`)

**Now:** `at` {"leg": 50, "fraction": 0.8}, `medium`. Reached after eight of the leg's ten stages.

**What the text says.** The army marches eight stages through the Mossynoecian country
and reaches the Chalybes, a small people subject to the Mossynoeci who live by mining
and forging iron. "Thence" it comes to the Tibareni, and after the deliberation it
reaches Cotyora in two days (5.5.1, 5.5.2).

**A place of the dataset?** No. `chalybes` (stage 57) is the people of Book IV
(correction b2c raises splitting them).

**The text's figures.**
- The eight stages are counted through the Mossynoecian country, not from Cerasus. The
  note's "eight of the leg's ten" therefore assumes that the frontier is at Cerasus.
- With Paradeisopoulos's one march to the frontier (2014 p. 246 n. 94): (1 + 8)/11 =
  0.82. On the drawn line, 0.8 is 36.7 km from Cerasus, between the Mossynoeci (0.438)
  and Tibareni (0.922) markers. So 0.8 stands either way.
- Paradeisopoulos's own amendment, 2 marches and 6 rest days (2013 p. 668 n. 93; 2014
  p. 246 n. 94), would give 3/5 = 0.6. That emends the text, so it is not followed.

**Commentators and gazetteers.**
- Ainsworth p. 203 notes that Xenophon's Chalybes lie east of Cotyora. The iron-workers
  Hamilton found are west of it, south of Ünye.
- Pleiades 857083 *Chalybes* (40.9931 N 37.0721 E, precise; "between Terme Çay and
  Bolaman") lies 67.5 km west of Cotyora, beyond the leg. It is the later
  Chalybes and is not usable here.

**Proposal.** `at` unchanged, `medium`. `location_note`: "After eight stages through
the Mossynoecian country the army reaches these Chalybes, then the Tibareni, then
Cotyora in two days. Counting one march from Cerasus to the Mossynoecian frontier, the
point is nine of eleven stages along. The writer places them east of Cotyora, unlike
the later Chalybes west of it, and the dataset's other Chalybes is the people of the
Armenian highlands."

**For the owner:** approve (the note only).

### <a id="v15"></a>V.15 The Tibareni spared: the omens refuse war (`tibareni-omens-forbid-war`)

**Now:** `at` {"region": "tibareni"}, `medium`. The last two days before Cotyora.

**What the text says.** The Tibareni's country is flatter and their forts on the shore
are weak. The generals refuse the guest-gifts and sacrifice. The omens forbid war, so
the gifts are taken and the army passes in two days to Cotyora, which lies in Tibarenian
land (5.5.1, 5.5.2).

**A place of the dataset?** Cotyora lies in their land, but the deliberation came
before the two days. The region is right.

**The text's figures.** The start of the last two of the leg's stages (about 0.82 on the
11-stage count). That is not better than the region.

**Commentators and gazetteers.**
- Ainsworth p. 203 paraphrases the episode. He says the Tibareni held the district of
  Cotyora (p. 184).
- Rennell p. 257 says the same.
- Pleiades 857356 *Tibareni*, 40.9139 N 37.5539 E, lies 28 km west of Cotyora, beyond
  the leg. Correction b2b would move the label there; that changes nothing for a region
  `at`.

**Proposal.** Stays as it is.

**For the owner:** decline.

### <a id="v22"></a>V.22 The riot against the market clerks; the army purified (`zelarchus-riot-and-purification`)

**Now:** `at` {"place": "cotyora"}, `low`. The riot is unplaced and only the purification is surely at Cotyora.

**What the text says.**
- Xenophon tells the story at Cotyora. The Cerasuntines "came to us" after the stoning
  of the elders at Cerasus (5.7.17).
- The generals sat in council outside the camp. The Cerasuntines fled to their vessels
  and into the sea, and Zelarchus made for the sea and sailed off (5.7.17, 5.7.24).
- The trials and the purification are resolved at Cotyora (5.7.30).

**A place of the dataset?** Cotyora for the purification. The riot could be any
coastal camp from Cerasus on.

**The text's figures.** None.

**Commentators and gazetteers.**
- Ainsworth p. 207 sums up Xenophon's speech as "occurrences of a predatory character,
  which took place at Kerasunt". He lumps the riot with the Clearetus affair and gives
  no camp.
- Rennell p. 259 notes that men from the camp at Cotyora were "in the habit of going to
  Cerazunt". He does not treat the riot.
- No gazetteer entry applies.

**Proposal.** Stays as it is. The current note is careful and accurate.

**For the owner:** decline.

### <a id="v24"></a>V.24 The sick man nearly buried alive in the snow (`man-nearly-buried-alive`)

**Now:** `at` {"leg": 43, "fraction": 0.5}, `low`. A recollection at the trial: snow, the
enemy close behind, the rearguard.

**What the text says.** At the trial in Cotyora the accuser's answer is "when we were
perishing of cold and there was a great depth of snow". Xenophon adds:
- the provisions had run out;
- men were dropping;
- "the enemy close on our heels";
- a man left behind, a free man made to carry him, and the driver found digging a grave
  when Xenophon "came up with the rearguard" (5.8.1, 5.8.5).

In Book IV only the day's march of 4.5 from the snow plain to the villages fits all of
this. It has hunger-faintness and Xenophon in the rear (4.5.5), enemy bands hanging on
the army's heels and men left behind (4.5.5, 4.5.12). The three snow-plain stages
before it (leg 42, 4.5.1) mention no enemy.

**A place of the dataset?** No.

**The text's figures.** One day. The rearguard ended it short of the village, near the
steaming spring (4.5.12). The incident came earlier in the day.

**Commentators and gazetteers.** Paradeisopoulos 2013 p. 658 places the spring at Ilıca
(Aziziye), 15 km west of Erzurum. This is already a waypoint (39.9204 N 41.1143 E,
author method) and falls at 0.60 of leg 43, 10.3 km off the line. Ainsworth pp.
207-208 has the charge refer to Xenophon beating men "when in charge of the rear … through
the snows of Armenia", with no place. Nothing found in Rennell on the trial.

**Proposal.** `at` unchanged, `low`. `location_note`: "Recalled at the trial: deep snow,
food gone, the enemy close behind, Xenophon coming up with the rearguard. Of the snow
marches, only the day from the snow plain to the underground villages has the enemy on
the army's heels and men falling out in the rear. The rearguard ended that day near the
warm spring placed at Ilıca, some way short of the village, so the incident lies
earlier on that leg. No place is named."

**For the owner:** approve (the note only).

## Book VI

### <a id="vi5"></a>VI.5 Coasting past Jason's beach and the river mouths (`jasons-beach-river-mouths`)

**Now:** `at` {"leg": 53, "fraction": 0.5}, `low`. The text puts it on the voyage from
Harmene to Heraclea; Dakyns's note suspects the passage is misplaced.

**What the text says.** On the two-day voyage from Harmene to Heraclea, the fleet sights
Jason's beach and passes the mouths of the Thermodon, the Iris, the Halys and the
Parthenius (6.2.1). Dakyns's note 1 says Jason's beach ("the modern Yasoun Bouroun")
and the first three rivers lie between Cotyora and Sinope. He suggests a recapitulatory
aside.

**A place of the dataset?** No.

**The text's figures.** None.

**Commentators and gazetteers.**
- Ainsworth p. 213: the passage is an interpolation of notes made on the voyage to
  Sinope.
- Rennell pp. 261-262: "these objects really occur between Cotyora and Sinope". He also
  says the Parthenius "really occurred" on the Heraclea voyage (p. 262). On p. 263 he
  puts the Thermodon in daylight on the first day out of Cotyora.
- Pleiades 857168 *Iasonion Pr.*, 41.1364 N 37.6830 E, precise, "Yasun Burnu". It falls
  at **0.09 of leg 51**, 6.2 km off the sea line.
- Pleiades 857352 Thermodon (Terme Çay) falls at 0.26 of leg 51.
- Pleiades 845036 Parthenios (Bartın Su, an inland point) falls at 0.77 of leg 53, 38.6
  km off the line.
- No gazetteer has the mouths of the Iris and Halys (their points are inland).

**Proposal.** `at`: {"leg": 51, "fraction": 0.09}, `confidence`: `medium`.
`location_note`: "The text puts the sight of Jason's beach and the mouths of the
Thermodon, Iris, Halys and Parthenius on the voyage from Harmene to Heraclea. But
Jason's beach is the cape of Yasun Burnu, and it and the first three rivers lie between
Cotyora and Sinope, as the translator's note and both early commentators say. The point
is the cape, on that earlier voyage. Only the Parthenius, by Bartın, lies on the
Heraclea voyage."

**Question for the owner:** this moves the episode off the leg its citation narrates.
Two alternatives:
- A `{"point": [37.683, 41.136], "source": "Pleiades 857168"}` form.
- Keep it on leg 53 at the Parthenius, 0.77.

**For the owner:** approve.

### <a id="vi8"></a>VI.8 The Arcadian disaster: the gorge and the siege on the knoll (`arcadian-disaster-gorge-knoll`)

**Now:** `at` {"place": "calpe"}, `medium`. The villages are thirty stades inland, direction unstated.

**What the text says.**
- The Arcadians land by night at Calpe Haven and strike the villages "about thirty
  furlongs from the sea", agreeing on a knoll as the rendezvous (6.3.1).
- Smicres's company is destroyed at the passage of a gorge, and Hegesander's nearly so.
- The Thracians ring the knoll and cut off the water (6.3.5).
- The text gives no distance for the knoll or the gorge.

**A place of the dataset?** Calpe is the landing and the base. The events lie about 5.6
km (30 stades) inland or further.

**The text's figures.** 30 stades from the sea, for the villages only.

**Commentators and gazetteers.**
- Ainsworth p. 217: "about five miles from the sea", and the siege "upon a hill". No
  direction or site.
- Rennell p. 265: "a few miles into the country from Calpé". No site.
- Paradeisopoulos does not treat Calpe.
- Pleiades has only Kalpe (511285) and Rhoe (511400, Kefken), both on the coast.

**Proposal.** Stays as it is.

**For the owner:** decline. Neither commentator places the knoll, the villages or the gorge.

### <a id="vi9"></a>VI.9 Xenophon's march to the rescue, the country set ablaze (`xenophon-march-to-rescue-fires`)

**Now:** `at` {"leg": 55, "fraction": 0.7}, `low`. Inland, off the drawn coastal line,
about two thirds along.

**What the text says.**
- Xenophon's division is marching "through the heart of the country" when its cavalry
  meet old men, who tell of the siege on the knoll (6.3.10).
- He judges Calpe the shortest road.
- He marches till supper, firing everything, and camps on a knoll with the enemy's
  watch-fires "about forty furlongs" off. The fires are doused after supper (6.3.17).
- At daybreak the cavalry reach the empty knoll. The division reaches Calpe the same day
  (6.3.23).

**A place of the dataset?** No.

**The text's figures.**
- The night camp, the one point with a figure, lay 40 stades (7.5 km) from fires about
  the Arcadians' knoll. The knoll lies by the villages thirty stades (5.6 km) from the
  sea at Calpe (6.3.1).
- So the camp lies within about 70 stades, 13 km, of Calpe. That puts it at
  **≥0.89** of the drawn 116.1 km.
- How far the afternoon's march began is not stated.

**Commentators and gazetteers.**
- Ainsworth p. 217 (already a note): Xenophon landed at the Alabli, the Elaeus, crossed
  the Yailah Tagh (Mons Hypius) and came down to the Düzce plain. The old men were met
  later, "upon his march through the middle of the country". In Pleiades, Elaios
  844913 falls at 0.20, 0.3 km off the line, and Prusias ad Hypium 845049 at 0.35, 18.6
  km off. Neither places the episode.
- Rennell p. 264: the landing was at the Sangarius, "from whence he marched through the
  interior". The basemap's Natural Earth Sakarya ends at 41.133 N 30.646 E, which falls
  at 0.695, 34.6 km from Calpe. Under Rennell the whole episode lies beyond about 0.7.

**Proposal.** `at`: {"leg": 55, "fraction": 0.89}, `low`. `location_note`: "Marching
inland toward Calpe, Xenophon's cavalry meet old men who tell of the siege. The
division marches on till supper, firing the country, and camps on a knoll forty stades
from the enemy's fires about the Arcadians' knoll, which lay by villages thirty stades
from the sea. The point is that camp, within some seventy stades of Calpe; the
direction is unstated, and his route was inland of the drawn line."

**For the owner:** approve. Recompute when Phase 5 redraws leg 55.

### <a id="vi12"></a>VI.12 Burial of the dead and the cenotaph (`burial-of-the-dead-cenotaph`)

**Now:** `at` {"place": "calpe"}, `medium`. Both burials lie inland of Calpe, direction unstated.

**What the text says.**
- The day after the meeting, the army marches out and buries the Arcadians, five days
  dead, where they fell. It raises a wreathed cenotaph for the missing and returns to
  camp the same day (6.4.9).
- Later, on the way to the battle, it buries Neon's foragers. The bodies begin "before
  they had gone two miles" and run to a common grave on the road out of the villages
  (6.5.1).

**A place of the dataset?** Calpe is the base. Both sites are inland: the first by the
villages about 30 stades from the sea, the second from under two miles out.

**The text's figures.** Thirty stades and "two miles"; no direction.

**Commentators and gazetteers.**
- Ainsworth p. 218: "burying the dead, and erecting a cenotaph". No site.
- Ainsworth p. 219: the second burial on the march out. No site.
- Rennell does not mention it.
- No gazetteer entry applies.

**Proposal.** Stays as it is.

**For the owner:** decline.

### <a id="vi14"></a>VI.14 The death of Cheirisophus (`death-of-cheirisophus`)

**Now:** `at` {"place": "calpe"}, `medium`. Reported in passing at Calpe; the text does not say where he died.

**What the text says.**
- Cheirisophus marches along the seaboard and "without check reached Calpe Haven"
  (6.3.10).
- Xenophon arrives the next day, and the army bivouacs on the beach by the harbour
  (6.4.1).
- The day after, it buries the dead and returns to camp (6.4.9).
- At the meeting the next day, Cheirisophus "had already died under medical treatment
  for fever", and Neon has his place (6.4.9).
- So he was alive at Calpe and dead by the meeting held there, with the army camped at
  the haven throughout.

**A place of the dataset?** Calpe.

**The text's figures.** Not needed.

**Commentators and gazetteers.**
- Rennell p. 265, on Calpe: "**At this place Cheirisophus died**; having been long ill."
- Ainsworth p. 218 reports the death in his Calpe narrative without naming the place.
- Pleiades 511285 Kalpe is the dataset's Calpe, an existing waypoint (Ainsworth p.
  218, Rennell pp. 260-265).

**Proposal.** `at` {"place": "calpe"}, `confidence`: **`high`**. `location_note`:
"Cheirisophus reached Calpe Haven by the seaboard ahead of the others. By the meeting
two days after the reunion he had died there under treatment for fever, while the army
lay camped by the haven, and Neon had taken his command. Rennell says he died at Calpe."

**For the owner:** approve. The text's sequence and a commentator with a page place it.

### <a id="vi16"></a>VI.16 Neon's foragers cut down; the night alarm at the camp (`neon-foragers-pharnabazus-cavalry`)

**Now:** `at` {"place": "calpe"}, `medium`. Villages "close by"; later battle about sixty stades out.

**What the text says.**
- Neon leads two thousand men to villages a Heracleot says are close by. Pharnabazus's
  cavalry kill five hundred, and the rest flee into the hills.
- Xenophon brings in the remnant.
- At sunset the Bithynians rush the pickets of the camp (6.4.22).
- The next march finds the bodies starting within two miles of camp and lying thick on
  the road out of the villages (6.5.1).

**A place of the dataset?** Calpe for the camp and the night alarm. The slaughter was at
the villages, somewhat inland.

**The text's figures.** "Two miles" to the first bodies (6.5.1). The seven miles of
6.5.28 is the way back from the battlefield beyond the villages, not the villages
themselves.

**Commentators and gazetteers.** Ainsworth p. 219 says "a partial incursion" and gives no
site. Rennell p. 265: "500 more being cut off", no site.

**Proposal.** Stays as it is. The note's "some sixty stades" would be better as "within a
few miles" (see the errors below).

**For the owner:** decline.

### <a id="vi18"></a>VI.18 The battle against Spithridates and Rhathines (`battle-near-calpe-spithridates`)

**Now:** `at` {"place": "calpe"}, `medium`. Beyond the gully at the villages, about sixty stades from the camp.

**What the text says.**
- The army marches out, burying Neon's dead. About midday it forages at the villages
  and sights the enemy two miles off (6.5.7).
- Xenophon argues it across the wooded gully (6.5.14, 6.5.22).
- The enemy is routed. A trophy is raised where the first encounter took place, and the
  army goes back to the sea at sunset, "something like seven miles to camp" (6.5.28).

**A place of the dataset?** Calpe is the base. The field is about 11 km inland, direction
unstated.

**The text's figures.** Seven miles (60 stades) from the camp.

**Commentators and gazetteers.**
- Ainsworth pp. 219-220: the enemy behind "a narrow and deep ravine six miles from the
  promontory". No site.
- Rennell p. 265: "a general battle", no site.
- No gazetteer entry applies.

**Proposal.** Stays as it is.

**For the owner:** decline. No allowed source places the gully or the field.

### <a id="vi20"></a>VI.20 The booty march through Bithynia (`booty-march-bithynia`)

**Now:** `at` {"leg": 56, "fraction": 0.5}, `low`. The turn's place on the road is unstated.

**What the text says.** From Calpe the army marches home through Bithynia, first by the
main road. Finding nothing, it turns sharply and marches a day and a night the other
way, taking slaves and cattle. It reaches Chrysopolis on the sixth day (6.6.35).

**A place of the dataset?** No. Chrysopolis is the sale of the spoils (VI.21).

**The text's figures.** Six days in all, with the day-and-night reversal somewhere
inside them. The text does not say on which day. Half-way along stands for "somewhere
on the road".

**Commentators and gazetteers.**
- Ainsworth p. 222: "resolved to march back one day and a night". No place.
- Rennell p. 265: six days at 13–14 British miles a day, no mention of the turn.
- No gazetteer entry applies.

**Proposal.** Stays as it is.

**For the owner:** decline.

## Book VII

### <a id="vii7"></a>VII.7 Anaxibius sends Xenophon back to the army (`xenophon-sent-back`)

**Now:** `at` {"leg": 59, "fraction": 0.5}, `medium`. Xenophon sails from Parium; Medosades finds him at Selybria, about halfway along the leg; the army goes on to Perinthus.

**What the text says.** At Parium Anaxibius gives Xenophon a thirty-oared galley, a letter of authority and an order telling the Perinthians to escort him "on horseback to the army". He crosses and is welcomed, but the text does not say where (7.2.3). Medosades comes "by sea" to meet him and is refused, and then "the Hellenes proceeded to Perinthus" (7.2.10). Later Xenophon recalls this second visit as made "in Selybria" after he had crossed from Parium (7.2.28).

**A place of the dataset?** Selymbria (stage 84, `high`) is the one place the text names in this episode, and only for Medosades' visit. With `{"place": "selymbria"}` the stage slider would show the episode only at stage 84, after Salmydessus. A leg 59 fraction shows it at stage 79, where the story is.

**The text's figures.** There are none. Dakyns' note at 7.5.14 puts Selybria about 44 miles from Byzantium, "two-thirds of the way to Perinthus". Leg 59, however, starts at the villages above Byzantium, not at Byzantium. Selymbria's nearest point on the drawn leg is at **0.467**, 10.2 km off the line.

**Commentators and gazetteers.** Ainsworth p. 227 says Medosades was sent by sea "to Selymbria, now Silivri, between Byzantium and Perinthus". That coordinate is already a waypoint in data/reconstructions.json (Pleiades 511414, 41.0785 N 28.2477 E, gazetteer). Parium is Pleiades 511354 (40.4237 N 27.0703 E, precise) and is not in the dataset. Rennell pp. 266–267 gives Anaxibius' aim, Perinthus, and no spot. Paradeisopoulos has nothing on it.

**Proposal.** `at`: {"leg": 59, "fraction": 0.47}, `confidence`: `medium`, `location_note`: "At Parium Anaxibius gives Xenophon a galley and an order for the Perinthians to escort him to the army. He later recalls that Medosades' second visit came to him in Selybria after he crossed from Parium, and the army then went on to Perinthus. Ainsworth (p. 227) names Selybria, which Dakyns' note puts two-thirds of the way from Byzantium to Perinthus, as the meeting place; it stands 10 km off this leg about 47% along. Where the army welcomed him is not said."

**For the owner:** approve. The fraction moves only slightly; the note gains its sources. Question: do you prefer `{"place": "selymbria"}`, `medium`, at the cost of the slider showing it at stage 84?

### <a id="vii9"></a>VII.9 The night ride to Seuthes and the pact in the tower (`pact-with-seuthes`)

**Now:** `at` {"leg": 60, "fraction": 0.15}, `medium`. The tower is sixty stades from the camp under Perinthus.

**What the text says.** That night Xenophon rides with his deputation "sixty furlongs" to Seuthes' army (7.2.15). They pass deserted watch-fires and find Seuthes in a well-guarded tower ringed with bridled horses (7.2.15). The country is the Thynians' (7.2.21). They are back in camp before day (7.3.1). No direction is given.

**A place of the dataset?** No. The tower is not a place in the dataset.

**The text's figures.** 60 stades × 0.1878 km (the project's stadion) = 11.3 km. On the 76.1 km drawn leg that is 0.148, so the current 0.15 is the text's own figure. The point lies at 41.064 N 28.006 E. The figure is a distance, not a position along a known road.

**Commentators and gazetteers.** Rennell p. 267 says Seuthes "was at first encamped at 60 stadia distant from Perinthus, inland", which agrees with the leg's northward start. Ainsworth p. 228 says only that Xenophon found Seuthes "in a castle much upon his guard". Pleiades has no entry for the tower.

**Proposal.** `at` and `confidence` unchanged. `location_note`: "The tower stands sixty stades, about 11 km, from the camp under Perinthus, which is 15% along this leg. Rennell (p. 267) reads it as inland of Perinthus; the text gives no direction. The deputation rides back to camp before dawn."

**For the owner:** approve. Only the note changes: it now says where 0.15 comes from and cites Rennell.

### <a id="vii11"></a>VII.11 Seuthes meets the army; it votes to serve him (`seuthes-meets-the-army`)

**Now:** `at` {"leg": 60, "fraction": 0.25}, `low`. Seuthes meets them three miles out; the villages are reached that afternoon, some 15–25 km along.

**What the text says.** The army votes at dawn, packs and marches. Before it has gone "much more than three miles" Seuthes meets it (7.3.3). He offers villages "just far enough off" to whet the appetite. These are reached in the afternoon, and the vote to serve him is taken there (7.3.9). The villages lie on Perinthus' side of the mountains crossed that night (7.3.40).

**A place of the dataset?** No.

**The text's figures.** Dakyns' "three miles" stands for thirty stades (his note at 7.5.14 for the same phrase), which is 5.6 km and fraction 0.074. That marks the meeting, not the villages. Getting from a morning start to the villages by afternoon adds an unstated distance. 0.25 (19 km, at 41.131 N 28.024 E) is a fair guess, but the text gives no figure that improves it.

**Commentators and gazetteers.** Ainsworth p. 228 describes the feasting without placing it. Rennell p. 267 places nothing between the tower and the mountain. Pleiades has nothing.

**Proposal.** Stays as it is.

**For the owner:** decline. Nothing sharper can be had.

### <a id="vii12"></a>VII.12 Seuthes' Thracian banquet (`seuthes-banquet`)

**Now:** `at` {"leg": 60, "fraction": 0.25}, `low`. The dinner is in a neighbouring village of Seuthes' own.

**What the text says.** After the vote the generals dine "at a neighbouring village which was in his possession" (7.3.9). Heracleides works the guests at the doors (7.3.16); the dinner, gifts and toast follow (7.3.21, 7.3.28). The night march starts from here at midnight (7.3.33, 7.3.40).

**A place of the dataset?** No.

**The text's figures.** None beyond VII.11. A neighbouring village is the same spot at this scale.

**Commentators and gazetteers.** Ainsworth p. 228 tells of the "great feasting" and Heracleides of Maronea, without a place. Rennell pp. 267–268 has nothing. Pleiades has nothing.

**Proposal.** Stays as it is, at the same fraction as VII.11.

**For the owner:** decline.

### <a id="vii13"></a>VII.13 The night march over the pass and the sack of the villages (`night-march-over-the-snow-pass`)

**Now:** `at` {"region": "thynians"}, `low`. Midnight march, the pass by midday, the villages beyond, the camp in the Thynian lowland.

**What the text says.** The column leaves at midnight with guides. At dawn it halts while Seuthes checks the snow for tracks (7.3.40). By midday he has "gained the top of the pass" and looks down on the villages in the plain. Xenophon seizes the heights; 1,000 captives and 2,000 cattle are taken (7.3.46). The next day Seuthes burns the villages and camps "in the lowland country of the Thynians" (7.4.1).

**A place of the dataset?** The Thynian region is right: the villages beyond the pass open onto the Thynian lowland. Its marker stands at 0.776 of leg 60.

**The text's figures.** About twelve hours of marching, but no distance. A leg fraction for the pass would have to fall somewhere between 0.25 and 0.78, and no figure narrows that.

**Commentators and gazetteers.** Rennell pp. 267–268 says they gained the summit of the ridge north of Perinthus and came down into "the plain of the Thyni", the plains between that ridge and the Euxine, with Thynias "now called Aineada". That is already a waypoint in data/reconstructions.json (Pleiades 511443 Thynias, 41.8841 N 27.9858 E, gazetteer), and it lies 29.5 km off the end of leg 60. Ainsworth p. 228 says they passed "a mountain covered with snow" and came to villages, without naming the pass. Paradeisopoulos 2013 p. 682 (Table 5) lists "With Seuthes at the land of Thyni" with no figures.

**Proposal.** Stays as it is.

**For the owner:** decline. The region is the honest `at`; Rennell supports it but adds no spot.

### <a id="vii14"></a>VII.14 Frozen wine and frost-bitten ears (`thracian-frost`)

**Now:** `at` {"region": "thynians"}, `low`. The cold strikes the camp in the Thynian lowland.

**What the text says.** In the camp "in the lowland country of the Thynians" the dinner water and the wine in the jars freeze, and noses and ears are frost-bitten (7.4.1).

**A place of the dataset?** The text names the Thynian country for it, so the region is exactly right.

**The text's figures.** None.

**Commentators and gazetteers.** Rennell p. 268 gives the plain of the Thynians as above, with no camp site. Ainsworth p. 228 does not mention the frost.

**Proposal.** Stays as it is.

**For the owner:** decline.

### <a id="vii15"></a>VII.15 Episthenes offers his life for a captive boy (`episthenes-and-the-boy`)

**Now:** `at` {"region": "thynians"}, `low`. A night raid from the lowland camp reaches the hill villages at daybreak.

**What the text says.** The young men take to "the villages on the skirts of the hills". Seuthes and Xenophon set out by night and reach them by daybreak, and the Episthenes scene follows (7.4.5).

**A place of the dataset?** No. The skirts of the Thynian hills fall within the region.

**The text's figures.** A night's march out of the lowland camp, with no distance.

**Commentators and gazetteers.** Ainsworth pp. 228–229 and Rennell pp. 267–268 do not mention it. Pleiades has nothing.

**Proposal.** Stays as it is.

**For the owner:** decline.

### <a id="vii16"></a>VII.16 The Thynians' night attack on Xenophon's quarters (`thynian-night-attack`)

**Now:** `at` {"region": "thynians"}, `low`. Xenophon's picked troops are in the highest village on the skirts of the hills.

**What the text says.** Xenophon camps in "the highest village on the skirts of the hills", the rest nearby "among the highland Thracians" (7.4.5). After a sham parley the Thynians come down at night and fire the stockaded houses (7.4.12). A trumpet signals the sally, Seuthes rides up, and the next day the hill folk submit (7.4.18).

**A place of the dataset?** No. The Thynian region is right.

**The text's figures.** None.

**Commentators and gazetteers.** Rennell p. 268 notes that no Thynians are heard of until the army has crossed the mountains, which supports the region. Ainsworth does not mention the attack.

**Proposal.** Stays as it is.

**For the owner:** decline.

### <a id="vii17"></a>VII.17 The pay quarrel at the Delta (`delta-pay-quarrel`)

**Now:** `at` {"region": "delta_of_thrace"}, `low`. The army crosses toward the Thracians above Byzantium; the Delta's locality is unknown.

**What the text says.** "Crossing over in the direction of the Thracians above Byzantium" they reach "the Delta, as it is called", in the country of Teres the Odrysian. Heracleides brings back only twenty days' pay, and Bisanthe, Ganos and Neontichos are dropped (7.5.1). The generals scene follows (7.5.8). From there they keep the Pontus on the right to Salmydessus.

**A place of the dataset?** The region is the right `at`. Its extent is `unknown` and its marker sits at 0.831 of leg 60.

**The text's figures.** None.

**Commentators and gazetteers.**
- **Dakyns' note at 7.1.33:** the locality is unknown; it lay between Byzantium and Salmydessus, "possibly at Declus (mod. Derkos)", or it was the whole narrow neck between the Euxine, Bosporus and Propontis.
- **Rennell p. 268:** the triangle between the Euxine, Propontis and Bosporus with Byzantium at its apex. He rejects D'Anville's point of Dercon because the text calls it a country (already a note in data/reconstructions.json).
- **Ainsworth p. 228:** says only that it "lay above Byzantium".
- **Pleiades:** 511231 *Delkos* (41.2999 N 28.6784 E, precise) is a gazetteer point for Dakyns' candidate. It is 49.5 km off leg 60 and 18 km off leg 58. Rennell's reading is against it.
- **Paradeisopoulos 2013 p. 682:** lists the Delta with no figures.

**Proposal.** `at` and `confidence` unchanged. `location_note`: "Crossing toward the Thracians above Byzantium, the army reaches the Delta, in Teres' country. Its locality is unknown: Dakyns' note suggests Declus (Derkos) or the whole neck between the Euxine, the Bosporus and the Propontis, and Rennell (p. 268) takes it as that triangle, rejecting the point at Derkos. The dataset's point is indicative."

**For the owner:** approve. Only the note changes, recording both readings. Recording Delkos as a sourced `alternatives` entry on the Delta is a separate question about places, not about this episode.

### <a id="vii21"></a>VII.21 Medosades' warning and the arrears won from Seuthes (`seuthes-pays-up`)

**Now:** `at` {"place": "selymbria"}, `medium`. Seuthes' camp is not located; the cattle reach the army in its villages above Selybria.

**What the text says.** Seuthes moves his camp "to some considerable distance", and the Greeks quarter in villages "on the road to the sea" that belong to Medosades (7.7.1). Medosades orders them out and his Odrysian companion leaves in shame (7.7.5). Xenophon goes with the Lacedaemonians to Medosades (7.7.14) and then to Seuthes, where he gives his speech (7.7.21–7.7.43). Seuthes pays, and the next day the cattle are driven to the army (7.7.51). The army was last placed on the flats above Selybria (7.5.14, the muster of 7.6), and next sails to Lampsacus (7.8.1).

**A place of the dataset?** Selymbria is the nearest named place the text implies, so `medium` is right. The text never says the villages of 7.7.1 are above Selybria; the current note says so as fact.

**The text's figures.** None.

**Commentators and gazetteers.** Ainsworth p. 229 summarises the "small remuneration" without a place. Rennell p. 270 says the army camped near Selymbria after Salmydessus, with no later move. Pleiades has nothing.

**Proposal.** `at` and `confidence` unchanged. `location_note`: "After Seuthes moves his camp some distance off, the army quarters in Medosades' villages on the road to the sea. The text does not place them, but it last puts the army on the flats above Selybria and next sails from there to Lampsacus. Seuthes' camp, where Xenophon wins the arrears, is not located; the cattle and slaves are driven to the army the next day."

**For the owner:** approve. This is a note correction: it replaces "its villages above Selybria" with what the text says.

### <a id="vii23"></a>VII.23 The holocaust at Ophrynium and the horse returned (`ophrynium-holocaust`)

**Now:** `at` {"leg": 63, "fraction": 0.3}, `low`. Ophrynium is not in the dataset; the fraction is a rough day's march.

**What the text says.** The day after the sacrifice at Lampsacus, Xenophon "went on to Ophrynium" and burns whole swine. That same day Bion and Nausicleides arrive and buy back his horse. "From that place" they march through the Troad (7.8.1). DECISIONS D66 treats the trip to Ophrynium as Xenophon's own.

**A place of the dataset?** No. Dardanus (40.05 N 26.39 E, not a stage) is 5.3 km away, but the text does not name it.

**The text's figures.** One day, no distance. Lampsacus to the Pleiades point is 46 km in a straight line.

**Commentators and gazetteers.** Ainsworth p. 229 calls Ophrynium "a town of Dardania, near which stood the grove of Hector", and places Xenophon's sacrifice there. Pleiades 550787 *Ophryneion* is at 40.0247 N 26.3378 E, precise (Barrington 56 C1), between Rhoeteum and Dardanus, 1.5 km north-east of İntepe; that is a gazetteer coordinate. On the drawn line its nearest point is leg 63 at **0.347**, 36.4 km off the line. Rennell p. 271 and Paradeisopoulos have nothing.

**Proposal.** `at`: {"leg": 63, "fraction": 0.35}, `confidence`: `low`, `location_note`: "Ophrynium, not in the dataset, is Pleiades' Ophryneion on the Hellespont shore between Rhoeteum and Dardanus, which Ainsworth (p. 229) gives as a town of Dardania by the grove of Hector. Xenophon reaches it the day after Lampsacus. It lies 36 km west of this leg, and the share is the leg's nearest point to it."

**For the owner:** approve. If Ophrynium is added as a place (side task C, Pleiades 550787), the episode should become `{"place": "ophrynium"}`, `high`, because the text names it for the sacrifice and the horse's return. It would be drawn off the line like VII.1 at Chalcedon, and the slider would show it from the stage in force at 7.8.1.

### <a id="vii24"></a>VII.24 Over Mount Ida and down the Mysian coast to Pergamum (`over-ida-to-pergamum`)

**Now:** `at` {"place": "mount_ida"}, `medium`. The text gives the stretch as a list of stops across seven legs, and the symbol goes at the Ida crossing.

**What the text says.** Through the Troad, over Mount Ida to Antandrus, along the Mysian seaboard to the plain of Thebe (7.8.1). Then through Adramyttium and Certonus "by Atarneus" into the plain of the Caicus, and on to Pergamum (7.8.8).

**A place of the dataset?** Mount Ida (stage 87) is still the best single `at`. The episode is the passage, not the crossing, so `high` is not claimed.

**The text's figures.** None.

**Commentators and gazetteers.** Ainsworth p. 230 gives the whole stretch:
- Antandrus "under the mountain and upon the sea-shore";
- the plain of Thebes as the plain of Adramyttium;
- Certonus as Karene in the Kelles liman (already a waypoint in data/reconstructions.json);
- Atarneus "between Adramyttium and Pitane".

Rennell p. 271 gives Lampsacus, the Troad, Antandrus, Adramyttium and Pergamus.

Pleiades has several entries:
- 550592 *Ida (mountain)*, 39.6927 N 26.8192 E, is 7 km from the dataset's Ida;
- 550919 *Thebe*, 39.5974 N 27.0202 E, is 0.7 km off the line at the end of leg 66;
- 550675 *Kytonion?/Kertonos?*, 39.2916 N 27.0926 E, is 8.8 km off leg 68;
- 550469 *Atarneus*, 39.0915 N 26.9213 E, precise, is **23.1 km** west of the line, which runs inland through the dataset's Certonus.

**Proposal.** Stays as it is.

**For the owner:** decline. Question: add Atarneus as a place (Pleiades 550469, a name Xenophon writes, `route_nearby`, 7.8.8)? It would not change this episode. The 23 km gap is a diagnostic on the inland Certonus–Caicus legs.

### <a id="vii27"></a>VII.27 The fighting retreat across the Carcasus (`fighting-retreat-across-the-carcasus`)

**Now:** `at` {"leg": 70, "fraction": 0.5}, `low`. The retreat recrosses the Carcasus, which is not in the dataset; the midpoint is a placeholder.

**What the text says.** Under arrows and slingstones, with relief from Parthenium, Apollonia and Comania, the raiders drive the stock in a hollow square. Gongylus and Procles come to help, and they "barely crossed the river Carcasus", nearly half wounded, before reaching home at Pergamum (7.8.14).

**A place of the dataset?** No. The tower (`low`) is located by no source: Ainsworth pp. 231–232 says only that Asidates "lay encamped in the plain", Rennell p. 271 "in the plain of Pergamus", and Pleiades has no entry.

**The text's figures.** None.

**Commentators and gazetteers.**
- **Ainsworth p. 232** paraphrases the crossing as "on passing the Caicus".
- **Pleiades 550624** *Karkasos (river)* is at 39.2535 N 27.3463 E, precise (Barrington 56 E3), a representative point for a river, not a crossing. It lies 19.4 km north-east of Pergamum and 22.6 km from the dataset's tower, 17.1 km off leg 70 at fraction 0.40.
- **Pleiades 550804** *Parthenion*, "probably along the modern Ilias Çay", is 4 km from that point and 24.9 km from the dataset's Parthenium.

On Pleiades' geography the tower would lie north-east of Pergamum beyond the Karkasos. The dataset puts it south-east of Pergamum, across the Caicus, which fits Ainsworth's reading.

**Proposal.** `at` and `confidence` unchanged. `location_note`: "The raiders retreat from the tower to Pergamum and barely cross the river Carcasus, which is not in the dataset. Pleiades sets the Karkasos north-east of Pergamum, 17 km off this leg, while Ainsworth (p. 232) reads the crossing as the Caicus. No source places the tower or the crossing, so the midpoint of the raid's leg is a placeholder."

**For the owner:** approve. Only the note changes. A drawn point would need a source for the tower. Adding the Carcasus as a place from Pleiades is not recommended: the river's representative point is not a crossing, and it contradicts the drawn raid line.

### <a id="vii30"></a>VII.30 The manuscripts' tally of the whole journey (`journey-tally-appendix`)

**Now:** `at` null, `low`. An editor's appendix listing the governors and summing the whole route.

**What the text says.** Dakyns prints it as a note at the close of 7.8 (in force: 7.8.20). It lists the king's governors and the independent tribes, then gives 215 stages, 1,155 parasangs, 34,650 stades, a year and three months. Dakyns adds that "the annotator apparently computes the distance from Ephesus to Cotyora".

**A place of the dataset?** No. It is a summary.

**The text's figures.** The totals cover Ephesus to Cotyora, not the whole march.

**Commentators and gazetteers.** Paradeisopoulos 2013 pp. 652–653 argues that the governors' list (7.8.25) may be authentic. On pp. 653–654 he reads the totals (7.8.26) as Ephesus to Cotyora, 5 parasangs short of the two earlier sums and at 29.79 stades to the parasang. Ainsworth p. 232 repeats the totals.

**Proposal.** `at` null and `confidence` unchanged. `location_note`: "An appendix in the manuscripts, printed by Dakyns as a note at the close of 7.8. It lists the king's governors of the lands traversed and gives totals of stages, parasangs and time that, as Dakyns notes, run from Ephesus to Cotyora rather than over the whole march. It belongs to no single place."

**For the owner:** approve. This is a note correction: "sums the whole route" is what the appendix claims, and Dakyns and Paradeisopoulos say the totals stop at Cotyora.

## Errors in the current notes, and observations beyond the episodes

None of these is fixed here. The first list is the current `location_note`s that the
reading found wrong; each is corrected in its entry's proposal above. The second is
outside `episodes.json`, for the local session or a later proposal; none of it is
needed for the episode proposals.

**In the current notes.**

| episode | what the note gets wrong | the correction |
| --- | --- | --- |
| I.34 | it counts the whole fourth stage to the trench (12/15) | the trench was met "in the middle of this day's march" (1.7.9), so 12/13.5 = 0.89 |
| II.7 | it leaves out the half stage after the trench and the four parasangs of 1.10.1 | about 0.6 |
| II.16 | "one on each day's march" | the text gives two stages and two canals, with no day for either |
| III.12 | "opening tenth" | the opening sixth |
| III.14 | "fifth stage from Mespila" | the fifth after the day of rest, the sixth from Mespila |
| III.15 | its fraction (0.58) | it lies before Zakho (0.603), the palace villages the army had just left |
| III.16 | "fourth day after the night march" | the third (the fourth from the palace villages) |
| III.19 | "a day's march" back | the text gives no distance, and both commentators call it short |
| IV.1 | "the fifth of twelve stathmoi" | the sixth |
| IV.2 | the second day in the mountains | the storm is the third day; "a little past the midpoint" is wrong too |
| IV.3 | "one day beyond the storm-day halt" | the volunteers leave from that halt the same afternoon, and the col falls at dawn of the fourth day |
| IV.18, IV.24, IV.25 | their shares are stathmos or parasang counts | they land 5 to 17 km from where the drawn line's own markers put the points the text counts to |
| V.14 | "eight of the leg's ten stages" | the eight are counted from the Mossynoecian frontier, not from Cerasus |
| VI.8 | "the gorge and the knoll lie some five kilometres inland" | the thirty stades are given for the villages only |
| VI.16 | the "sixty stades" | that is the return from the battlefield, not the villages' distance |
| VII.21 | "its villages above Selybria" | an inference; the text says only Medosades' villages on the road to the sea |
| VII.30 | "sums the whole route" | Dakyns' note and Paradeisopoulos 2013 p. 654 say the totals run from Ephesus to Cotyora |

**Beyond the episodes.** Checked against their sources on 2026-10-21 and the errors
fixed (`docs/STATUS.md`, "The side findings of `docs/EPISODE_LOCATIONS.md`"): 1, 2, 6, 7,
8, 9, 10 and 11 corrected in the data; 3 and 5 as notes on the legs; 4 overtaken by b3;
12 and 15 left as questions for the owner; 13 recorded in `docs/SOURCE_REVIEW.md`; 14 a
diagnostic on the tower's provenance.

1. **The Fenik waypoint** (`data/reconstructions.json`, Ainsworth "p. 151-153", the
   entry into the Carduchian mountains).
   - **Where it stands.** It is placed at 37.456 N 41.86 E, on the Tigris stem at
     Ainsworth's tabled latitude.
   - **Where it should be.** That latitude crosses the river twice, and the rule took the
     wrong reach. Pleiades 874648 Pinaka/Phaenica (37.4453 N 42.0525 E, precise) is the
     gazetteer entry for the very name Ainsworth gives (p. 155: Ammianus' Phoenica,
     "whence its present name Fenik"). It lies 16.6 km from the waypoint and 3 km from
     Rennell's ascent waypoint.
   - **The page.** The page should read p. 153 for the Jebel Judi and pp. 154-155 for
     Fenik.
2. **Leg 48's stathmoi.**
   - **The count.** `legs.json` counts 3 + 3 + 2 = 8.
   - **The commentators.** Ainsworth p. 190, Rennell p. 249 and Paradeisopoulos 2014
     pp. 245, 247 all read the Macrones' "three days" escort (4.8.5) as the same three
     stages as 4.8.1. That gives 5, or 6 with a day for the Colchian ascent.
   - **What depends on it.** The leg's km per stathmos does. The episode fractions do not:
     they use the markers.
3. **Leg 39's figures.** They count five stathmoi from Mespila to the Carduchi marker
   (3.4.10, 3.4.21). That leaves out the fifth (hill) stage, the four later marches and
   the retraced day, so the diagnostic of 128.8 km over 5 overstates a stage.
4. **Leg 39 and the commentators.** The drawn line turns into the Carduchian mountains
   about 17 km east of Cizre and never follows the Tigris above it. Ainsworth and Rennell
   put the plain villages at or above Jezireh (Cizre) and the ascent at Fenik, 11
   geographical miles above Jezireh.
   - **Projected onto the line.** Cizre falls at 0.88, Rennell's cliffs at 0.95 and Fenik
     at 0.96, all past the 0.81 marker.
   - **What that leaves.** Only 33 km for four marches, the retraced day and the night
     crossing, against their 60 to 80.
   - **For Phase 8.** This bears on b3: the line would run up the Tigris if the Centrites
     moved to the Botan mouth.
5. **Leg 27's figures** count the whole three-parasang stage to the King's Ditch. The
   text puts the ditch mid-march (1.7.9), and leg 28 then starts with half a stage.
6. **Greek section numbers in notes.**
   - **Where they occur.** Leg 39's note in `legs.json` cites "4.1.5", and
     `docs/DECISIONS.md` cites "4.1.2-3" and "4.3.2".
   - **The problem.** None of these is a mark in Dakyns (4.1.1 and 4.3.1 are in force).
     They are not `refs`, so the build does not catch them.
7. **Pages in `reconstructions.json`.**
   - Rennell "p. 32-33", the end of Lycaonia near Ereğli: the statement is on p. 36.
   - Rennell "pp. 260-265" for Harmene, Heraclea and Calpe: the heads are legible
     (Harmene p. 261 in a footnote, the landing at the Sangarius p. 264, Calpe = Kirpe
     p. 265).
   - Rennell "p. 246-247", the Colchian mountain: the identification is on p. 245.
8. **The Ilıca waypoint** (Paradeisopoulos 2013 p. 658) is computed as 15 km west of
   Natural Earth's Erzurum.
   - **A gazetteer method instead.** Pleiades 874410 Calcidava carries Barrington's
     "Ilıca" at 39.9061 N 41.0810 E, 3.3 km away, and would give the waypoint the
     gazetteer method.
   - **Traps.** Pleiades 874373 (Erzurum) also carries "Ilıca" name forms, and 874461
     Elegeia is at Pekeriç, far to the west.
9. **`armenian_snow_plain`'s mention** cites 4.5.12 for the frostbite, the snow-blindness
   and the men left behind. Those happen on the next day's march (leg 43; IV.14).
10. **Leg 61's note** says "Xenophon's earlier visit to Seuthes at Selybria (7.2.28)". At
    7.2.28 it is Medosades who came to Xenophon in Selybria.
11. **Leg 49's note** cites "5.2.32" for the return to Trapezus. Dakyns' marks in 5.2 end
    at 5.2.27, the mark in force there.
12. **Charmande.** The dataset's point lies about 55 km up the Euphrates from Hit, which
    Ainsworth p. 84 and Rennell p. 107 both identify as Charmande (both already
    waypoints on leg 26).
13. **Gazetteer traps.**
    - Pleiades 641191183 "Ḫinis" (northern Iraq) matches a search for Hınıs. It is not
      the Armenian town of Paradeisopoulos' palace and pass, which is in neither
      gazetteer.
    - Pleiades 884166 "Kapan" is Kafan in Armenia, not Ainsworth's Kapan Tagh.
14. **Pergamum.** Pleiades sets the Karkasos (550624) and Parthenion (550804) north-east
    of Pergamum. The dataset's Asidates' tower and Parthenium stand south-east. Both
    dataset points are `low`, and no allowed source locates the tower.
15. **Places a source supports and the dataset lacks.** These are for side task C or the
    places' own alternatives:
    - Pleiades 511231 Delkos, Dakyns' candidate for the Delta (7.1.33 note), which
      Rennell p. 268 rejects;
    - Pleiades 550469 Atarneus, 23 km west of the drawn line at Certonus;
    - Pleiades 550787 Ophryneion (VII.23, E2);
    - Pleiades 511354 Parium;
    - Pleiades 857113 Drilai (in the Gümüşhane basin, 57 km from the dataset's Drilae
      label).
