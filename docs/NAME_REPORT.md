# Name report

Written by `scripts/build.py` on every build. It lists the capitalised words in Dakyns' text that the name index (`data/name_index.json`) did not link to any place, for a human to review: most are people, gods and sentence-initial words, but a place the dataset lacks, or a spelling the index lacks, would show up here too. A word that also occurs in lower case anywhere in the text is left out as not a proper noun. A word that is not a place goes into `IGNORE` in `scripts/seed_name_index.py`, a form of a place into `EXTRA`, and a word that may name a place the index cannot link into `OPEN` with the note saying why the question is open; re-seed the index and rebuild.

## Summary

- Occurrences of place names linked to the map: 920, across 161 places and 248 surface forms.
- Named places with no linked occurrence: armenian_snow_plain, armenian_villages, asidates_tower, cilician_gates, cunaxa, euphrates_sources, kings_ditch, pyramus_river.
- Context objects (never named, never linked): gambrium, larisa_thessaly, marathon, plataea, salamis, taurus, zacynthus.
- Ambiguous forms left unlinked: 0 occurrences.
- Capitalised words set aside as not places (`ignore`): 195.
- Open questions (`open`): 43 words, each with its note below.
- Capitalised words matched by nothing: 0 distinct words.

## Open questions

Words that may name a place but are not linked, with the reason the question is open (the `OPEN` table of `scripts/seed_name_index.py`).

