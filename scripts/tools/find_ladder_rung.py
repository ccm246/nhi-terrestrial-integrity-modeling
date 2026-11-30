"""Find which step of the reference ladder each finished run's reference raster used.

Usage:
    python -m scripts.tools.find_ladder_rung NAME [NAME ...] [--out results/ladder_rungs_used.csv]

For each landscape NAME (config/NAME_all.toml, data/habitat/NAME_habitat_2018.tif) this recomputes the
seven ladder steps of scripts.tools.make_forest_reference_v2 (human modification at most X and human
influence below Y, 2001 to 2020) on the habitat grid, then compares each step with the reference rasters
already saved for the run. The step with the highest overlap (intersection over union) is reported. Forest
uses habitat codes 1 and 2; grassland is tried with code 3 and with codes 3 and 4 (dry woodland).

Reference raster stems are NAME_reference_500m.tif, except where --ref-stem NAME=STEM gives another stem
(the Upper Midwest ladder run is stored as upper_midwest_ladder_reference_500m.tif).
"""
import argparse
import csv
from pathlib import Path

import ee
import numpy as np
import rasterio

from ..analysis_config import load_analysis_configuration
from .make_forest_reference_v2 import LADDER, fetch_human_pressure

ROOT = Path(__file__).resolve().parents[2]


def best_step(masks, reference):
    scores = []
    for k, mask in enumerate(masks):
        union = (mask | reference).sum()
        scores.append(((mask & reference).sum() / union) if union else 0.0)
    k = int(np.argmax(scores))
    return k, scores[k]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("names", nargs="+")
    parser.add_argument("--ref-stem", action="append", default=[], help="NAME=STEM")
    parser.add_argument("--out", type=Path, default=ROOT / "results" / "ladder_rungs_used.csv")
    parser.add_argument("--ee-project", default="charged-sled-403915")
    args = parser.parse_args()
    ee.Initialize(project=args.ee_project)
    stems = dict(item.split("=") for item in args.ref_stem)
    rows = []
    for name in args.names:
        stem = stems.get(name, name)
        config = load_analysis_configuration(ROOT / "config" / f"{name}_all.toml")
        with rasterio.open(ROOT / "data" / "habitat" / f"{name}_habitat_2018.tif") as src:
            habitat = src.read(1)
            hm, hii = fetch_human_pressure(config, src)
        for kind, folder, codes_options in (("forest", "forest_inputs/forest_reference_v2", [(1, 2)]),
                                            ("grass", "grass_inputs/grass_reference_v2", [(3,), (3, 4)])):
            path = ROOT / folder / f"{stem}_reference_500m.tif"
            if not path.exists():
                continue
            with rasterio.open(path) as r:
                reference = r.read(1) == 1
            best = None
            for codes in codes_options:
                zone = np.isin(habitat, codes)
                masks = [zone & (hm <= limit) & (hii[k] == 1) for k, (limit, _) in enumerate(LADDER)]
                k, score = best_step(masks, reference)
                if best is None or score > best[1]:
                    best = (k, score, codes)
            k, score, codes = best
            row = {"landscape": name, "habitat": kind, "habitat_codes": "+".join(map(str, codes)),
                   "ladder_step": k + 1, "human_modification_at_most": LADDER[k][0],
                   "human_influence_below": LADDER[k][1], "overlap_iou": round(float(score), 3),
                   "reference_km2": round(float(reference.sum() * 0.25), 1)}
            print(row, flush=True)
            rows.append(row)
    new_file = not args.out.exists()
    with open(args.out, "a", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        if new_file:
            writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
