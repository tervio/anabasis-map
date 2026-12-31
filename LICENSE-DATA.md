# Licence, credit, and what is under other terms

Everything here that is the project's own, the pages (`dist/`, `src/`), the dataset (`data/`), the
documentation and the scripts, is by **tervio** and licensed under the
**Creative Commons Attribution-ShareAlike 4.0 International** licence (CC BY-SA 4.0), whose text is in `LICENSE`:
https://creativecommons.org/licenses/by-sa/4.0/

You may share and adapt it for any purpose, if you give credit, indicate changes, and
distribute what you make from it under the same licence. Suggested credit:

> tervio, *The march of the Ten Thousand: the places of Xenophon's Anabasis*,
> version 1.0, https://github.com/tervio/anabasis-map

Share-alike is not a choice of taste here: ten polygons of `data/areas.json` derive from a
CC BY-SA 4.0 map (Achaemenid-satrapies.svg, by Cattette, after Bruno Jacobs), so the
dataset and the maps built from it carry that condition (`docs/SOURCES.md`).

The exceptions are `data/raw/`, `data/paleo_aegean.json`, `data/paleo_lakes.json`, the river lines from
HydroRIVERS in `data/geo.json`, and the typefaces in `src/fonts/`, as follows.

## What is not ours, and stays under its own terms

- **Public domain:** the text of the *Anabasis* in H. G. Dakyns' translation (Project
  Gutenberg eBook #1170; the Gutenberg header, licence and trademark are not used in the
  pages); Natural Earth; ETOPO 2022 (NOAA NCEI); the books of W. F. Ainsworth (1844) and
  J. Rennell (1816).
- **Under their own licences, with attribution:** Pleiades (CC BY 3.0); Itiner-e (CC BY 4.0); the Gulf reconstruction digitised by
  A. de Graauw (CC BY 4.0); ANE Waters by O. Pedersén (CC BY 4.0); Ancient Regions Greece and Asia-en.svg by UndercoverClassicist
  (CC BY 4.0); Achaemenid-satrapies.svg by Cattette (CC BY-SA 4.0); I. K. Paradeisopoulos'
  articles in *GRBS* (CC BY 3.0); the AWMC linework of regions, consulted and not copied (ODbL 1.0);
  the typefaces IBM Plex Sans Condensed and Spectral (SIL Open Font License; the files and
  their licences are in `src/fonts/`, and every page carries them).
- **`data/paleo_aegean.json`** (the gulfs of Miletus and Ephesus) is a derivative of the open-water
  database of the Ancient World Mapping Center (github.com/AWMC/geodata, with modifications to
  OpenStreetMap) and stays under its licence, the **Open Database License 1.0**
  (https://opendatacommons.org/licenses/odbl/1-0/): share it, or what you derive from it, under the
  same terms. It is a separate file so that the rest of the dataset keeps its own. The pages, and
  the relief and water mask cut with it, are works produced from it and carry its credit.
- **The river lines** (`named_rivers` and the unnamed `fine.rivers` of `data/geo.json`, and the pages
  that draw them) derive from HydroRIVERS and stay under the HydroSHEDS licence. It allows the data to
  be passed on inside a derived work, not as a stand-alone product, so the extract they were made from
  is not in the repository (`scripts/fetch_rivers.py` makes it). Its required notice:

  > This product, the Anabasis map, incorporates data from the HydroSHEDS version 1 database
  > which is © World Wildlife Fund, Inc. (2006-2022) and has been used herein under license. WWF
  > has not evaluated the data as altered and incorporated within the Anabasis map, and
  > therefore gives no warranty regarding its accuracy, completeness, currency or suitability
  > for any particular purpose. Portions of the HydroSHEDS v1 database incorporate data which
  > are the intellectual property rights of © USGS (2006-2008), NASA (2000-2005), ESRI
  > (1992-1998), CIAT (2004-2006), UNEP-WCMC (1993), WWF (2004), Commonwealth of Australia
  > (2007), and Her Royal Majesty and the British Crown and are used under license. The
  > HydroSHEDS v1 database and more information are available at https://www.hydrosheds.org.
- **`data/paleo_lakes.json`** (lakes the basemap lacks) is a derivative of the same centre's
  `inland_water` and is under the **Open Database License 1.0** on the same terms.
- **`data/raw/`** holds the sources as obtained, each under its own licence, listed file
  by file in `data/raw/README.md`.

The full credits, with links, are in `data/release.json` and on the About page of the
built set (`dist/about.html#credits`).
