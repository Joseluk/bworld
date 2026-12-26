"""Repeat a built bworld-sim executable and check every non-timing field for reproducibility."""

import argparse
import csv
from pathlib import Path
import statistics
import subprocess
import sys


SCENES = ("field", "crowd", "instances", "sparse")


def run(binary, scene, seed):
    output = subprocess.check_output([binary, scene, str(seed)], text=True)
    name, *items = output.split()
    if name != scene:
        raise ValueError(f"expected {scene}, got {name}")
    row = {key: int(value) for key, value in (item.split("=") for item in items)}
    if row["matched"] != row["ticks"] * row["observers"] or row["seed"] != seed:
        raise ValueError(f"incomplete comparison for {scene}")
    return row, row.pop("grid_ns"), row.pop("scan_ns")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path, help="release build of bworld_sim.main")
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--seed", type=int, default=41)
    parser.add_argument("--scene", choices=SCENES, action="append")
    args = parser.parse_args()
    if args.runs < 1 or not 0 <= args.seed < 2**32:
        parser.error("runs must be positive and seed must fit u32")

    writer = csv.writer(sys.stdout, lineterminator="\n")
    for index, scene in enumerate(args.scene or SCENES):
        timings = [run(args.binary.resolve(), scene, args.seed) for _ in range(args.runs)]
        row = timings[0][0]
        if any(other != row for other, _, _ in timings):
            raise ValueError(f"non-reproducible output for {scene}")
        if index == 0:
            writer.writerow(["scene", *row, "runs", "median_grid_ns", "median_scan_ns"])
        grid = statistics.median(g for _, g, _ in timings)
        scan = statistics.median(s for _, _, s in timings)
        writer.writerow([scene, *row.values(), args.runs, grid, scan])


if __name__ == "__main__":
    main()
