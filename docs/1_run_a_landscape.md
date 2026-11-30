# Guide 1: run a landscape on your computer

This is the general route: set up once, then make a landscape and run the original (stock)
workflow. For the forest and grassland split, go on to [guide 2](2_forest_grassland_split.md).

## One-time setup

You need Python 3.12, a Google Earth Engine account, and an Earth Engine project with quota.

```bash
git clone https://github.com/ccm246/nhi-terrestrial-integrity-modeling.git
cd nhi-terrestrial-integrity-modeling
git checkout central-india-variants
uv venv --python 3.12 .venv
uv pip install -p .venv -r requirements.txt geopandas "pandas<3"
.venv/bin/earthengine authenticate
```

Notes:

- `pandas` must be below version 3, or the fit step crashes on large samples.
- On macOS older than 15, `rasterio` may need a prebuilt wheel. See `SETUP_NOTES.md`.
- Before long runs, raise the open-file limit in the same terminal: `ulimit -n 4096`.
  The `run_*.sh` scripts already do this.
- Use your own Earth Engine project everywhere a command takes `--ee-project`. Some scripts default
  to the project of the person who wrote them, so always pass it.

## Make a landscape

Give a name, a display name, and one or more vector files (shapefile, GeoJSON or GeoPackage; must
have a CRS) that outline your area, such as protected areas.

```bash
.venv/bin/python -m scripts.tools.make_landscape_config my_landscape "My landscape" \
    path/to/areas.geojson --ee-project YOUR_EE_PROJECT --buffer-km 25 --aoi-mode hull
```

`--aoi-mode` chooses the area from your files:

- `hull`: a convex hull around everything, so the gaps between areas are included (default choice
  for several areas).
- `dissolve`: the features themselves.
- `bbox`: their bounding rectangle.

This writes `config/aoi/my_landscape.geojson`, `config/my_landscape_all.toml` and
`config/my_landscape_predictors_only.toml`. The two configs are identical except for their name.

Keep the area modest at first. A 264,000 km² area took about 25 minutes to download.

## Run the original workflow

```bash
./run_landscape_pipeline.sh my_landscape
```

It fetches the tiles from Earth Engine (retrying on transient errors), builds a grassland mask,
samples, fits, and applies the models. Progress is in `logs/my_landscape/steps.log`, and
`logs/my_landscape/DONE` appears when it finishes. If a step fails, the log for that step is in the
same folder. Rerunning resumes from the cached tiles.

In the original workflow the reference is grassland, defined from the Global Pasture Watch
grassland probability (at least 80%) plus human modification and human influence limits set in the
config's `[reference]` section.

## The steps by hand

The script runs these in order, which you can also run one by one:

```bash
.venv/bin/python -m scripts.fetch_gee_raster_tiles config/my_landscape_all.toml
.venv/bin/python -m scripts.tools.make_grassland_mask config/my_landscape_all.toml
.venv/bin/python -m scripts.build_spatial_sample config/my_landscape_all.toml
.venv/bin/python -m scripts.fit_grassland_integrity_parameters config/my_landscape_predictors_only.toml \
    outputs/samples/my_landscape_all_2018_spatial_sample.parquet \
    --output-directory outputs/integrity_parameters/my_landscape_predictors_only
.venv/bin/python -m scripts.fit_all_variables_models config/my_landscape_all.toml \
    outputs/samples/my_landscape_all_2018_spatial_sample.parquet \
    --output-directory outputs/integrity_parameters/my_landscape_all_variables
.venv/bin/python -m scripts.apply_reference_condition_models config/my_landscape_predictors_only.toml \
    outputs/integrity_parameters/my_landscape_predictors_only
```

What each does, in plain words: download the 39 data layers on a 500 m grid; mark where grassland
is; draw a balanced sample of reference and other cells; fit the environment-only models; fit a
comparison model that also uses vegetation variables as predictors (not mapped); apply the
environment-only models everywhere.

## Next

Maps and where every file lands: [guide 6](6_outputs.md).
