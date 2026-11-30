# Guide 7: copy data to another machine

GitHub carries the code, configs, reference rasters, maps and the results table. It does not carry
the big data. This note says what to copy by hand, how, and how to check it arrived.

## What moves how

| What | Where | Size (as of Nov 2026) | How it moves |
|---|---|---|---|
| Code, configs, reference and zone rasters, maps, results table, docs | tracked folders | under 300 MB | `git pull` |
| Habitat rasters (forest, grassland split) | `data/habitat/` | 64 MB | copy by hand, or remake with `classify_habitat` |
| Data tiles (500 m, one cache per run) | `data/gee_cache_*/` | 11 MB to 215 MB each | copy by hand, or re-download from Earth Engine |
| Sample tables | `outputs/samples/` | 203 MB in all, about 3 MB per run | copy by hand if needed |
| Fitted models | `outputs/integrity_parameters/` | 5 GB in all | copy only what you need |
| Model output rasters | `outputs/reference_condition_inference/` | 6 GB in all, 150 MB to 730 MB per run | copy only what you need |

`data/` and `outputs/` are git-ignored, so `git pull` never brings them.

## First: do you need to copy anything?

| You want to | Copy |
|---|---|
| Look at results, or read the docs | Nothing. `git pull` on the branch `central-india-variants`. |
| Run a landscape that is new to both machines | Nothing. It downloads tiles from Earth Engine (about 25 minutes for 264,000 km²). |
| Run another reference on a landscape whose tiles exist on the other machine | That landscape's tile cache, and its habitat raster. The run then reuses the tiles and needs no download. |
| Remake maps for a finished run | The run's `reference_condition_inference` folder, its sample table, and a tile cache (the similarity map needs the tiles). |
| Fit models again on the other machine | The run's sample table, or the tile cache plus habitat raster so it can rebuild the sample. |

Copying a tile cache is almost always worth it. A fresh Earth Engine download is slow and sometimes
stalls for hours.

## Which tile caches are on which machine

On the Mac that did the Sumatra, Upper Midwest and Adirondack wider-area runs, these caches have tiles
(count of tile files):

- `gee_cache_sumatra_forestv2` (100) and `gee_cache_sumatra_ladder_forestv2` (100): Sumatra
- `gee_cache_adirondacks_large_ladder_forestv2` (91): Adirondacks wider area
- `gee_cache_upper_midwest_*` (209 each): Upper Midwest; one cache per run (five runs)
- `gee_cache_central_india_boundary_forestv2` (96) and `gee_raster_cache` (211): Central India
- `gee_cache_adirondacks_forestv2` (12), `gee_cache_nepal_tal_2026_forestv2` (16), `gee_cache_sabah_forestv2`
  (33), `gee_cache_seka_forestv2` (12)

The folders `gee_cache_kaza` and `gee_cache_pacha` are empty on that Mac. KAZA, PACHA, Guatemala, SOKNOT and
Carpathian tiles live on the other machine, if they exist anywhere. Run `find data/gee_cache_NAME -name
"*.tif" | wc -l` on each machine to see what it has.

Runs of the same landscape share predictor tiles: only band 1 (the reference) differs. So one cache per
landscape is enough as a source for clones, for example `gee_cache_sumatra_forestv2` for any Sumatra
variant.

## Copy with a zip file

On the machine that has the data, from the repo folder:

```bash
cd ~/Desktop/nhi-terrestrial-integrity-modeling
zip -r data_for_other_machine.zip \
    data/habitat \
    data/gee_cache_sumatra_forestv2 \
    -x "*.DS_Store"
```

List every folder you want after `zip -r name.zip`. Keep the `data/...` paths exactly as they are: the
zip is made to be unpacked at the top of the repo.

Move the zip to the other machine (AirDrop, a shared drive, a cloud folder, or a USB drive), then:

```bash
cd ~/nhi-fork                          # your clone on the other machine
unzip -o ~/Downloads/data_for_other_machine.zip
```

`-o` overwrites files that already exist. If a cache is already there, delete the folder first so
you don't mix old and new tiles.

## Copy over the network with rsync

If both Macs are on the same network and the other one has Remote Login turned on (System Settings,
General, Sharing, Remote Login), this copies a folder directly and can be resumed:

```bash
cd ~/Desktop/nhi-terrestrial-integrity-modeling
rsync -avh --progress --exclude ".DS_Store" \
    data/gee_cache_sumatra_forestv2 data/habitat \
    YOUR_USER@OTHER_MAC.local:~/nhi-fork/data/
```

Replace `YOUR_USER`, `OTHER_MAC.local` and `~/nhi-fork` with your account, the other Mac's name and the path
of its clone. Run it again if it stops: it picks up where it left off.

## Check it arrived

```bash
find data/gee_cache_sumatra_forestv2 -name "*.tif" | wc -l      # should match the table above (100)
ls data/gee_cache_sumatra_forestv2/manifest.json                 # must exist
ls data/habitat/sumatra_habitat_2018.tif
```

Then test a clone, which needs no Earth Engine if the cache is good:

```bash
./run_split_pipeline.sh sumatra_ladder forestv2 data/gee_cache_sumatra_forestv2
```

If this starts downloading tiles instead of cloning, the cache or the habitat raster did not arrive
whole.

## Copy results back to this machine

After a run on the other machine, bring back only what you need. From its repo folder:

```bash
zip -r results_from_other.zip \
    outputs/reference_condition_inference outputs/integrity_parameters outputs/samples \
    -i "*RUN_NAME*" -x "*.DS_Store"
```

Replace `RUN_NAME` with the run, such as `kaza_grassv2`. The maps and the summary table, being in the
tracked folders, come through git instead:

```bash
git add results config forest_inputs grass_inputs
git commit -m "Results from run RUN_NAME"
git push origin central-india-variants
```

(On the other machine the fork's remote is called `origin`.) Then `git pull` on the first machine.

## Pitfalls

- **Pull fails with "untracked files would be overwritten".** Files such as map PNGs exist locally and
  also in the pull. Remove the local copies first, for example `git clean -fdq results/maps/similarity`,
  then pull. Check what `git clean` will remove with `git clean -nd` before running it.
- **Do not copy `.venv`.** Make a fresh one on the other machine ([guide 1](1_run_a_landscape.md)).
- **Partial copies.** An interrupted zip or AirDrop leaves a cache with missing tiles. Compare the tile
  count with the original.
- **Paths.** Caches and configs use paths relative to the repo, so the clone can live anywhere, but the
  folder layout inside it must match.
- **Disk space.** The model output folders are large. Copy single runs, not the whole `outputs/` folder.
