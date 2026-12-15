# Correct construction-time Versions for select and slice backward

The priority product is `combined2364/aggregate.hepta`: actual Git
`8ac3c4438697bec8e94ac1fa8210996486c9d041`, 7,358,521 bytes, SHA256
`ed53cd57c3806cf24de54abe94ca9caeebca480fac75ccd4458dd2824ceec9fb`.
Its fixed parent is `b50a3d895da23fa45c111e7d07ffdabc61f77c1e`, 7,358,989
bytes, SHA256 `7201c4dee1b9017b22ccbfab0fc310608c6fdbf55819d8eec0f7145b39cc5b18`.

Only `rankn_select_backward60003_make` and `rankn_slice_backward60004_make`
change. A successful construction fill now goes directly to the existing
descriptor validation, omitting the extra internal Version bump. The fresh
output keeps Version 0. Later public mutations retain their normal increments.
All other 2,362 functions, function order, public routing, geometry, allocation,
value handling, and error handling are byte unchanged. The complete changed
functions, every function identity, and full-parent inverse are retained in
`combined2364/whole-inverse.json`.

## Actual original failure

Original official select run 49601898345, job 152747199286, remains
`FAIL_STRICT_REFERENCE_COMPARISON`. The original comparison report is retained
verbatim in `evidence/original-failure-report.json`, 1,679,079 bytes, SHA256
`fd52e56d0618f0f392156112c62b3944dcc2f7af51a2b26066cb6721e65d8538`.
The new diagnostic reader recomputed all differences directly from the original
native rows and the original compressed official rows, without rewriting them.

| Output observation | Original native | Direct official | Differences |
|---|---:|---:|---:|
| Copied | 1 | 0 | 144 |
| After source mutation | 1 | 0 | 144 |
| After output mutation | 2 | 1 | 144 |
| After source release | 2 | 1 | 72 |

All 504 differences are output Version; every one of the 72 recipes and both
release orders is affected. The 18 empty recipes/36 empty lifecycles contribute
126 differences, and nonempty cases contribute 378. Each dtype contributes 84.
All 19,584 raw fields were compared; 19,080 are exactly equal. The original
report records all 8,418 numerical values and raw bits equal, 92 matching NaN
pairs, zero signed-zero bit differences, maximum finite absolute error 0, and
all 1,128 shared public argument errors successfully compared.

Those are original observations, not results for this corrected product. The
old native/model qualification remains preserved; the official comparison
identified the same erroneous extra Version bump in the old product and model.

## Fixed official source cause

The design lock uses PyTorch commit
`31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`; the actual official Torch2.15.0+cpu
reports commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. These are distinct
identities. Eight complete official files were fetched at the actual installed
commit; their complete original GitHub SDK responses and content are preserved
under `evidence/upstream` and pinned in `evidence/pytorch-source-lock.json`.
The native declaration and TensorShape files have the same blob identities as
the earlier design lock.

Both operators have derivative definitions. The fixed generator emits their
functional wrapper with `AutoDispatchBelowADInplaceOrView`, excluding autograd
and inplace/view dispatch keys around the underlying implementation. Internal
copying therefore does not execute the public inplace/view Version increment.
The fresh result remains at Version 0. A later public fill still increments it.
This explains the direct select observation, including empty outputs.

Version 0 for slice is currently an inference from that fixed official source
chain; there has been no direct official slice capture. A manually assembled
public zeros/view/copy sequence has a different dispatch boundary and is not
the reference for the single public backward operator. Sources include
[wrapper generation](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/tools/autograd/gen_variable_type.py),
[dispatch guards](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/core/LegacyTypeDispatch.h),
and [public copy Version handling](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/autograd/VariableTypeManual.cpp).

## Expected-source change and pending new execution

Each `qualification/<operator>/native_core.after.py` changes exactly two literal
expectations: initial output Version 1 to 0, and output Version after public
mutation 2 to 1. The complete before/after sources, forward/inverse differences,
and two changed AST constants are retained. All recipes, both release orders,
all17 field checks, raw bytes, Owner checks, rollback checks, public errors,
source Version expectations, and equality rules are unchanged.

The original locks retained as `original-source-lock.json` are historical
inputs; the new build worker must bind its new image and code in new locks.
The assigned worker constructs corrected2364 once, then runs original select
72×2 and slice132×2 qualifications on that same image. This source preparation
does not execute any compiler, native, Torch, or original pure process, update
refs, or dispatch workflows. All new runtime results remain null here.

The standalone2314 and combined2352 outputs are source-only traceability
variants, each with a complete parent inverse; no duplicate cold build is
needed. The official comparator is unchanged: Version exceptions0, byte
normalization false, numerical tolerance0. The frozen slice reference
preparation remains separate pending new native data and a direct official run.
