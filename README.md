<p align="center">
  <img src="assets/cover.svg" width="830" alt="bworld: a world in pieces, with blood">
</p>

<p align="center">
  <b>Large multiplayer worlds for games, written in Blood.</b>
</p>

<p align="center">
  <a href="https://github.com/Joseluk/bworld/actions/workflows/ci.yml"><img alt="CI" src="https://img.shields.io/github/actions/workflow/status/Joseluk/bworld/ci.yml?branch=main&style=flat-square&label=ci"></a>
  <a href="#status"><img alt="Status: experimental" src="https://img.shields.io/badge/status-experimental-636b74?style=flat-square"></a>
  <a href="https://github.com/anomalyco/blood"><img alt="Blood 0.0.23 or later" src="https://img.shields.io/badge/blood-0.0.23%2B-dc1f3a?style=flat-square"></a>
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-dc1f3a?style=flat-square"></a>
</p>

## What it does

A server can keep a single spatial index and sample it once for each player. bworld tells the
application who entered, who left and who crossed a cell boundary. A selected target can
be checked against the current grid between samples.

This is an original design in [Blood](https://github.com/anomalyco/blood). The core has no
host capabilities or native bindings. It uses [becs](https://github.com/Joseluk/becs) identity
through a [small optional adapter](adapters/becs/lib.blood). The ECS owns the entities.
The application owns the simulation clock, content and transport.

## Try it

With Blood 0.0.23 and Clang installed, run these from the repository root.

```sh
blood check
blood lint
blood test --release
blood run --release interest.main
blood run --release session.main
blood run --release bworld_sim.main -- field 41
```

In the [first example](examples/interest/main.blood), a target enters at x = 7 and crosses
into the next cell at x = 8. At x = 10 the target is still visible but out of reach.
It leaves the view at x = 11.

```blood
let observer = bworld.Observer.new()
let area = bworld.Area { center: bworld.Position { x: 3 }, radius: 5, margin: 2 }
let search = observer.sample(grid, area)
```

Read `exited()`, `entered()`, `crossed()` and `visible()` on the observer before sampling again.
See [identity, costs and interest rules](docs/interest.md) for integration details.

The [session example](examples/session/main.blood) follows a selected target through an
instance change. It shows what happens when the outgoing queue refuses a batch. The same
example runs as [WebAssembly with no host imports](docs/portability.md).

## Status

The experimental API provides a sparse integer grid, live identity conversion,
[group transfers between instances](docs/interest.md#moving-a-group), per-observer interest
with a retention margin, layer filtering and strict target checks. The core works entirely
in memory.

- [Cell streaming](docs/streaming.md) merges requests across observers and proposes a
  bounded list of loads and unloads. The host applies them and commits the successful prefix.
- [Simulation level of detail](docs/scheduling.md) selects the fastest cadence needed by
  any observer, with an optional boost for a selected target.
- [Incremental replication](docs/replication.md) plans whole batches, commits accepted
  changes and detects sequence gaps at the receiver. The application supplies the ordered
  channel, such as TCP or WebSocket, and its own encoding.

The [headless comparison](docs/comparison.md) checks each visible state and event against
an independent scan of the same synthetic population. It includes a dense crowd to show
where a grid offers little benefit. The numbers describe specific workloads.

Movement prediction and interpolation remain future work.

## The family

Related libraries for games in Blood include the following projects.

| Library | For | State |
|---|---|---|
| [bgpu](https://github.com/Joseluk/bgpu) | graphics | works |
| [bbox3d](https://github.com/Joseluk/bbox3d) | physics | works |
| [becs](https://github.com/Joseluk/becs) | entities and systems | in development |
| [bnav](https://github.com/Joseluk/bnav) | navigation | in planning |
| [bozz](https://github.com/Joseluk/bozz) | animation | in planning |
| [bmeshopt](https://github.com/Joseluk/bmeshopt) | meshes | in planning |
| **bworld** | large multiplayer worlds | experimental |
| [bnet](https://github.com/Joseluk/bnet) | networking | in planning |
| [baudio](https://github.com/Joseluk/baudio) | audio | in planning |
| [bui](https://github.com/Joseluk/bui) | interfaces | in planning |
| [bfx](https://github.com/Joseluk/bfx) | effects | in planning |

## Contributing

Ideas and corrections are welcome in the issues. See [CONTRIBUTING.md](CONTRIBUTING.md), and please report
security problems [privately](SECURITY.md).

## License

[MIT](LICENSE). The bundled fonts have their [own license](assets/fonts/LICENSE).
Applications that distribute becs should also keep its
[license and notices](https://github.com/Joseluk/becs#license).
