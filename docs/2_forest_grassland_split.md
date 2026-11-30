# Guide 2: run with the forest and grassland split

The split runs forest and grassland separately. Each habitat gets its own reference cells and its
own zone where the models are applied. Do [guide 1](1_run_a_landscape.md)'s setup and
"Make a landscape" step first.

## 1. Split the landscape into habitats

```bash
.venv/bin/python -m scripts.tools.classify_habitat my_landscape
```

Rule per 500 m cell:

- Cropland, built-up, bare, snow or water covers at least half the cell: left out.
- Natural, with tree canopy over 20% on at least half of the cell: forest.
- Natural, with canopy 20% or less: grassland.
- Tree cover (per WorldCover) whose canopy fails the 20% test, such as plantation or regrowth: left
  out.

Output: `data/habitat/my_landscape_habitat_2018.tif` (0 unscored, 1 and 2 forest, 3 grassland,
4 disturbed tree cover). To see it: `python -m scripts.tools.make_habitat_maps results/maps my_landscape`.

## 2. Choose reference cells

Pick one:

- the ladder ([guide 3](3_reference_ladder.md)), or
- your own polygons ([guide 4](4_other_reference_polygons.md)).

Each writes a reference raster and a zone raster per habitat:
`forest_inputs/forest_reference_v2/` and `forest_inputs/forest_masks_v2/`, and
`grass_inputs/grass_reference_v2/` and `grass_inputs/grass_masks_v2/`.

## 3. Make the run configs

```bash
.venv/bin/python -m scripts.tools.make_forest_v2_configs my_landscape
.venv/bin/python -m scripts.tools.make_grass_v2_configs my_landscape
```

These write `config/my_landscape_forestv2_{all,predictors_only}.toml` and the `grassv2` pair. They
set the run name, a separate tile cache, the zone as the area where models are applied, and (forest)
the 15 vegetation variables that suit forest. Grassland uses all 18.

Check the validation blocks. The models are tested on held-out geographic blocks, and the reference
must fall in at least as many blocks as there are folds (5). Count them for your reference:

```python
import rasterio, numpy as np
with rasterio.open("forest_inputs/forest_reference_v2/my_landscape_reference_500m.tif") as s:
    a, t = s.read(1), s.transform
ys, xs = np.nonzero(a)
X, Y = t.c + xs * t.a, t.f + ys * t.e
for block in (25000, 50000, 100000):
    print(block, len({(int(x // block), int(y // block)) for x, y in zip(X, Y)}))
```

The config default is 100 km blocks. If your count at 100 km is below 5 (or barely 5), edit both
generated configs: set `validation_block_size_meters = 50000` (keep `fold_count = 5`).

## 4. Run

```bash
./run_split_pipeline.sh my_landscape forestv2
./run_split_pipeline.sh my_landscape grassv2
```

Steps: tiles, sample, environment-only fit, all-variables fit, apply. Logs are in
`logs/my_landscape_forestv2/steps.log`; `DONE` marks completion.

Tiles: the script reuses tiles from the landscape's original cache if one exists, swapping in the
new reference, so no Earth Engine download is needed. If there is none it downloads them. You can
name a cache explicitly:

```bash
./run_split_pipeline.sh my_landscape grassv2 data/gee_cache_my_landscape_forestv2
```

Two runs that differ only in the reference can share one download this way. Grassland and forest
share predictor tiles, since only band 1 (the reference) differs.

## 5. Make the maps

```bash
RUN=my_landscape_forestv2
.venv/bin/python -m scripts.tools.make_maps results/maps $RUN
.venv/bin/python -m scripts.tools.make_similarity_maps results/maps/similarity $RUN
.venv/bin/python -m scripts.tools.make_assessable_maps results/maps/assessable results/maps/similarity $RUN
.venv/bin/python -m scripts.tools.make_diagnostic_maps extent results/maps/diagnostics $RUN
.venv/bin/python -m scripts.tools.make_diagnostic_maps residual results/maps/diagnostics $RUN
```

`make_maps` titles come from the `NAMES` table at the top of `scripts/tools/make_maps.py`. Add your
landscape there (and a reference label in `describe()`), or the map title shows the raw run name.

## Tips

- Grassland in savanna: `make_grass_habitat_inputs --dry-woodland` also scores open dry woodland
  (code 4) as grassland. Use it only where code 4 is open woodland, not plantation or regrowth.
- Run order for a new landscape with both habitats: forest first, then grassland.
- Very small references (under a few hundred km²) give weak fits. Check the reference size in the
  output of the reference step before a long run.
- Add a row for each finished run to `results/split_runs_summary.csv`.
