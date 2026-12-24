# Ordinary F32 Frac incoming-gradient repair

This self-contained package contains the complete HIA source and Python client for native SHA256 `5323657cd92c0805eb6cb0ec5cf954b6588abfa261692fe24e229945a91b5963` (16,764,928 bytes). The fixed image limit remains 16,777,216 bytes, leaving 12,288 bytes.

The image actually passed **3,522 / 3,522** fixed observations: the original 3,354 regressions and the separately frozen Frac population of 168 cases. The previous 4b2f image passed 89 of those Frac cases. Its 79 failures and complete original controls remain recorded.

## Source change

One existing function, `expm1_previous_incoming_describe`, now preserves the real incoming gradient alias for ordinary F32 Frac operation 55, rank at most 4, first parent edge. The existing copy and accumulation machinery then produces the correct gradient version. No returned version is patched and no counter is artificially incremented.

The other 4,351 function bodies, all 4,352 typed ABIs and owners, 64 units, module dependency edges, 14 limits and 14 client files are unchanged from 4b2f. Complete before and after function bodies appear under `changes/functions/`. This image does not include the independent d9ff capacity candidate or later Adam, Conv2d or Dropout candidates.

## Reproduce

Run with assertions enabled:

```sh
python -I -B -S restore_source.py --output restored
python -I -B -S verify_source.py --package restored --inverse-output reconstructed
python -I -B -S verify_qualifications.py --package restored --output recomputed
python -I -B -S REBUILD_SOURCE.py --package restored --output cold
```

The bundle includes current 82 source files, 14 client files, the full 4b2f source parent and its four complete source/client ancestors, original compiler/linker, source inverse records, frozen controls, reference and actual reports, and complete current execution logs.

The source verifier reverses the current full source change, then invokes the unchanged published 4b2f verifier on a separately restored parent package. That verifier reconstructs its four ancestors and verifies the original complete Frac subtraction derivation. Original parser, caps, typed ABI and module graph checks remain active.

The cold builder compiles all 64 objects and links a new image. All 65 products and the complete link request must match the recorded identities. The qualification verifier recomputes stored data with the original comparers and does not execute native workloads or Torch. Actual native qualification was performed independently on this exact image before packaging.

## Observed groups

| Fixed group | Passed / observed |
| --- | ---: |
| Mish inplace | 152 / 152 |
| Existing Saved messages | 42 / 42 |
| Hardtanh and ReLU6 | 252 / 252 |
| LeakyReLU and Threshold | 324 / 324 |
| Softplus | 200 / 200 |
| Softsign | 200 / 200 |
| Normalization | 494 / 494 |
| Hardsigmoid normalization compositions | 192 / 192 |
| Hardswish normalization compositions | 192 / 192 |
| ELU, CELU and SELU | 410 / 410 |
| Hardshrink and Softshrink | 392 / 392 |
| Tanhshrink | 200 / 200 |
| PReLU | 272 / 272 |
| Additional PReLU Saved cases | 32 / 32 |
| New ordinary F32 Frac | 168 / 168 |
| **Total** | **3,522 / 3,522** |

There are 3,452 ordinary Owner sessions, 3,494 fresh wire replays, 168 bounded Owner audits in the 42-message group and 28 configuration cases. Existing mixed-dtype controls retain their scope; not every observation is F32-only.

The 79 changed Frac observations differ from 4b2f only at the expected gradient-version field, from 0 to 1. Other semantic values and the previous 89 passing cases are preserved. Plans, references, workers, comparison policies, Owner checks and CPU settings are retained. No stopped F64 high-rank or geometry task was resumed.

## Public evidence

Source and client bytes are unchanged. Private identities in evidence are projected recursively, including nested JSON and encoded logs. Public plan hashes are rebound only in top-level `plan_sha256` fields of reference, actual and historical baseline records. Complete bidirectional control inverses remain preserved privately; the public ledger binds their hashes. Case values, semantic observations, Owner/replay results and original comparer bytes are unchanged.

`NAMESPACE.json` locks exact directory membership. Large historical evidence belongs in the sibling `ordinary_f32_api_frac_incoming_evidence_r46_v1` namespace.

These are fixed component observations, not completion of a full PyTorch rewrite. Remaining API, device and general acceptance work is not assigned a passing score by this package.
