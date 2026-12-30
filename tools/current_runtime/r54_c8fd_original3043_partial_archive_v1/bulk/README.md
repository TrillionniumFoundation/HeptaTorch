# Complete failed original3043 archive: bounded transfer

The original timed-out run remains unqualified. Its complete remote archive is fixed at 137,235,763 bytes across 2,979 transport pages and 262 exact payload parts.

Current durable transfer: **36 complete pages**, **3 full payload parts**, and **1658880 decoded payload bytes** including the exact retained partial next part. Every raw MCP page-batch response, complete part and partial-part checkpoint is preserved. The current checkpoint references its predecessor and all newly verified blobs.

The transfer is incomplete. The complete 137,235,763-byte aggregate hash has not yet been recomputed locally; full archive reconstruction and full3043 numerical qualification are not claimed. `LATEST_CHECKPOINT.json` is the exact resume identity. The bounded reader reconstructs one original 524,288-byte part at a time and retains the original page version/pin checks.
