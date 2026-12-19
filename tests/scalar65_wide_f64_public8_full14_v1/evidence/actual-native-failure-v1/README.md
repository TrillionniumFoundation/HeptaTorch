# Preserved first full14 public8 native failure

All eight cases ran in the frozen b795bfe9 native image. Each creates a genuine F64 view successfully, then the ordinary opcode 90 requires-grad request returns status 5. This precedes every Tensor snapshot, optimizer creation and optimizer STEP. The driver exits 1; all eight children exit 0 after releasing the three temporary handles, with complete stdout EOF and empty stderr EOF.

The successful-frame ledger contains 72 pairs. Complete raw streams contain 80 pairs, including the eight refused opcode 90 requests. The readback checks each raw pair and every successful ledger entry; it does not discard failed frames. No strict numeric comparison has run and no full14 qualification is claimed.

The complete archive contains 87 pinned original files plus its manifest: all 24 frozen source files, the full fixed reference, every original native report/traffic file, the actual source-check results and the original request/start/terminal records. recover.py independently verifies compressed CRC/EOF and SHA, raw tar SHA, all 88 members with modes, all eight case reports, all 80 public frame pairs and exact failure/cleanup semantics. The executable and aggregate bytes are pinned but not embedded in this archive.

The original twelve-field public8 PASS is separate. Its expectations, the fixed eight cases and the complete Torch reference are unchanged. This packet preserves a real API failure; it does not infer success from a child exit code or substitute public fields for the original Owner/lifetime or original35 gates.
