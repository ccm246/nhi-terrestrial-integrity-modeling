# Adirondack wider area: how much does the reference matter?

Extent: `config/aoi/adirondacks_large.geojson` (79.0 to 71.5 W, 42.8 to 46.8 N; 264,000 km²; northwest
Ontario and Quebec, the St. Lawrence, Champlain and Mohawk lowlands). The Adirondack Park inside it is
23,600 km². Forest zone (habitat codes 1 and 2): 178,151 km², where the models are applied. All three
runs are forest only and use the forest v2 response list (d02-d07, d11-d19), 50 km validation blocks and
5 folds.

## Three references, same box

| Run | Reference sites | Reference km² | Fit (R², environment only) | Outside reference range | Assessable |
|---|---|---|---|---|---|
| `adirondacks_large_ladder_forestv2` | Ladder over the whole box: forest cells with human modification at most 0.1 and human influence below 0.08 (strictest step, which left more than 1,000 cells) | 60,311 | 0.33 | 16% | 79% |
| `adirondacks_large_hm` | The same limits, but only cells inside the Adirondack Park | 12,273 | 0.22 | 80% | 14% |
| `adirondacks_large_wild` | Forest inside the Park Agency Wilderness, Primitive and Canoe Area classes (no human-pressure test) | 5,071 | 0.17 | 90% | 8% |

Reading: a reference confined to one park covers few of the box's environments, so most of the box is
extrapolation. The ladder applied across the whole box covers most of it. Departure scores are not
comparable between runs with different references.

Numbers for each run are in `results/split_runs_summary.csv`; maps are in `results/maps/` (integrity,
`similarity/`, `assessable/`, `diagnostics/`).

## Make the whole-box ladder run

```bash
python -m scripts.tools.make_forest_reference_v2 adirondacks_large --ee-project YOUR_EE_PROJECT
mv forest_inputs/forest_reference_v2/adirondacks_large_reference_500m.tif \
   forest_inputs/forest_reference_v2/adirondacks_large_ladder_reference_500m.tif
# configs: copy config/adirondacks_large_hm_{all,predictors_only}.toml to
# config/adirondacks_large_ladder_forestv2_*.toml and change the run name, display name and tile cache
./run_split_pipeline.sh adirondacks_large_ladder forestv2
```

The tiles were downloaded fresh (91 tiles, about 28 minutes). See
[docs/3_reference_ladder.md](../../docs/3_reference_ladder.md) for the general recipe.

## The park-only runs

These need the inputs made by `scripts.tools.make_transfer_inputs` (reference rasters
`transfer_inputs/adirondacks_large/reference_hm_500m.tif` and `reference_wild_500m.tif`, and the forest
zone), then:

```bash
./run_transfer_pipeline.sh adirondacks_large hm          # downloads the tiles, then fits and applies
./run_transfer_pipeline.sh adirondacks_large wild hm     # reuses the hm tiles (band d01 swapped)
```

Run them one after the other: the wild run needs the finished hm tile cache. Each writes
`logs/adirondacks_large_<ref>/steps.log` and a `DONE` file when finished.

## Rebuilding the inputs from scratch

```bash
python -m scripts.tools.make_landscape_config adirondacks_large "Adirondacks large (transfer)" \
    config/aoi_sources/adirondacks_large_extent.geojson --ee-project YOUR_EE_PROJECT --buffer-km 0 --aoi-mode dissolve
python -m scripts.tools.classify_habitat adirondacks_large
python -m scripts.tools.make_transfer_inputs adirondacks_large
python -m scripts.tools.make_transfer_configs adirondacks_large
```
