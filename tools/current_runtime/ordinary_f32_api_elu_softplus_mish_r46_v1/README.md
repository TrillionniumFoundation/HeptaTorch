# ELU family, Softplus and inplace Mish: complete HIA source

This namespace contains the complete source and fixed qualification snapshot for image
`db21fc76f6c0afa3364aa6bee5c0349c4b4f268f960970c5dd9b4891a5607e46`
(16,723,968 bytes). All 2,258 cases below were actually executed on that one image and passed.

## Included implementation

The restored runtime contains 4,352 HIA functions in 64 units, all 82 source inputs and all 14 Python client files. The package also restores complete source and client copies of the three declared parents: the ordinary API base, the shared floating-point / Softplus / Mish parent, and the standalone ELU-family donor. The pinned compiler and linker are included.

The four complete HIA function changes relative to the shared floating-point parent are directly visible under `changes/functions/`:

- `native_parameterized_elu_backward_word` preserves the defined ELU NaN gradient behavior.
- `native_f32_selu_backward_word` preserves the corresponding SELU gradient behavior.
- `native_celu_backward_word` includes the CELU NaN behavior and uses the existing precise exponential helper for the positive scaled-exponent branch.
- `publicinspect_typed_body_v1` composes the real ELU / SELU and CELU gradient-node classifications with the existing query branches.

The client changes are explicitly limited to `heptatorch/_tensor.py` and `heptatorch/nn.py`; the other 12 files are byte-identical to the parent. The two modified files retain the existing Mish, Softplus and mixed-dtype Saved diagnostics. The source includes all existing Hardtanh / ReLU6, LeakyReLU, Threshold, SiLU, Mish, Softplus, normalization and activation-composition functionality.

No function owner or existing typed ABI moved. The module dependency edges remain unchanged. The SiLU unit receives the one required typed import and reaches the original 256-function limit. All original 14 build limits are unchanged. The linked image has 53,248 bytes of space remaining under the 16,777,216-byte limit.

## Restore, inspect and rebuild

Run from the repository root with Python 3 and fresh output directories:

```bash
python3 -I -B -S tools/current_runtime/ordinary_f32_api_elu_softplus_mish_r46_v1/restore_source.py --output elu_combined_restored
python3 -I -B -S tools/current_runtime/ordinary_f32_api_elu_softplus_mish_r46_v1/verify_source.py --package elu_combined_restored --inverse-output elu_combined_parent_inverses
python3 -I -B -S tools/current_runtime/ordinary_f32_api_elu_softplus_mish_r46_v1/verify_qualifications.py --package elu_combined_restored --output elu_combined_comparison_recheck
python3 -I -B -S tools/current_runtime/ordinary_f32_api_elu_softplus_mish_r46_v1/REBUILD_SOURCE.py --package elu_combined_restored --output elu_combined_cold
```

The restore entry checks exact namespace membership, all shards, compressed and decoded lengths, every content-addressed blob, every restored file, and all declared modes. It rejects traversal, symlinks, hard links and an existing destination.

The source verifier uses the original builder to check complete function bodies and units, all original owners and typed ABIs, the module dependencies and all original limits. It reconstructs all three complete 82-source / 14-client parents using whole function bodies and exact surrounding module content. It also verifies both compositions of the shared query function and the complete client and unit edit inverses.

The qualification verifier recomputes every stored case with its frozen comparison policy. It does not run Torch or the native runtime. Stored Owner audits and fresh-wire sessions remain evidence of their original actual executions; recomputation does not create additional runtime results.

The rebuild entry performs all 64 object compilations and the final link using the bundled fixed tools. It verifies all 65 products against the original byte counts and SHA-256 values, reconstructs the complete link request and checks all 23,896 relocations. It does not execute the resulting runtime. Use a Linux environment capable of running the included toolchain.

## Actual fixed qualifications

