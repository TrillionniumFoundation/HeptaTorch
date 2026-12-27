# Reproducible current96 development builds

The default `unified-retained-r47` profile joins the published current96,
storage, signed-scalar, Mish, complex32/float8, unified dtype, and retained-rank
increments. One coordinator verifies their complete source/client transformations,
restores the exact HIA compiler and linker, and cold-builds all 64 units.
Tensor arithmetic and gradients execute in the native HIA child.

## Build and execute

Use an unoptimized CPython 3.12 or newer on Linux x86-64. From the repository
root, with a new output directory:

```sh
make development-native HT_DEVELOPMENT_OUTPUT=build/development-r47
make development-example HT_DEVELOPMENT_OUTPUT=build/development-r47
```

These commands use the checked compiler/linker archive in the repository and
the matching client from the newly assembled source. They require no separately
installed PyTorch, NumPy, compiler service, or remote runtime.

The default source contains **4,431 functions, 45,179 blocks, 212,200
instructions, and 24,497 external call occurrences**. Its executable is:

```text
bytes   16601088
sha256  2604a90da3417d92cb8eb4d0282c9e57dd11a68144587b8e588ba1ea82f1759d
```

The [independently pinned profile](../tools/current_runtime/development_profiles/unified_retained_r47.json)
binds all 82 source files, both 14-file clients, the immutable assembly entries,
the fourteen original limits, and this native identity.

## Actual example

The native example passes the following observations on the default profile:

| Observation | Actual result |
| --- | --- |
| `(x * x).sum()` for `x = [2, 3]` | `13` |
| Gradient | `[4, 6]` |
| SGD with learning rate `0.125` | `[1.5, 2.25]` |
| int16 construction followed by `fill_(3)` | `[[3, 3], [3, 3]]` |
| float16 construction followed by `fill_(0.25)` | `[0.25, 0.25]` |
| Audit with signed and half tensors still live | `true` |
| F64 rank-five parent and intermediate view released before backward | Final view remains readable |
| First retained gradient with explicit seed | `[1, 2, 3]` |
| Second backward on the retained graph | `[2, 4, 6]` |
| Audit after retained-chain cleanup | `true` |

Add `HT_DEVELOPMENT_TRACE=build/development-r47-trace` to the example command
to save every native request and response. The trace directory must also be new.

The [saved build and example evidence](../validation/development-unified-r47/EVIDENCE.json)
contains the actual outer process records, complete stage logs, the fifteen-test
result, and references to the complete build and cold-build reports. This run
reused the independently checked Mish **source/client assembly** and executed all
three successor entries, all 64 compilers, and the linker. It reused no object
files or native executable. The earlier four bootstrap entries were not rerun
in this particular execution.

## Reuse an exact source assembly

An existing immutable Mish assembly can be supplied explicitly:

```sh
make development-native \
  HT_DEVELOPMENT_BASE=build/current96-mish \
  HT_DEVELOPMENT_OUTPUT=build/development-r47
```

The coordinator verifies and copies its complete 82 source files and both
14-file clients before executing the complex32/float8, unified dtype, and
retained-rank overlays. A changed file, an extra file such as `__pycache__`,
a missing file, a symlink, or a substituted index fails validation.
Use `python3 -I -S -B` when inspecting or importing pinned source trees.

For source verification without running native tools:

```sh
make development-source \
  HT_DEVELOPMENT_BASE=build/current96-mish \
  HT_DEVELOPMENT_OUTPUT=build/development-source-r47
```

## Profiles

| Selection | Source endpoint | Native SHA-256 prefix |
| --- | --- | --- |
| `unified-retained-r47` (default) | Unified dtype, native iteration, retained lifetime and direct seeded rank gradients | `2604a90d` |
| `live-dtype-r47` | Historical live dtype audit correction | `ca4c92c3` |
| `mish-r46` | Historical Mish saved-history endpoint | `9b606d3b` |

Set `HT_DEVELOPMENT_PROFILE` to select a historical profile. Their original
independent expectations remain intact. The rank-five retained-chain example is
enabled for the unified profile. The live signed dtype audit in the common
example remains a recorded failure on the historical Mish image.

## Validation and failure records

Every output has `BUILD.json`, complete stage stdout/stderr, and stage process
receipts. Source verification ends with `PASS_SOURCE_ASSEMBLY`; a cold build
ends with `PASS_NATIVE_BUILD`. The coordinator verifies the independent profile,
complete source/client trees, original limits, exact toolchain, all 65 compiler
and linker results, object files, and final native bytes before accepting a build.
The three source overlays retain their original entry code and validations.

Failed commands, timeouts, launch failures, and partial compilation preserve
their original logs and unsuccessful status. The fifteen focused tests exercise
these failure paths, independent source/client validation, both legacy profile
pins, and the new unified assembly's complete entry sequence and native binding.

## Same-image regression scope

The [2604 regression record](r47-unified2604-regressions.json) records
**3,918/3,918** original comparisons and **5,176/5,176** observations in the six
dtype groups on this exact image. These remain separate populations. Both
14-file client trees in the 3,918-comparison report match the development
profile exactly. The six groups retain full transport and owner checks and
their original warning behavior.

The [retained-rank source guide](r47-unified-dtype-retained-rank.md) records the
additional 48 retained-chain, 64 direct-rank, and 144 iteration cases on each
client. The full compatibility ledger still tracks 2,590 native declarations,
688 derivative declarations, and 17 subsystem contracts. The original long
qualifier, cast-autograd matrix, and full SOURCE admission remain separate open
work. These finite results do not establish full PyTorch replacement.
