# Native rank-N F32 true division / 1531

Opcode 167 adds native HIA true division to the fixed binary1525 parent. Six new
functions preserve all 1,524 original non-dispatcher functions byte for byte.
Removing the additions and restoring the single outer dispatcher reproduces the
entire parent. This is a standalone CPU F32 profile without gradients.

## Actual results

Two independent cold builds compile all 29 objects and link the same ELF. The
second build executes the public `build.py` entry point. On that exact image,
572 input pairs and 7,538 result words agree with an independent integer/rational
IEEE oracle and actual pinned PyTorch `2.15.0+cpu`, using AVX2. All eleven output
fields agree: dtype, shape, strides, offset, element count/width, storage byte
count, physical/logical bytes, Version and view flag.

The population preserves the 496 original rank 0–64 geometry recipes and adds
76 cases: two 31-by-31 special-value matrices, both scalar directions for all
31 special words, and twelve 65-pair raw finite-word vectors. It covers signed
zero, subnormal rounding, minimum normal, overflow, infinity, signaling/quiet
NaNs and differing NaN payloads. The 36 native children produce 2,896 frames
and 2,860 full Owner observations; all are independently read back, including
input immutability, output survival and final ownership reclamation.

Additional actual gates pass 33 refusal/rollback transactions, five retained-root
view divisions and a real allocation refusal under a 56 MiB address-space
limit. A small division then succeeds in that same limited child. This is
small-request recovery, not success of the original oversized request.

All unchanged original 496 F32 add/sub/mul cases are also executed on this
new image: 1,488 calls, 3,503 frames and 3,472 Owner observations, followed by
complete physical replay. Those results are bound to this successor image.

| Identity | SHA-256 |
| --- | --- |
| HIA source, 4,897,189 bytes | `570476c418378b23a945ae026f2b6e455ff39baf3c8d1a5486bbc42929cdd88c` |
| Partition manifest | `540944eb20e1f56e4ca2e1c47c835414543ef58899e083c36daa86bc28d57b55` |
| Native ELF, 6,275,072 bytes | `632ada0c2e7502aadcc573cb9e22968e1f183b2f13d3840894f2eb97de591b41` |
| Entire fixed binary1525 parent | `d4288cae9147bc80a25cb0329390e742210a410690ae0d8baf9c588d4f1bc593` |

## Rebuild

Use CPython 3.12 and the compiler/linker from the existing
[toolchain instructions](../rankn_toolchain/README.md). Output must be new.

```sh
python3 -I -S -B tools/current_runtime/rankn_f32_division_v1/build.py \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/generator-session-linker --output /new/f32-division
```

Optional `--parent /path/to/aggregate.hepta` avoids recursive recomposition only
after the complete supplied source matches the fixed parent SHA above. Every
new HIA body, full inverse, partition, newly compiled object and linked image
is still verified. Without `--parent`, the original full parent composer runs.
`--check-only` explicitly performs no native compilation or tensor execution.

The [test instructions](../../../tests/rankn_f32_division_v1/README.md) reproduce
native execution, reference capture, all physical replay and parent regression.
The evidence archive preserves original compiler/linker streams, wire traffic,
full physical Owner CAS, reference observations and process stdout/stderr.

## Scope

The parent is binary1525: this profile does not include the separate F64 binary
or F64 division candidates. Canonical promotion, original35, mixed dtype,
Python scalar semantics, AD and whole PyTorch/system acceptance remain open.
Reference provenance binds the entire official wheel and three exact loaded
core members; it does not qualify every installed Python dependency.
