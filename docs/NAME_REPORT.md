# Name report

Written by `scripts/build.py` on every build. It lists the capitalised words in Dakyns' text that the name index (`data/name_index.json`) did not link to any place, for a human to review: most are people, gods and sentence-initial words, but a place the dataset lacks, or a spelling the index lacks, would show up here too. A word that also occurs in lower case anywhere in the text is left out as not a proper noun. To silence a word that is not a place, add it to `ignore` in the index; to link one, add it to `forms` (or to `EXTRA` in `scripts/seed_name_index.py` so a re-seed keeps it).

## Summary

- Occurrences of place names linked to the map: 911, across 161 places and 238 surface forms.
- Named places with no linked occurrence: armenian_snow_plain, armenian_villages, asidates_tower, cilician_gates, cunaxa, euphrates_sources, kings_ditch, pyramus_river.
- Context objects (never named, never linked): gambrium, larisa_thessaly, marathon, plataea, salamis, taurus, zacynthus.
- Ambiguous forms left unlinked: 0 occurrences.
- Capitalised words matched by nothing: 248 distinct words.

## Capitalised words matched by nothing

| word | count | first at |
| --- | --- | --- |
| I | 660 | 1.2.1c, 1.3.1, 1.3.5b |
| Xenophon | 275 | 1.8.10c, 2.4.13b, 2.5.24c |
| Cyrus | 230 | 1.1.1, 1.1.1b, 1.1.5b |
| Hellenes | 208 | 1.1.1, 1.1.5c, 1.2.1c |
| Seuthes | 120 | 5.1.10b, 7.1.1b, 7.1.6c |
| Clearchus | 94 | 1.1.5c, 1.2.1, 1.2.1c |
| Cheirisophus | 87 | 1.4.1, 2.1.4, 2.2.1 |
| Tissaphernes | 68 | 1.1.1, 1.1.1b, 1.1.5b |
| Hellas | 47 | 1.2.1c, 1.3.1, 1.4.3c |
| Hellenic | 43 | 1.1.1b, 1.2.1, 1.3.1 |
| Cleander | 34 | 6.2.10b, 6.4.13b, 6.6.1 |
| Ariaeus | 32 | 1.8.1b, 1.9.28b, 1.10.1 |
| Menon | 29 | 1.2.1c, 1.2.10b, 1.2.15c |
| Proxenus | 25 | 1.1.9c, 1.2.1, 1.5.8c |
| Anaxibius | 24 | 5.1.1, 6.1.11b, 6.1.29c |
| Timasion | 23 | 3.1.42b, 3.2.31c, 5.6.15b |
| Heracleides | 21 | 7.3.9c, 7.3.21c, 7.5.1 |
| Medosades | 19 | 7.1.1b, 7.2.10, 7.2.21b |
| Agasias | 17 | 3.1.27b, 4.1.19c, 4.7.6b |
| Dexippus | 16 | 5.1.10b, 6.1.29c, 6.6.2b |
| Aristarchus | 15 | 7.2.3b, 7.2.10b, 7.2.15b |
| Cleanor | 15 | 2.1.4c, 2.5.24c, 3.1.42b |
| Hellene | 15 | 1.8.16b, 1.8.16c, 1.9.5c |
| Orontas | 14 | 1.6.1, 1.6.6b, 1.9.28b |
| Asiatics | 13 | 1.2.15b, 1.7.1, 1.8.1b |
| Zeus | 12 | 1.8.10c, 3.1.7b, 3.2.2b |
| Asia | 11 | 5.3.3c, 7.1.1, 7.1.19c |
| Phalinus | 11 | 2.1.4c, 2.1.13b, 2.1.13c |
| Pharnabazus | 10 | 5.6.20b, 6.4.22b, 6.5.1d |
| Silanus | 10 | 1.7.15b, 5.6.9c, 5.6.15b |
| Socrates | 10 | 1.1.9c, 1.2.1, 2.5.24c |
| Abrocomas | 8 | 1.3.15c, 1.4.1, 1.4.3b |
| Callimachus | 8 | 4.1.19c, 4.7.6b, 5.6.9b |
| Sophaenetus | 8 | 1.1.9c, 1.2.1, 1.2.1c |
| Syennesis | 8 | 1.2.10, 1.2.21, 1.4.3b |
| Episthenes | 7 | 1.10.3c, 4.6.1, 7.4.5b |
| Mithridates | 7 | 2.5.24c, 3.3.1, 3.3.3b |
| Tiribazus | 7 | 4.4.1b, 4.4.5b, 4.4.12b |
| Xenias | 7 | 1.1.1, 1.2.1, 1.2.10 |
| Apollo | 6 | 1.2.1c, 3.1.1d, 5.3.3b |
| Artemis | 6 | 1.6.1, 3.2.2c, 5.3.3b |
| Coeratadas | 6 | 7.1.27c, 7.1.33b, 7.1.39b |
| Greek | 6 | 1.3.1, 1.8.1, 1.9.28b |
| Lycius | 6 | 1.10.8c, 3.3.18b, 4.3.17b |
| Medocus | 6 | 7.2.28b, 7.3.9c, 7.7.1 |
| Philesius | 6 | 3.1.42b, 5.3.1, 5.6.25b |
| Polycrates | 6 | 4.5.19b, 5.1.10b, 7.2.15b |
| Yes | 6 | 4.8.1b, 5.8.1, 5.8.5b |
| Artaxerxes | 5 | 1.1.1, 1.1.1b, 2.4.21c |
| Charminus | 5 | 7.6.1, 7.6.37b, 7.7.5b |
| Corylas | 5 | 5.5.2c, 5.5.18b, 5.6.9b |
| Eurylochus | 5 | 4.2.13b, 4.7.6b, 7.1.27c |
| Heracles | 5 | 4.8.22, 6.2.1, 6.2.10b |
| Lycon | 5 | 5.6.25b, 6.2.1b, 6.2.4b |
| O | 5 | 3.1.21d, 7.2.28b, 7.3.21c |
| Phryniscus | 5 | 7.2.1, 7.2.21b, 7.5.1 |
| Polynicus | 5 | 7.6.1, 7.6.37b, 7.6.37e |
| Saviour | 5 | 1.8.10c, 3.2.2c, 4.8.22 |
| Thereat | 5 | 3.3.1, 4.4.5b, 6.4.9d |
| Thibron | 5 | 7.6.1, 7.6.37e, 7.7.51b |
| Aristippus | 4 | 1.1.9b, 1.2.1, 2.6.23b |
| Consequently | 4 | 2.5.1, 6.4.9d, 6.4.13b |
| Darius | 4 | 1.1.1, 1.1.1b, 1.7.4c |
| Eucleides | 4 | 7.8.1 |
| Glus | 4 | 1.4.11b, 1.5.3b, 2.1.1 |
| Hecatonymus | 4 | 5.5.2c, 5.5.18b, 5.5.18c |
| Pasion | 4 | 1.2.1, 1.3.5b, 1.4.3c |
| Tamos | 4 | 1.2.21, 1.4.1, 2.1.1 |
| Thorax | 4 | 5.6.15b, 5.6.20b, 5.6.20c |
| Timesitheus | 4 | 5.4.1 |
| Agias | 3 | 2.5.24c, 2.6.29b, 3.1.42b |
| Arexion | 3 | 6.4.9d, 6.5.1b, 6.5.1d |
| Aristonymous | 3 | 4.7.6b |
| Asidates | 3 | 7.8.8b, 7.8.8c, 7.8.20 |
| Cyreian | 3 | 1.10.1, 7.2.3b |
| Dracontius | 3 | 4.8.22, 4.8.22b, 6.6.28b |
| Eteonicus | 3 | 7.1.6b, 7.1.13b, 7.1.13c |
| Gongylus | 3 | 7.8.8b, 7.8.14b |
| Halys | 3 | 5.6.4d, 6.2.1 |
| Hieronymus | 3 | 6.4.9b, 7.1.27c, 7.4.18 |
| Megabyzus | 3 | 5.3.3c, 5.3.3d |
| Parium | 3 | 7.2.3b, 7.2.21b, 7.3.9c |
| Pigres | 3 | 1.2.15b, 1.5.3b, 1.8.10b |
| Procles | 3 | 2.1.1, 2.2.1, 7.8.14b |
| Soteridas | 3 | 3.4.39b |
| Thermodon | 3 | 5.6.4d, 6.2.1, 7.5.14d |
| Tolmides | 3 | 2.2.16c, 3.1.42b, 5.2.12c |
| Xanthicles | 3 | 3.1.42b, 5.8.1, 7.2.1 |
| Aeschines | 2 | 4.3.17b, 4.8.16 |
| Amphicrates | 2 | 4.2.6c, 4.2.13b |
| Archagoras | 2 | 4.2.6c, 4.2.13b |
| Argive | 2 | 4.2.6c, 4.2.13b |
| Aristonymus | 2 | 4.1.19c, 4.6.11b |
| Artagerses | 2 | 1.7.9b, 1.8.16c |
| Artaozus | 2 | 2.4.13b, 2.5.24c |
| Artapates | 2 | 1.6.10b, 1.8.21b |
| Arystas | 2 | 7.3.21b |
| Attic | 2 | 1.5.3b |
| Ay | 2 | 1.7.4b, 4.7.1 |
| Basias | 2 | 4.1.13b, 7.8.8b |
| Bisanthe | 2 | 7.2.28b, 7.5.1b |
| Boreas | 2 | 4.5.1, 5.7.1 |
| Cephisodorus | 2 | 4.2.6c, 4.2.13b |
| Chaldaeans | 2 | 4.3.1b, 5.5.10c |
| Clearetus | 2 | 5.7.11 |
| Ctesias | 2 | 1.8.21b |
| Damaratus | 2 | 2.1.1, 7.8.14b |
| Epyaxa | 2 | 1.2.10, 1.2.21 |
| Hegesander | 2 | 6.3.1 |
| Iris | 2 | 5.6.4d, 6.2.1 |
| Maesades | 2 | 7.2.28b, 7.5.1 |
| Maybe | 2 | 6.3.10b, 7.3.9c |
| Midas | 2 | 1.2.10b |
| Nicarchus | 2 | 2.5.24c, 3.3.1 |
| Parthenius | 2 | 5.6.4d, 6.2.1 |
| Samolas | 2 | 5.6.9b, 6.5.1d |
| Selinus | 2 | 5.3.3d |
| Smicres | 2 | 6.3.1 |
| Teres | 2 | 7.2.15c, 7.5.1 |
| Xerxes | 2 | 1.2.1c, 3.2.2c |
| Zelarchus | 2 | 5.7.17b, 5.7.24c |
| ARTEMIS | 1 | 5.3.7b |
| Abrozelmes | 1 | 7.6.37e |
| Abydos | 1 | 1.1.5c |
| Aeetes | 1 | 5.6.30b |
| Aeneas | 1 | 4.7.6c |
| Agasis | 1 | 4.7.6b |
| Agesilaus | 1 | 5.3.3c |
| Amazons | 1 | 4.4.12b |
| Amphidemus | 1 | 4.2.6c |
| Anixibius | 1 | 7.2.3b |
| Antileon | 1 | 5.1.1 |
| Apollonides | 1 | 3.1.21d |
| Arbaces | 1 | 1.7.9b |
| Archaeans | 1 | 6.2.4c |
| Argo | 1 | 6.2.1 |
| Aristeas | 1 | 4.1.19c |
| Ariston | 1 | 5.6.9b |
| Artapes | 1 | 1.8.21b |
| Artuchas | 1 | 4.3.1b |
| Asniaean | 1 | 5.6.30b |
| Aspendians | 1 | 1.2.10 |
| Atarneus | 1 | 7.8.1b |
| Athenaia | 1 | 7.3.33 |
| Belesys | 1 | 1.4.8b |
| Bion | 1 | 7.8.1 |
| Boiscus | 1 | 5.8.21b |
| Carcasus | 1 | 7.8.14b |
| Carpaea | 1 | 6.1.6b |
| Cephisophon | 1 | 4.2.6c |
| Cerberus | 1 | 6.2.1 |
| Chaldaean | 1 | 4.3.1b |
| Cleagoras | 1 | 7.8.1 |
| Cleanetus | 1 | 5.1.10b |
| Clearchuses | 1 | 3.2.26d |
| Cleonymus | 1 | 4.1.13b |
| Colchis | 1 | 4.8.22 |
| Curiously | 1 | 1.8.10b |
| Cyniscus | 1 | 7.1.6c |
| Cyzicus | 1 | 7.2.3b |
| Daphnagoras | 1 | 7.8.8b |
| Democrates | 1 | 4.4.12b |
| Dercylidas | 1 | 5.6.20b |
| ENJOYS | 1 | 5.3.7b |
| Early | 1 | 7.6.1b |
| Euodean | 1 | 7.4.18 |
| Europe | 1 | 7.1.19c |
| European | 1 | 7.6.31 |
| Eurymachus | 1 | 5.6.20b |
| Ganos | 1 | 7.5.1b |
| Gaulites | 1 | 1.7.4b |
| Gnesippus | 1 | 7.3.21c |
| Gobryas | 1 | 1.7.9b |
| Gorgias | 1 | 2.6.11b |
| Gorgion | 1 | 7.8.8b |
| Haunted | 1 | 3.1.1b |
| Helleens | 1 | 2.4.21c |
| Heracliedes | 1 | 7.4.1 |
| Hieronymous | 1 | 3.1.27c |
| Howbeit | 1 | 3.1.21c |
| Inhospitable | 1 | 7.5.14c |
| Itabelius | 1 | 7.8.8c |
| Jason | 1 | 6.2.1 |
| Lacedeamonians | 1 | 6.1.29b |
| Locrian | 1 | 7.4.18 |
| Lycaea | 1 | 1.2.10 |
| Lycium | 1 | 7.8.1 |
| Lycus | 1 | 6.2.1 |
| Macistian | 1 | 7.4.12b |
| Mardian | 1 | 4.3.1b |
| Mariandynians | 1 | 6.2.1 |
| Medea | 1 | 3.4.3c |
| Megaphernes | 1 | 1.2.15c |
| Meilichios | 1 | 7.8.1 |
| Miltocythes | 1 | 2.2.3b |
| Mysus | 1 | 5.2.27b |
| Nausicleides | 1 | 7.8.1 |
| Neontichos | 1 | 7.5.1b |
| Nicander | 1 | 5.1.10b |
| Nicomachus | 1 | 4.6.11b |
| Ochomenian | 1 | 3.2.2b |
| Odysseus | 1 | 5.1.1 |
| Oetean | 1 | 4.6.11b |
| Oh | 1 | 4.8.22b |
| Ophrynium | 1 | 7.8.1 |
| Overwhelmed | 1 | 5.2.12b |
| PRODUCE | 1 | 5.3.7b |
| Pardon | 1 | 6.1.29b |
| Parians | 1 | 7.3.9c |
| Pategyas | 1 | 1.8.1 |
| Pellene | 1 | 5.2.12b |
| Persian-speaking | 1 | 4.5.33 |
| Pesians | 1 | 3.4.3c |
| Philoxenus | 1 | 5.2.12b |
| Phocaean | 1 | 1.10.1 |
| Pholoe | 1 | 5.3.7b |
| Phrasias | 1 | 6.5.1d |
| Polus | 1 | 7.2.3b |
| Polystratus | 1 | 3.3.18b |
| Pyrrhias | 1 | 6.5.1d |
| Pyrrhic | 1 | 6.1.6c |
| Pythagoras | 1 | 1.4.1 |
| REPAIR | 1 | 5.3.7b |
| RESIDUE | 1 | 5.3.7b |
| Rely | 1 | 3.1.34 |
| Rhathines | 1 | 6.5.1d |
| Righteously | 1 | 2.6.11b |
| Salmudesia | 1 | 7.5.14b |
| Salmudesian | 1 | 7.5.14c |
| Salmydesian | 1 | 7.5.14d |
| Secondly | 1 | 6.2.10c |
| Sitalcas | 1 | 6.1.1b |
| Slices | 1 | 5.4.23b |
| Soli | 1 | 1.2.21 |
| Sosis | 1 | 1.2.1c |
| Spithridates | 1 | 6.5.1d |
| Stratocles | 1 | 4.2.20d |
| Subsequently | 1 | 7.6.37e |
| Syenesis | 1 | 1.2.21 |
| Thapascus | 1 | 1.4.11b |
| Tharypas | 1 | 2.6.23b |
| Theogenes | 1 | 7.4.18 |
| Theopompus | 1 | 2.1.4c |
| Thurii | 1 | 5.1.1 |
| Tralles | 1 | 1.4.8 |
| Twins | 1 | 7.6.37b |
| Western | 1 | 4.4.1b |
| Xenonphon | 1 | 4.3.24b |
