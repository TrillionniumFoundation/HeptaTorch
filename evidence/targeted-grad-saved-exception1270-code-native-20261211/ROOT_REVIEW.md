# Root review: intermediate-target propagation and Saved-error state

This increment publishes the complete bounded HIA implementation at source `caff4abb69f47397c25aefb282c20825405237261822d2ea79efe329581b474b`, its actual validation records and the original four failing cases. It extends the already published single-Owner source `5bc91c0cf280169c5207b4012ee1cc6bc24f0b6b891b9f76d978e8c4e4a2a05b` through `7de196e60408d26c27d38dc4effeb9d4f84872e7088c6189e564a0df170029d8`.

## Behavior implemented

The intermediate-target layer propagates private gradients for one output and one or two requested F32 targets. Propagation stops at a requested intermediate when no other requested ancestor needs that edge. Saved validation and release follow the executed nodes. Each returned slot owns one reference, including duplicate handles.

The Saved-error layer preserves an executed prefix only for the observed, narrowly admitted case: one complete 96-byte command-142 request, flags zero, retain_graph false, actual consumption of a Saved token, an original SavedVersion or SavedFreed error (6 or 10), successful scratch/result cleanup, and the original state-header guard. The actual Saved-token fields are at 280/288/296; private held-node fields 264/272 are not accepted as that evidence. The private reply marker is cleared before every attempt and allocation retry. Ordinary errors keep whole-Owner rollback and the original 32-byte error response.

Complete before/after bodies and suffix inverses restore the entire parent aggregates, including bytes outside functions. Original owners/build/entry support and the executed observer changes are included with whole-file inverses.

## Actual results on this source

| Gate | Actual result |
| --- | --- |
| Source a0f3 and physical compiler a134 | Original parser, all-function SSA, the 16-parameter ceiling and all 25 physical units passed. |
| Original V9 intermediate-target census | Its actual completed report preserves four semantic failures, at cases 49/99/149/249. Exit zero alone is not interpreted as a semantic pass. |
| Saved-error boundary a17f | 106 fixed HIA controls passed, including all four failing sequences, stale marks, insufficient reply space, mixed/multiple requests, ordinary rollback and duplicate-result cleanup. |
| Original V10 matrix a1b5 | 250 cases / 1,000 rounds: 600 numerical comparisons, 200 original exception comparisons and 200 explicit retained-intermediate unsupported rejections. All passed their stated predicates; unsupported rejections are not reference equivalence. |
| Independent cold build a2fb | All 25 objects compiled afresh, compared completely against the compiler-stage objects, then linked with the original stack, resource and timeout gates. No previous object was reused. |
| Real native replay a3f3 | 250 native processes exited zero. All 12,854 frames (8,604 model requests plus 4,250 initialization requests) matched the full expected response and complete before/committed Owner bytes. 406 ordinary errors rolled back; four Saved-error cases committed their validated prefix. |

The cold/native ELF SHA256 is `670de724394902849360f2c846db0d7196678aadf71a00605fdb98ca1f425472`. The native replay used the actual machine-code executable and did not run Torch or the HIA interpreter. It performed no native process-memory writes. Each stage includes its own actual H terminal and complete stdout/stderr records. The native report SHA256 is `f8f0119ff470c0d38f3d43246e79f0dc6f9fc0cc626db6dedb8dc794c0c50cc5`.

The fixed 250-reference JSONL remains byte-identical. Its five unobserved fields (is_view, base_is_none, is_leaf, storage_bytes and physical_hex) remain outside direct reference comparison. Complete native Owner comparison is against the actual HIA model within that published reference scope.

## Publication verification and exact archive scope

Root independently read and verified all 172 original payloads: 75 implementation files and 97 evidence files, totaling 12,586,820 UTF-8 bytes. Every full byte string, mode, SHA256 and Git blob SHA1 matched the original manifest. The frozen original tree description is 13,418,330 bytes with SHA256 `7974440fcf22b6b759a62113bea5575160f5c7a9f357a1e81a057677dc6c6812`; the original manifest is 144,266 bytes with SHA256 `839f0a94db99a5150114ab95e0c083fe2c14bf1bc6a631554ef0cc704a592429`.

The package job `1a26675c824-10ced-a57a` actually succeeded with exit zero and complete durable 818-byte stdout / zero-byte stderr. Its original terminal and output text, original manifest and original package report are included beside this review. Publication preparation reran no compiler, model, native or reference gate.

The selected CAS physically restored and checked all 664 declared originals (9,068,796 bytes, 222 unique objects) from the four original failures, all 106 boundaries and the causal diagnosis. All 250 current model case reports and all 250 native case reports were rehashed. The full per-frame collections, large native input map, compiler objects and ELF bytes are still outside this small increment; their actual host identities and the omission list are preserved in the packet. This increment is not a complete offline archive of every native frame.

## Remaining qualification

This candidate has one actual cold build and bounded real-native evidence. Its whole-800 source seal, two-cold qualification, retained-intermediate successor, retain_graph=True Saved-error poststate domain and complete API/system contracts require their own same-source results. Results from other aggregates do not transfer here.

The repository's full PyTorch target remains 2,590 native declarations, 688 derivative declarations and 17 complete system contracts, with zero complete declarations/contracts closed. The 1,270 internal HIA functions measure source size only.
