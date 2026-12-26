# Streaming shared cells

Use one `Stream.new()` per shared pool of cells. It starts empty. The host owns the cell contents,
performs all loads and unloads, and tells the stream which actions succeeded. `stream.loaded(cell)`
reports the last confirmed state, even for an empty cell.

## One step

Pass all current observer cells to `stream.plan(centers, load, keep, budget)`. The centers are a
slice of `Cell` values. Both radii and the action budget are `u32`. Distances count cells along
the longer axis. For example, `load = 1` requests the center and its eight neighbors. With
`keep = 2`, the observer can move two cells away from a loaded cell without losing it.
The outer ring alone never triggers a load.

Overlapping squares share cells. A single observer in range suffices to retain a loaded cell.
Different zones or instances never share cells. An empty slice requests removal of every
resident cell. Squares stop at the limits of each signed 32-bit coordinate.

This example uses a host function `apply` that returns true on success and leaves the cell
unchanged on failure.

```blood
if stream.plan(centers, 1, 2, 8) {
    let applied: u64 = 0
    for action in stream.actions() {
        if !apply(action) { break }
        applied += 1
    }
    let committed = stream.commit(applied)
    assert committed
}
```

`actions()` borrows the batch. Each cell appears at most once. `StreamAction.Unload(cell)`
comes before `StreamAction.Load(cell)`. Each group sorts by zone, instance, x and y, independent
of observer order. A zero budget yields an empty batch.

Stop at the first failure. Commit the number of successes before planning again. `commit(0)`
discards the batch. A count larger than the batch returns false and leaves it intact. Planning
again replaces any uncommitted proposals and retries work still needed. With a positive budget
and fixed centers, successful batches eventually drain the difference. A persistent failure
can block later actions.

## Limits and cost

`plan` returns false and clears the batch if `load > keep`, `keep > 127`, or the total number
of candidate positions `V = centers.len() * (2 * keep + 1)^2` exceeds 65,536. This counts
duplicates and positions outside the coordinate range. Planning never changes residency.
Unloading first keeps the resident count at or below 65,536 even after a partial commit.

For a positive budget the planner visits up to `V` positions, scans the `R` resident cells and
sorts all `D` changes before taking the requested prefix. With average constant-time set
operations, gathering and sorting cost O(V + R + D log D) time. The stream reuses its
target set and action buffers. Their capacity reflects peak demand and clearing a set
can cost time proportional to its capacity. The budget limits host actions. Planning can
still examine the whole difference, up to 131,072 changes. Committing costs one set
update per successful action.
