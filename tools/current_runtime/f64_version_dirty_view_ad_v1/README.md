# Bounded F64 view rebasing after a Version change

This increment creates the first real backward edge for a previously unrecorded F64 view whose shared Version changed before its dense leaf base enabled gradients. The recovered projected source is 11,870,837 bytes / `9d92c0cac5bd623aec3ce4d3b829942897205ba1d8f1be5505727d394d833420`; the full aggregate is 13,011,816 bytes / `15bc4a35d24399088c61eb30e0171a82d9cbf457569a04213b5ce483348293b8`. Both complete sources were reconstructed and inverted byte for byte.

## Fresh physical qualification

A new, independent recovery execution has now passed all 403 frozen cases on its own freshly compiled image: 32 new Version-dirty-view cases and all 371 prior cases (260 frontend/leaf/shape, 52 F64 lifecycle, 16 strided, 9 binary, 8 permutation, 22 scan lifecycle, and 4 frozen reconstructed F64 controls). All test sources, assertions, and the independent 32-case expectation matrix are unchanged. The native image is 13,783,040 bytes / `5d25cb752a79546922214610374bc25e43c2cc57b12ab6560735f56898efb19b`. All 32 compiler/linker processes exited successfully under the original 120/1200-second limits; no object reuse was used.

The C parent runtime/full aggregate, all 31 units, parser, and manifest were restored byte for byte. A new C admission report explicitly records that the old C report itself was not restored. The successor source admission is 30,970 bytes / `25b50cf2f6adc165361b8f7bfd84b6dadd2a99230e9040430e88dde1d682d942`. The fresh combined report is 10,412 bytes / `f0c3ef284c53b8f94572c52de27efb8274382e4766c94a8af2be3ebcbfc01413`.

Twelve complete stage archives contain the new parent admission, successor admission, cold build, combined execution, and all eight per-suite executions. Every archive member, mode, byte count, hash, and population was reread before publication. Archive member occurrences overlap where the combined archive also retains the per-suite raw outputs. They are not additional tests. `verify_physical_archives.py --repository <checkout>` checks every published file and decodes and verifies every complete original archive without executing native code.

This new physical result does not change the unknown outcome of the old 371-case process. The historical 32-case terminal observations and missing-custody disclosure below remain separate. The equal image hash alone is not used to transfer any physical qualification.

## Evidence status after the executor restart

The original cold build completed all 32 compiler/linker processes. The resulting image `5d25cb752a79546922214610374bc25e43c2cc57b12ab6560735f56898efb19b` completed the frozen new matrix with 32/32 PASS. Complete cached terminal SDK observations are preserved under `evidence/primary-offline-cached-v1`.

The executor then restarted and cleared `/run`. The full original image, source-admission report, raw process frames, and archives for that physical run were lost. The subsequently launched 371-case old regression run has an unknown outcome: its terminal report was never retrieved. Cached terminal observations are not complete physical custody. This package does not claim those 371 cases passed, does not replay the unknown run, and transfers no old physical qualification to a new execution.

The HIA source, source preparer, 32-case checker, and independent expected matrix were recovered with their recorded exact hashes. `recover_source.py` is a new recovery tool, not the lost original generator. It requires both complete target source hashes before writing its delta. Fresh source admission, native compilation, and numerical execution require their own physical identities and complete evidence; the new qualification above supplies those records separately.

## Source changes and boundaries

Eight existing functions change: `to_view_refresh`, `binary`, `reduce`, `backward_command`, `retained_enable`, `publicinspect_lookup_v1`, `matmul`, and `unifiedhalf2876_previous_command_argument`. One helper, `f64dirtyview_candidate_v1`, is added. Complete old/new bodies, byte counts, and hashes are in `source/inverses` and `source/source-change.json`.

The candidate requires an unrecorded flag-1 F64 view, rank at most 4, at most 256 logical elements, a live earlier dense tracked leaf base, a strictly older stored Version snapshot, and every logical view address to belong to its base. Explicit independent flag-3 view leaves are excluded. It uses the existing history recorder with operation 44 and updates the existing Version snapshot when the view is observed or consumed. The entire `to_view_sync_requires` body is unchanged.

The sum command performs argument validation before entering `reduce`. Its additional refresh precedes the original `f64ad_node_valid` predicate; the predicate and all other command branches remain intact.

The profile has 3,950 full functions, 3,746 projected functions, and 31 units. `dtype_backward_admit` moves unchanged from unit 04 to unit 05 to retain the original 256-signature limit. The original admission recorded 32,363 external calls out of 32,768. All 14 compiler/linker/stack limits remain unchanged. The HIA implementation contains no Python or NumPy tensor-arithmetic fallback.

Real native PyTorch observations distinguish Version-dirty views from unmutated late-enabled views. An unmutated pre-existing view can report `requires_grad=True` while remaining a leaf without a backward function or incoming accumulation edge. The earlier eager-attachment hypothesis was superseded. This increment covers only the Version-dirty first rebase. Unmutated empty-edge arithmetic, explicit independent late view leaves, and later disabled-base edge behavior remain separate work. The matmul refresh supports later composition with the independent matmul-view delta; this C-based package does not claim matmul numerical coverage.

The new matrix checks three view routes, coordinate Jacobians, direct backward and sum without prior metadata inspection, retained and repeated gradients, Saved-version refusal, same-frame rollback, freed graphs, overlap, empty/scalar layouts, a base toggle before first view inspection, and the unchanged 257-element refusal.

## Reproduction

Provide a fully restored C parent candidate containing runtime/full aggregate, manifest, source report, parser, and all 31 units. Its projected/full hashes must be `926250861e2ee4ec96d0abd0ec469e83229fd713c7d088dd06599d9ce015f4b8` / `d1caba58814172741d56c96c827c67a840384fe3e3ce3e68a91db5b553c0f55e`.

```sh
python3 -I -S -B prepare.py --basis "$PARENT_C" --delta source --output "$NEW_SOURCE"
```

The included original `build.py` takes the new source-report SHA256, a fresh output directory, and explicit original compiler-basis/tool-repository inputs. Keep its original 120-second per-tool and 1,200-second phase budgets. The included archive supervisor captures every output and checks all members, including on failure.

```sh
python3 -I -S -B check_native.py --repository "$FROZEN_TEST_REPOSITORY" --binary "$NEW_NATIVE" --sha256 "$NEW_NATIVE_SHA256" --runtime-source "$NEW_SOURCE/runtime.hepta" --output "$NEW_32_OUTPUT"
```

The checker is 10,667 bytes / `a4ee284a5b10a77ccd3f9fd33ebfc2877fa99413e47df35b3761e421713cbb33`. Its expected matrix is 36,396 bytes / `f92d062ca11ac358efbafca953a723d213b2e8fe36b46ca4013b7efe41935277`. Retain the original assertions, all request/response frames, process exits, and source identities. This bounded increment does not qualify the full PyTorch rewrite.
