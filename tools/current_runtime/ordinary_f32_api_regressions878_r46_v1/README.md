# Original 878 regressions on the combined ordinary F32 API image

This evidence addendum records **878/878 actual cases** on the same 16,670,720-byte native image, SHA-256 `cb9afb18bc92efe594bcf6ebf4d49bfbeadf4ab9b68cb5e98b30356b35aabd37`.

| Frozen cohort | Passed | Eight-table ownership and fresh wire replay |
| --- | ---: | ---: |
| Normalization modules | 494 / 494 | 466 / 466; 28 configuration cases use no native session |
| Hardswish joint graph/cast/LayerNorm | 160 / 160 | 160 / 160 |
| Hardswish Saved mutation | 32 / 32 | 32 / 32 |
| Hardsigmoid joint graph/cast/LayerNorm | 160 / 160 | 160 / 160 |
| Hardsigmoid Saved mutation | 32 / 32 | 32 / 32 |

The 494 capture replayed 63,813 wire frames. The four joint cohorts compared 17,184 numerical fields using their unchanged original tolerances. All original case populations, worker/comparer bytes, references and comparison policies were preserved. The public plans rebind only their declared Owner helper location. Actual and reference semantic values, numeric words, shapes, versions, errors, statuses and case order remain unchanged. Private paths and network literals in diagnostic fields are projected, with original and published hashes recorded separately.

The accompanying [ordinary F32 API source package](../hard_ordinary_f32_api_r46_v1/README.md) supplies the complete 82-source / 14-client image, pinned toolchain, and three complete source/client inverses. This addendum qualifies the native image above through five new actual runs; it does not transfer scores from an older image. The previously qualified 252 + 324 + 42 cohorts remain documented in the source package.

## Restore and independently compare the recorded results

```bash
python3 restore.py --output evidence878
python3 verify_records.py --root evidence878 --output evidence878-verification
```

The second command runs the unchanged original comparers against the complete published reference and actual records. It does not execute the native runtime or PyTorch. The package was actually restored and all 878 records were re-compared before publication.

Each restored `controls/<cohort>` directory contains the original worker and comparer, the full frozen plan and reference, and complete Owner helpers. For a new native execution, bind the single helper path listed in `CONTROL_DERIVATIONS.json` to the local helper file; retain all cases and policies. The native image and client identity must be checked against `SOURCE_BINDING.json`. Such a new execution requires its own records and is not implied by successful evidence verification.

## Provenance and limits

`EVIDENCE.public.json` identifies every original and projected report. `SOURCE_BINDING.json` gives all source/client file pins and the native pin. The private internal handoff additionally retains full original paths, 878 individual case files, all source and cold products, and authoritative process identities/nonces/logs. Public authority records retain terminal state, exit code, durable/full output flags and stream sizes; private identities are represented by digests.

The initial source-admission attempt failed before any native execution because its new ownership enumeration included duplicated SUPPORT definitions. That failed attempt is preserved. The subsequent reader applies the unchanged authoritative builder's SUPPORT exclusion while checking all SUPPORT bytes and all three complete parent inverses.

The original 14 compiler/linker limits remain unchanged. This bounded qualification does not establish a complete PyTorch rewrite. Previously stopped F64 geometry and high-rank work was not resumed.
