# One entry for complete HIA runtime builds

For the complete current3908 or retained current3777 runtime, use [the current native entry](current.md) with an explicit profile. It preserves all eight original phase records and the complete 132/130 cold-product comparisons. The 3908 profile also rereads both whole original ELF relocation and machine-stack audits. The earlier profiles documented below remain available through `build.py`.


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
| `extensions2035` | 2,035 | `tools/current_runtime/rankn_extensions_v1/build.py` | One cold build, rank-N rounding and mixed-dtype joins on common2019 |
| `extensions2431` | 2,431 | `tools/current_runtime/rankn_extensions_v1/build.py` | One cold build, both rank-N extensions and the legacy F64 repair on chain2414 |
| `extensions2455` | 2,455 | `tools/current_runtime/rankn_extensions_v2/build.py` | One cold build, read-only validation, argmin/argmax and typed copying with all prior extensions |
| `extensions2484` | 2,484 | `tools/current_runtime/rankn_extensions_v3/build.py` | One cold build, six-dtype any/all and disjoint chained-layout AD with all prior extensions |
| `extensions2506` | 2,506 | `tools/current_runtime/rankn_extensions_v4/build.py` | One cold build, differentiable F32 clone on the complete logical/layout runtime |
| `extensions2527` | 2,527 | `tools/current_runtime/rankn_extensions_v5/build.py` | One cold build, six-dtype minimum/maximum after all nine preceding stages |
| `extensions2537` | 2,537 | `tools/current_runtime/rankn_extensions_v6/build.py` | One cold build, six mixed-dtype comparisons with noAD Bool outputs after all ten preceding stages |
| `extensions2544` | 2,544 | `tools/current_runtime/rankn_extensions_v7/build.py` | One cold build, six-dtype logical AND/OR/XOR with Bool outputs after all eleven preceding stages |
| `common2699` | 2,699 | `tools/current_runtime/rankn_retained_leaf_layout_v1/build.py` | One cold build from exact2678, typed classification, logical operations and retained leaf layouts |
| `common2711` | 2,711 | `tools/current_runtime/rankn_clone_leaf_overlap_v1/build.py` | One cold build from exact2699, F32 clone leaf overlap and retained gradients |
| `common2712` | 2,712 | `tools/current_runtime/f64_leaf_seed_version_v1/build.py` | One cold build from exact2711, dense F64 direct-leaf gradient Version repair |
| `common2757` | 2,757 | `tools/current_runtime/common_frontier2757_v1/build.py` | One cold build from exact2711 plus typed2748, signed gcd2719 and F64 seed2712 sources |
| `typed2765` | 2,765 | `tools/current_runtime/typed_clone_inline_v1/build.py` | One cold build from exact2757, scalar and inline Half/BF16 clone gradients |
| `typedview2776` | 2,776 | `tools/current_runtime/typed_clone_view_common2765_v1/build.py` | One cold build from exact2765 plus complete2732/2743 view sources |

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

For the current common2699, common2711 and common2712 compositions, supply the
exact immediate parent shown by `--list`, the fixed compiler and image16 linker:

```sh
python3.12 -I -S -B tools/runtime_cli/build.py \
  --profile common2712 \
  --parent /build/common2711/aggregate.hepta \
  --compiler /tools/stack-module-compiler \
  --linker-image16 /tools/generator-session-linker-image16 \
  --output /new/common2712
```

These three profiles require `--parent` in both native and source-only modes.
Their original builders accept no input32 `--linker`. Each uses the unchanged
1800-second per-stage default; `--timeout` makes an explicit override. To compose
the complete source without compiling, replace the two tool arguments with
`--source-only`. The launcher checks the parent before starting and verifies the
actual source, native image, original process streams and original build receipts
after completion. It reports a build result; use each runtime's numerical and
lifetime gates for runtime qualification.

### Shared common2757 runtime

The common2757 profile composes the exact common2711 parent with three complete
source components and compiles all 52 units into the recorded executable.
Supply every source explicitly:

```sh
python3.12 -I -S -B tools/runtime_cli/build.py \
  --profile common2757 \
  --parent /build/common2711/aggregate.hepta \
  --typed /build/typed2748/aggregate.hepta \
  --gcd /build/gcd2719/aggregate.hepta \
  --f64 /build/common2712/aggregate.hepta \
  --compiler /tools/stack-module-compiler \
  --linker-image16 /tools/generator-session-linker-image16 \
  --output /new/common2757
```

The launcher verifies every source and tool before starting. After compilation,
it uses the exact common2757 binding reader to recompose the full source,
recover all component and parent inverses, read every compiler/linker object
and process stream, and check all three outer processes and sixteen inputs.
The ELF must be the recorded
`27e649da79c37abd600c65ba28c87b45bb1976527edb7db225eaa6cb96ba1a7a`.

