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
