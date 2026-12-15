# Original Saved219 reference36: actual success and complete ROOT closure

Original push [49490207168](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49490207168), attempt 1, job 152354754040, head 674fd69a248df58d82b22681ee6fe54f86a06f8d, completed SUCCESS. The [complete API](original-api.json) and [complete 1,357,059-byte job log](original-job.log) preserve all 17 steps and both finalized artifact identities. No replacement Torch run was used.

## Original observations

All 36 recipes completed: 468 checkpoints, 756 snapshots with 17 fields each, 396 directed four-field relations and 288 Saved events, with zero errors. The original log carries each complete JSONL row with its own byte count and SHA. Concatenating those exact rows gives the [716,190-byte original observations](observations.jsonl), byte-identical to the corresponding compact archive member. The receiver's separate 1,509,513-byte pretty JSON is a derived representation, not the original JSONL.

ROOT executed the unchanged [8,243-byte complete checker](verify-complete-log.js) against the whole original API, log and compact review. Its 21,118-byte full result and all 716,190 original JSONL bytes were exactly equal to the original checker outputs. [ROOT closure](root-closure.json) binds the actual V8 execution and the independent archive replay.

## Complete compact and original-reader replay

The 3,056,862-byte original compact artifact 16857392936 has SHA256 ca468ad8ddb64b40c9cdb26d0f425a73ce3e8b7e7cf8cab7d83ea66947c0eadb. All eight complete base64 parts are linked by [the valid index](zip-carrier-index.json). Concatenate those eight text parts in index order, then decode once. The old three-part truncated transport was rejected and remains recorded in [the complete original review](compact-review.json); its earlier index must not be used for reconstruction.

The original ZIP/TAR read verifies 125 members, 95 regular payloads and 20,969,970 bytes, including every original reference/process record. Directories and links retain their original metadata; links are not materialized. The unchanged original reference reader replays all 23 reference input records.

ROOT separately copied the exact original ZIP into a fresh directory and executed the original transport/replay adapters, changing only one physical root constant in each. Both processes exited 0. Complete original proof, process records, observations, counts and provenance strings were identical; only actual new materialization paths and new physical input metadata differed. The whole adapter inverses, exact commands and SDKs are in [ROOT actual replay](root-actual-replay.json), with the [full reader report](root-reader-result.json) and [full transport report](root-transport-result.json). These actual reports were preserved before the later executor reset removed temporary files.

## Scope

The official code observes real MulBackward SavedVariable state, and explicitly detaches public unpack results to match the declared wire219 contract. This success does not qualify wire220 original TensorImpl identity, autograd metadata restoration, hooks, forward AD or backward execution. Strict coupled native/reference acceptance remains a separate formal workflow.

The compact omits the original wheel and full 12,567-member installed tree. The original 909,569,161-byte primary artifact is represented by its complete API metadata; its body was not downloaded here. Original installation custody succeeded in CI, while local compact replay does not independently recreate that full custody.

Default remains 800 / 15; full contracts remain 0 / 2,590, 0 / 688 and 0 / 17.