This builder keeps fixed 1200-second composition/partition and 1800-second
native-stage timeouts. Its public CLI rejects `--timeout`, `--source-only`
and input32 `--linker`; direct source composition remains available through
`tools/current_runtime/common_frontier2757_v1/compose.py`. The three component
flags are rejected for profiles that do not use them. The build result remains
separate from the original F64, gcd/lcm, F32 clone and typed clone lifecycle
execution gates.

### Scalar and inline typed2765 successor

The `typed2765` profile extends the shared2757 source with scalar and
rank1-through4 Half/BFloat16 clone gradients. It requires the exact complete
common2757 parent, compiler and image16 linker:

```sh
python3.12 -I -S -B tools/runtime_cli/build.py \
  --profile typed2765 \
  --parent /build/common2757/aggregate.hepta \
  --compiler /tools/stack-module-compiler \
  --linker-image16 /tools/generator-session-linker-image16 \
  --output /new/typed2765
```

Its actual build crosses a partition boundary: all **53** cold units and **54**
compiler/linker processes are required. The complete reader independently
recovers the whole2757 parent, checks all four validator inverses and verifies
the thirteen outer inputs and all three outer process records. The known ELF is
`723fed5a9e2832d1fc6497b0d51dd205a212c0b5964d1f483e8e243663f104f0`.

Only `--parent` is a source input for this profile. The separate
`--typed`, `--gcd` and `--f64` source flags belong to common2757 composition
and are rejected here. Fixed stage timeouts and native-only operation match
the original successor builder. The unchanged retained48 and new inline60
lifecycle gates are recorded separately from build completion.

### Direct typed views on typedview2776

The `typedview2776` profile adds direct differentiable Half/BFloat16 leaf views
to the complete typed2765 source. Supply the current parent and both original
component sources explicitly:

```sh
python3.12 -I -S -B tools/runtime_cli/build.py \
  --profile typedview2776 \
  --parent /build/typed2765/aggregate.hepta \
  --ancestor /build/typed2732/aggregate.hepta \
  --view /build/directview2743/aggregate.hepta \
  --compiler /tools/stack-module-compiler \
  --linker-image16 /tools/generator-session-linker-image16 \
  --output /new/typedview2776
```

The complete reader recovers every byte of the 2765 parent, 2743 view component
and 2732 component ancestor. It checks all sixteen outer inputs, all three
outer processes, every compiler/linker process and all **53** cold
objects. The recorded executable SHA-256 is
`6451b1a5da266abe0d9f5ca9ad16d08b9d0fb3922e7545151a3bb720567d49eb`.

The new path admits direct views of contiguous Half/BFloat16 leaves at ranks
5 through 64, followed by cloned results with retained gradients. Its original
leaf and view bounds remain 256 and 4,096 elements. The complete composition
preserves the scalar/inline clone fixes, F32 paths, signed I64 gcd/lcm and F64
gradient Version repair. Numerical and Owner checks must execute on this
new image; source preservation and a cold build alone do not qualify them.

Both component flags are required here and rejected by profiles that do not
use them. Fixed native-only construction and stage timeouts match the original
builder. Both `--list` aliases reject any component input rather than ignoring
it.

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
| `extensions2035` | common2019 |
| `extensions2431` | chain2414 |
| `extensions2455` | chain2414 |
| `extensions2484` | chain2414 |
| `extensions2506` | chain2414 |
| `extensions2527` | chain2414 |
| `extensions2537` | chain2414 |
| `extensions2544` | chain2414 |
| `common2699` | common2678 |
| `common2711` | common2699 |
| `common2712` | common2711 |
| `common2757` | common2711, plus exact typed2748/gcd2719/F642712 components |
| `typed2765` | common2757 |
| `typedview2776` | typed2765, plus exact typed2732/directview2743 sources |

The extension profiles select their base and repair arguments explicitly. For
the 2,431-function image, this invokes the integrated builder with
`--base chain2414 --legacy-f64-rounding`:

```sh
python3.12 -I -S -B tools/runtime_cli/build.py \
  --profile extensions2431 \
  --compiler /tools/stack-module-compiler \
  --linker /tools/generator-session-linker32 \
  --linker-image16 /tools/generator-session-linker-image16 \
  --output /new/extensions2431
```

Supplying the exact `--parent /build/chain2414/composed/aggregate.hepta` avoids
rebuilding that parent and makes input32 optional. The 2,035-function profile
requires the compiler and input32 linker, and accepts its exact common2019
parent or reconstructs that base. Both select complete measured source and
executable identities; a different stage selection is rejected on readback.

