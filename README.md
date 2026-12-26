<p align="center">
  <img src="assets/cover.svg" width="830" alt="bworld: a world in pieces, with blood">
</p>

<p align="center">
  <b>Large multiplayer worlds for games, written in Blood.</b>
</p>

<p align="center">
  <a href="https://github.com/Joseluk/bworld/actions/workflows/ci.yml"><img alt="CI" src="https://img.shields.io/github/actions/workflow/status/Joseluk/bworld/ci.yml?branch=main&style=flat-square&label=ci"></a>
  <a href="#status"><img alt="Status: planning" src="https://img.shields.io/badge/status-planning-636b74?style=flat-square"></a>
  <a href="https://github.com/anomalyco/blood"><img alt="Blood 0.0.23 or later" src="https://img.shields.io/badge/blood-0.0.23%2B-dc1f3a?style=flat-square"></a>
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-dc1f3a?style=flat-square"></a>
</p>

## What it will be

In a world with many players, nobody can know everything all the time. bworld will decide who needs to know what, and
when: it splits the world, loads its parts, and keeps what each player sees the same as what the server has.

It is a design of its own, written in [Blood](https://github.com/anomalyco/blood) on top of
[becs](https://github.com/Joseluk/becs), and it does not depend on how messages travel. The
[Replication Graph](https://dev.epicgames.com/documentation/en-us/unreal-engine/replication-graph-in-unreal-engine) of
Unreal Engine is one of the things that we look at.

## Status

Only the workspace, the checks and the pictures are here. **There is nothing to use yet.**

The plan, in this order:

- [ ] **Space:** the world split in cells, and what is in each.
- [ ] **Areas of interest:** which entities each player needs to know about.
- [ ] **Replication:** entities on a server and on its clients, sending only what changed.
- [ ] **Movement:** prediction for the player, and interpolation for everybody else.
- [ ] **Streaming:** parts of the world that load and unload.
- [ ] **Time:** fewer steps for what is far from everybody.
- [ ] **Instances:** dungeons and channels, and entities that go from one zone to another.

## How we will know that it is right

There is no original to compare with. Instead, whole worlds will run without a window, with simulated players and
bad networks, and the same seed will give the same run. Each limit that we publish will come with the program that measures it.

## The family

Libraries for games in Blood. bworld is built on becs, and each of the others is of use on its own:

| Library | For | State |
|---|---|---|
| [bgpu](https://github.com/Joseluk/bgpu) | graphics | works |
| [bbox3d](https://github.com/Joseluk/bbox3d) | physics | works |
| [becs](https://github.com/Joseluk/becs) | entities and systems | in planning |
| [bnav](https://github.com/Joseluk/bnav) | navigation | in planning |
| [bozz](https://github.com/Joseluk/bozz) | animation | in planning |
| [bmeshopt](https://github.com/Joseluk/bmeshopt) | meshes | in planning |
| **bworld** | large multiplayer worlds | in planning |
| [bnet](https://github.com/Joseluk/bnet) | networking | in planning |
| [baudio](https://github.com/Joseluk/baudio) | audio | in planning |
| [bui](https://github.com/Joseluk/bui) | interfaces | in planning |
| [bfx](https://github.com/Joseluk/bfx) | effects | in planning |

## Contributing

Ideas and corrections to the plan are welcome in the issues. See [CONTRIBUTING.md](CONTRIBUTING.md), and please report
security problems [privately](SECURITY.md).

## License

[MIT](LICENSE).
