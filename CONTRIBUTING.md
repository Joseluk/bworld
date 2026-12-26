# Contributing to bworld

The [public API](README.md#status) is experimental. For a large change, please open an issue first
describing the workload, the expected behavior and a way to test it.

## Build and test

You need [Blood 0.0.23](https://github.com/anomalyco/blood#get-started) or later.

```sh
blood test --release      # while you work
blood check && blood lint # before you commit
```

See [the reproducible comparison](docs/comparison.md) for the four synthetic scenes,
[host boundaries](docs/portability.md) for the WebAssembly check and
[using becs](docs/interest.md#using-becs) for the optional cross-project tests.

On Linux, Blood links with Clang 16 or later: `sudo apt install clang lld` on Debian and Ubuntu. On Windows it needs
Clang and the Visual Studio Build Tools, as [its guide](https://github.com/anomalyco/blood/blob/HEAD/docs/windows-bootstrap.md#install-it) says.

## Design first

bworld has its own design. Describe the cost for each observer and entity and how to measure it.
Keep the core independent of host services and the ECS implementation. Extend the
[headless comparison](docs/comparison.md) when changing visibility rules.

## The pictures

What is in `assets/` is drawn by one command. It needs Python 3, and Chrome for the PNG image:

```sh
python tools/cards.py
```

Do not edit what it makes: `tools/art.py` has the mark and the picture of bworld. `tools/ink.py`, `tools/solid.py` and
`tools/cards.py` are the same in all the [family](README.md#the-family).

## Guidelines

- Write code, comments, commits and documentation in English.
- Follow the [Blood style guide](https://github.com/anomalyco/blood/blob/HEAD/docs/blood-style.md).
- Add a test for each behavior you add or fix.
- When you port code or tests, say where they come from, and add their license to `THIRD-PARTY-NOTICES.md`.
- Publish only times that were measured, with how to repeat them.

By contributing, you agree to license your work under the [MIT License](LICENSE).