| Original group | Passed | Owner and replay scope |
| --- | ---: | --- |
| Inplace Mish | 152 / 152 | 152 native sessions and fresh replays |
| Hardtanh / ReLU6 | 252 / 252 | 252 native sessions and fresh replays |
| LeakyReLU / Threshold | 324 / 324 | 324 native sessions and fresh replays |
| Existing Saved messages | 42 / 42 | 168 Owner audit events and 42 fresh replays |
| F32 normalization modules | 494 / 494 | 466 native sessions and fresh replays; 28 configuration cases |
| Hardsigmoid composition | 160 / 160 | 160 native sessions and fresh replays |
| Hardsigmoid mutation | 32 / 32 | 32 native sessions and fresh replays |
| Hardswish composition | 160 / 160 | 160 native sessions and fresh replays |
| Hardswish mutation | 32 / 32 | 32 native sessions and fresh replays |
| Softplus | 200 / 200 | 200 native sessions and fresh replays |
| ELU / CELU / SELU | 410 / 410 | 410 native sessions and fresh replays |
| **Total** | **2,258 / 2,258** | 2,188 ordinary Owner sessions; 168 bounded-message audit events; 2,230 fresh replays; 28 configuration cases |

The ELU-family group contains 162 ELU, 162 CELU and 86 SELU cases. It retains the original finite and nonfinite words, versions, warnings, exceptions, module representations, graph-node queries and ownership checks.

The original composition groups include cross-dtype cases. The existing Saved-message group includes bounded F64 scalar, rank-1 and rank-2 cases. This is not an entirely F32 population. No stopped F64 high-rank or geometry route was resumed.

The original references, workers, comparison code, CPU dispatch policy and tolerances are retained. No parent-image score is transferred to this image. These bounded results do not establish complete PyTorch compatibility or a complete rewrite.

## Evidence and publication boundaries

The bundle includes the complete fixed plans, workers, comparison code, references and actual reports for all eleven groups, full current binding inverses, all 23 execution authority records with their complete outputs, current source and cold-build metadata, and the declared parent history records.

Private machine paths, host names and network identifiers in diagnostic metadata are projected explicitly. `PUBLIC_PROJECTION.json` records the original and published pins. Source, client, toolchain, numeric case values and comparison policies remain unchanged. For the ELU comparison, the published plan has portable observer paths; the two published report headers explicitly bind to that plan's new SHA-256. `CONTROL_BINDING_PROJECTION.json` preserves the original identities, the complete pre-rebinding projected reports, and the exact single-field inverse. All case, semantic, Owner and replay fields remain unchanged by this identity rebind, and the original comparison program is byte-identical. The first publication attempt's strict plan-identity failure remains preserved in the history records. Every decoded blob and every restored member is scanned.

The original private historical inventories and raw traces remain preserved by their complete handoffs. Larger historical trace and census archives belong to the separate `ordinary_f32_api_elu_softplus_mish_evidence_r46_v1` namespace. This source namespace has exact membership and remains frozen after publication; later evidence and new versions must use separate namespaces.

## Superseded publication attempts and recursive privacy correction

Publication attempt v1 retained its original strict comparison failure because the published ELU plan identity had not yet been rebound. Attempt v2 restored and verified all source and qualification records and cold built all 65 products, but an independent audit subsequently found private network identifiers inside a JSON string containing a hex encoded historical stderr stream. Attempt v2 is not approved for publication. Its original producer records and the independent failing audit are retained.

This version recursively parses JSON strings and declared hex or base64 text extents before projecting private identities. Unchanged embedded strings preserve their original formatting. The final decoded audit also visits nested JSON, declared encodings, Python constants, and HIA attribute objects. Original source and client bytes, every case and semantic field, all Owner and replay policies, and the original comparers remain unchanged.

This packaging attempt restores the corrected archive, reconstructs all three parents, and reruns only the original comparison programs on existing observations. It does not execute a native candidate, Torch, a compiler, or a linker. It separately rereads the 65 actual cold products created by v2, proves all source, client, parent and toolchain inputs equal, and reconstructs all 23,896 relocations and the full linker request. The supplied cold build entry remains available for independent reproduction.
