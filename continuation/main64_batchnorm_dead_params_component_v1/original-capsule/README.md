# BatchNorm: three unused terminal block parameters

This capsule contains a bounded, reversible source increment for ordinary CPU F32 BatchNorm. It removes three unused mutbuf block parameters (b13.v148, b21.v250, b26.v306) and the four matching incoming edge arguments. Those terminal blocks remain under the original valid_f32 success path and rank-at-least-two check. Their zero returns, all 79 operations in the measured context, every call, checked operation, error path, and the function ABI are unchanged.

## Local replay

Run from the repository root:

```sh
python3 tools/current_runtime/ordinary_f32_batchnorm_dead_params_static_r46_v1/replay_local_static.py --output /tmp/bn3-static-replay
```

Use a fresh output directory. The runner checks LOCK membership, every member hash and Git blob identity, the exact transform and whole inverse, and the original complete symbolic proof functions. It verifies both frozen function contexts: 6,333 to 6,284 source bytes (25 blocks and 79 operations) and 5,309 to 5,260 bytes (21 blocks and 62 operations). It also restores the complete measured owner19 source unit in both directions and checks its 104 definitions, 215 signatures, imports, exports, calls and original 14 limits.

The four original guard bodies are included. Geometry, allocation, tensor access, floating point operations and other calls remain opaque in this proof. The original verification controller is archived as evidence; only its two complete pure proof functions and their two literal tables are selected by the local runner. Its top level is never executed.

## Recorded object measurement

Two original compiler invocations used the same frozen compiler and the same subprocess stdin pipe protocol. The baseline object is byte-identical to the earlier cold-qualified object.

| Quantity | Before | After | Change |
| --- | ---: | ---: | ---: |
| Executable section bytes | 494,907 | 494,672 | -235 |
| Complete ELF object bytes | 599,664 | 599,424 | -240 |
| BatchNorm symbol bytes | 9,668 | 9,433 | -235 |
| External relocations | 834 | 834 | 0 |

The recorded ELF objects are preserved as UTF-8 JSON containing zlib/base64 data. The runner decodes and inspects them; it never executes them. The full symbol census records 52 changed function-code hashes, including BatchNorm, with only BatchNorm changing size. Other function machine bytes are not claimed identical.

The package preserves the original failed preparation, its exact serialization repair, the FIFO wrapper derivation, complete public process streams and original file pins. Operator identifiers are explicitly aliased; private originals and reversible mappings remain in the publication receipt. All HIA, transform, parser and recorded ELF bytes remain exact.

This is a local source proof and an isolated two-object measurement. Parent 82-source/14-client records are referenced by pins; this package does not restore the ancestor trees or run admission, compilation, linking, native cases or Torch. The current shared BatchNorm context has only a static proof here. No complete-image saving, full cold65 result, behavior score or closure of the existing 84 KiB common-image deficit is assigned to this increment. The running final4402 tree is unchanged.
