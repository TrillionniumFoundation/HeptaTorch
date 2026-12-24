# Tanhshrink with the combined ordinary F32 APIs: complete HIA source

This namespace contains the complete source and fixed qualification snapshot for image
`fa36c81b798f657f0e8b59fe7cd4177c31703ff28a4341cfa4689c2680d03234`
(16,728,064 bytes). All 3,050 cases below were actually executed on that one image and passed.

## Included implementation

The restored runtime contains 4,352 HIA functions in 64 units, all 82 source inputs and all 14 Python client files. The package restores three complete source and client parents: the shared floating-point / Softplus / Mish base, the previously qualified ELU / Shrink / Softsign combination, and the Tanhshrink donor. The fixed compiler and linker are included.

The four complete HIA function changes relative to the prior combined image are visible under `changes/functions/`:

- `native_f32_tanhshrink_tanh_word` preserves the ordinary tanh path and handles the original NaN sign and payload explicitly.
- `native_f32_tanhshrink_backward_word` incorporates the complete existing FMA result wrapper while retaining the actual two-parent derivative.
- `native_f32_tanhshrink` incorporates the complete existing subtraction result wrapper while preserving the original allocation, graph edges and Saved bindings.
- `publicinspect_typed_body_v1` adds the real kind-73 classification using the existing `SubBackward0` class 13, preserving all previous query branches.

The composition proof includes all nine complete function changes relative to the shared base. Applying the prior combination and the Tanhshrink donor in either order yields identical final query-function bytes. Every parent is reconstructed using complete functions and the exact surrounding module content.

The only client file changed relative to the prior combined image is `heptatorch/nn.py`, which adds the explicit Tanhshrink constructor. The other 13 files, including `_tensor.py`, are byte-identical to that parent. All existing Mish, Softplus, Softsign, Shrink, ELU-family and mixed-dtype Saved behavior remains present.

No functions, typed imports, module edges, owners or existing ABIs are added or moved. All original 14 build limits remain unchanged. The SiLU unit keeps its original 256 signatures. Unit 05 uses 7,770 of its 8,192 allowed instructions. The image has 49,152 bytes remaining under the original 16,777,216-byte limit.

## Restore, inspect and rebuild

Run from the repository root with Python 3 and fresh output directories:

```bash
python3 -I -B -S tools/current_runtime/ordinary_f32_api_tanhshrink_elu_shrink_softsign_r46_v1/restore_source.py --output ordinary_tanhshrink_restored
python3 -I -B -S tools/current_runtime/ordinary_f32_api_tanhshrink_elu_shrink_softsign_r46_v1/verify_source.py --package ordinary_tanhshrink_restored --inverse-output ordinary_tanhshrink_parent_inverses
python3 -I -B -S tools/current_runtime/ordinary_f32_api_tanhshrink_elu_shrink_softsign_r46_v1/verify_qualifications.py --package ordinary_tanhshrink_restored --output ordinary_tanhshrink_comparison_recheck
python3 -I -B -S tools/current_runtime/ordinary_f32_api_tanhshrink_elu_shrink_softsign_r46_v1/REBUILD_SOURCE.py --package ordinary_tanhshrink_restored --output ordinary_tanhshrink_cold
```

The restore entry checks exact namespace membership, every shard, compressed and decoded lengths, every content-addressed blob, every restored file, and declared modes. It rejects traversal, symlinks, hard links and an existing destination.

The source verifier uses the original builder to check complete bodies and units, owners and typed ABIs, module dependencies and limits. It reconstructs all three complete 82-source / 14-client parents, verifies both query compositions, and checks complete client and unit edit inverses.

The qualification verifier recomputes every stored case using its frozen comparison policy. It does not run Torch or the native runtime. Stored Owner audits and fresh wire sessions remain evidence of the original actual executions; recomputation creates no additional runtime result.

The rebuild entry performs 64 object compilations and the final link with the bundled fixed tools. It verifies all 65 products against their original byte counts and SHA-256 values, independently reconstructs the complete link request and checks all 23,904 relocations. It does not execute the resulting runtime. Use a Linux environment capable of running the bundled toolchain.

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
| Tanhshrink | 200 / 200 | 200 native sessions and fresh replays |
| **Total** | **3,050 / 3,050** | 2,980 ordinary Owner sessions; 168 bounded-message audit events; 3,022 fresh replays; 28 configuration cases |

The ELU-family group contains 162 ELU, 162 CELU and 86 SELU cases. The Shrink group contains 196 Hardshrink and 196 Softshrink cases. The Tanhshrink group's full exception-message comparison was frozen before its reference and baseline. All original finite and nonfinite words, versions, warnings, exceptions, module representations, graph-node queries and ownership assertions remain subject to their original comparison policies.

The composition groups include cross-dtype cases. The existing Saved-message group includes bounded F64 scalar, rank-1 and rank-2 cases. This is not an entirely F32 population. No stopped F64 high-rank or geometry route was resumed.

Original references, workers, comparison code, CPU dispatch policy and tolerances are retained. No parent-image score is transferred to this image. These bounded results do not establish complete PyTorch compatibility or a complete rewrite.

## Evidence and publication boundaries

The bundle includes complete fixed plans, workers, comparison code, references and actual reports for all fourteen groups; current binding inverses; complete execution authority records and outputs; source and cold-build metadata; and declared parent history. The donor's dependency-gate rejection and failed constant-attribute cold build remain preserved. The first combined admission's record-schema mismatch is also preserved: the follow-up reads every donor-relative file and checks its exact bytes and pin, without changing source, cold products or runtime tests.

Private machine paths, host names and network identifiers in diagnostic metadata are projected explicitly. `PUBLIC_PROJECTION.json` records original and published pins. Source, client, toolchain, numeric case values and comparison policies remain unchanged. Published ELU, Shrink and Tanhshrink plans contain portable observer paths; only the top-level plan SHA-256 fields in their published reference and actual report pairs are rebound. `CONTROL_BINDING_PROJECTION.json` retains the original identities, projected reports before this rebind, and exact single-field inverses. Case, semantic, Owner and replay fields remain unchanged by that identity rebind. Every original comparison program is byte-identical.

Projection and scanning recursively parse JSON strings and declared hex or base64 text extents. Unchanged embedded strings preserve their original formatting. The decoded audit also visits Python constants and HIA attribute objects. Earlier parent publication failures and their corrected follow-ups remain declared in preserved history.

The package is independently restored, all three parents are reconstructed, all stored original comparisons are recomputed, and all 65 cold products are rebuilt and checked against the actual candidate. Packaging does not execute a native candidate or Torch.

Original private historical inventories and raw traces remain preserved by complete handoffs. Larger historical trace and census archives belong to the separate `ordinary_f32_api_tanhshrink_elu_shrink_softsign_evidence_r46_v1` namespace. This source namespace has exact membership and remains frozen after publication; later evidence and versions use separate namespaces.
