# Integrated activation1063

This candidate adds the frozen native F32 Mish implementation to ownership/layout1056 and repairs the forward history ordering of three existing activations. Its source identity is `272307f55c8176591fa72ab28c6281107c499c5f9272d905faa454c319b30a14`.

The complete source seal has passed. Native compilation and the new candidate's numerical and lifetime qualifications are separate gates. The results table in [RESULTS.md](RESULTS.md) records the observed stage; standalone component results are not transferred to this candidate.

## Native changes

The parent is the entire 1056 source `01c20e8721ed19e1d27f04533df1187d2834b3326a4572aaddaed8c92e3ac566`. All 1056 bodies are accounted for: 1,047 remain byte identical, nine change, and seven functions are added. The resulting count is 1,063; this count describes native helper functions, not PyTorch API coverage.

The four Mish source files are byte identical to the qualified Mish v2 files. They contain its unary and backward dispatchers and five native implementation functions. The original1056 dispatch bodies survive under `mish_previous_unary` and `mish_previous_apply_node`. Five exact membership splices extend saved input, direct gradient, owned contribution, incoming layout, and preserve routing with graph 74. The public command is 3, unary selector 65553.

The additional changes are in `native_f32_tanhshrink`, `native_f32_softsign`, and `native_f32_logsigmoid`. Each now calls the existing native `to_view_refresh` before reading input metadata or allocating output. A failed refresh returns through that function's original failure block, preserving its error. Every original block beginning with `block start` is retained byte for byte. The existing unary dtype admission remains in the preserved dispatch chain.

## Why the refresh must precede allocation

The independently retained same-view v2 diagnostic exercised 24 cases: six each for Tanhshrink, Softsign, LogSigmoid, and the already fixed Mish control. All 18 cases for the first three failed when backward ran on the new target. All six Mish controls passed. The first native error was saved before terminal auditing, so the status 9 failure is distinct from the earlier observer hashing error.

The native `history_order` function reads descriptor offset 632 (word 79), falling back to offset 320 (word 40) when that override is zero. A refreshed public view can acquire a newer history order than its numeric node identifier. Allocating the child first allowed the later refresh to give the parent an order greater than or equal to that child. The old graph was redirected to a private history snapshot, but the new graph was invalid.

The new entry refreshes the view first, allowing subsequent output allocation to establish the required order. This does not alter SavedTensor policy: the tests preserve Torch's distinct behavior for Tanhshrink's saved hidden result and the saved inputs of the other activations. The old target and the new target remain independently checked.

## Complete source and driver inverses

`recover_parent` removes the Mish suffix, restores both previous dispatchers and all five membership splices, and removes exactly the three early refresh entries. It requires complete equality with the fixed 1056 parent. `verify_source(candidate_bytes, bind)` then follows the entire frozen source chain back to original800, checking every bound input again.

The parent metadata is pinned to project `2448f2191b8622f412724e2a32e2b77ba41e128b8332f729beb0a82497b78f37` and contract `7eecdb349c9787085b870d2b1b276f983ad24ac25a4872eb9e550c1251764b75`. The inherited build driver changes only three identity labels; all compilation checks, independent output comparisons, and existing deadlines remain intact.

The source controls retain 77 parent corruptions and add 34 candidate corruptions, including missing refresh, skipped actual refresh, and reversed error routing for each affected forward. Both production inverse readers must reject each corruption. Source checks do not execute a tensor program or establish numerical qualification.

`qualify_mish.py` and `read_mish_record.py` are exact derivations of the frozen Mish producer and reader. Their complete byte inverses are verified. The adaptations bind the actual1063 project, source, function count, and report identities. The full `compare`, `observe`, `check_result`, and `execute` bodies, case source, lifecycle/resource predicates, and original comparison tolerances are unchanged.

## Qualification sequence

The complete pipeline seals this source, runs all 111 source corruption controls, projects all 1,063 functions, and performs two independent cold builds with the original compiler, linker, and generic physical build admission. Both complete ELF bytes and every unit/object byte must agree, with distinct output file identities and no reused objects.

The Mish gate then executes all 2,632 input rows, 1,320 first backwards, 26 lifecycle cases, actual allocation failure and recovery, complete Owner rollback checks, and the original strict reference custody. The pure reader consumes all recorded requests, responses, physical Owners, numerical comparisons, lifecycle/resource predicates, and the complete evidence census. Its replay does not run Torch or the tensor executable.

The other component gates, original 33, mixed 1092, real resource recovery, and same-view 24 use independently bound adapters for this same candidate and its actual cold pair. Their individual completion remains explicit. None of these bounded gates establishes the full PyTorch contract.

Use isolated, unoptimized CPython 3.12 with `-I -S -B` for the seal, source controls, builds, and pure reader. The actual Torch producer uses `-I -B` and the same strict oracle lock as every other process accessing its private reference pool.
