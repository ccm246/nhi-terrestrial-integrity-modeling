# Guide 6: where to find every output

`RUN` is the run name, such as `kaza_grassv2` or `sumatra_ladder_forestv2`. `NAME` is the landscape.

## Inputs made along the way

| What | Where |
|---|---|
| Landscape area | `config/aoi/NAME.geojson` |
| Configs | `config/NAME_all.toml`, `config/NAME_predictors_only.toml`, `config/NAME_forestv2_*.toml`, `config/NAME_grassv2_*.toml` |
| Forest and grassland split | `data/habitat/NAME_habitat_2018.tif`; picture: `results/maps/habitat_NAME_map.png` |
| Reference cells | `forest_inputs/forest_reference_v2/NAME_reference_500m.tif`, `grass_inputs/grass_reference_v2/NAME_reference_500m.tif` |
| Zones (where models are applied) | `forest_inputs/forest_masks_v2/`, `grass_inputs/grass_masks_v2/` |
| Data tiles | `data/gee_cache_RUN/tiles/` (500 m GeoTIFFs, with `manifest.json`) |
| Sample table | `outputs/samples/RUN_all_2018_spatial_sample.parquet` |

## Model fit

Folder `outputs/integrity_parameters/RUN_predictors_only/` (the main, environment-only fit):

| File | What it holds |
|---|---|
| `response_metrics.csv` | Fit (R²) for each vegetation variable; `overall_weighted_r2` is the figure we report |
| `ecological_response_predictions.parquet` | Out-of-fold expected values and deviations per sample cell |
| `models/` | One saved model per vegetation variable |
| `figures/` | Observed against expected plots, partial responses |

Folder `outputs/integrity_parameters/RUN_all_variables/`: the comparison fit that also uses the other
vegetation variables as predictors. Fit only. It is not mapped, and its higher R² mostly shows that
vegetation variables predict each other.

## Model output over the landscape

Folder `outputs/reference_condition_inference/RUN_predictors_only_2018/`:

| File | What it holds |
|---|---|
| `*_reference_departure_percentile.tif` | The integrity score: 0 like the reference, 1 far from it |
| `*_expected_reference.tif`, `*_observed_minus_expected.tif`, `*_standardized_deviation.tif` | Per-variable expected values and deviations (one band per variable) |
| `*_inference_status.tif` | Whether each cell was scored, and how many predictors were missing |
| `*_inference_report.md` | A written summary of the run |
| `*.png` | Quick-look pictures |

## Maps

All under `results/maps/`:

| Map | Where | Shows |
|---|---|---|
| Integrity | `RUN_map.png` | Departure percentile; purple = reference cells; grey = not scored |
| Similarity | `similarity/RUN_similarity_map.png`, `.tif`, `_summary.csv` | How like the reference each cell's environment is; orange = outside the reference range |
| Assessable | `assessable/RUN_assessable_map.png`, `_summary.csv` | Integrity only where the reference can speak; hatched grey elsewhere |
| Reference | `diagnostics/RUN_reference_map.png` | The reference cells on land cover |
| Extent | `diagnostics/RUN_extent_map.png` | Reference, scored and unscored cells |
| Observed, expected, residual | `diagnostics/RUN_obs_pred_resid.png` | The best-fitting vegetation variable, three panels |
| Habitat | `habitat_NAME_map.png` | Forest, grassland and unscored land |

## The one table

`results/split_runs_summary.csv` has one row per run:

| Column | Meaning |
|---|---|
| `zone_km2` | Area of the habitat zone |
| `reference_km2` | Reference area |
| `scored_km2` | Area scored (zone minus reference cells) |
| `r2_abiotic` | Fit of the environment-only models |
| `r2_all` | Fit of the all-variables comparison |
| `beyond_95th` | Share of scored area with departure at or above 0.95 |
| `outside_reference_range` | Share of scored area outside the reference environment |
| `assessable_share_of_scored` | Share of scored area inside the reference range |
| `mean_departure` | Mean departure percentile |

Departure scores are not comparable between runs with different references.

## Logs

`logs/RUN/steps.log` lists each step with its time; `DONE` appears at the end, `FAILED: step` on
failure. Each step also has its own log (`fetch_1.log`, `sample.log`, `fit_pred.log`, `fit_all.log`,
`apply.log`).
