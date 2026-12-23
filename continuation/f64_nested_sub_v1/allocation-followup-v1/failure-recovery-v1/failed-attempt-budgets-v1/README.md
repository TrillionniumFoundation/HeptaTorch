# Allocation recovery failed-attempt budget correction

This isolated successor preserves the original read-only recovery target, selected roles, three required reports, authentication and redirect rules. It changes only resource accounting and controlled self-tests. It does not rerun allocation, compilation, or any native experiment.

## Complete changes

The Python reader has fifteen sequential literal edits affecting only RangeFile, selected_members, selftest, and main. Eleven other complete definitions are byte-identical. The runtime input changes only program_identity. The workflow changes three SHA256 literals. Complete before, after, sequential offsets, and full inverses are in complete-forward-inverse.json.

An eligible selected ZIP member reserves its declared uncompressed size before ZipFile.open. A CRC, read, or save failure consumes that reservation. Completed selected bytes count only complete saved bodies. Member metadata, refusal, failure, and attempt/completion counters remain separate. The original 16 MiB/member and 64 MiB selected limits and three mandatory reports are unchanged.

Each HTTP range reserves its requested body length plus the existing one-byte overlong-response probe before invoking the fetch function. Failed requests consume this reservation and a request slot; the same failed range is not retried. The original 128 MiB total, 32 MiB single-read, and 256 request limits remain unchanged. Confirmed complete responses alone contribute to the existing transferred byte and successful range fields. Requested/reserved/attempted values are explicitly separate from actual successful transfer facts.

## Controlled execution still pending

The original self-tests are retained. One additional control uses an actual DEFLATED ZIP whose first member has a deliberately invalid CRC, verifies the next member is not opened when it exceeds the remaining reservation, and verifies a smaller later member is fully saved. A second group injects failing fetches and checks nonrefundable byte/request reservations, no repeated failed range, and the length-plus-one bound.

These Python controls have not run in the authoring environment. The saved JavaScript constructor was actually reexecuted from saved program and input bytes: all 107 finite checks passed, the complete 189950-byte return was identical, and all three whole output files matched their saved identities. No HTTP, ZIP self-test, native, or Torch execution is claimed.

## Replay

Load fixed-input.json as I. Load its three before files into B keyed by blob_sha. Execute deriveAllocationFailedAttemptBudgets(I, B, H) from derive-failed-attempt-budgets.js, where H.identity returns Git blob SHA1, UTF-8 byte length, and SHA256. Serialize the return with JSON.stringify(result, null, 2) plus a newline and compare the entire body with complete-forward-inverse.json.

The prior successful 206 record of 13,832,806 transferred bytes and the original allocation failure are preserved. Any later addition of exact optional selectors is a separate reviewed input/workflow successor.
