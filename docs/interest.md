# How to sample a world

One `Grid` indexes projections from one source world. One `Observer` keeps the history of one
view. All coordinates, cell widths, radii and margins use the same integer unit chosen by the
application. For a 3D world, project onto its horizontal plane and apply height or line-of-sight
rules in the application.

## Identity and lifetime

An `Entity` consists of a nonzero 32-bit index and a nonzero 32-bit generation. Never save the
index alone. Two worlds can issue the same pair. Keep their grids separate, and discard observer
history when changing source worlds. A zone or instance belongs to a world and has its own cells.

1. Choose a nonzero width with `Grid.new(width)`. Width 0 returns `.None`. One grid can
   contain multiple zones and instances. Pick a width near the typical viewing radius, then
   compare candidate and probe counts on representative data.
2. On spawn, insert the live key and a `State`. Only one generation can occupy an index.
   Insertion returns false for any duplicate index. The grid allocates by occupancy, so high
   indices and large empty regions need no preallocated slots.
3. On movement, transfer or a change to the projection, call `grid.update(key, state)`.
   It returns `.None` if the key is stale or absent. Otherwise `.Stayed` means the same cell,
   including movement within it. `.Crossed { from, to }` gives both cells. A direct teleport
   reports only its endpoints. Increment `revision` when application data needs refreshing.
4. Remove the projection on despawn. `grid.remove(key)` returns the old state or `.None`.
   Late updates and removals for the old generation cannot touch its replacement. The grid
   cannot tell whether an *unoccupied* index is live. Check liveness before inserting.

## Moving a group

Use `grid.transfer(source, destination, arrivals)` between samples to move several entities
together. Each `Arrival` contains an entity and its destination position. The grid first
checks all identities, their source space and uniqueness. `.Missing(key)`, `.WrongSpace(key)`
or `.Duplicate(key)` identifies the first rejected input. Rejection leaves the entire index
intact. On `.Applied`, every arrival has its new position and space with the previous
layers and revision. An empty list succeeds. Equal spaces allow a group teleport.

The operation takes expected O(group size) time and temporary storage. This transaction
covers the grid only. Coordinate ECS component changes and any content prerequisites at
the application boundary. Sample both spaces after the change. Old observers see exits,
new observers see entries, and followers crossing to the same destination start a fresh view.

## Using becs

The optional [adapter](../adapters/becs/lib.blood) uses the public
[becs identity contract](https://github.com/Joseluk/becs/blob/main/docs/identity.md).
Include the packages `becs`, `bworld` and `bworld-becs` in one Blood workspace and depend
on the ones you use. `bworld_becs.project(world, e)` checks `world.alive(e)` and returns
a key for insertions. Save it for removals. `bworld_becs.resolve(world, key)` reconstructs
a handle from both parts and checks liveness again.

Run `python tools/test_becs.py ../becs` with a local checkout of becs. Add `--rev 73f7206`
to select a commit with the query API while work continues in that checkout. The script stages
the three packages under `target/`, checks and lints them, then runs the adapter tests.
The default workspace uses synthetic keys and has no sibling checkout requirement.

The [changed-position example](../adapters/becs/changed_tests.blood) uses a cached becs query
to visit only written positions. It borrows the table column, projects two signed coordinates
and advances the change cursor after processing the batch. It explicitly forwards component
removal and despawn to the grid. A change query over data that still exists cannot report
the items that disappeared. Choose the component layout and space mapping in your application.

## Sampling and targeting

Finish updating the grid before sampling all observers for a tick. The `Area` specifies a
center, closed radius, space, layer mask, optional excluded entity and optional retention
margin. Position coordinates are signed 32-bit integers. Width and radii are unsigned 32-bit
integers. A cell of width 10 at x = -1 covers positions -10 through -1.

- `observer.sample(grid, area)` replaces the previous results. The returned `Search` counts
  cell probes and candidate rows visited. `full_scan` indicates that the bounding rectangle
  contained more cells than there were indexed entities.
- `visible()` lends the current identities, states and cells. `find(key)` searches that sample.
  The lists are in ascending index, then generation order. Read the slices before sampling again.
- `exited()` lists old keys to forget. `entered()` lists new keys. Apply exits first, including
  when the observer and an entity move together into a new space. `crossed()` lists changes
  of cell for continuous members in the same space. For every intermediate move use the
  immediate result of `Grid.update`.
- A nonzero margin keeps an existing member visible through `radius + margin` (saturated
  at `u32.MAX`). A new generation or a different space starts with a fresh radius check.
  Exclusion and layers always apply. At least one layer bit must be shared.
- `grid.target(area, key)` looks up a selected target in the **current** grid and checks
  the strict radius. Use an area centered on the actor with the applicable interaction
  range and exclude the actor. Recheck liveness, authorization and any game-specific rules
  before acting. A previous sample or selection alone grants no permission.

## Cost

Rows live in a dense array with links between members of the same cell. Each row caches
its cell coordinates and uses 32-bit links. The grid maintains hash tables for indices
and occupied cells. An insertion, update, removal or target lookup
takes expected O(1) time. Grid storage is O(N + C) for N indexed rows and C occupied cells.
Containers can retain capacity from earlier populations. Use authoritative keys and positions.

Let P be the number of cells in the clipped query rectangle and K the number of candidates.
For P ≤ N a sample takes P probes and checks K rows. Otherwise it checks N rows directly.
A zero layer mask skips the search. For M matches in the outer disc, the observer sorts
compact keys consisting of the entity index and its dense row number. One live generation
per index guarantees that ordering by index is sufficient within one sample. The merge
checks the full identity, including generation, across samples.

Below 256 matches, comparison sorting takes O(M log M) time. Larger sets use up to four
linear radix passes, one per varying byte of the index. The merge costs O(M + V) for V
previously visible members. Each observer reuses storage proportional to its largest
sample and change lists. An extremely dense cell can still contain the entire population.
See the [headless comparison](comparison.md) for measurements and limitations.
