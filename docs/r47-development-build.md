# Reproducible current96 development builds

The development entry builds the complete current96 source profile through one
command. Its default `cast-int64-r48` profile composes
the published current96, storage, signed-scalar and Mish sources with the
complex32/float8, unified dtype, retained-rank and public cast-autograd
increments, then routes high-rank int64 arithmetic through the existing HIA
kernel in both clients. The resulting assembly contains 82 source files, both
14-file clients, and 4,433 HIA functions across 64 typed units.

## Build and execute

Use unoptimized CPython 3.12 or newer on Linux x86-64. From the repository root,
with a new output directory:

```sh
make development-native HT_DEVELOPMENT_OUTPUT=build/development-cast-int64-r48
make development-example HT_DEVELOPMENT_OUTPUT=build/development-cast-int64-r48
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
| Retained rank-six view after releasing its public parent | gradient `[2, 4, 6]` |
| F32 transpose copied to F64; source view released before backward | F32 root gradient `[[1, 3, 5], [2, 4, 6]]` |
| Rank-five int64 `[5, -2, 9] + 7` | `[12, 5, 16]` |
| Audit after retained rank-six, cast and int64 temporary tensors are released | `true` |
| Rank-five chain with both parent and middle view released before backward | `[1, 2, 3]`, then `[2, 4, 6]` |
| Ownership audit after both retained chains are released | `true` |

Add `HT_DEVELOPMENT_TRACE=build/development-cast-int64-r48-trace` to the example
command to retain every native request and response. The trace directory must
also be new.

## Reuse an exact assembled source

An existing complete source/client assembly can be reused without restoring
all historical preparation records again. Select the profile that matches the
source and provide `--assembled-source`:

```sh
python3 -I -S -B tools/current_runtime/development.py \
  --assembled-source build/assembly-cast-int64-r48 \
  --output build/development-cast-int64-r48
```

The input must match every independently registered source and client identity.
The entry copies only those 110 files and their assembly receipt into the new
output. It does not copy object files, a native image, toolchain outputs, or
historical test results. The native build still runs all 65 child processes.
The new `BUILD.json` explicitly records source reuse and that the original
assembly entries were not executed during that invocation.

The historical `unified-retained-r47` source entry writes `APPLIED.json` without an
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
  --source-only --assembled-source build/assembly-cast-int64-r48 \
  --output build/development-cast-int64-source-r48
```

## Reuse the Mish parent before applying successors

The separate `--base-assembly` option accepts the exact immutable Mish source
and both client trees, then runs the selected profile's successor entries. It
is mutually exclusive with `--assembled-source`:

```sh
make development-native \
  HT_DEVELOPMENT_BASE=build/current96-mish \
  HT_DEVELOPMENT_OUTPUT=build/development-cast-int64-r48
```

For the default profile the successor sequence is:

1. `ordinary_current96_complex32_float8_r46_v1`;
2. `ordinary_current96_unified68ce_source_r47_v1`;
3. `current96_unified_retained_rank_r47_v1`;
4. `current96_cast_int64_r48_v1`.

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
| `cast-int64-r48` (default) | 4,433 | `38d0806b575a2c8ac197b5e385a4f29125ef356a7ce55210e61b70c528c78267` |
| `unified-retained-r47` | 4,431 | `2604a90da3417d92cb8eb4d0282c9e57dd11a68144587b8e588ba1ea82f1759d` |
| `live-dtype-r47` | 4,415 | `ca4c92c3f5cf2c27d3bfd50dbef9b0cb274a2d054efbd5ec702fec3ef511ed4c` |
| `mish-r46` | 4,415 | `9b606d3b812a23d5fd8aa9bb8b54600631a873d9a1d96f7d1fc1f318de29eb43` |

Use `--profile unified-retained-r47` with `--assembled-source build/assembly2604`
to reproduce the earlier unified endpoint. Select `--profile live-dtype-r47` or
`HT_DEVELOPMENT_PROFILE=live-dtype-r47` for the earlier live-audit endpoint.
The Mish profile remains available
for historical reproduction; its live signed dtype audit failure is the
original motivation for the later HIA correction.

The default native image is 16,613,376 bytes. Its source has 4,433 functions,
45,199 blocks and 212,469 instructions. The complete cast/int64 composition
has its own source, client and native identities; the high-rank int64 routing
changes no HIA functions beyond the cast increment.
The [unified source and behavior guide](r47-unified-dtype-retained-rank.md)
records the original exact-image implementation and finite qualification.

## Validation and failure records

The [R48 execution record](../validation/development-cast-int64-r48/EVIDENCE.json)
records **28 passing coordinator tests**, a complete 64-object cold build and
link producing `38d0806b`, the expanded native example, and **31/31** int64
boundary checks through each final client. All these processes executed again
after the workspace recovery. The restored coordinator and complete profile
reproduced their original byte identities before this new acceptance run.

The development invocation reused the exact final source assembly. It ran all
64 compilers and the linker with zero reused objects; it did not rerun the
historical source entries. The archive contains the new original build and
process receipts, complete stage stdout/stderr, and all 18 native trace files
from the example and the two boundary sessions. It does not reconstruct lost
execution records from the previous workspace.

An initial Make invocation stopped before entering the development coordinator
because the sparse checkout omitted ten included Makefiles. That failure is
retained alongside the successful run. Restoring the original repository files
resolved the checkout issue without changing their contents.

The historical R47 [merged coordinator execution record](../validation/development-unified-r47-merged-v1/EVIDENCE.json)
records **27 passing tests**, a fresh native build through the exact Mish parent
and all three immutable successors, a separate source-only final-assembly reuse
check, and the combined native example. The native build ran all 64 compiler
processes and the linker with zero reused objects and reproduced `2604a90d`.
The four earlier bootstrap entries were not rerun in that invocation.

The example keeps the rank-six parent-release case and a rank-five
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
The R48 profile adds a separate source/client composition test.

The historical R47 [same-image regression record](r47-unified2604-regressions.json) also records
the separate **3,918/3,918** original comparisons and **5,176/5,176** six-group
dtype observations, with exact native and client identities and original warnings.
These numerical suites are independent of the coordinator tests and example.

The [earlier execution record](../validation/development-unified-r47/EXECUTION.json)
retains the historical R47 coordinator report, all 65 cold-build child records
and the actual R47 example result. That Make target was executed with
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
linker, all object identities and the exact final native bytes. Each unit is
also checked against its physical source, source index, manifest and individual
cold compiler record. The complete core-body count must equal the aggregate
function count; changed or omitted units cannot be hidden by rewriting an index.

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
