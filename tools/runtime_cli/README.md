# One entry for complete HIA runtime builds

`build.py` selects an existing complete runtime builder by an explicit profile.
It runs that original program with `-I -S -B`, from the selected repository root,
and preserves its source construction, native compilation, timeouts and output
tree. Tensor computation stays in the HIA executable.

The launcher has no default profile. It does not change `make all`, canonical800,
the older rank-N profile default, or any runtime qualification record. A build
compiles the selected source; numerical, ownership and complete PyTorch
acceptance remain the existing separate gates.

## Available profiles

| Profile | HIA functions | Original builder | Native build |
| --- | ---: | --- | --- |
| `common2019` | 2,019 | `tools/current_runtime/source2019_v1/build.py` | One complete cold build; source-only reconstruction also supported |
| `current2322` | 2,322 | `tools/current_runtime/triangle_integrated_v1/build.py` | Two complete cold builds, common triangular/autograd/training image |
| `strided2398` | 2,398 | `tools/current_runtime/rankn_strided_autograd_fix_v1/build.py` | Two complete cold builds, direct-leaf strided autograd fixes |
| `chain2414` | 2,414 | `tools/current_runtime/rankn_strided_chained_autograd_fix_v1/build.py` | Two complete cold builds, bounded chained graph lifetime candidate |

Print full source identities, known executable identities, required immediate
parent identities, tool hashes and output paths:

```sh
python3.12 -I -S -B tools/runtime_cli/build.py --list
```

Function counts identify these source compositions; they do not measure
PyTorch API coverage. A complete local reconstruction of the historical
ancestry and two cold chain2414 builds produced the same 136 products in each
build. The registered executable SHA-256 is
`862c6a44dcf6797e2dbba84ad310c10bdcae0b79001d7c1609498c6b319f7a80`.
The launcher checks this identity and the original complete build report.
Numerical and graph-lifetime qualification remains a separate execution gate.

## Plan before building

`--dry-run` prints the exact argument vector, working directory and output
locations. It does not create directories, inspect tool/source bytes, import the
selected builder, or execute HIA, Python build stages or PyTorch. Tool paths may
refer to an environment in which the planned command will later run. Argument
compatibility is still checked, so a missing historical linker or unsupported
profile option is an error.

```sh
python3.12 -I -S -B tools/runtime_cli/build.py \
  --profile current2322 \
  --compiler /tools/stack-module-compiler \
  --linker /tools/generator-session-linker32 \
  --linker-image16 /tools/generator-session-linker-image16 \
  --output /new/current2322 \
  --dry-run
```

All user-supplied relative paths are resolved against the caller's working
directory. The selected builder always runs from the repository root, so invoking
the launcher by its absolute path from another directory works. `--repo-root`
selects a different checkout. `--python` selects the Python interpreter used by
the delegated builder; by default it is the launcher's interpreter. The original
source/test workflows use CPython 3.12. The interpreter's symlink path is retained
so choosing a virtual environment does not silently select its base executable.

## Native builds

For common2019, supply the pinned module compiler and input32 linker:

```sh
python3.12 -I -S -B tools/runtime_cli/build.py \
  --profile common2019 \
  --compiler /tools/stack-module-compiler \
  --linker /tools/generator-session-linker32 \
  --output /new/common2019
```

For current2322, strided2398 or chain2414, supply all three tools to reconstruct
the complete ancestry and cold-build the selected application twice:

```sh
python3.12 -I -S -B tools/runtime_cli/build.py \
  --profile strided2398 \
  --compiler /tools/stack-module-compiler \
  --linker /tools/generator-session-linker32 \
  --linker-image16 /tools/generator-session-linker-image16 \
  --output /new/strided2398
```

An explicit `--parent /path/to/aggregate.hepta` selects the original builder's
provided-parent route. In that mode the input32 `--linker` is optional; the
module compiler and image16 linker remain required. The launcher and original
builder both check the exact entire immediate-parent source hash. A common2019
source cannot be used directly as the parent of strided2398 or chain2414.

| Profile | Exact immediate parent |
| --- | ---: |
| `current2322` | common2305 |
| `strided2398` | strided2394 |
| `chain2414` | chained2409 |

Only common2019 supports source construction without native tools:

```sh
python3.12 -I -S -B tools/runtime_cli/build.py \
  --profile common2019 --source-only --output /new/common2019-source
```

Unsupported options are refused explicitly. In particular, common2019 does not
accept `--parent` or `--linker-image16`, and the paired profiles do not support
`--source-only` through their complete builders. Existing output directories
are refused before a build starts. Incorrect or nonexecutable native tools and
incorrect supplied parent bytes also fail before any output is created.

Omitting `--timeout` preserves the original per-stage defaults: 900 seconds for
common2019, 1,800 seconds for the paired builders. An explicit positive
`--timeout` is forwarded unchanged. The launcher adds no outer build deadline.
Original builder failures keep their exit status and retained output.

## Results

The original `report.json` stays in the output root. Common2019 writes source to
`aggregate.hepta` and its image to `native/heptatorch`; the paired profiles write
source to `composed/aggregate.hepta` and images to `native-first/heptatorch` and
`native-second/heptatorch`.

After the original program succeeds, the launcher reads its report, hashes the
complete actual source and images, checks the selected fixed identities and
function census, and prints a final JSON result. It preserves the original
build-only status and reports `runtime_qualified: false`. It does not create an
additional evidence tree, reuse compiled objects, run numerical tests, or
promote a runtime.

## Launcher tests

```sh
python3.12 -I -S -B tests/runtime_cli/test_build.py
```

The tests cover explicit profile selection, parent/tool routing, unsupported
arguments, invocation from a different directory, paths containing spaces,
planning without side effects, refusal of wrong tool bytes, and actual result
identity checks. They also invoke `--help` on every original builder to check
the real delegated argument surface without compiling or running an image.
These tests qualify the launcher only.
