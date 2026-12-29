# Current4470 SOURCE v4 Query and CPU resource actual records

This is the actual Query child from the complete SOURCE v4 attempt. The Query child passed all four original populations and the current complete 67-case SSA model in its parent's original 180-second, 2 GiB service. The complete SOURCE attempt still failed while collecting the Core child; no SOURCE qualification is granted here.

The raw Query ACTUAL, WAIT4, LAUNCH, INPUTS, RESULT and complete stdout/stderr are included. The full original Query result and four binding records, current binding, whole-SSA report/request/streams, and outer FINAL_REPORT/HANDOFF/artifact inventory are preserved without rewriting their contents. The root agent separately owns the Parent REPORT and 3,968-byte supervisor RECEIPT; this readback intentionally did not reread those files.

## Actual Query populations

- Original seven-reader population: 1,302 controls plus 8 mutations.
- Original unroll population: 202 controls plus 5 mutations.
- Original loop cut: 2,304 concrete controls plus 6 mutations; its original cut scope is retained.
- Original directory population: 338 controls, including 192 successful and 146 trapping paths, plus 6 mutations.
- Current full target SSA: 67 cases, 65,535 descriptors, 256 page tails, 822 byte-reader comparisons, 117 inline-dptr comparisons and 6 semantic mutations.
- Current binding controls: all 12 factory mutations and all 6 current-binding mutations rejected, in their frozen order.

The complete current source contains 4,470 logical functions and the model's actual dependency closure contains 395. The original 38,652-byte callable prefix remains bound; the controller honestly declares its three source-identity edits and does not claim all verifier callables are original.

## Actual resources

The entire systemd-run argv contains exactly one CPUWeight=100 property in the reviewed position. MemoryMax=2147483648 and RuntimeMaxSec=180 remain unchanged. The actual service and all four recorded ancestor CPU quotas are max 100000; the cgroup root record contains no max-file fields. The observed systemd CPU quota is infinity. Query initial/final profiles, model before/after profiles and wait records all identify the same service and child PID.

Query exited zero without parent cancellation after 16.188350102 seconds and 14.056835507 CPU seconds. The shared service reached a 2 GiB memory peak and recorded 158 memory-max events, with zero recorded OOM and OOM-kill events. This pressure observation is preserved; it is not called a Core root-cause diagnosis.

## Verification and remaining transport

VERIFY_QUERY_AND_RESOURCES.js replays deterministic checks over the complete supplied raw files. Its result is an independent records check, not a model rerun. Original H file-info, complete small reads and all version-pinned binary-read receipts are included.

Seven referenced compressed payloads, totaling 3001823 bytes, remain listed in REFERENCED_OUTPUT_CUSTODY.json. This delivery does not claim they were fully transported or independently decoded. Original artifact rows, including their compressed and decoded identities, remain in the complete actual RESULT. The successfully executed models are not rerun by this archive.
