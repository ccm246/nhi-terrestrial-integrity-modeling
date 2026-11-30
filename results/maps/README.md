# Maps

One set of maps per finished run. `RUN` is a run name such as `kaza_grassv2` or
`sumatra_ladder_forestv2`. For how to make them, see
[docs/2_forest_grassland_split.md](../../docs/2_forest_grassland_split.md); for every output file, see
[docs/6_outputs.md](../../docs/6_outputs.md).

## Integrity map: `RUN_map.png`

From the original method (environment-only models). Each scored cell gets a departure percentile.

- Green to red: departure from the modeled reference condition. Green is close to reference, red is far.
- Purple: reference cells, taken from the reference raster. They are not scored.
- Grey: outside the habitat zone (forest or grassland) or not scored.
- Background: MODIS 2018 land cover, muted.

The footer gives the scored area, the reference area, the mean departure, and the share of cells at
or beyond the 95th percentile.

## Similarity map: `similarity/RUN_similarity_map.png`

Uses climate, soil and terrain only, with no vegetation. For each cell in the zone it asks how typical
the cell's environment is of the reference.

- Left panel: 1 means as typical as the reference core, 0 means farther out than every reference cell.
- Right panel: orange marks cells outside the reference range (past the reference's own 95th percentile
  distance). Their integrity scores are extrapolation.

Also written: `RUN_similarity.tif` and `RUN_similarity_summary.csv`.

## Assessable map: `assessable/RUN_assessable_map.png`

The integrity map restricted to cells the reference can speak for: cells whose environment is inside the
reference range. The rest is hatched grey ("not assessable"). Report results for the assessable area
only.

## Diagnostic maps: `diagnostics/`

- `RUN_reference_map.png`: reference cells only, on land cover.
- `RUN_extent_map.png`: reference, scored and unscored cells inside the outline.
- `RUN_obs_pred_resid.png`: observed, model-expected and observed-minus-expected for the best-fitting
  vegetation variable.

## Habitat maps: `habitat_NAME_map.png`

The forest, grassland and unscored split for a landscape (ESA WorldCover and Hansen canopy).

## Naming

- `NAME_forestv2`, `NAME_grassv2`: forest and grassland runs with the habitat split.
- Names with a variant (`guatemala_mid_forestv2`, `upper_midwest_bw_forestv2`,
  `sumatra_ladder_forestv2`, `adirondacks_large_wild`) differ only in the reference. The map title and
  `make_maps.py` (`NAMES` and `describe`) give the reference used.
- Files without `v2` (`kaza_map.png`, `carpathian_w2_map.png` and similar) come from the earlier mixed
  runs and are kept for the record. See `results/wave1_initial_workflow` and
  `results/wave2_selected_responses`.

## Read with care

- Low-fit models and references that cover little of the landscape's environment give scores that
  mostly reflect extrapolation. Use the similarity and assessable maps to see where.
- Some maps show straight-edged blocks. They come from coarse climate and soil-moisture layers
  (ERA5 and GLDAS, about 28 km), constant inside each cell.
- Departure scores are not comparable between runs that have different references.
