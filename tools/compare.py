"""Repeat a built bworld-sim executable and check every non-timing field for reproducibility."""

import argparse
import csv
from pathlib import Path
import statistics
import subprocess
import sys


SCENES = ("field", "crowd", "instances", "sparse")


def run(binary, scene, seed, records):
    command = [binary, scene, str(seed)]
    if records:
        command.append("--records")
    output = subprocess.check_output(command, text=True)
    name, *items = output.split()
    if name != scene:
        raise ValueError(f"expected {scene}, got {name}")
    row = {key: int(value) for key, value in (item.split("=") for item in items)}
    if row["matched"] != row["ticks"] * row["observers"] or row["seed"] != seed:
        raise ValueError(f"incomplete comparison for {scene}")
    if records and row["snapshots"] != row["visible"]:
        raise ValueError(f"mismatched replication sample count for {scene}")
    grid_ns = row.pop("grid_ns")
    scan_ns = row.pop("scan_ns")
    return row, grid_ns, scan_ns


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path, help="release build of bworld_sim.main")
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--seed", type=int, default=41)
    parser.add_argument("--scene", choices=SCENES, action="append")
    parser.add_argument("--records", action="store_true", help="also check full and rate-limited replicas")
    parser.add_argument("--against", type=Path, help="alternate with a previous build using the same output format")
    args = parser.parse_args()
    if args.runs < 1 or not 0 <= args.seed < 2**32:
        parser.error("runs must be positive and seed must fit u32")

    binaries = [args.binary.resolve()]
    if args.against:
        binaries.append(args.against.resolve())
    writer = csv.writer(sys.stdout, lineterminator="\n")
    for index, scene in enumerate(args.scene or SCENES):
        timings = [[] for _ in binaries]
        for iteration in range(args.runs):
            order = range(len(binaries))
            for i in reversed(order) if iteration % 2 else order:
                timings[i].append(run(binaries[i], scene, args.seed, args.records))
        row = timings[0][0][0]
        if any(other != row for runs in timings for other, _, _ in runs):
            raise ValueError(f"non-reproducible output for {scene}")
        if index == 0:
            extra = ["previous_grid_ns", "previous_scan_ns"] if args.against else []
            writer.writerow(["scene", *row, "runs", "median_grid_ns", "median_scan_ns", *extra])
        medians = []
        for runs in timings:
            medians.append(statistics.median(g for _, g, _ in runs))
            medians.append(statistics.median(s for _, _, s in runs))
        writer.writerow([scene, *row.values(), args.runs, *medians])


if __name__ == "__main__":
    main()
