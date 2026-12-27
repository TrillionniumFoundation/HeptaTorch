# Generic no-grad fill for owned ToCopy tensors

This source increment adds the existing scalar-word route for F16 and four FP8 formats, and the separate two-lane complex route for C64/C128, after the published half/complex source assembly. It preserves the frozen BF16/C32 implementation and every client file.

## Apply

Run the command in DECLARED_CLI.json with Python isolation flags, a fresh output directory, and an external 180-second / 2-GiB limit. The parent is the complete output of half_complex_source_draft_r47_v1 at commit 118572120c06573da1cf5ae06023ca547aa8c72b. Supply its assembly directory and STATIC_SOURCE_INDEX.json directly. The complex index's counts object is consumed without rewriting that index. Legacy flat counts remain supported; contradictory duplicate counts fail. SOURCE_ENTRY_REVISION.json records the complete unexecuted original entry, revised entry, and exact reversible edits.

The entry binds every source and client file to the parent index, loads the original 18,797-byte builder from that assembly, and checks the original 64 units and fourteen limits before and after. It changes exactly three HIA bodies and relocates one existing function without changing its ABI. All five changed source files and the unchanged 28 client files are retained in a complete, lossless forward/reverse archive.

## Implementation

The scalar selector adds only dtype 5 and 14 through 17 for low-rank, tracked, plain ToCopy nodes in no-grad mode. It requires the complete normalization graph result 2 and the existing Owner audit and clean state. The raw-word writer rejects oversized FP8 words and preflights every physical element before any write, after the existing version check.

C64/C128 retain their existing opcode 3 / suboperation 60124 interface. Their new tracked branch validates the complete graph and Owner state, checks the full physical element extent, and writes two 4-byte or two 8-byte lanes. The original scalar converter and its width-at-most-eight store remain unchanged. complex_fill_v1 moves from silu_inplace_f32_forward_v1 to resize_inplace_storage_v1; the sole existing caller keeps the same ABI. Complete exports, imports, and ownership are checked by the original builder. No new function is introduced. The aggregate delta is 19 blocks and 123 instructions.

## Evidence and remaining execution

The complete delivered JavaScript interpreter was independently replayed by the root agent. The full saved result reproduced: 57,600 selector states, 314 writer and rejection cases, all 1,024 FP8 raw byte inputs, eight old complex observable comparisons and four wide-lane controls. Complete data bytes, untouched regions and version writes are compared. Graph and Owner results are explicit model inputs; public dispatch and transaction rollback are outside this model.

Python execution, the original full-source gate, all 64 object builds plus linking, the native image and stack limits, and the unchanged original 318-case comparison have not executed for this candidate. No previous image's qualification or match count is assigned to it. Source entry revision and model replay do not change the original half18 result of 158/318.
