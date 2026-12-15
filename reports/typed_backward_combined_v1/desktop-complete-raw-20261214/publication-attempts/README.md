# Immutable GitHub publication readback history

All requests target the exact archive published at commit `529a10dd49175e286e8d08b01a5d3ddae76751bb`. None executes or modifies the runtime, native gate or frozen test.

Attempt v1 (`1a278ad2e27-10ced-1cb36`) reconciled as `launch_unknown`. Its original request was fenced with the exact request digest using the supported `retire_unobserved` operation. Its historical execution outcome remains unknown. The fence does not claim historical quiescence or revert business effects. The original request is never replayed.

Attempt v2 (`1a278b0e627-10ced-1cb67`) was authoritatively launched and then failed with exit 1. The complete durable stderr is retained: the second 6,291,456-byte fragment raised `IncompleteRead` after 6,057,536 bytes, with 233,920 still expected. The complete manifest, helper and first fragment had been written; no overall readback report or reassembly PASS was produced. It was not a native runtime failure, and it is not relabeled success.

A bounded HTTP probe confirmed that the exact published fragment supports byte ranges: HTTP 206 and `Content-Range: bytes 0-0/6291456`. New attempt v3 (`1a278bbf953-10ced-1cc0f`) uses a different output directory, refetches all producers and every archive byte from the exact committed URLs in 524,288-byte ranges, and retains every unsuccessful transport attempt. It still requires the complete fragment hashes, Git object identities, exact original helper bytes, an actual helper execution, the whole archive SHA-256 and byte-for-byte equality with the original desktop archive. Its launch is recorded here. It subsequently completed with authoritative exit 0, complete durable streams, and exact whole-archive equality. The new terminal report and all 32 range receipts, including both retained unsuccessful transport attempts, are in `../publication-readback-v3`. The v1 unknown and v2 failed outcomes above remain unchanged.

The prior successful all-4,681-member archive verification remains in the parent directory. Archive verification and the incomplete desktop five-entry matrix remain separate conclusions.
