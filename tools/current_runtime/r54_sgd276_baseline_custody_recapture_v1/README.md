# Complete SGD baseline archive custody recapture

The existing **7,316,948-byte** baseline archive now has complete fresh read-only custody at both the original desktop source and the committed ai395 target. Complete byte replay records exact equality and SHA-256 `0e529b17dadfc100c60bd91c21ded7212f4670366e2b5e2336feeaa23d0fcc99`. Both file versions and modes remain unchanged.

## Complete evidence

This package contains all **138 original files / 20,309,717 bytes** listed in [AGENT_LEDGER.json](AGENT_LEDGER.json), including **116 original MCP receipt pages**, all **232 read attempts**, and the complete **112-chunk comparison** for each endpoint. The two failed SSH reads remain verbatim alongside their successful retries with identical arguments. Root has read back every listed Git blob in full and checked its Git SHA-1, SHA-256, size and complete manifest links before publication.

- [FULL_GIT_REPLAY_REPORT.json](FULL_GIT_REPLAY_REPORT.json) records complete source/target byte replay.
- [ALL232_H_CALL_ATTEMPTS.json](ALL232_H_CALL_ATTEMPTS.json) indexes every fresh read attempt and original receipt.
- [ALL112_CHUNK_BYTE_COMPARISONS.json](ALL112_CHUNK_BYTE_COMPARISONS.json) covers every byte at both endpoints.
- [RECOVERED_READ_ERRORS.json](RECOVERED_READ_ERRORS.json) preserves both failures and exact-request recovery.
- [ROOT_PUBLICATION_REVIEW.json](ROOT_PUBLICATION_REVIEW.json) records whole-blob publication and manifest checks.

## Historical evidence gap

The prior transfer completed before the exec runtime reset, but its final 56-file archival index and complete original 350-attempt index were lost from volatile state. Surviving original commit responses, intermediate ledgers and transport sources remain unchanged in `historical/`. The new 232 read attempts establish current byte custody; they do not reconstruct missing older receipts. [HISTORICAL_SCOPE_AND_RUNTIME_RESET.json](HISTORICAL_SCOPE_AND_RUNTIME_RESET.json) preserves this distinction explicitly.

This recapture performs no upload, commit or process launch on H and does not rerun the native workload. The [separate original276 actual qualification and complete captures](../r54_c8fd_original276_actual_v1/README.md) retain current SGD **112/112**, lifecycle **52/52**, and historical baseline **8/112** with its original failures. Full optimizer qualification, current original3043 integration, and whole-project **HOLD** remain open.
