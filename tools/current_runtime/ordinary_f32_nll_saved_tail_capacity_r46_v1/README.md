# Bounded F32 NLL Saved-tail source capsule

This capsule reconstructs the ordered fixed 3e → Next23 → Saved-tail source branch. It depends on the published Next23 namespace, commit `f8fb6f7035416c081594acfeba28bdc816ae8056`, and that namespace's exact fixed 3e parent, commit `35c164a75f5e97e9920a5a6d2776e875879300bc`. Both dependencies are locked by complete membership and byte hashes. Their namespaces must remain siblings of this capsule under `tools/current_runtime`.

The Saved-tail stage replaces three complete NLL constructor tails with three wrappers and one private helper in their existing owner, `scan3920v1_19`. Its modes are no weight, required weight, and optional weight. The existing ordinary F32 input and Long target contracts remain explicit. The helper receives a literal mode only from the three original constructors. The original admission, allocation, forward arithmetic, graph record, Saved writes, subsequent failure checks, and return order are preserved by the whole-function proofs. This capsule does not extend any dtype, rank, geometry, or public operation contract.

## Reconstruct and verify source

From the repository root:

```sh
python3 -I -B -S tools/current_runtime/ordinary_f32_nll_saved_tail_capacity_r46_v1/rebuild.py --output /tmp/r46_nll_saved_tail_source
```

Use a fresh output directory. The verifier checks all 144 fixed-parent public members, restores its 2,113 payload members, and runs its original nine complete ancestor tree inverses. It then verifies the 209-member Next23 namespace, replays all 23 original transformation records and the complete dual-parent guard scope, and restores the exact Next23 source. Finally it reconstructs the Saved-tail source, clients, and complete inverses to both Next23 and fixed 3e.

The resulting Saved-tail source contains 82 source files, 14 unchanged client files, 4,375 functions, 64 compilation units, and 24,034 external calls. All 4,374 original function ABIs and owners remain unchanged. The only new function is the same-owner private Saved-tail helper. All 14 original resource limits, imports, and module dependencies remain in force.

The runner recomputes the three mode proofs from the complete original bodies. An independent typed verifier is extracted as an exact contiguous region from the prior review controller. It checks arbitrary opaque operation results, Saved write/failure ordering, block argument flow, and return values. The whole extraction and runner transformations have explicit inverse records. Full original controller identities are distinguished from their public projections.

The source verification command does not invoke a compiler, linker, native runtime, or Torch.

## Existing cold build evidence and optional reproduction

The historical build for this branch produced all 64 objects and one linked image. Its native image identity is:

- Bytes: 16,773,120.
- SHA-256: `0a6e59d7559db511f33843134781942f7dbee9e84d5aec4c318341bfdda160b3`.
- Headroom under the unchanged 16 MiB image limit: 4,096 bytes.
- Complete link request: 24,034 relocations.
- Measured change relative to fixed 3e: −4,458 bytes of object text and −4,096 bytes of linked image.
- Sixty other whole objects remain byte-identical to fixed 3e.

These measurements cover the whole fixed 3e → Next23 → Saved-tail sequence. They are not added to gains reported for another branch. The independent source/cold review is bound in `INDEPENDENT_REVIEW.json`; its original first review failure and exact repair remain recorded.

For a separately requested source-only build, use a fresh output directory and append `--build-native`. The optional cold function is byte-identical to the published Next23 runner's complete cold function. It preserves the original 65 build processes, fixed tools, compiler inputs, complete link request, all product hashes, and 14 resource limits. It does not execute the linked native program or Torch. Packaging itself performed only fresh source restoration, source verification, and rereading of the existing build products; it did not repeat the cold build.

## History and identity

`HISTORY.json` preserves 17 original H records for this branch, including seven preparation, read-only review, or packaging failures. The first packaging failure retained the original multi-page logs and corrected only the distinction between whole-log size and page length. The second packaging failure retained the complete original controller and renamed diff-position variables that shadowed the unchanged JSON reader. The published Next23 dependency separately retains and verifies its own original history, including five failures. Original failure stderr is retained with only explicitly recorded personal-path replacements. Complete private originals, every controller and stdin repair inverse, original H streams, and exact raw uint64 metadata remain retained privately.

`LOCK.json` fixes every public member's bytes, SHA-256, and mode. `SOURCE_INDEX.json` fixes the parent identities, all reconstructed source/client bytes, stage patch, exact inverse, effect and scope proofs, native image, and every cold product. Public proof JSON omits declared artifact path fields while retaining their original byte lengths and hashes. Public failure projections have their own hashes and are not presented as original private bytes. Private encoded H streams are not embedded in the public capsule.

No new behavior qualification is claimed. The old 3,918-case result is not inherited by this source variant. The capsule does not claim that a cumulative image now fits or that any broader PyTorch subsystem is complete.
