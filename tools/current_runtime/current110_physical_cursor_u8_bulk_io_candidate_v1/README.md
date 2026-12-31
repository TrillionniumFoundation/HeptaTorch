# Physical u8 cursor with bulk Owner journal I/O

The composed HIA Owner module replaces only `owner_inspect_journal_transfer`. All other 34 complete declarations, every runtime aggregate body, all nine header words and the entire descriptor transfer prefix are unchanged. The final 64-byte reply and 5,056-byte scratch transfers use two bounded `buffer.copy_range` operations with explicit read-loan lifetimes. This composes the historical bulk tail with the current u8 physical cursor; it does not inherit the older image's runtime qualification.

## Actual completed checks

The source preparation checked all 110 source members, 4,470 aggregate functions, 44,444 blocks and 210,372 instructions. The composed units have 26,588 imported calls, including 58 in Owners. All 14 original limits remain enforced. The strict active builder keeps the Owner digest check and changes its exact expected digest to the complete new module.

The source model passed 52 entry cases, seven header cases, all 96 truncated request prefixes, the 65,535-descriptor / 256-alias-page case, 13 output/scratch boundaries and both original mutants. All 236 complete buffer captures / 147 unique contents and the complete 149-member capsule are retained. The real model process exited zero, was reaped, and reached both stream EOFs under the original 60 CPU / 90 wall seconds / 1 GiB limits.

The diagnostic build compiled the new Owners provider and linked it with 63 original u8 objects. Both real processes exited zero with complete streams. The complete 64-object stack audit and all 14 limits passed. The image is 16,773,120 bytes, SHA256 `951c2c4c36cd2530b650d775b24971465854ce72ba43639ace2a623ac8422a69`, with 4,096 bytes below the original image cap. This is a two-process diagnostic build; fresh65 and both original3043 clients are still pending.

Root read all 39 complete Git payloads, checked all six full controller inverses / 65 edits in both directions, compared all 35 Owner declarations and the unchanged model VM/helpers, and checked actual process records and complete model archive transport. Root did not rerun the model or native binary in this publication review.

## Remaining integration

The v4 preparation updates the active builder only. The mirrored builder in `source82/tools/current_runtime/build.py` still carries the previous strict Owner digest; the v5 integration must update that exact literal as well before the original formal pipeline can run. All three preceding source-only refusals and the complete v4 outputs remain preserved. Full fixed replay, complete native-capsule transport and the independent full machine/readback evidence follow in separate completed deliveries.

Production registry counts, original qualification selectors and all 2,590 native / 688 derivative / 17 full-subsystem targets remain unchanged. No cross-run wall-time speedup or full PyTorch rewrite completion is claimed.
