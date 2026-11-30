# Guide 5: add new environmental or vegetation variables

Every data layer is a "band" in the config. Bands d02 to d19 are vegetation variables (responses,
the things the model predicts). Bands d20 to d39 are environmental variables (predictors, what the
model predicts from). Band d01 is the reference mask.

A new variable needs three edits, and a new tile download. This is the one case where an upstream
script (`scripts/fetch_gee_raster_tiles.py`) has to be edited. Make the edit on its own branch,
keep it small and clearly commented, and expect to re-merge it if upstream changes.

The example below adds a predictor called elevation. It follows how the existing bands are defined
and has not been run end to end, so test it on a small landscape first.

## 1. Add the Earth Engine dataset (config)

In every config you will use (`config/NAME_all.toml` and `config/NAME_predictors_only.toml`, or the
`forestv2` and `grassv2` copies), add the dataset ID under `[datasets]`:

```toml
[datasets]
srtm_elevation = "USGS/SRTMGL1_003"
```

## 2. Add the band (config)

Add a `[[bands]]` block at the end of the band list. The file order is the band order in the
tiles. Use a new id that is not taken:

```toml
[[bands]]
id = "d40"
computation = "elevation"
suffix = "elevation_m"
display_name = "Elevation (m)"
role = "predictor"
data_type = "continuous"
sources = ["srtm_elevation"]
```

- `role`: `predictor` or `response`. A predictor feeds the models. A response is a vegetation
  variable the models predict. (Band d01 is the only `reference`.)
- `data_type`: `continuous`, `binary`, or `categorical`. The pipeline requires exactly one
  categorical predictor (landform). Add a categorical variable only if you replace that one.
- `suffix` becomes part of the output column name: `y2018_d40_elevation_m`.
- `sources` must name aliases that exist in `[datasets]`.

If you add a **response**, also list its id in the run config's `[model] responses = [...]` list.
The forest and grassland config generators write that list from a fixed set of ids, so edit the
generated configs, or the lists in `make_forest_v2_configs.py` and `make_grass_v2_configs.py`. An empty
list fits every response.

## 3. Add the calculation (upstream script)

In `scripts/fetch_gee_raster_tiles.py`, `build_earth_engine_stack` holds a dictionary,
`computed_images_by_name`, keyed by each band's `computation`. Add an entry that returns the Earth
Engine image for your variable:

```python
computed_images_by_name.update({
    # NEW: elevation
    "elevation": ee.Image(dataset_ids["srtm_elevation"]).select("elevation"),
})
```

Use the same year handling as the neighbouring entries if the data are annual: see how
`annual_collection(dataset_id, analysis_year)` is used for ERA5 or MODIS.

## 4. Get new tiles

Adding a band changes the stack, so it needs a new tile cache. Tiles cannot be cloned from an old
cache. Set a new `cache_directory` in the config (or use a new landscape name) and run the fetch. A
band added to the config but not to the script stops the run with an error.

## Check the result

- Fit: `outputs/integrity_parameters/RUN_predictors_only/response_metrics.csv` (a response that cannot
  be fitted is listed with a reason).
- Predictors with too little coverage are dropped automatically. A predictor is removed if it has a
  value for less than 80% of the represented area (`minimum_predictor_coverage` in the config).
  `predictors_used` in `results/maps/similarity/RUN_similarity_summary.csv` shows how many were kept.
- Plot the new band from a tile before a long run:

  ```python
  import rasterio, glob
  tile = sorted(glob.glob("data/gee_cache_NAME/tiles/*/*.tif"))[0]
  with rasterio.open(tile) as s:
      print(s.descriptions[-1], s.read(s.count).mean())
  ```

## Replacing or removing a variable

Delete its `[[bands]]` block, and its id from `responses` if it is a response. Keep the other ids
unchanged: the id, not the position, is what models and reports use. Any config change that alters
the bands gives a new cache namespace, so the old tiles are not silently reused.