Extensions2455 uses the second integrated builder with all six source stages fixed. Select the same native tools and exact 2414 parent, replacing the profile in the example with `extensions2455`. The second builder always includes the legacy repair and therefore does not accept a separate repair flag. Readback additionally checks every complete composition stage and bound producer input. Its [five complete same-image suites](../../tests/rankn_extensions_v2/README.md) have new execution records; whole-image graph and training qualification remain separate.

Extensions2484 uses the third integrated builder with all eight source stages
fixed. It adds logical reductions at 60019 and chained-layout AD at 60021 while
preserving the published argmin/argmax interface at 60017. Select the same native
tools and exact 2414 parent with `--profile extensions2484`. All stage sources,
source admissions, bound producer inputs, the full final source and the actual
native executable are checked. Source construction and runtime qualification
remain distinct records.

Extensions2506 selects all nine stages, adding differentiable F32 clone at
60020 after the complete logical/layout composition. Its last stage reconstructs
both original derivation chains and retains the current layout wrappers in
complete aliases. Use `--profile extensions2506` with the same exact 2414 parent
and native tools. The full source and registered 45-unit executable identities
are fixed; every stage and bound input is checked on readback.

Extensions2527 selects all ten stages, adding native minimum/maximum at60022.
It supports the finite six-dtype, rank-0-through-64 no-gradient domain with
rank-zero promotion and mixed-type conversion before iteration. The complete v4
builder is retained by a byte-for-byte inverse; original ancestor, compiler,
linker, process and before/after input checks remain active. Use
`--profile extensions2527` with the same exact2414 parent and native tools.
The recorded source and ELF identities identify the cold-built candidate;
its numerical and lifetime qualification remains a separate execution gate.

Extensions2537 selects all eleven stages and appends native eq/ne/lt/le/gt/ge
at60023. It retains rank-zero promotion across the six dtypes and returns
Bool outputs while preserving admitted floating input gradient state.
The new builder reverses completely to the frozen v5 body and its original
v4 source; all ancestry, compiler, linker and complete input checks remain.
Use `--profile extensions2537` with the same exact2414 parent and tools.
The original independent native build is pinned in the profile. Full
numerical and ownership qualification is recorded separately for this image.

Extensions2544 selects all twelve stages and appends native logical AND/OR/XOR
at60024. It preserves common-dtype conversion before truth evaluation, including
rank-zero promotion, and returns independent noAD Bool outputs. The complete v7
builder retains the whole v6/v5/v4 inverses and original ancestry checks.
Use `--profile extensions2544` with the same exact2414 parent and tools.
The registered 9,523,200-byte ELF comes from an actual standalone cold build with
46 fresh compilation units. The extra source crosses a partition boundary;
the preceding image's 45-unit count is not reused. Full numerical and ownership
qualification remains a separate execution gate.

Common2019 and all eight extension profiles support source construction without
native tools. Common2019 and extensions2035 can reconstruct their sources:

```sh
python3.12 -I -S -B tools/runtime_cli/build.py \
  --profile common2019 --source-only --output /new/common2019-source
```

For source-only extensions2431, extensions2455, extensions2484, extensions2506, extensions2527, extensions2537 or extensions2544, supply the exact complete chain2414 parent:

```sh
python3.12 -I -S -B tools/runtime_cli/build.py \
  --profile extensions2431 --source-only \
  --parent /build/chain2414/composed/aggregate.hepta \
  --output /new/extensions2431-source
```

Unsupported options are refused explicitly. In particular, common2019 does not
accept `--parent` or `--linker-image16`, and the paired profiles do not support
`--source-only` through their complete builders. Existing output directories
are refused before a build starts. Incorrect or nonexecutable native tools and
incorrect supplied parent bytes also fail before any output is created.

Omitting `--timeout` uses 900 seconds for common2019/extensions2035 and
1,800 seconds for the paired builders. Extensions2431, extensions2455, extensions2484, extensions2506, extensions2527, extensions2537 and extensions2544 explicitly forward
3,600 seconds to allow its complete historical reconstruction. An explicit positive
`--timeout` is forwarded unchanged. The launcher adds no outer build deadline.
Original builder failures keep their exit status and retained output.

## Results

The original `report.json` stays in the output root. Common2019 writes source to
`aggregate.hepta` and its image to `native/heptatorch`; the paired profiles write
source to `composed/aggregate.hepta` and images to `native-first/heptatorch` and
`native-second/heptatorch`.
The eight extension profiles retain their original `build.json`, with source at
`aggregate.hepta` and the executable at `native/heptatorch`. The first integrated
builder records the completed legacy repair under its selection key. The
launcher accepts that original format only after hashing the complete stage
source and source-admission record and matching both recorded identities.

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
