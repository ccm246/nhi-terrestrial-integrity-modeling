# Guide 3: use the reference ladder

The ladder chooses reference cells from two global human-pressure maps, with no polygons needed.

## The rule

For each habitat (forest cells, or grassland cells), a cell passes a step if:

- its human modification (Global Human Modification, one 2022 map, scaled 0 to 1) is at or below the
  step's first value; and
- its human influence (annual Human Influence Index divided by 7000) is below the step's second
  value in the years 2001 to 2020, allowing no two failing years in a row.

| Step | Human modification at most | Human influence below |
|---|---|---|
| 1 (strictest) | 0.1 | 0.08 |
| 2 | 0.2 | 0.15 |
| 3 | 0.3 | 0.20 |
| 4 | 0.4 | 0.25 |
| 5 | 0.4 | 0.30 |
| 6 | 0.5 | 0.35 |
| 7 (loosest) | 0.6 | 0.40 |

The script uses the strictest step that leaves at least 1,000 cells (250 km², since cells are 500 m).
If no step does, it uses the strictest one anyway. Change the minimum with `--min-pixels`.

## Which step did each run use?

`results/ladder_rungs_used.csv` lists the step used for each landscape and habitat. All used step 1
(modification at most 0.1, influence below 0.08) except Guatemala and Carpathian grassland (step 2).
To check a run yourself, or to recover the step for a reference you made earlier:

```bash
.venv/bin/python -m scripts.tools.find_ladder_rung my_landscape --ee-project YOUR_EE_PROJECT
```

It recomputes the seven steps and reports the one that matches the saved reference raster.

## Run it

Needs `data/habitat/NAME_habitat_2018.tif` from [guide 2](2_forest_grassland_split.md), step 1.

```bash
.venv/bin/python -m scripts.tools.make_forest_reference_v2 my_landscape --ee-project YOUR_EE_PROJECT
.venv/bin/python -m scripts.tools.make_grass_habitat_inputs my_landscape --ee-project YOUR_EE_PROJECT
```

Each prints a JSON summary: the reference area at every step, which step was used, and whether the
1,000-cell minimum was reached. Read it before running. If the strictest step leaves a small
reference, that landscape will have a weak grassland or forest model.

Outputs:

- `forest_inputs/forest_reference_v2/my_landscape_reference_500m.tif` and
  `forest_inputs/forest_masks_v2/my_landscape_forest_mask_2018.tif`
- the same under `grass_inputs/grass_reference_v2` and `grass_masks_v2`

Then continue with [guide 2](2_forest_grassland_split.md), step 3.

## Compare references on the same landscape

The ladder scripts always write `NAME_reference_500m.tif`, which overwrites an earlier reference of
that name. To keep two references (for example your polygons and the ladder), save each under its
own name, then run each as its own run that shares the tile download. This is how Sumatra's hand-drawn
and ladder runs were made:

```bash
F=forest_inputs/forest_reference_v2
cp $F/my_landscape_reference_500m.tif $F/my_landscape_polygons_reference_500m.tif   # keep the first
.venv/bin/python -m scripts.tools.make_forest_reference_v2 my_landscape --ee-project YOUR_EE_PROJECT
cp $F/my_landscape_reference_500m.tif $F/my_landscape_ladder_reference_500m.tif
cp $F/my_landscape_polygons_reference_500m.tif $F/my_landscape_reference_500m.tif   # restore the first
```

Make the variant's configs by copying the originals and changing three things (run name, display
name, tile cache):

```bash
for v in all predictors_only; do
  sed -e 's/my_landscape_forestv2_'$v'_2018/my_landscape_ladder_forestv2_'$v'_2018/' \
      -e 's#gee_cache_my_landscape_forestv2#gee_cache_my_landscape_ladder_forestv2#' \
      config/my_landscape_forestv2_$v.toml > config/my_landscape_ladder_forestv2_$v.toml
done
cp config/aoi/my_landscape.geojson config/aoi/my_landscape_ladder.geojson
./run_split_pipeline.sh my_landscape_ladder forestv2 data/gee_cache_my_landscape_forestv2
```

The last argument reuses the first run's tiles, so this takes minutes instead of a download. In
`make_maps.py`, add the new run's name to `NAMES` and `describe()`.

## When the ladder gives a poor result

- Large outside-range share means the reference misses part of the landscape's environment. Compare
  the similarity map with the reference map (`results/maps/diagnostics/*_reference_map.png`).
- A looser step gives a larger, more varied reference, at the price of more human influence in it.
  To force a step, copy `make_forest_reference_v2.py` and change which rung it picks.
