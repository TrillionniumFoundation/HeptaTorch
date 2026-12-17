# Direct dense F64 seed-copy version repair

This fixed successor composes onto the actual common2711 aggregate
`d4f5fc7d5729fd8928d3ebf955eae970a51a0ebc7a8037ac1ddc8792ff47ed53`.
Its candidate contains 2,712 functions and has source SHA-256
`5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026`.
Source composition does not grant native or numerical qualification.

The observed common2699 failure is preserved in
`tests/common2699_f64_factory_successor_v1/evidence/`: all four actual Torch
cases produce gradient versions `[1, 2, 1]`, while the original native first
gradient has Version `0`. Its gradient bytes, dtype, shape, strides, offset,
and Storage extent match. All 26 `f64ad_` bodies remain byte-identical between
the actual common2699 and common2711 parents.

The fixed official Torch wheel and three installed autograd headers were read
in full and compared. `clone_obey_contract` uses an empty strided tensor followed
by an in-place copy for a non-overlapping dense parameter, and a contiguous clone
for a parameter with holes. Actual branch observations also distinguish those
versions: direct dense leaves, including implicit scalar seeds, give `[1,2,1]`;
direct leaves with holes give `[0,1,0]`. The original 24-case diagnostic collector
completed 96 events, but its unchanged strict supervisor retained a failing
status because Torch emitted a singleton-zero-stride layout warning. That
strict failure is not relabeled as a clean reference-process pass.

## Change

The new `f64ad_seed` first calls a declaration-only alias of the entire original
function. If it succeeds and the admitted target is a direct leaf (`op == 0`)
whose existing `is_dense` classifier accepts its complete geometry, it bumps
the new seed tensor's real Version through the original `bump_version` helper.
Both explicit and implicit seeds follow this branch. Failed allocations,
nonleaf targets, and nondense targets retain the original return behavior.

No shape, dtype, rank, graph, or public-command admission changes. Existing
gradient accumulation, gradient assignment, clone behavior, rollback handling,
all command bodies, and all original read-only closures remain unchanged.
The old seed function is preserved as `f64seedversion_original_seed`; removing
that alias and restoring its declaration recovers every original parent byte.
The composer locks all 49 actual transitive dependencies and rejects five
corrupted source variants, including modifications to the new mutation, the
old alias, the dense classifier, and retained opcode60025.

The F64 nonleaf clone boundary remains a separate issue requiring actual native
verification. The generic `clone` route selects `typed_clone` for F64, whose
current body constructs a no-grad output without recording op17. The
memory-format clone route has a different body. This version repair does not
claim that either route now implements Torch's F64 CloneBackward behavior.

## Build

`compose.py --parent PATH --output FRESH_DIRECTORY` reproduces the complete
source and all admission evidence. `build.py` reversibly derives the whole
frozen image16 cold builder; its compiler, linker, partitioning, process streams,
and before/after source predicates remain intact.

```bash
python3 -I -S -B tools/current_runtime/f64_leaf_seed_version_v1/build.py \
  --parent /absolute/common2711-build/aggregate.hepta \
  --compiler /absolute/stack-module-compiler \
  --linker-image16 /absolute/generator-session-linker-image16 \
  --output /absolute/fresh-common2712-build
```

The complete original four-case F64 numerical and Owner predicates must run on
the actual cold successor through a separate exact admission adapter. Neither
source success nor a parent's prior native results replace that execution.

## Observed cold build

The first complete cold build passed with 52 units, 53 compiler/linker processes,
and 60 portable inputs. Its 10,350,592-byte ELF has SHA-256
`dbd468dc988b3e323114cf6a0ba2a3846c09cb2c3c3c37102cb76f865ab06701`.
The external process completed in 32.066 seconds with exit 0, both stream EOFs,
empty stderr, and no resource violation. The explicit local profile used `/tmp`
for all generated files, a 900 MiB running disk reserve, a 2 GiB memory reserve,
and a 200 MiB output cap. It does not claim the older hosted resource profile.
The source/cold receipt is `evidence/source-cold-v1.json`; the exact numerical
successor remains a separate gate and is not granted by this receipt.