| word | count | first at | why open |
| --- | --- | --- | --- |
| Abydos | 1 | 1.1.5c | a place Xenophon names that the dataset lacks: the city on the Hellespont over against which Cyrus' third army gathered in the Chersonese; referenced, never visited |
| Argive | 2 | 4.2.6c, 4.2.13b | the ethnic of a soldier's or a person's city, a place the dataset lacks; the dataset gives such cities a person_origin entry elsewhere (Temnos, Phlius, Methydrium), so adding it with a Pleiades point is the owner's call (Argos) |
| Asia | 11 | 5.3.3c, 7.1.1, 7.1.19c | the continent across the straits from Thrace, and Asia Minor; not in the dataset, and like Hellas a question of whether a continent-scale label belongs on the map |
| Asiatics | 13 | 1.2.15b, 1.7.1, 1.8.1b | follows the Asia question: a form of Asia if it is added, ignored if not ('Asiatic Thrace' is already linked to Bithynian Thrace) |
| Aspendians | 1 | 1.2.10 | the ethnic of a soldier's or a person's city, a place the dataset lacks; the dataset gives such cities a person_origin entry elsewhere (Temnos, Phlius, Methydrium), so adding it with a Pleiades point is the owner's call (Aspendus, in Pamphylia: Epyaxa's guard) |
| Atarneus | 1 | 7.8.1b | a place Xenophon names that the dataset lacks, and on the march: the army passed by it between Certonus and the plain of the Caicus (seed_legs.py notes the gap on that leg); Pleiades 550469 |
| Bisanthe | 2 | 7.2.28b, 7.5.1b | a place Xenophon names that the dataset lacks: one of the three Propontis forts Seuthes promised Xenophon; referenced, never visited |
| Carcasus | 1 | 7.8.14b | a place Xenophon names that the dataset lacks, and on the march: the river Xenophon's party crossed retreating from the tower of Asidates; cited as a clue in data/legs.json; Pleiades 550624, Karkasos |
| Chaldaean | 1 | 4.3.1b | follows the Chaldaeans question |
| Chaldaeans | 2 | 4.3.1b, 5.5.10c | mercenaries beside the Armenians and Mardians, and a free tribe ranked with the Carduchians and Taochians; commentators often identify them with the Chalybes, but the text uses both names, so they are not linked to the Chalybes on a commentator's say-so |
| Cyzicus | 1 | 7.2.3b | a place Xenophon names that the dataset lacks: the city on the Propontis where Aristarchus met Anaxibius; referenced, never visited |
| Europe | 1 | 7.1.19c | the European shore over against Asia; follows the Asia question: a form of Asia if it is added, ignored if not |
| European | 1 | 7.6.31 | follows the Asia question: a form of Asia if it is added, ignored if not |
| Ganos | 1 | 7.5.1b | a place Xenophon names that the dataset lacks: one of the three Propontis forts Seuthes promised Xenophon; referenced, never visited |
| Greek | 6 | 1.3.1, 1.8.1, 1.9.28b | Dakyns' English for the Hellenes, and for their language; follows the Hellas question: a form of Hellas if it is added, ignored if not |
| Halys | 3 | 5.6.4d, 6.2.1 | a place Xenophon names that the dataset lacks: a river of the land route Hecatonymus describes as impassable without boats, and passed at its mouth on the voyage to Heraclea |
| Hellas | 47 | 1.2.1c, 1.3.1, 1.4.3c | Greece as a whole, the army's home and goal, named throughout; the dataset maps Greek cities and regions but no country-scale Hellas, and whether a broad label belongs on the map is the owner's call (one occurrence is a woman's name, the wife of Gongylus) |
| Helleens | 1 | 2.4.21c | a Gutenberg misprint of Hellenes; follows the Hellas question: a form of Hellas if it is added, ignored if not |
| Hellene | 15 | 1.8.16b, 1.8.16c, 1.9.5c | follows the Hellas question: a form of Hellas if it is added, ignored if not |
| Hellenes | 208 | 1.1.1, 1.1.5c, 1.2.1c | the army's own name for itself; follows the Hellas question: a form of Hellas if it is added, ignored if not |
| Hellenic | 43 | 1.1.1b, 1.2.1, 1.3.1 | follows the Hellas question: a form of Hellas if it is added, ignored if not |
| Iris | 2 | 5.6.4d, 6.2.1 | a place Xenophon names that the dataset lacks: a river of the land route in Hecatonymus' speech, and passed at its mouth on the voyage to Heraclea |
| Jason | 1 | 6.2.1 | 'Jason's beach', a place on the Pontic coast, but only in the coasting passage of Book VI, chapter 2, that Dakyns' note marks as suspected by commentators; not linked |
| Locrian | 1 | 7.4.18 | the ethnic of a soldier's or a person's city, a place the dataset lacks; the dataset gives such cities a person_origin entry elsewhere (Temnos, Phlius, Methydrium), so adding it with a Pleiades point is the owner's call (Locris) |
| Lycium | 1 | 7.8.1 | the Lyceum at Athens, where Cleagoras' painting hung; a site within Athens, below the map's scale, and only a form of Athens if the owner wants it linked |
| Lycus | 1 | 6.2.1 | a place Xenophon names that the dataset lacks: the river through the plain of Heraclea, where the army lay |
| Macistian | 1 | 7.4.12b | the ethnic of a soldier's or a person's city, a place the dataset lacks; the dataset gives such cities a person_origin entry elsewhere (Temnos, Phlius, Methydrium), so adding it with a Pleiades point is the owner's call (Macistus in Triphylia, per Dakyns' note) |
| Mardian | 1 | 4.3.1b | a contingent of mercenaries with the Armenians and Chaldaeans; the dataset gives a contingent its land elsewhere (Hyrcania), so a Mardian entry is the owner's call |
| Mariandynians | 1 | 6.2.1 | a place Xenophon names that the dataset lacks: the people in whose land Heraclea lies; a label the dataset could carry like the other peoples |
| Neontichos | 1 | 7.5.1b | a place Xenophon names that the dataset lacks: one of the three Propontis forts Seuthes promised Xenophon; referenced, never visited |
| Oetean | 1 | 4.6.11b | the ethnic of a soldier's or a person's city, a place the dataset lacks; the dataset gives such cities a person_origin entry elsewhere (Temnos, Phlius, Methydrium), so adding it with a Pleiades point is the owner's call (Oeta) |
| Ophrynium | 1 | 7.8.1 | a place Xenophon names that the dataset lacks, and on Xenophon's own way: where he sacrificed to Zeus Meilichios on leaving Lampsacus for the Troad; Pleiades 550787, Ophryneion |
| Parians | 1 | 7.3.9c | the people of Parium (Greek Parianoi, not Parioi of Paros), envoys to Medocus; follows the Parium question |
| Parium | 3 | 7.2.3b, 7.2.21b, 7.3.9c | a place Xenophon names that the dataset lacks: Anaxibius' harbour on the Propontis, from which Xenophon crossed to rejoin the army in Thrace; Pleiades 511354 |
| Parthenius | 2 | 5.6.4d, 6.2.1 | a place Xenophon names that the dataset lacks: a river of Paphlagonia in Hecatonymus' speech and on the voyage to Heraclea; not the Mysian Parthenium (NOT_FORMS keeps them apart) |
| Pellene | 1 | 5.2.12b | the ethnic of a soldier's or a person's city, a place the dataset lacks; the dataset gives such cities a person_origin entry elsewhere (Temnos, Phlius, Methydrium), so adding it with a Pleiades point is the owner's call (Pellene in Achaea, named directly) |
| Phocaean | 1 | 1.10.1 | the ethnic of a soldier's or a person's city, a place the dataset lacks; the dataset gives such cities a person_origin entry elsewhere (Temnos, Phlius, Methydrium), so adding it with a Pleiades point is the owner's call (Phocaea: Cyrus' concubine; the Milesian woman beside her gives Miletus its mention) |
| Pholoe | 1 | 5.3.7b | a place Xenophon names that the dataset lacks: the mountain from which the game for Xenophon's festival at Scillus came; part of his account of Scillus, never on the march |
| Selinus | 2 | 5.3.3d | a place Xenophon names that the dataset lacks: two rivers of that name, one through Xenophon's estate at Scillus, one past the temple of Artemis at Ephesus; minor, and the owner may prefer them as detail of Scillus and Ephesus |
| Soli | 1 | 1.2.21 | a place Xenophon names that the dataset lacks: the Cilician coastal city whose people stayed in Tarsus when the rest fled |
| Thermodon | 3 | 5.6.4d, 6.2.1, 7.5.14d | a place Xenophon names that the dataset lacks: the first river of the land route in Hecatonymus' speech, passed at its mouth on the voyage; one occurrence is in Dakyns' note to 7.5 that the parser left in the body |
| Thurii | 1 | 5.1.1 | the ethnic of a soldier's or a person's city, a place the dataset lacks; the dataset gives such cities a person_origin entry elsewhere (Temnos, Phlius, Methydrium), so adding it with a Pleiades point is the owner's call (Thurii, in Italy, named directly) |
| Tralles | 1 | 1.4.8 | a place Xenophon names that the dataset lacks: the city where Cyrus held the deserters' families |

## Capitalised words matched by nothing

None: every capitalised word is linked, ignored or an open question.
