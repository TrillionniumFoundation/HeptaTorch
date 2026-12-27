# Reproducible current96 development builds

The development entry builds the complete unified dtype and retained-rank
runtime through one command. Its default `unified-retained-r47` profile composes
the published current96, storage, signed-scalar and Mish sources with the
complex32/float8, unified dtype and retained-rank increments. The resulting
assembly contains 82 source files, both matching 14-file clients, and 4,431 HIA
functions across 64 typed units.

## Build and execute

Use unoptimized CPython 3.12 or newer on Linux x86-64. From the repository root,
with a new output directory:

```sh
make development-native HT_DEVELOPMENT_OUTPUT=build/development-unified-r47
make development-example HT_DEVELOPMENT_OUTPUT=build/development-unified-r47
```

The entry restores the exact HIA compiler and linker from their checked
repository archive. It runs all 64 compiler processes and the linker, then
checks the source, clients, toolchain, objects and image against the registered
profile. Python presents native results; tensor arithmetic and derivative
computation execute in the native HIA child. No separately installed PyTorch,
NumPy, compiler service or remote runtime is required for these commands.

The training and storage example checks these observations:

| Operation | Expected native result |
| --- | --- |
| `(x * x).sum()` for `x = [2, 3]` | `13` |
| Gradient | `[4, 6]` |
| SGD with learning rate `0.125` | `[1.5, 2.25]` |
| int16 construction followed by `fill_(3)` | `[[3, 3], [3, 3]]` |
| float16 construction followed by `fill_(0.25)` | `[0.25, 0.25]` |
| Audit with all tensors still live | `true` |
| Rank-six retained view after public-parent release | `[2, 4, 6]` accumulated gradient |
| Rank-five chain with both parent and middle view released before backward | `[1, 2, 3]`, then `[2, 4, 6]` |
| Ownership audit after both retained chains are released | `true` |

Add `HT_DEVELOPMENT_TRACE=build/development-unified-r47-trace` to the example
command to retain every native request and response. The trace directory must
also be new.

## Reuse an exact assembled source

An existing complete source/client assembly can be reused without restoring
all historical preparation records again. Select the profile that matches the
source and provide `--assembled-source`:

```sh
python3 -I -S -B tools/current_runtime/development.py \
  --assembled-source build/assembly2604 \
  --output build/development-unified-r47
```

The input must match every independently registered source and client identity.
The entry copies only those 110 files and their assembly receipt into the new
output. It does not copy object files, a native image, toolchain outputs, or
historical test results. The native build still runs all 65 child processes.
The new `BUILD.json` explicitly records source reuse and that the original
assembly entries were not executed during that invocation.

The retained-rank source entry originally writes `APPLIED.json` without an
`ASSEMBLED_FILES.json`. The coordinator accepts that documented form only when
the source and both clients match the registered complete final profile. It
writes the deterministic index to the new destination, preserves the original
`APPLIED.json`, and leaves the input assembly untouched. Later validation of a
saved build requires the destination index and never repairs missing files.

For source checks alone, add `--source-only`. This verifies the same selected
source profile and the original 64-unit source constraints, and does not claim
compiler, linker or native execution:

```sh
python3 -I -S -B tools/current_runtime/development.py \
  --source-only --assembled-source build/assembly2604 \
  --output build/development-unified-source-r47
```

## Reuse the Mish parent before applying successors

The separate `--base-assembly` option accepts the exact immutable Mish source
and both client trees, then runs the selected profile's successor entries. It
is mutually exclusive with `--assembled-source`:

```sh
make development-native \
  HT_DEVELOPMENT_BASE=build/current96-mish \
  HT_DEVELOPMENT_OUTPUT=build/development-unified-r47
```

For the default profile the successor sequence is:

1. `ordinary_current96_complex32_float8_r46_v1`;
2. `ordinary_current96_unified68ce_source_r47_v1`;
3. `current96_unified_retained_rank_r47_v1`.

Each successor has a pinned entry, package controls, complete output index,
original assembly receipt and resource bounds. Intermediate source/client
outputs are rechecked against those pins when a saved build is validated.
The original fourteen HIA resource limits remain unchanged.

A changed source or client, an extra tree member such as `__pycache__`, a
missing member, a symlink or a substituted assembly index fails validation.
Use `python3 -I -S -B` when inspecting or importing pinned source trees.

