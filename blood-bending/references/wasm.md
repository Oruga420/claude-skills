# Blood in the browser

This exact program was built with 0.0.30 and called from Node.

`package.blood` (the `ffi` line is what allows `@export`):

```
Package {
    name: "core"
    src: "."
    entry: "core.root"
    deps: []
    caps: []
    ffi: Ffi { symbols: ["core_*"] }
}
```

`main.blood`:

```
namespace core

@repr(C)
@derive(Copy)
pub struct Body { x: f64, y: f64, t: u32 }

@export("core_step")
pub fn step(mut b: Body, dt: f64) -> f64 {
    b.x += std.f64.sin(dt)
    b.t += 1
    b.x
}

@export("core_sum")
pub fn sum(xs: [f64]) -> f64 {
    let s: f64 = 0.0
    for x in xs { s += x }
    s
}

pub fn root() -> u32 { 0 }

test "sum adds" { assert sum([1.0, 2.0]) == 3.0 }
```

```sh
blood check && blood test
blood build core.root --target wasm32-unknown-unknown --emit cdylib -o core.wasm
```

Host side:

```js
const { instance: { exports: e } } = await WebAssembly.instantiate(bytes, {});
e.__wasm_call_ctors?.();                      // once
const p = e.blood_alloc(24, 16) >>> 0;        // 0 means it failed
new Uint8Array(e.memory.buffer, p, 24).fill(0); // memory is not zeroed
e.core_step(p, 0.5);                          // `mut Body` crosses as a pointer
new Float64Array(e.memory.buffer, p, 2);      // x, y
```

- A slice crosses as `(pointer, length)`, a `u64` as a signed BigInt: `BigInt.asUintN(64, v)`.
- Memory can grow in any call. Build typed-array views again after each call.
- There are no mutable globals. Keep the state in a flat `@repr(C)` struct or a byte buffer that the
  host owns and passes in.
- After a trap, throw the instance away. It refuses to run again.
- The module is single threaded and sees no clock, files or network.
