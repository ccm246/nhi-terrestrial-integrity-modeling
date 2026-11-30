# NHI terrestrial integrity: guide to this fork

This fork of `springinnovate/nhi-terrestrial-integrity-modeling` adds a forest and grassland
split, several ways of defining reference sites, similarity and assessable-area maps, and run
scripts for many landscapes. It is written for the project team and collaborators.

The upstream `README.md` still describes the original scripts and is unchanged. Nothing in
upstream scripts was edited to add the split workflow: new behaviour lives in new files
(`scripts/tools/`, `run_*.sh`, `config/`). The one place you must edit an upstream file is to add
a new data layer (see [guide 5](docs/5_add_variables.md)).

All fork work is on the branch `central-india-variants`, not `main`. Use the branch selector on
GitHub, or open
`https://github.com/ccm246/nhi-terrestrial-integrity-modeling/tree/central-india-variants`.

## The idea in one paragraph

Pick reference sites (the least human-modified places). Learn, from reference cells only, what each
vegetation variable should be given climate, soil and terrain. Apply that to every cell. The
distance between what is observed and what is expected is the departure score. A separate
similarity check says whether a cell's environment looks like the reference at all.

## The workflow at a glance

| Step | What happens | Main script |
|---|---|---|
| 1. Landscape | Make the area (AOI) and config files | `scripts/tools/make_landscape_config.py` |
| 2. Habitat | Split cells into forest, grassland, or left out | `scripts/tools/classify_habitat.py` |
| 3. Reference | Choose reference cells per habitat | `make_forest_reference_v2.py`, `make_grass_habitat_inputs.py` (ladder), or your own polygons |
| 4. Run | Get tiles, sample, fit models, apply | `run_split_pipeline.sh` |
| 5. Maps | Integrity, similarity, assessable and diagnostic maps | `scripts/tools/make_maps.py` and friends |

## Guides

1. [Run a landscape on your computer](docs/1_run_a_landscape.md): setup, the original workflow.
2. [Run with the forest and grassland split](docs/2_forest_grassland_split.md)
3. [Use the reference ladder](docs/3_reference_ladder.md)
4. [Use your own reference polygons](docs/4_other_reference_polygons.md)
5. [Add new environmental or vegetation variables](docs/5_add_variables.md)
6. [Where to find every output](docs/6_outputs.md)
7. [Copy data to another machine](docs/7_copy_data_to_another_machine.md)

## Data used

- **Forest or grassland:** ESA WorldCover v200 (2021) and Hansen Global Forest Change v1.11
  (2000 tree cover minus loss through 2018).
- **Reference (ladder):** Global Human Modification (v20240801, 2022, 300 m) and the annual Human
  Influence Index (2001 to 2020).
- **20 predictors:** climate (ERA5, GRIDMET), fire (VIIRS), water and soil (JRC, MERIT Hydro,
  SoilGrids, GLDAS), terrain (SRTM, ALOS), evapotranspiration (MODIS), snow (GLDAS, SMAP). Year 2018,
  except rainfall variability (2009 to 2018) and the fixed maps.
- **Vegetation variables:** Landsat NDVI and MODIS phenology, cover, leaf area and productivity (2018).
  Forest runs fit 15, grassland runs 18.

The full band list, with Earth Engine IDs, is in any `config/*_all.toml`.

## Landscapes run

Run names are `NAME_forestv2` and `NAME_grassv2`. Reference is the ladder unless noted.
Ladder step: step 1 (HM ≤ 0.1 and HII < 0.08, where HM is human modification and HII is human
influence) everywhere, except Guatemala and Carpathian grassland, which used step 2 (HM ≤ 0.2 and
HII < 0.15). The step each run used is in `results/ladder_rungs_used.csv`.

| Landscape (NAME) | Habitats | Reference variants |
|---|---|---|
| Adirondacks (`adirondacks`) | forest | ladder |
| Adirondacks, wider area (`adirondacks_large_*`) | forest | `adirondacks_large_ladder`: ladder over the whole box; `adirondacks_large_hm`: ladder in the park only; `adirondacks_large_wild`: park wilderness classes. See `results/transfer/README.md` |
| Nepal, Terai Arc (`nepal_tal_2026`) | forest | ladder |
| SEKA, Sebangau Katingan, Indonesia (`seka`) | forest | ladder |
| Sabah, Malaysia (`sabah`) | forest | ladder |
| Guatemala (`guatemala`) | forest, grassland | ladder; `guatemala_pa` adds protected-area highland forest; `guatemala_mid` adds highland forest |
| KAZA, Kavango-Zambezi (`kaza`) | forest, grassland | ladder |
| SOKNOT, Southern Kenya and Northern Tanzania (`soknot`) | forest, grassland | ladder |
| Central India (`central_india_boundary`) | forest, grassland | ladder |
| Carpathian (`carpathian`) | forest, grassland | ladder |
| PACHA, Pantanal-Chaco (`pacha`) | forest, grassland | ladder |
| Upper Midwest (`upper_midwest`) | forest, grassland | `upper_midwest`: Wisconsin State Natural Areas; `upper_midwest_bw`: plus Boundary Waters; `upper_midwest_ladder`: ladder |
| Sumatra (`sumatra`) | forest | `sumatra`: hand-drawn polygons; `sumatra_ladder`: ladder |

Numbers for every run (reference size, fit, outside-range share, and more) are in
`results/split_runs_summary.csv`.

## Terms

- **Fit (R²):** held-out R² of the environment-only models, averaged over the vegetation variables.
  Cross-validated in spatial blocks. Column `r2_abiotic`.
- **Similarity:** 1 means a cell's climate, soil and terrain are as typical as the reference core;
  0 means farther out than every reference cell.
- **Outside reference range:** similarity at or below about 0.05, meaning past the reference's own
  95th percentile distance. The model is extrapolating there.
- **Assessable:** a scored cell whose environment is inside the reference range.
- **Departure percentile:** 0 is like the reference, 1 is far from it. Not comparable between runs
  with different references.

## Known limits

- A reference that misses part of a landscape's environment gives low fit and a large outside-range
  share (Guatemala strict, the Upper Midwest with Wisconsin only, Sumatra hand-drawn).
- Grassland references are small in Central India, Guatemala, Carpathian and the Upper Midwest.
- Some maps show straight-edged blocks, which come from coarse climate layers (about 28 km).
- Some vegetation variables are skipped in a landscape when they lack enough support; Sumatra fits 10
  of 15 forest variables.

## Other documents

- `SETUP_NOTES.md`: problems met on a second Mac and their fixes.
- `results/split_runs_README.md`: how the split runs were distributed over two machines.
- `results/maps/README.md`: how to read the maps.
- `results/*` older folders (`wave1_initial_workflow`, `wave2_selected_responses`,
  `forest_workflow`): earlier runs, kept for the record.