## Registered profiles

| CLI profile | HIA functions | Native SHA-256 |
| --- | ---: | --- |
| `unified-retained-r47` (default) | 4,431 | `2604a90da3417d92cb8eb4d0282c9e57dd11a68144587b8e588ba1ea82f1759d` |
| `live-dtype-r47` | 4,415 | `ca4c92c3f5cf2c27d3bfd50dbef9b0cb274a2d054efbd5ec702fec3ef511ed4c` |
| `mish-r46` | 4,415 | `9b606d3b812a23d5fd8aa9bb8b54600631a873d9a1d96f7d1fc1f318de29eb43` |

Use `--profile live-dtype-r47` or `HT_DEVELOPMENT_PROFILE=live-dtype-r47` to
reproduce the earlier live-audit endpoint. The Mish profile remains available
for historical reproduction; its live signed dtype audit failure is the
original motivation for the later HIA correction.

The default native image is 16,601,088 bytes. Its source has 4,431 functions,
45,179 blocks, 212,200 instructions and 24,497 external call occurrences.
The [unified source and behavior guide](r47-unified-dtype-retained-rank.md)
records the original exact-image implementation and finite qualification.

## Validation and failure records

The [merged coordinator execution record](../validation/development-unified-r47-merged-v1/EVIDENCE.json)
records **27 passing tests**, a fresh native build through the exact Mish parent
and all three immutable successors, a separate source-only final-assembly reuse
check, and the combined native example. The native build ran all 64 compiler
processes and the linker with zero reused objects and reproduced `2604a90d`.
The four earlier bootstrap entries were not rerun in that invocation.

The example now keeps the rank-six parent-release case and adds a rank-five
chain whose public parent and intermediate view are both released before its
first backward. The final view remains readable and accumulates explicit-seed
gradients from `[1, 2, 3]` to `[2, 4, 6]`. Both chains complete in the same
native session, followed by an ownership audit.

Saved build validation requires an integer zero exit code for each successful
stage, exact agreement with its saved process receipt, and complete stdout and
stderr byte identities. A changed manifest cannot substitute for the original
stage receipt, and a missing receipt is not reconstructed from a success label.
Cold-build validation binds the block and instruction counts as well as the
function count to the independently registered source profile. Four additional
tests exercise these checks while retaining the previous twenty-three tests.

The [same-image regression record](r47-unified2604-regressions.json) also records
the separate **3,918/3,918** original comparisons and **5,176/5,176** six-group
dtype observations, with exact native and client identities and original warnings.
These numerical suites are independent of the coordinator tests and example.

The [earlier execution record](../validation/development-unified-r47/EXECUTION.json)
retains the complete coordinator report, all 65 cold-build child records and
the actual example result. The default Make target was executed with
`HT_DEVELOPMENT_SOURCE=build/assembly2604`; it independently checked that final
source and both clients, compiled every object, and reproduced `2604a90d`.
The example passed its loss/gradient/SGD checks and a rank-six retained view
whose gradient accumulated to `[2, 4, 6]` after releasing the public parent.
All 23 coordinator tests passed. The source-only reuse entry and the actual
complex32/float8 and unified68ce assembly records were also checked against
the registered profile.

Each output contains `BUILD.json`, complete stage stdout/stderr and process
receipts. A source-only invocation ends with `PASS_SOURCE_ASSEMBLY`; a fresh
native build ends with `PASS_NATIVE_BUILD`. The latter requires a complete
64-compiler/one-linker execution, zero reused objects, the exact compiler and
linker, all object identities and the exact final native bytes.

The coordinator retains failed commands, timeouts, launch failures and partial
compilation with their original logs. Source reuse is recorded separately from
source-entry execution. Historical behavior results remain specific to their
original images; assembling or compiling a profile does not rerun its behavior
suites.

The focused coordinator tests exercise failed and timed-out subprocesses,
source and client substitution, intermediate stage tampering, original boolean
assembly gates, final-source copying, omission of historical artifacts, and
the mutually exclusive reuse options:

```sh
python3 -I -S -B tests/test_current96_development.py
```

The full compatibility ledger continues to track 2,590 native declarations,
688 derivative declarations and 17 subsystem contracts. Build availability and
finite runtime results do not close those complete contracts.
