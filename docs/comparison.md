# Headless comparison

[The simulator](../pkg/bworld-sim/main.blood) advances the same synthetic population for
the spatial index and an [independent reference](../pkg/bworld-sim/reference.blood).
The reference walks every source slot in index order, including empty slots. It computes
its own floor division, squared distances, retention and changes. Coordinate differences
in these scenes fit its signed 64-bit arithmetic. Extreme coordinates are tested separately
in [space_tests.blood](../pkg/bworld/space_tests.blood) and
[interest_tests.blood](../pkg/bworld/interest_tests.blood).

## Reproduce

From the repository root with Blood 0.0.23, Clang and Python 3, build once and run
the four scenes three times each. The executable can have any name.

```sh
blood build --release bworld_sim.main -o bworld-sim.exe
python tools/compare.py ./bworld-sim.exe --runs 3 --seed 41
```

For one run, use `blood run --release bworld_sim.main -- instances 41`. The last argument
is an unsigned 32-bit seed. Each tick after the initial sample moves a subset of entities,
changes some layers and revisions, transfers or teleports others and recycles vacant slots.
Observers move independently and periodically return to their source positions.
All four scenes use cell width 64, radius 96 and margins of 0, 8 or 16 units.

Each sample checks every visible identity, state and cell, plus the ordered lists of entries,
exits and crossings. Movement reports are also checked at update time. The executable exits
with an error on a mismatch. A rolling checksum of ordered visible identities helps compare
replays. The correctness check compares the actual values. The [runner](../tools/compare.py)
requires every field except timings to match on every repetition.

## Observations

One local run of the commands above used Blood 0.0.23 (`5451f8f8`), release mode, Windows
x86-64 and an AMD Ryzen 7 9800X3D on a shared machine. Counts are for **one** pass with
seed 41. The time columns are medians of three passes, in milliseconds, rounded to two
decimals. These are elapsed times for all observer samples in a scene, including the first
allocation, with the grid measured first on each tick. They exclude scene generation, grid
maintenance, validation, checksumming and output.

| Scene | Slots | Observers × ticks | Matched | Candidates | Reference slots | Grid ms | Scan ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| field | 4,096 | 64 × 64 | 4,096 | 268,318 | 16,777,216 | 14.79 | 97.55 |
| crowd | 4,096 | 32 × 32 | 1,024 | 3,853,339 | 4,194,304 | 290.55 | 127.70 |
| instances | 8,192 | 96 × 48 | 4,608 | 670,422 | 37,748,736 | 45.56 | 348.58 |
| sparse | 100,000 | 256 × 8 | 2,048 | 56,919 | 204,800,000 | 11.34 | 1,048.89 |

The crowd starts within 72 units of the origin on each axis. Most queries touch most
entities. Traversing the cell lists and sorting visible members costs more here than
walking the reference's already ordered slots. The sparse scene starts within 8,192
units on each axis. Its queries discard almost all slots before doing a distance test.
The instances scene partitions the population across eight spaces. The field uses one
space and a starting extent of 1,024 units.

Results vary with density, query order, movement and machine load. These measurements
do not establish a player limit, end-to-end tick time, memory budget or network throughput.
