// Run the import-free WebAssembly example in any recent Node.js release.
import assert from "node:assert/strict"
import { readFile } from "node:fs/promises"

const file = process.argv[2]
if (!file) throw new Error("usage: node tools/check_web.mjs session.wasm")
const module = await WebAssembly.compile(await readFile(file))
assert.deepEqual(WebAssembly.Module.imports(module), [])
const { exports: api } = await WebAssembly.instantiate(module, {})
api.__wasm_call_ctors?.()

assert.equal(api.replay_session(0), 0)
for (const budget of [1, 2, 3, 0xffff_ffff]) {
    const changes = api.replay_session(budget)
    assert.ok(changes > 0)
    assert.equal(api.replay_session(budget), changes)
    console.log(`budget=${budget} changes=${changes}`)
}

// Independently scan and sort the 32 by 32 sample in offsets from its corner.
function reference(radius) {
    const keys = []
    for (let i = 0; i < 1024; i++) {
        const dx = (i % 32) - 15
        const dy = Math.floor(i / 32) - 15
        if (dx * dx + dy * dy > radius * radius) continue
        const index = BigInt((i + 1) * 2654435761) & 0xffff_ffffn
        keys.push((index << 32n) | (0xffff_ffffn - BigInt(i)))
    }
    keys.sort((a, b) => a < b ? -1 : a > b ? 1 : 0)
    return keys.reduce((value, key) => BigInt.asUintN(64, value * 65599n + key), 0n)
}

for (const radius of [0, 5, 9, 10, 15, 21, 64, 0xffff_ffff]) {
    const stamp = BigInt.asUintN(64, api.crowd_stamp(radius))
    assert.equal(stamp, reference(radius))
    console.log(`radius=${radius} ordered_identity_stamp=${stamp}`)
}
