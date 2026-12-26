# Reproducible current96 development builds

The development coordinator joins the published current96 assembly, storage
dtypes, signed scalar conversion, Mish saved-history correction, and live dtype
audit into one explicit build profile. It restores the exact compiler and linker
from the repository and cold-builds the complete native runtime. The matching
client comes from that build's own assembly.

## Build and execute

Use an unoptimized CPython 3.12 or newer on Linux x86-64. From the repository
root, with a new output directory:

```sh
make development-native HT_DEVELOPMENT_OUTPUT=build/development-r47
make development-example HT_DEVELOPMENT_OUTPUT=build/development-r47
```

No separately installed PyTorch, NumPy, compiler service, or remote runtime is
used by these commands. The HIA compiler and linker are restored from their
existing checked repository archive. Python constructs requests and presents
native results; tensor arithmetic and derivative computation run in the native
HIA child.

The example checks a small training graph and keeps signed and half-precision
tensors live while running the native ownership audit:

| Observation | Actual result |
| --- | --- |
| `(x * x).sum()` for `x = [2, 3]` | `13` |
| Gradient | `[4, 6]` |
| SGD with learning rate `0.125` | `[1.5, 2.25]` |
| int16 construction followed by `fill_(3)` | `[[3, 3], [3, 3]]` |
| float16 construction followed by `fill_(0.25)` | `[0.25, 0.25]` |
| Audit with all tensors still live | `true` |

Add `HT_DEVELOPMENT_TRACE=build/development-r47-trace` to the example command
to save every native request and response. The trace directory must also be new.

## Reuse an exact source assembly

If the immutable Mish assembly has already been reconstructed, the coordinator
can verify and copy its complete 82 source files and both 14-file clients before
applying the new audit correction:

```sh
make development-native \
  HT_DEVELOPMENT_BASE=build/current96-mish \
  HT_DEVELOPMENT_OUTPUT=build/development-r47
```

Only the source/client assembly is reused. All 64 object files and the native
image are compiled again. A modified file, an extra file such as `__pycache__`,
a missing file, a symlink, or a substituted assembly index fails validation.
Use `python3 -I -S -B` when inspecting or importing pinned source trees.

For source verification without native execution:

```sh
make development-source \
  HT_DEVELOPMENT_BASE=build/current96-mish \
  HT_DEVELOPMENT_OUTPUT=build/development-source-r47
```

The historical Mish endpoint remains selectable with
`HT_DEVELOPMENT_PROFILE=mish-r46`. The default is `live-dtype-r47`. The new
training-and-storage example includes a live signed dtype audit which fails on
the historical Mish image; that recorded failure motivated the native fix.

## Validation and failure records

Every output has `BUILD.json`, complete stage stdout/stderr, and stage process
receipts. Source-only verification ends with `PASS_SOURCE_ASSEMBLY`; a cold build
ends with `PASS_NATIVE_BUILD`. The coordinator verifies the independent profile,
complete source/client trees, exact toolchain, all compiler and linker results,
object files, and final native bytes before setting the latter status. Failed
commands, timeouts, launch failures, and partial compilation remain failures
with their original logs.

The default profile's native identity is:

```text
bytes   16457728
sha256  ca4c92c3f5cf2c27d3bfd50dbef9b0cb274a2d054efbd5ec702fec3ef511ed4c
```

The [saved build and example evidence](../validation/development-r47/EVIDENCE.json)
binds the actual fresh build to its result. The
[live dtype regression](../tools/current_runtime/current96_live_dtype_audit_r47_v1/README.md)
contains the separate 30-scenario, 228-check old/new comparison. The development
entry also has twelve focused regression tests covering its validation and
failure recording behavior.

These are finite native results. The full compatibility ledger still tracks
2,590 declarations, 688 derivative declarations, and 17 subsystem contracts.
The iteration successor and later native dtype/view work keep their own source,
client, image, and behavior records until explicitly integrated into a profile.
