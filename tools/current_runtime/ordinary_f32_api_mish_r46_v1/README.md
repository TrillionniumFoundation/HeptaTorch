# Ordinary F32 APIs and inplace Mish: complete HIA source

This namespace contains a self-contained source and qualification snapshot for native image
`1ad38f8f15f5e35e37eecfaa23dfb4e44b0310a86895c8fbf0462faa1ef401ce`
(16,748,544 bytes). All 1,648 fixed cases listed below were actually run on that one image and passed.

## Included implementation

The complete runtime contains 4,348 HIA functions in 64 units. The bundle restores all 82 source inputs and all 14 client files, plus complete 82-source/14-client copies of the common, ordinary-API, and standalone-Mish parents. It also includes the unchanged pinned compiler and linker.

The implementation combines ordinary F32 Hardtanh/ReLU6, LeakyReLU and Threshold interfaces with inplace Mish. Mish preserves the original history, Saved-value, view, shared-parent, retained-graph and ownership contracts. Its mathematical helpers preserve the observed scalar/vector arithmetic and special-value rules. The combined source retains the ordinary scalar multiplication gradient-layout corrections and the exact query classifications. Complete changed and added HIA function bodies are directly visible under `changes/`.

No original builder limit was increased. The fixed image limit is 16,777,216 bytes; this image has 28,672 bytes of remaining space.

## Restore and verify

Run these commands from the repository root with Python 3, using fresh output directories:

```bash
python3 -I -B -S tools/current_runtime/ordinary_f32_api_mish_r46_v1/restore_source.py --output ordinary_mish_restored
python3 -I -B -S tools/current_runtime/ordinary_f32_api_mish_r46_v1/verify_source.py --package ordinary_mish_restored --inverse-output ordinary_mish_parent_inverses
python3 -I -B -S tools/current_runtime/ordinary_f32_api_mish_r46_v1/verify_qualifications.py --package ordinary_mish_restored --output ordinary_mish_comparison_recheck
python3 -I -B -S tools/current_runtime/ordinary_f32_api_mish_r46_v1/REBUILD_SOURCE.py --package ordinary_mish_restored --output ordinary_mish_cold
```

The restore entry checks exact namespace membership, every shard, compressed and decoded lengths, every decoded blob, every restored file, and every mode. It refuses an existing output directory and rejects traversal, symlinks and hard links.

The source verifier checks the original builder, complete function bodies, every old function owner and typed ABI, all original limits, the full three-parent source and client inverses, and the explicit unit/client edit inverses.

The qualification verifier uses the frozen comparison code on the included original references and actual reports. It does not execute Torch, native kernels or replay sessions. Original Owner and fresh-wire results remain recorded as the actual qualification evidence; comparison rechecking does not turn them into new runtime executions.

The rebuild entry performs a complete cold build with the bundled compiler and linker. It checks all 64 object files and the linked image against their original byte counts and SHA-256 values. It does not execute the resulting runtime. The original native and Torch comparison runs are a separate qualification step.

## Actual fixed qualifications

| Fixed group | Passed | Owner and replay scope |
| --- | ---: | --- |
| Inplace Mish | 152 / 152 | All 152 sessions and fresh wire replays |
| Ordinary Hardtanh/ReLU6 | 252 / 252 | All 252 sessions and fresh wire replays |
| Ordinary LeakyReLU/Threshold | 324 / 324 | All 324 sessions and fresh wire replays |
| Existing messages regression | 42 / 42 | 168 Owner audits and 42 fresh wire replays |
| F32 normalization modules | 494 / 494 | 466 tensor cases plus 28 configuration cases |
| Hardsigmoid composition | 160 / 160 | All 160 sessions and fresh wire replays |
| Hardsigmoid mutation | 32 / 32 | All 32 sessions and fresh wire replays |
| Hardswish composition | 160 / 160 | All 160 sessions and fresh wire replays |
| Hardswish mutation | 32 / 32 | All 32 sessions and fresh wire replays |
| **Total** | **1,648 / 1,648** | Original group-specific policies retained |

The composition groups include their original cross-dtype cases. The messages regression includes its existing bounded F64 scalar/rank-1/rank-2 cases. This is not an all-F32 population, and these results do not establish complete PyTorch compatibility. The previously stopped F64 geometry route was not resumed.

The recorded Torch reference uses the original fixed CPU build and dispatch policy. The Mish comparisons retain exact integer words, including NaN, infinity and signed zero, together with exact errors, warnings and versions. The existing groups retain their own original tolerances and comparison policies.

## Evidence and publication boundaries

The restored package includes complete frozen plans, workers, comparison code, current references and actual reports, all nine comparisons, the original cold-build record, current execution authority records, and standalone-Mish history metadata. Published diagnostic strings have explicit privacy projections; `PUBLIC_PROJECTION.json` records original and published pins. Source, client, toolchain, numeric case values and comparison policies remain unchanged. Decoded bundle contents are scanned before publication.

The complete private historical inventories, failures and raw execution records remain pinned by the production handoffs. Large historical trace and census archives belong to the separate `ordinary_f32_api_mish_evidence_r46_v1` namespace; they are not represented as members of this source snapshot. This source namespace has exact membership and must remain frozen. Later history publication or new runtime versions must not append files here.

This is a reproducible, qualified increment. Full PyTorch rewriting remains incomplete.
