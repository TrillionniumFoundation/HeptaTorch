# F64 retained-view history

This bounded HIA increment gives a tracked F64 view a private history node when a base mutation and a later view refresh require its autograd edge to be rebased. Old outputs keep their captured graph edge. The retained-gradient target is detached from that old edge, while subsequent outputs use the refreshed view. Calling `retain_grad()` again on an already retained view preserves the existing no-refresh behavior.

The implementation changes 20 complete HIA functions and adds 6 helpers. Private nodes preserve typed storage, version and parent-edge ownership without pretending to own a public Tensor row. Their geometry, allowed descriptor fields, epoch, address containment, graph traversal, full audit and release paths are checked explicitly. The parent-header check is nonrecursive; complete parent validation remains in the existing bounded DAG traversal.

## Exact source identity

| Item | Bound value |
| --- | --- |
| Parent runtime | `98b7b5135d7ca87e59a32f534e253f23ec4077d5d579222cfeaa2156fa9b9fbc` |
| Parent manifest | `078e994835d256d85093ea3f9698717658fe89057f589682b6d5f063be614197` |
| Candidate runtime | `7f4ac832eb183f3af3a5ae590b9f4d65fc8b41b4787f8b24e002087cc56fa0b2` |
| Candidate manifest | `7cb0638577a5edee321978d44dc312126f453011c513e7a6139718153e1b28e1` |
| Candidate image | 14,753,792 bytes; `5404dc96ecb069093851855b5fc91c045fb1dcb53f66f63b2b81c6d915e439a6` |
| Source population | 3,912 functions, 40,139 blocks, 180,210 instructions, 39 units |
| External calls | 32,765, including both support modules; 3 remain below the fixed 32,768 cap |
| Whole-function placement changes | 110 parent functions move between units; complete bodies are preserved except the 20 declared modifications |

All 14 compiler, linker and stack limits retain their fixed values. Static reconstruction checks source limits, signatures, unit coverage, module dependencies, exact entry parameter names and types, unique SSA names, and the scoped function call graph. The two actual cold builds separately check native products and resource limits.

`before/`, `after/` and `added/` contain all 46 complete body files. `SOURCE_CONTRACT.json` binds their exact source populations and whole-function moves. The two layout parts preserve complete headers, import order and body order for every parent and candidate file. Both private support modules retain their complete original bytes.

## Reconstruct the source

Obtain the exact 98b7 parent using the published [rounding/storage source entry](../alpha_rounding_storage_r40_v1/README.md), whose input digest is `0b07a6151c88cd5ef7f37bbabacf9158b24d2a2280fd18e9cb3c5f00b7210783`. That entry consumes the complete d6dd repository produced by `alpha_f64_joint_source_r39_v1` and writes its parent candidate under `OUTPUT/candidate`.

From a checkout containing this namespace:

```sh
python3 -I -S -B tools/current_runtime/f64_retained_view_history_r40_v1/apply.py \
  --basis /absolute/path/to/98b7-repository \
  --output /absolute/path/to/absent-history-output \
  --inputs-sha256 944ba46b8d1a81b2925cf1a459d4cd5a9b5a1b00dcbc0b17b3a2539562bf4fd9
```

The output contains `candidate/`, the complete `inverse/` parent source, `function-dag-order.json` and `report.json`. An actual independent run rebuilt all 41 target source files byte for byte and recovered all 38 parent source files byte for byte. It also passed four pre-write refusal checks: optimized Python, a wrong input digest, a wrong parent, and an existing output directory.

This entry performs source reconstruction. The fixed builder copied into `candidate/tools/current_runtime/build.py` accepts the resulting manifest and the separately pinned compiler/linker for an explicitly selected cold build. The finite native executions below are preserved as distinct records.

## Actual finite results

Every row uses the 5404 image above. The 13-module companion is the unchanged a821 Tensor profile, with `_tensor.py` SHA256 `a821913858857d54364b6a27e469d75eb6f34478a547c556c43803f773c1f4e5`.

| Population | Actual result |
| --- | --- |
| Two independent cold builds | 40 compiler/link processes each; all 43 corresponding whole products are byte equal, with separate file identities |
| Original F64 view/alpha cross-12 | 11 pass, 1 fail; case 0011 passes; 0012 remains outside this candidate; all 12 lifecycle checks and 1,939-frame saved replay pass |
| Original alpha-496 | 496/496 pass; 73,176 strict fields; 496 lifecycle checks; 38,352 commands and 27,872 frames; complete replay observations are byte equal |
| Original 68 positive cases | 68/68 pass; 1,590 checks and 126 tensor observations; 98 native sessions and 3,002 frames |
| Independent ROOT retained-epoch 24 | 13 equal / 11 different under the unchanged observer; all 24 lifecycle checks and 1,399-frame replay pass |

The alpha-496 comparator retains exact logical bytes, exception categories/messages and warning categories/messages. It applies no float tolerance and no NaN or signed-zero normalization.

The old 68 control differences remain exactly `alpha_two_float32`, `alpha_zero_float64`, `alpha_half_float64` and `integer_broadcast_failure`. The first three retain their old restricted-alpha expectations; the final one retains its historical status-7 expectation. Their original fixtures and failure records are preserved.

ROOT24 still records 45 unavailable `_version` observations under its original observer. Eleven F64 cases match within that unchanged comparison contract; F64 case 03 still lacks `grad_fn`. Ten F32 cases differ. The separate query4, audit4, metadata and newer frontend increments have no transferred qualification here.

## Recover complete original reports

`QUALIFICATION.json` records precise populations, jobs, scope and report paths. The evidence capsule contains 18 complete original reports, including both cold builds, all finite comparisons, original differences, source reconstruction, the initial missing-path failure and the subsequent Git recoveries.

```sh
python3 -I -S -B tools/current_runtime/f64_retained_view_history_r40_v1/evidence/restore_reports.py \
  --output /absolute/path/to/absent-report-output \
  --inputs-sha256 6ab89b034502785891159ad8a680f321ff398d4ee4e1166d65c4f14244eb8678
```

The report reader checks every encoded part, the complete compressed archive, every original report byte, file modes and observed input identities. Restored files receive new physical identities. It restores historical evidence and performs no new native qualification. The capsule includes complete report bytes; raw native frame files remain in their original execution records.

The missing old paths were preserved as failures. Alpha-496 inputs and its original reference were recovered from the already published `real_alpha_native_r39_v1` capsule at commit `f44b839f7da4c06d500e4c6211aa0d105c0d2a14`. All 4,127 old alpha/int64 originals were recovered from `tests/python_tensor_alpha_int64_v1` at that same commit. No Torch reference was sampled again, and no old source path was refilled.

All 17 global gates remain **HOLD**. This finite increment leaves full PyTorch parity, production-oracle qualification, default promotion and combined-candidate qualification open.
