# Bounded Git publisher independent SOURCE review

The complete candidate publish.js (bd99b1b38c8b248e9603256def81f1db52a5b2e9) is unchanged. This review found no confirmed blocker within the requested SOURCE and explicit NON_NATIVE API boundary.

The independent source review checks the complete 2,794-byte original helper, the unchanged 6,170-byte embedded tree helper, complete request/commit/ref sequencing, and the saved Cold tree proof. It reconstructs the complete 928,046-byte proof only from its two existing parts. All 43 new files, 14 complete affected nodes, and 1,529 unchanged entries/subtrees agree. Unvisited subtrees are preserved through identical Git tree identities. This is not a flat recursive listing. The prior publication's missing original post-ref response remains unrecovered.

The controls invoke the actual publisher function with in-memory fake tools only. All 25 scenarios and 169 assertions pass: normal addition/modification; 130 rows in original 128+2 batches; wrong/missing beforeimages; unexpected sibling modification, deletion or addition; missing afterimage; wrong commit parent/tree or multiple parents; pre-CAS, CAS and post-CAS ref conflicts; UNKNOWN tree/commit/ref outcomes; null tool throw; truncated nodes; missing identityCode; wrong parent tree; and duplicate invocations after success and UNKNOWN. Failures never advance local Root head/tree. Successful advancement occurs after the complete final ref readback. No actual Git publication, remote ref mutation, native execution, original log or payload read occurred.

The original helper still obtains its identity implementation from state.get("identityCode"). The exact verified 2,494-byte source must be seeded by the caller. The explicit missing-dependency control rejects with zero tree writes. state.get/set remain synchronous trusted host primitives; arbitrary failures of that host storage primitive were outside this requested review.

The independent reviewer records 5,248 checks. A fresh read of all 19 fixed full inputs (3,103,539 bytes) produces 44 replay checks, an identical 516,473-byte source result, the identical complete saved-tree proof, and the identical 31,814-byte deterministic control projection. The 568,671-byte complete replay result is stable. All full original and fresh error stacks are separately preserved; cross-invocation stack byte equality is not claimed.

## Replay

Read replay-input.json and replay.js in full and verify their complete byte/SHA256/Git identities. Evaluate the named function expression and call:

    replayBoundedPublisherIndependentPeer(input, readBlobWholePin, captureCompleteRaw)

readBlobWholePin(pin, label) returns the complete immutable raw string for the exact {blob_sha, bytes, sha256} pin. It must not fetch a logical aggregate listed as uncreated. captureCompleteRaw(label, raw) must retain the entire string before comparisons. The replay reserves source/check slots before asynchronous reads; read completion order does not affect output order.

Compare the returned JSON.stringify(result, null, 2) + "\n" against complete-fresh-result.json. Fresh full control outputs are emitted separately through captureCompleteRaw. Both original and fresh 1.5 MB control captures use their exact ordered two-piece manifests, preserving every fake request, response, throw and observed state write.

This package contains reports and replay sources only. Root remains the sole publisher of branch refs.
