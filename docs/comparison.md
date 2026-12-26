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
the four scenes five times each. The executable can have any name.

```sh
blood build --release bworld_sim.main -o bworld-sim.exe
python tools/compare.py ./bworld-sim.exe --runs 5 --seed 41 --records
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
requires every field except timings to match on every repetition. Pass
`--against ./previous.exe` to alternate two builds in the same run. Both executables must
support the requested options and produce the same non-timing fields.

## Observations

We compared [the compact ordering and cached cells](https://github.com/Joseluk/bworld/commit/3f6e5b0c02144e403953088e6dfd2df6341db01c)
with [the previous grid](https://github.com/Joseluk/bworld/commit/7ab25d9bb0dde12e4b1da2e4383a3a7829334166).
To repeat the comparison, build the previous revision as `previous.exe` in a separate
checkout and append `--against ./previous.exe` to the Python command above.

The local run used Blood 0.0.23 (`5451f8f8`), release mode, Windows x86-64 and an AMD
Ryzen 7 9800X3D on a shared machine. Counts are for **one** pass with seed 41. Times
are medians of five passes per build, in milliseconds, rounded to three decimals. Each
time covers all observer samples in a scene, including the first allocation. Each tick
measures the grid first, then the scan. The scan column uses the current build. Times
exclude scene generation, grid maintenance, validation, checksumming, replication and output.

| Scene | Slots | Observers × ticks | Matched | Candidates | Reference slots | Grid ms | Scan ms | Previous grid ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| field | 4,096 | 64 × 64 | 4,096 | 268,318 | 16,777,216 | 8.793 | 91.481 | 12.835 |
| crowd | 4,096 | 32 × 32 | 1,024 | 3,853,339 | 4,194,304 | 65.393 | 70.745 | 330.025 |
| instances | 8,192 | 96 × 48 | 4,608 | 670,422 | 37,748,736 | 20.056 | 191.534 | 32.838 |
| sparse | 100,000 | 256 × 8 | 2,048 | 56,919 | 204,800,000 | 7.508 | 884.754 | 7.929 |

The crowd starts within 72 units of the origin on each axis. Most queries touch most
entities. Sorting compact keys instead of whole projections helped most here, but the
gap to a linear scan remains small relative to machine noise. The sparse scene starts within 8,192
units on each axis. Its queries discard almost all slots before doing a distance test.
The instances scene partitions the population across eight spaces. The field uses one
space and a starting extent of 1,024 units.

Results vary with density, query order, movement and machine load. These measurements
do not establish a player limit, end-to-end tick time, memory budget or network throughput.

## Replication and update frequency

Pass `--records` to the runner to repeat each scene under three delivery policies. This
additional pass runs outside the query timers. For one scene the corresponding command is
`blood run --release bworld_sim.main -- field 41 --records`.

- `snapshots` counts one row per visible entity at every sample. Missing rows implicitly
  disappear from a full snapshot.
- `incremental` counts entries, updates and explicit exits on a stream with uniform detail.
  At each tick its mirror must exactly reproduce every visible position, revision and space.
- `scheduled` counts the same types of changes with full detail through distance 24,
  reduced detail through 60 and periods of two and eight ticks. The first visible identity
  is requested as the target and receives priority only inside strict range. The receiver
  must agree on membership, space and level each tick, and on state whenever due.
- `lagged` counts visible samples with deferred position or revision changes. `active` counts
  distinct requested entities summed over ticks. `due` counts those scheduled for simulation
  after combining all views.

Both incremental streams use an unlimited change budget and immediate in-memory delivery.
Record sizes vary, so these counts cannot establish a byte saving. The
[separate delivery test](../pkg/bworld-sim/delivery_tests.blood) covers delays and refusals.

Both builds returned the following counts on each pass.

| Scene | Snapshots | Incremental | Scheduled | Lagged | Active | Due |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| field | 101,393 | 46,646 | 41,930 | 27,056 | 84,520 | 29,359 |
| crowd | 2,422,931 | 1,013,453 | 948,977 | 594,474 | 129,876 | 115,851 |
| instances | 269,496 | 130,783 | 118,877 | 69,795 | 190,985 | 67,421 |
| sparse | 20,402 | 10,004 | 8,955 | 4,501 | 20,261 | 7,370 |

Overlapping observers in the crowd keep most active entities due for work even when
individual recipients accept lower update rates. In the field, the combined schedule
requests fewer than half of the active entity steps.
