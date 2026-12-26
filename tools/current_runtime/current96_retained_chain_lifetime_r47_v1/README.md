# Retained inline view-chain lifetime

This native successor preserves the retained tensor row while a chained view
has incoming graph references, and releases the physical-root hold in the
correct order when the chain is finally retired. It closes the F32/F64
intermediate-public-release failures exposed by the direct-rank-transition
successor, including F64's final whole-chain cleanup failure.

The fixed matrix changes from **0/48 to 48/48 in each client**: 96 observed
old-fail/new-pass executions. Every case checks native ownership before
backward, after repeated backward, and after explicitly releasing every public
handle created by the test. No client code changes in this successor.

## What changes

The source delta contains **five HIA functions, one added block and six added
instructions**. Function count, signatures, imports, exports, 64-object
partitioning and all 14 original resource limits remain unchanged.

| Function | Change |
| --- | --- |
| `f64ad_previous_tensor_row_release` | Extend the existing retained-chain row preservation check to inline ranks, preserving its complete chain, incoming-reference and ownership checks. |
| `typedclone2711_previous_tensor_row_release` | Route a validated retained F64 inline view through that retained-chain row path before the distinct inline F64 graph validator. |
| `ua2019_tensor_row_release` | Validate and retain the physical-root identity before unbinding a tracked F64 inline view. |
| `tb221_previous_tensor_row_release` | Apply the same ordering in the existing typed-view protocol path. |
| `tad218_previous_tensor_row_release` | Apply the same ordering in the existing typed-autograd protocol path. |

The latter three wrappers previously captured the physical root before
unbinding only for extended-rank F64 views. An inline retained view then tried
to validate the root while the ownership census was already changing. The
new condition uses the same existing prevalidation path for a tracked view
with the existing retained-view flags and operation kind. The original
root-generation, Storage, Version and reference-count checks remain in that
path. The root hold is still released by the original cleanup code.

`SPEC.json` records every complete preimage and replacement identity;
`native/` contains the five readable replacement functions and `NATIVE.diff`
shows the source edits. `apply.py` validates complete source82/client14
membership, exact hashes, whole-source inverse replacement, the original typed
64-unit dependency graph, and input/output readback. Both client trees are
copied byte-for-byte.

## Build and qualification

Apply this increment to the complete direct-rank-transition assembly. Its
three explicit function dependencies are pinned in `SPEC.json`.

```sh
python -I -S -B tools/current_runtime/current96_retained_chain_lifetime_r47_v1/apply.py \
  --base-assembly build/rank-transition --output build/retained-chain-lifetime
python -I -S -B build/retained-chain-lifetime/source82/tools/current_runtime/build.py \
  --manifest build/retained-chain-lifetime/source82/tools/current_runtime/source/manifest.json \
  --source-root build/retained-chain-lifetime/source82/tools/current_runtime/source \
  --compiler build/toolchain-r47/stack-module-compiler \
  --linker build/toolchain-r47/stack-linker-session \
  --output build/retained-chain-lifetime/native
python -I -S -B tests/current96_retained_chain_lifetime_r47_v1/qualify.py \
  --client build/retained-chain-lifetime/client14 \
  --native build/retained-chain-lifetime/native/heptatorch \
  --native-sha256 141cc667478b8b1c0be722b5728a0a10d625ed197af44d677f90935e1aa1a0f7 \
  --output build/retained-chain-lifetime/matching
```

Repeat the last command with `canonical-client14` and a fresh output directory
for the canonical client. The output directory must be new for every run.

| Evidence | Observed result |
| --- | --- |
| Full source | 4,415 functions, 44,835 blocks, 210,371 instructions; 64 units |
| Aggregate source SHA-256 | `b545051c95e4f685d273471a23dd096a642e28680d986ce33717307fe034cdcf` |
| Fresh cold image SHA-256 | `141cc667478b8b1c0be722b5728a0a10d625ed197af44d677f90935e1aa1a0f7` |
| Native size | 16,461,824 bytes |
| Reused objects | none; 64 compiler children and one linker child |
| Maximum stack path | 457,648 bytes; 461,744 bytes with the original reserve |
| Before, matching / canonical | 0/48 / 0/48 |
| After, matching / canonical | 48/48 / 48/48 |
| Inherited direct matrix, matching / canonical | 60/60 / 60/60 |
| Inherited four additional probes, each client | 3/4; only the F32 high-rank `no_grad` fill probe remains failing |

The predecessor is the published direct-rank image
`afb53adbeb772b5595e82cd65b4df2ec02635babd80c66a59c10d46e3c21c0b6`.
The qualified clients are identical before and after this native increment.

The matrix covers F32/F64 source ranks 5 and 6, scalar and vector endpoints,
two storage offsets, forward and reverse intermediate release, immediate
release while constructing the chain, parent release before backward,
retained gradients on a still-public intermediate, and release of only the
last intermediate. Nonuniform seeds check the expected physical scatter;
repeated backward checks accumulation. Every public test handle is explicitly
released before the final native audit. Version values are observations and
are not asserted as a fresh PyTorch comparison.

`EVIDENCE.json` pins the source assembly, cold build, both client trees, runner,
six result reports and complete trace sets. The accompanying test `evidence/`
archive preserves the reports and every wire/transport trace without loss,
along with actual compiler stdout objects, compiler/linker stderr and build
identities. Its external member manifest gives every member's length and
SHA-256; every archived member was decompressed and read back for verification.
The 16 MB native image is identified rather than duplicated in the archive.

## Remaining scope

The original F32/F64 rank-5 iteration followed by row sum/add still has four
graph-composition failures. This package changes ownership and release order;
it does not complete integration between retained rank-N views and the inline
reduction engines. The inherited 64-case broader probe invocation still exits
1 because its F32 high-rank fill probe fails; that failure is preserved in the
evidence. Shared unbind provenance, higher-order autograd, larger ranks and
layouts, fresh actual-PyTorch differential qualification, and full repository
compatibility acceptance are not claimed by these finite cases.
