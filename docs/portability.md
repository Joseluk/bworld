# Host boundaries

The [library package](../pkg/bworld/package.blood) has an empty capability list. It uses
integer arithmetic, standard containers and caller-provided ticks. It has no graphics, file
system, sockets, threading, platform bindings or window requirement. The examples, comparison
tool and optional integration live outside it.

## Native

Use a Blood workspace with a dependency on `bworld`. Run the following from the repository root
to exercise the API across package boundaries.

```sh
blood run --release interest.main
blood run --release session.main
```

The first shows a single target crossing cells. The second runs the grid, streaming planner,
activity scheduling and incremental replication together. It changes instance and simulates
a rejected batch before checking the final projection.

## WebAssembly

Use a Clang build with the WebAssembly backend and `wasm-ld`. If your default compiler lacks
the backend, point `BLOOD_CC` and `BLOOD_WASM_LD` at the corresponding executables in a WASI SDK.
Only the example declares an export. The core stays independent of any host ABI.

```sh
blood build --release session --emit cdylib --target wasm32-unknown-unknown -o session.wasm
node tools/check_web.mjs session.wasm
```

The [check](../tools/check_web.mjs) verifies an empty module import list and repeated runs
with several budgets. `replay_session(budget)` takes an unsigned 32-bit change budget and
returns the total changes delivered. Zero signals an invalid budget or a failed replay.
The second export, `crowd_stamp(radius)`, samples 1,024 entities near opposite coordinate
limits. The script compares a checksum of their ordered identities against an independent
JavaScript scan using BigInt. Both exports run a fresh demonstration on every call.

In a browser, after making the compiled module available as an ArrayBuffer called `bytes`,
the same entry point can run without a WASI shim.

```js
const { instance } = await WebAssembly.instantiate(bytes, {})
instance.exports.__wasm_call_ctors?.()
const changes = instance.exports.replay_session(2)
```

For a WASI host, build with
`blood build --release interest.main --target wasm32-wasip1 -o interest.wasm`.
That example requests standard output.

## Mobile

The core has no platform startup, renderer or event loop. Use it from the application's Blood
code or expose a small application-specific boundary as the web example does. The project
does not ship Android or iOS bindings. The desktop and WebAssembly checks do not cover
mobile devices. The local Windows build lacked the iPhoneOS SDK, so the iOS static
library remains unverified. On a host with Xcode and the SDK, the example build to test is

```sh
blood build --release session --emit staticlib --target ios-arm64 --emit-header session.h -o libsession.a
```
