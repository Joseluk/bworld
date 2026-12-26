# Simulation level of detail

The application decides when a tick starts. Give all workers a consistent snapshot of the
grid and finish updates before sampling. The core needs no threads or clock.

1. Choose `Lod.new(full, reduced, reduced_period, distant_period)`. Radii must be ordered.
   Periods are positive tick counts with `reduced_period <= distant_period`. Invalid inputs
   return `.None`. Use `Lod.uniform()` for a full update at every tick.
2. Keep an `Activity.new(lod)`. Call `activity.clear()` at the start of each step, then
   `activity.include(observer, selected)` for every freshly sampled observer. Pass `.None`
   for no selection. A selection promotes an already visible entity inside the strict
   radius. It cannot reach through the retention margin, a layer mask or a space boundary.
3. For each live key, call `activity.due(key, tick)` before running optional work. The
   most detailed request wins across all views, independent of observer order.
   `activity.detail(key)` returns `.None` if no observer requested the entity. The application
   remains responsible for work that must continue out of view, including movement that
   might bring an entity back into range.

For `Lod.new(20, 50, 2, 8)`, a point at distance 20 receives full detail, a point at
distance 50 receives reduced detail and any other visible point beyond 50 receives
distant detail. Full detail runs every tick. The other levels use the selected period.
With period `p`, work is due when `tick % p == key.index() % p`. This distributes adjacent
indices across ticks and avoids adding an offset to a possibly large tick number.

Accumulation visits every visible member of every included observer once, with an expected
constant-time table operation per visit. Storage grows with the union of visible keys.
Each due check is an expected constant-time lookup. The policy controls cadence only.
Use a suitable elapsed time for deferred work. Keep authoritative checks independent of
presentation frequency.
