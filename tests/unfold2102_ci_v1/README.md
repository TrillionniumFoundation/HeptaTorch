# Exact 2102 unfold CI admission

This directory adds an explicit unfold227 branch to
`.github/workflows/hia-layout-chain2096.yml`. The existing 2096 gate remains
independent. One fresh pinned compiler and one fresh 32 MiB input linker build
both 2096 parents and both 2102 successors. The source2019 and recovered2077
intermediates are reconstructed without compiling additional native images.

## Explicit build selection

| Field | Required value |
| --- | --- |
| Parent functions | 2096 |
| Parent source SHA-256 | `b73ee91d5ca1c5a4ad96b64f0967b2ac86eed3659998c2ba7d67b76c7b44ce54` |
| Parent ELF SHA-256 | `d0ca69536121550b79bb9745757c9324e00ce00925448053f127b9269603f9c4` |
| Successor functions / units | 2102 / 38 |
| Actual builder unit prefix | `hiaunfold227` |
| Protocol opcode | 227 |
| Successor source SHA-256 | `ba5b32843df5d62b846b7f34de3d43f311bfa5511561d4ba0dea222b543d50ae` |
| Expected reproduced ELF SHA-256 | `2ecb889eba65eaac72a1bbd371130d692aec9835792e7f29691fd183b12ec060` |

These pins select the intended image. They do not replace the requirement to
compile two independent images and compare their complete bytes in the current
run. No historical native qualification is imported.

`cold_pair.py` checks each complete current parent, recomputes the whole source
inverse, verifies all 2095 unchanged non-dispatcher bodies through the original
composer, and binds the successor's admission, candidate and actual build.
It adapts only six fixed unit-count contexts of the original complete artifact
reader from 36 to 38 units. Reversing those edits must reproduce the entire
original reader byte for byte. The full original source/object/link-request,
compiler/linker, process-stream, independent-inode and byte-comparison predicates
remain active. All 120 artifacts are compared; JSON receipts are independently
bound and are not treated as reproducible artifacts.

## Actual reference and native execution

The workflow reuses the one fully resolved, hash-locked private Torch installation
and original wheel from the 2096 gate. It executes:

```bash
python3.12 -I -B tests/rankn_unfold_v1/reference.py \
  --wheel ORIGINAL_PINNED_WHEEL --output NEW_REFERENCE_DIRECTORY
python3.12 -I -S -B tests/rankn_unfold_v1/native.py \
  --runtime SECOND_2102_ELF --build-report SECOND_2102_BUILD_JSON \
  --reference NEW_REFERENCE_DIRECTORY --output NEW_NATIVE_DIRECTORY
```

The final gate requires all 1800 frozen recipes, population SHA-256
`7d4a86af32784b87d23adc614f9029a48ae9ba48d57ae88561f473c697e25cf0`.
Its expected contract is 1242 actual Torch successes and 558 actual Torch errors,
with all 1800 rows admitted for comparison. These counts are assertions to be
verified by the current actual collector; this source package does not claim that
the fresh Torch run has already occurred.

The unchanged reference reader rechecks every original recipe, raw input storage,
actual output status, producer, original wheel, all 12567 immutable installed
members and actual loaded library maps. The final gate also requires each native
row in original order, exact source and ELF binding, full shared Storage/Version
mutation and lifetime checks, all Owner rollbacks, and 58 completed native
children with both stream EOFs. Fixed complete counts are 12357 request frames,
11035 Owner observations and 1840 rollback frames.

Native controls remain separate: 13 header/handle refusals, 20 AD refusals,
2 late-frame rollbacks, 5 representation refusals and one empty-dimension boundary
success. The five representation controls are not counted as Torch comparisons;
no upstream rejection or success is inferred for those native-only calls.
Original Torch outcome and native-domain labels remain in the full raw records.

## Parent layout regressions on the same 2102 ELF

The second 2102 image also executes the complete expand population (138 fixed
plus 2676 separately collected actual reference rows), 2004 actual repeat/tile
comparisons, all repeat controls including six real OOM/recovery pairs, and all
36 expand/repeat integration cases. Actual expand/repeat references are reused
from the same private Torch installation, without recollecting or changing them.

`final.py` derives the existing complete layout gate by changing only explicit
evidence paths and the cold-image selector. Its complete source inverse proves
that the original actual-reference, native, Owner and integration predicates
remain intact. Both whole artifact sets and every frozen producer input are
rechecked after all native execution.

The original 44-child AD gate and its raw-capture replay still execute only on
2096. The 2102 receipt explicitly records
`original44_AD_regression_executed_on2102=false`. It also leaves unfold-specific
OOM recovery, unfold gradients, general autograd, full runtime qualification and
the complete PyTorch rewrite unqualified. Parent repeat OOM controls are reported
under their own scope.

## Evidence and failure behavior

The initial preflight freezes all unfold CI producers, parent layout producers,
support inputs and their physical identities. Final admission requires the same
complete bodies, file census and identities. The always-run archive preserves
the entire evidence directory: both source chains and builds, native raw streams,
every Owner witness and compressed Owner body, original producer copies, all
reference rows, wheel/member records, process maps, dependency receipts, and any
partial failure. The final receipt reads and inventories every file present in
the unfold collector and native capture directories. This inventory does not
independently prove that every frame or Owner reference has a corresponding raw
capture file; `complete_capture_reference_closure_verified=false` remains explicit.
Missing required reports, reference custody artifacts or complete test populations
fail admission. Analytic results and input-only recipes cannot satisfy the actual
differential.
