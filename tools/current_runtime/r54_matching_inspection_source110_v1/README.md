# Matching client v2: complete 110 source materialization

The exact 199,341-byte client v2 is now materialized with all 110 source files in a new create-only H directory. Actual job `1a2c5c3b8cd-49c7-1e675` succeeded with exit zero, durable complete stdout/stderr, and no timeout. The original 15 CPU / 30 alarm / 35 outer seconds and 256 MiB limit were retained.

The production patch avoids redundant whole-owner inspection only at exact successful, clean mode-4 or mode-6 boundaries. Failed, nested and direct-probe paths invalidate that state. Its 58 local checks and 20 independent production-class/wire-parser checks are retained in [client v2](../r54_c8fd_graph_inspection_client_v2/).

## Complete input and output relation

The actual report verifies 113 original inputs, 226 derivation reads and 339 complete runtime input reads. All 120 payload files were checked against frozen complete hashes before any directory creation. All 110 source files total 32,996,973 bytes: only matching `client14/heptatorch/_tensor.py` changes; the other 109 members are byte-identical. The three additional actual records yield a closed 123-file output tree. Forty-three Python members passed syntax checks.

All files were created with exclusive writes, completely read back, and fsynced before Linux `RENAME_NOREPLACE` publication. Existing source directories were not overwritten. The independent root check replays the entire 1,975,660-byte original-launch inverse, preserving every original launch field except source arguments, stdin and the unique job identity.

## Actual evidence and next gates

The whole 436,203-byte actual report and all seven original MCP pages are preserved, along with the actual handoff and complete new SOURCE and ORIGIN indexes. Both indexes exactly match their independently frozen prepared bytes. Root reconciles all 120 outputs and every one of the 339 input reads.

SOURCE admission, fresh cold build/binding, original32, original3043 and full PyTorch qualification remain unbound. This step establishes the new complete source input directory; it does not inherit the earlier c8fd qualification or establish native speedup.
