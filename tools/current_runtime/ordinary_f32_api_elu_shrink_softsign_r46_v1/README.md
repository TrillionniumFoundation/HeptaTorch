# ELU, Shrink and Softsign with Softplus and inplace Mish: complete HIA source

This namespace contains the complete source and fixed qualification snapshot for image
`3cfc33536fe5a00d43ef412c0b8c3b0d8c5632db73344c41c77adef4068a8a27`
(16,723,968 bytes). All 2,850 cases below were actually executed on that one image and passed.

## Included implementation

The restored runtime contains 4,352 HIA functions in 64 units, all 82 source inputs and all 14 Python client files. The package also restores four complete source and client parents: the shared floating-point / Softplus / Mish base, the ELU-family combination, the Softsign donor, and the Shrink donor. The pinned compiler and linker are included.

The three complete HIA function changes relative to the ELU-family combination are directly visible under `changes/functions/`:

- `native_f32_softsign_word` preserves the existing arithmetic and applies the existing IEEE result helper to the defined special values.
- `native_f32_softsign_backward_word` preserves the backward arithmetic and uses the same existing IEEE result helper.
- `publicinspect_typed_body_v1` composes the real Softsign and Shrink gradient-node classifications with all existing query branches.

The complete composition proof also includes all six functions in the union of donor changes relative to the shared base, including the three previously qualified ELU-family backward functions. The query proof reconstructs all six donor orders and verifies identical final whole function bytes.

The client changes relative to the ELU-family combination are explicitly limited to `heptatorch/_tensor.py` and `heptatorch/nn.py`; the other 12 files are byte-identical. These changes add the two real Shrink graph-node mappings and the existing module representations. All existing Mish, Softplus, ELU, CELU, SELU and mixed-dtype Saved diagnostics remain in the complete source.

No function owner or existing typed ABI moved. The module dependency edges and all original 14 build limits are unchanged. Unit 05 receives one typed import for the existing IEEE result helper. The SiLU unit remains byte-identical to the ELU-family parent at its original 256-function limit. The linked image has 53,248 bytes remaining under the 16,777,216-byte image limit.

## Restore, inspect and rebuild

Run from the repository root with Python 3 and fresh output directories:

```bash
python3 -I -B -S tools/current_runtime/ordinary_f32_api_elu_shrink_softsign_r46_v1/restore_source.py --output ordinary_combined_restored
python3 -I -B -S tools/current_runtime/ordinary_f32_api_elu_shrink_softsign_r46_v1/verify_source.py --package ordinary_combined_restored --inverse-output ordinary_combined_parent_inverses
python3 -I -B -S tools/current_runtime/ordinary_f32_api_elu_shrink_softsign_r46_v1/verify_qualifications.py --package ordinary_combined_restored --output ordinary_combined_comparison_recheck
python3 -I -B -S tools/current_runtime/ordinary_f32_api_elu_shrink_softsign_r46_v1/REBUILD_SOURCE.py --package ordinary_combined_restored --output ordinary_combined_cold
```

The restore entry checks exact namespace membership, all shards, compressed and decoded lengths, every content-addressed blob, every restored file, and all declared modes. It rejects traversal, symlinks, hard links and an existing destination.

The source verifier uses the original builder to check all complete function bodies and units, original owners and typed ABIs, module dependencies and limits. It reconstructs all four complete 82-source / 14-client parents using whole function bodies and exact surrounding module content. It verifies all six query compositions and the complete client and unit edit inverses.

The qualification verifier recomputes every stored case with its frozen comparison policy. It does not run Torch or the native runtime. Stored Owner audits and fresh wire sessions remain evidence of their original actual executions; recomputation creates no additional runtime results.

The rebuild entry performs 64 object compilations and the final link using the bundled fixed tools. It verifies all 65 products against the original byte counts and SHA-256 values, reconstructs the complete link request and checks all 23,904 relocations. It does not execute the resulting runtime. Use a Linux environment capable of running the included toolchain.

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
| Softsign | 200 / 200 | 200 native sessions and fresh replays |
| ELU / CELU / SELU | 410 / 410 | 410 native sessions and fresh replays |
| Hardshrink / Softshrink | 392 / 392 | 392 native sessions and fresh replays |
| **Total** | **2,850 / 2,850** | 2,780 ordinary Owner sessions; 168 bounded-message audit events; 2,822 fresh replays; 28 configuration cases |

The ELU-family group contains 162 ELU, 162 CELU and 86 SELU cases. The Shrink group contains 196 Hardshrink and 196 Softshrink cases. All original finite and nonfinite words, versions, warnings, exceptions, module representations, graph-node queries and ownership checks remain subject to their original comparisons.

The original composition groups include cross-dtype cases. The existing Saved-message group includes bounded F64 scalar, rank-1 and rank-2 cases. This is not an entirely F32 population. No stopped F64 high-rank or geometry route was resumed.

The original references, workers, comparison code, CPU dispatch policy and tolerances are retained. No parent-image score is transferred to this image. These bounded results do not establish complete PyTorch compatibility or a complete rewrite.

## Evidence and publication boundaries

The bundle includes complete fixed plans, workers, comparison code, references and actual reports for all thirteen groups, current binding inverses, all 33 execution authority records and their complete outputs, current source and cold-build metadata, and declared parent history records. The earlier cast intake assertion failure is preserved alongside successful current executions.

Private machine paths, host names and network identifiers in diagnostic metadata are projected explicitly. `PUBLIC_PROJECTION.json` records the original and published pins. Source, client, toolchain, numeric case values and comparison policies remain unchanged. For ELU and Shrink, the published plans contain portable observer paths; only the top-level plan SHA-256 fields in their two published report pairs are rebound. `CONTROL_BINDING_PROJECTION.json` retains the original identities, complete projected reports before this rebind, and exact single-field inverses. All case, semantic, Owner and replay fields remain unchanged by the identity rebind. Every original comparison program is byte-identical.

Projection and scanning recursively parse JSON strings and declared hex or base64 text extents. Unchanged embedded strings keep their original formatting. The final decoded audit also visits Python constants and HIA attribute objects. The earlier parent publication attempts' strict plan-identity and nested encoded-log privacy failures, and their corrected follow-up, remain declared in the preserved history.

This package is independently restored, all four parents are reconstructed, all stored original comparisons are recomputed, and all 65 cold products are rebuilt and checked against the actual candidate. Packaging does not execute a native candidate or Torch.

The original private historical inventories and raw traces remain preserved by their complete handoffs. Larger historical trace and census archives belong to the separate `ordinary_f32_api_elu_shrink_softsign_evidence_r46_v1` namespace. This source namespace has exact membership and remains frozen after publication; later evidence and versions must use separate namespaces.
