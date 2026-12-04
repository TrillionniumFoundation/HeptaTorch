# Consolidated HIA implementation sources

The integration branch includes all 62 open implementation heads from PR56
through PR117, retaining their Git ancestry and original evidence. Twenty-six
independent branch tips cover that set. The complete inventory and static
review are in [source-review.json](../validation/source-consolidation-20261204/source-review.json).

The active source directory remains the exact existing current800 candidate
from `cf23e9250234c788eb58b1a9de48d9c38fa655f8`: 800 functions and 15 units,
source SHA-256 `aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c`.
Its matching readers, source transitions and pending 35-group qualification
are retained together. This consolidation does not change any canonical HIA
function. The exact previous775 source and partition remain available from
`e9444902df9878060ab389a70ee957c1b7f4a887`; the recorded 29-group result applies
only to that source and image.

## Available implementation families

The tree now contains the pointwise, rounding, fractional-part, copysign,
integral reduction, indexing, logical, nonzero, where, convolution, pooling,
square-AD and nested-view source projectors with their dependencies. The
current800 inference and SGD examples, source-bound reference controls,
immutable complete-contract requirements and original775 run records are
also present. Every original branch remains an ancestor; no branch is deleted.

The source directories still represent separately qualified candidates.
Two concrete wire conflicts require explicit resolution in a combined image:

| Interface | Existing meanings | Required integration |
| --- | --- | --- |
| Command126 | current800 signbit; spatial candidate bias-first Conv2d | Give both meanings explicit nonconflicting entries and test each original behavior. |
| Command3/suboperation22 | floating frac; Bool/I64 whole-tensor product | Dispatch by admitted dtype and replay both families in the same process. |

No combined runtime execution or PyTorch comparison was performed by this
source consolidation. The complete PyTorch contract counts remain zero.

## Merge decisions and verification

PR116 changed the historical775 status while the current800 branch changed
the same status fields. The active800 qualification stays pending, and the
original775 report and plan are retained as historical evidence. Both manual
hosted replay options are preserved. Their runners now use their exact
775-era source checkouts, because the original replay scripts deliberately
reject a current800 source manifest.

Static checks cover the complete current800 manifest and all 15 source units,
673 changed Python sources, 494 JSON files, 33 literal sibling dependencies,
23 shell blocks and nine Python blocks in the combined workflow. Acceptance
accounting, its32 negative controls and25 contract-fixture tests passed. These
checks do not execute the compiler, runtime or Torch reference.

The preserved `opt_in_masked_select_i64/qualify-first.py` is an original failed
draft with an indentation error. Its bytes remain identical to PR67 and its
SHA is recorded in the review. The active `qualify.py` parses successfully;
the historical failure has not been rewritten as a passing attempt.

Recheck the active source manifest without executing native code:

```sh
python3 -I -S -B tools/current_runtime/build.py \
  --manifest tools/current_runtime/source/manifest.json \
  --source-root tools/current_runtime/source \
  --output /absolute/path/to/new-source-review --check-only
python3 -I -S -B tools/check_acceptance.py
```
