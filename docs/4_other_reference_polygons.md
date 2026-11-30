# Guide 4: use your own reference polygons

Use this when you have polygons that mark reference (high-integrity) areas: a protected-area
database, an agency dataset, or areas drawn by hand by someone who knows the landscape.

Worked examples in this repo:

| Landscape | Polygons | Script |
|---|---|---|
| Sumatra | Hand-drawn high-integrity polygons (West Leuser, East Leuser, Bukit Barisan Selatan) | `scripts/tools/make_sumatra_references.py` |
| Upper Midwest | Wisconsin State Natural Areas (agency polygons) | `scripts/tools/make_upper_midwest_references.py` |
| Upper Midwest + Boundary Waters | The above plus a WDPA wilderness polygon | `scripts/tools/make_upper_midwest_bw_reference.py` |
| Guatemala highlands | WDPA strict protected areas plus human-pressure limits | `scripts/tools/make_guatemala_highland_references.py` |

## What the polygon script does

1. Draws your polygons onto the 500 m habitat grid (a cell counts when its centre is inside).
2. Keeps only cells the habitat split scores as forest or grassland.
3. Drops cells with human modification above a limit (default 0.2), which removes roads, clearings
   and settlement inside a rough outline.
4. Writes a reference raster and a zone raster per habitat.

Polygons are not used as they are, because an outline always catches some roads, fields and water.

## Steps

1. **Make the landscape area.** Include your polygons as an AOI source, and add a buffer so the
   model sees environments beyond the polygons:

   ```bash
   .venv/bin/python -m scripts.tools.make_landscape_config my_landscape "My landscape" \
       config/aoi_sources/my_polygons.geojson --ee-project YOUR_EE_PROJECT --buffer-km 50 --aoi-mode hull
   ```

   Put the polygon file in `config/aoi_sources/`. Polygons with no CRS are assumed to be
   EPSG:4326 (longitude and latitude).

2. **Split into habitats:** `.venv/bin/python -m scripts.tools.classify_habitat my_landscape`

3. **Build the reference.** Copy the closest example and edit the top:

   ```bash
   cp scripts/tools/make_sumatra_references.py scripts/tools/make_my_landscape_references.py
   ```

   In the copy, change `NAME`, the `POLYGONS` path, and the line that selects polygons (the Sumatra
   script keeps polygons whose `name` contains "High Integrity"). Then:

   ```bash
   .venv/bin/python -m scripts.tools.make_my_landscape_references --hm-max 0.2 --ee-project YOUR_EE_PROJECT
   ```

   It prints the polygon area, the forest and grassland reference area, and how much was dropped.
   If the grassland reference is near zero (as in Sumatra, where all polygons were forest), do not
   run grassland on it.

4. **Configs, validation blocks, run, maps:** [guide 2](2_forest_grassland_split.md), steps 3 to 5.
   Hand-drawn references are often small and compact, so check the block count there; Sumatra needed
   50 km blocks.

## Choosing which polygons to use

- Use only polygons labelled high integrity as reference.
- Keep low-integrity polygons out of the reference and use them as a check (below).
- Leave out polygons the author marks as unverified.
- Polygons that cover one environment (for example only mountain forest) give a reference that
  covers only that environment. Expect a large outside-range share. Compare with the ladder
  ([guide 3](3_reference_ladder.md)) on the same landscape.

## Check the model against your labels

After a run, see how the model scores your labelled polygons. Low-integrity polygons should score high
departure; high-integrity polygons should score low. Reference cells themselves are not scored, so only
the part of a high-integrity polygon outside the reference has a value.

```python
import rasterio, numpy as np, geopandas as gpd
from rasterio.features import geometry_mask

run = "my_landscape_forestv2"
path = (f"outputs/reference_condition_inference/{run}_predictors_only_2018/"
        f"{run}_predictors_only_2018_reference_departure_percentile.tif")
polys = gpd.read_file("config/aoi_sources/my_polygons.geojson").set_crs(4326)
with rasterio.open(path) as s:
    a = s.read(1).astype(float)
    if s.nodata is not None:
        a[a == s.nodata] = np.nan
    polys = polys.to_crs(s.crs)
    for _, row in polys.iterrows():
        m = geometry_mask([row.geometry], out_shape=a.shape, transform=s.transform, invert=True)
        v = a[m]; v = v[~np.isnan(v)]
        print(row["name"], "scored km2", len(v) * 0.25,
              "mean departure", round(float(v.mean()), 2) if len(v) else "none")
```

Do not rely on polygons that sit inside the reference: they are not scored.
