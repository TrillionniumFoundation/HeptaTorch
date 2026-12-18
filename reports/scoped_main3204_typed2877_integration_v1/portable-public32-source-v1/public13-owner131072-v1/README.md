# Public opcode 32 fixtures with the original Owner initialization

These 13 fresh source-execution cases use the corrected 2b7bf0b3 HIA aggregate published in commit 955c895286e602fabd3b1347917f652c273960e8. They begin with the unchanged original owners.hepta initialization: 64 slots and a 131072-byte pool. The complete initial state is 305808 bytes; complete-initial-owner.json encodes every byte, including exact zero runs.

The corpus contains 8 successful cases and 5 selected-domain refusals. It covers F32 rank 5, F64 rank 64, left and right vectors, zero K, empty rows, zero batch, the same input handle, and refusals for K mismatch, batch mismatch, work limit, output count and empty dense-stride overflow. Refusals in this newly selected domain have shape status 2. Existing unselected paths have a separate fallback corpus that is not included here.

## Native replay inputs

Start the unchanged native Owner through the original empty HTORCH03 public frame in empty-initialization.json. Do not inject a model-generated Owner state. Each cases/*.json file contains its complete recipe and report.complete_public_histories. Replay those client request_hex frames in order and compare each complete response_hex. The frames include original public input creation, the target public opcode 32, value readback, drops and stale-handle checks.

There are 100 client frames and 113 recorded source entry attempts. The additional 13 attempts are the original transaction's first-input create147 capacity failure and retry, once per case. They are internal attempts, not extra client requests, and are not target matmul allocation retries. Each case retains the complete clone/trial state deltas for every attempt.

The independent evidence reader reconstructs 283 complete state boundaries, checks all 100 request/response pairs and 113 attempts, checks 57 Owner observation phases and compares 22 numerical values with the independent reference. Every case and every readback receipt was read in full from its frozen GitHub blob.

## Files and provenance

fixtures-index.json maps every case and its readback receipt to exact blob, byte count and SHA-256. manifest.json preserves the original complete manifest. evidence-readback.js is the exact reader used for this corpus; reader-provenance.json contains its complete parent, all 14 edits and both whole-source inverse proofs. The source model, transaction session, Owner observer, numerical reference and state-delta encoder are pinned by the manifest and the preceding source package.

The 2920-function hosted model-map identity uses this exact expression:

    identity(JSON.stringify(Object.entries(defs).sort((a,b)=>a[0].localeCompare(b[0]))))

This is an array of full [name, body] entries in the hosted runtime's localeCompare order, encoded as compact JSON with no trailing newline. It is not an ASCII-sorted map.

## Qualification

These artifacts are complete source-execution witnesses and native replay inputs. They do not report a new native ELF execution, Python/Torch execution, current3204 integration, full PyTorch coverage or all-blocker closure. The separate native build and replay must execute this exact target and these public inputs before native qualification can change. Earlier 524288-pool probes remain separately identified historical source evidence.
