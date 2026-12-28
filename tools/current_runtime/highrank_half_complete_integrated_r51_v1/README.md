# Integrated high-rank half HIA candidate

This successor composes the complete 35-function high-rank half implementation with the current alpha-capacity, complex-retained, r50 constructor/stop-gradient, op90 leaf-flag, real-source cast, public-gradient and live-Owner fixes. The parent used by the recorded SOURCE run is `cast-live-owner-v1`.

The actual complete SOURCE gate and a fresh original 64-compiler-plus-link build passed. The resulting native image passed all 24 independent leaf-gradient pressure cases across both clients, including all 72 live-gradient audits. The original196 population remains unqualified: the original strided case 409 produces its forward and backward observations, then rejects release of its tracked permute view. This package preserves that failure and its exact native replay.

## HIA and client changes

The package carries complete before/after HIA bodies for the original 35 changed functions and the original `half_rankn_external_seed_valid_r47_v1` helper. It preserves every current-parent change outside the uniquely matched original edit fragments. All 20 inner functions still had the exact historical parent body. Fourteen of the 15 outer functions accepted their original edit fragments directly. The remaining function, `native_f32_nograd_fill_admit_v1`, had already coalesced its identical graph-validation blocks in the alpha-capacity layer: the new guard keeps the existing `bf16_fill_graph` destination instead of reintroducing the removed `reduced_fill_graph` block.

`COMPOSITION.json` records each complete parent identity, each original edit and the sole adjusted branch name. `PATCH_SPEC.json` contains complete current-parent and final functions, complete changed client files, all original recipe identities and 146 complete reused-function identities. The original recipes remain frozen in `highrank_half_complete_source_r47_v1`.

Three client files change: matching `heptatorch/_tensor.py`, canonical `heptatorch/_tensor.py`, and canonical `heptatorch/_rankn.py`. Both current constructor dtype guards already admit Float16 and BFloat16, so those edits are recorded as already present. The matching `_rankn.py` body remains unchanged. The changes route high-rank physical metadata and owned graph queries; all conversion and gradient arithmetic remains native HIA.

This candidate uses the existing shared strided gradient, conversion and accumulation paths. It does not include the seven additional functions from the separate `highrank_half_leaf_gradient_r51_v1` development candidate.

## Executed SOURCE result

The run in `/tmp/heptatorch-475e279a4f75/highrank-native/full35-v1` exited 0 with status `PASS_HIGHRANK_HALF_COMPLETE_INTEGRATED_SOURCE_ONLY`.

| Measure | Integrated candidate |
|---|---:|
| HIA functions | 4,456 |
| Blocks | 44,297 |
| Instructions | 211,418 |
| Original compilation units | 64 |
| Original resource limits | 14 |
| Changed original HIA functions | 35 |
| New HIA helpers | 1 |
| Changed client files | 3 |
| Unchanged client files | 25 |
| Highest native SSA slot | 2,047 |

All original source checks, module dependency checks, native SSA capacity checks and declaration-uniqueness checks passed. Every other existing HIA function and every existing function ABI remained unchanged. The materializer reversed the complete 82-source/28-client result to the exact parent and reread all 110 physical files. It did not execute a compiler, native process, Torch, or the historical bounded source models.

The full SOURCE report has 54,764 bytes and SHA-256 `e2496dc498b44bf5e48b911b5e047404c02b3fd63354606093871807ed42d699`.

## Materialize

Use the current parent's complete assembly and source index, with a fresh separate output:

```sh
python3 -I -S -B tools/current_runtime/highrank_half_complete_integrated_r51_v1/SOURCE.py \
  --base-assembly /absolute/current-parent/candidate \
  --base-index /absolute/current-parent/STATIC_SOURCE_INDEX.json \
  --output /fresh/absolute/highrank-complete
```

The exact current-parent function bodies and reused-function pins must match. The command rejects missing, added, symlinked or modified members of the indexed source/client groups.

## Executed native result and remaining release defect

The actual fresh build completed all 64 compiler processes and one linker process with exit code 0, no reused objects, all original limits, and unchanged indexed inputs. Its 16,756,736-byte native image has SHA-256 `6817142922333e5015f3701d3e76381d75b1a617dae5f44888a37e0f6df73a80`, leaving 20,480 bytes below the original image limit.

The unchanged independent probe from `highrank_half_leaf_gradient_r51_v1/probe_native.py` passed 12 cases for each client: Float16 and BFloat16, ranks 5, 6 and 64, each with dense and empty geometry. Every case completed three backwards with exact gradient bytes and versions 1, 2 and 3. Repeated gradient queries, release and republication of the private gradient, unchanged source/seed bytes, all 72 live-gradient audits, all 24 final audits, native process exit and transport EOF passed. These cases form their own pressure population; they are not substituted for the frozen original196 cases.

The first representative original run selected cases 408–413 and 606–611. Case 408 completed and released successfully. Case 409 wrote its complete observation with an empty strict difference list, but its reverse wrapper-release phase raised native status 9 while releasing the tracked Float16 permute view. Thus only one case was counted complete, despite two observations being written. The run is retained as `FAIL_CURRENT_HOST_ORIGINAL_CASE_EXECUTION`.

An independent replay reproduced the complete first 3,246 request/response frames byte for byte. At that exact state, physical metadata, complete rank-n metadata, the owned-graph type probe and the live audit all succeeded. Releasing the valid view still returned status 9; the subsequent audit again passed. This localizes an atomic release rejection without suppressing or ignoring it. A separate `highrank_half_view_release_r51_v1` successor changes the relevant strict private-row release validator; qualification of that successor requires its own native records.

`NATIVE_EVIDENCE.json` and `NATIVE_EVIDENCE.zlib.b64` retain all 247 files of the executed source, cold-build records, independent native pressure runs, failed representative run, complete wire streams, and diagnostic replay. The encoded archive has 1,387,974 bytes and expands to 9,622,404 bytes. Every whole member has a size and SHA-256 identity. The verifier also binds the current recipe to the executed archived recipe:

```sh
python3 -I -S -B tools/current_runtime/highrank_half_complete_integrated_r51_v1/verify_native_evidence.py
```

The verifier's actual result is `PASS_NATIVE_RECORDS_WITH_OPEN_VIEW_RELEASE`, with 24 passed pressure cases and 72 live-gradient audits. It verifies retained records; it does not execute a native image. Neither the complete original196 population nor full PyTorch compatibility is claimed by this package.
