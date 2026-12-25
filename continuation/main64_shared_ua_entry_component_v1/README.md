# Shared UA entry SOURCE component

This component replaces six duplicated unit28 entry bodies with six ABI-preserving wrappers and one shared function. It is a finite SOURCE transformation and static review. It has not been compiled, linked, executed by CPython, or run through a native numerical population.

## Exact source boundary

The before unit is the final closed-round unit 1aaea8fc61746f8760f072187842b2327e784167, 534,988 bytes, SHA256 908463374408bd81a10629dde4d50f99b5f0c1ce1ba1ccd8461397b73ab33a84. Parent derivation 95b03b4f02a44e0391c9aee8c27d1da25717dd33 binds this exact source. The old actual observer happened to use the same unit bytes; the candidate is bound to the final source directly.

The six names are adam_scalar64_ua_entry, adam_scalar65_ua_entry, adam_scalar66_ua_entry, adam_scalar67_ua_entry, publicinspect_ua_entry_v1 and publicstorage_ua_entry_v1. Their original readbuf, mutbuf, mutbuf, mutbuf -> u32 signatures, effects and entry b0 are unchanged. All other 88 complete definitions and all 94 original ABI headers are byte-identical.

The helper shared_ua_entry_dispatch_v1 takes the same four buffers plus a u64 mode and returns u32. Modes 0–5 correspond to the six names above. Each wrapper contains only its mode constant, helper call and scalar return.

The original builder requires every core definition in exports. The original 94 names and relative order are preserved; the new internal HIA symbol is appended. No Python/public operator registry entry is added.

## Signature capacity

The original 94 definitions plus 162 imports already fill 256 signatures. The complete unit contains so_saved_live only in its unused external declaration, with no call or re-export. Only this declaration is removed. Its complete owner numeric_capacity_partition_r40_v1, implementation and export are unchanged.

The same owner still supplies three unchanged imports: native_softmin_protocol_public_count, rankn_as_strided_vjp_nonoverlap and ranknmmad3128_gradient. Their complete signatures match the whole owner unit. The dependency edge remains.

The candidate has 95 definitions, 161 imports, 256 signatures and 95 exports. No cap is changed.

## Full semantic correspondence

The original six bodies differ only in their header and three hook calls:

| Mode | Frame validation | Typed dispatch | Optimizer |
| --- | --- | --- | --- |
| 0 | adam_scalar64_frame_valid | typed_command | owned_optimizer_command, 6 args |
| 1 | adam_scalar65_frame_valid | typed_command | adam_scalar65_optimizer_command, 7 args |
| 2 | adam_scalar66_frame_valid | typed_command | adam_scalar66_optimizer_command, 7 args |
| 3 | adam_scalar67_frame_valid | typed_command | adam_scalar67_optimizer_command, 7 args |
| 4 | frame_valid | publicinspect_typed_dispatch_v1 | owned_optimizer_command, 6 args |
| 5 | frame_valid | publicstorage_typed_dispatch_v1 | owned_optimizer_command, 6 args |

The seventh optimizer argument is the original scratch buffer; it is preserved only for modes 1–3. Frame dispatch remains after the original output-length refusal and reply_error(out,0), before state reset. Typed and optimizer dispatch remain inside original b23/b27, after their unchanged opcode admission and record-address arithmetic.

One scalar mode is threaded through original edges. Added selector operations are only u64 constants and compare.eq. No allocation, ownership transfer, loan, buffer mutation or numerical operation is added by a selector.

The specializer evaluates only those new selectors, follows actual mode branches, substitutes private block parameters, inlines private blocks and erases the extra mode. For all six modes, the entire resulting 52-block function equals its original bytes. This is structural proof over the six existing entry choices, not new numerical or protocol cases.

The original u32 return domain is explicit. The old transparent-CFG helper restricted to u64 returns must not be made to accept these entries by weakening its assertion. The component checks complete local SSA, call argument/result/effect signatures, every edge and u32 returns; the unchanged original compiler remains the native authority.

## Exact unit census

| Field | Before | After |
| --- | ---: | ---: |
| Definitions | 94 | 95 |
| Imports | 162 | 161 |
| Signatures | 256 | 256 |
| Exports | 94 | 95 |
| Blocks | 1,427 | 1,192 |
| Instructions | 6,654 | 5,307 |
| Source bytes | 534,988 | 443,967 |
| External call occurrences | 1,303 | 1,153 |

The helper has 71 blocks, 303 instructions, 985 SSA names, 99 edges and at most 13 block parameters. Each wrapper has one block and two instructions. Original bounds remain 16 parameters, 3 results, 256 blocks/function, 2,048 SSA slots, 256 signatures, 2,560 unit blocks and 8,192 instructions.

The arithmetic successor is 4,397 functions / 44,504 blocks / 207,471 instructions / 64 units / 24,068 external calls. This component does not construct the aggregate or complete source82/manifest. Final integration must recompute these from actual bytes.

## Frozen emitter templates and stack

The fixed Hepta f33 source emits four 7-byte memory operations per transferred scalar machine word on a CFG edge; buffer descriptors have two words. The six original bodies have 5,658 edge words, versus 1,389 in the helper: a net 119,532 bytes of edge-copy templates after new mode/selector traffic.

Subtracting all six wrappers (1,998 bytes), helper scalar entry copy (14), extra hook calls (1,179), selector operations (406) and branch predicates (144) gives a conservative fixed-source template delta of 115,791 bytes. It does not credit removed edge jumps (1,635 bytes) or most duplicated ordinary instructions. The initial 132,020-byte gross estimate omitted these new costs.

This is not measured machine-code saving. Actual .text, metadata, relocations, object caps, complete stack graph and 16 MiB image must be checked with the unchanged frozen compiler/linker and both cold builds.

Original SSA discovery and frame rules give 12,304 bytes per old entry, 16,352 for the helper and 688 for a wrapper. Including the additional 16-byte call/saved-rbp boundary gives 4,752 bytes along a matched mode execution path. This is not a global stack bound: the helper's conservative graph combines all six callee sets. Full graph recomputation may expose a caller-to-callee combination absent from a previous individual entry. Keep the original stack, path and reserve limits.

The original four resource formal positions are forwarded once. New predicates do not access buffers. All original metadata/error/cleanup/trap/return operations remain in the specialized bodies. The whole local callback search reaches no original wrapper from its callees. Imports are not added and module dependencies are unchanged. Native ownership validation and complete graph admission remain pending.

## Composition, inverse and replay

There is no Python producer in this component. complete-derivation.json contains complete literals:

1. Replace the whole exports line.
2. Replace the whole neighboring external-declaration splice.
3. Replace six unique complete function bodies in order.
4. Append the exact helper at the final function boundary.

The inverse removes the helper suffix, reverses six functions, restores the external splice and restores exports. The whole unit round-trips exactly.

The JavaScript API is Function("return " + transformRaw)()(H).derive(beforeUnitRaw, ownerUnitRaw). It returns the complete unit, literal edits, audits, projections and inverse. It is an authoring/static API.

Function(entryRaw)()(IO,H) runs review_source.js against input.json and requires exact equality with the sealed review_source.json. The author replay has 338 explicit outer checks, 18 whole files and 2,428,288 bytes. Internal transform assertions are also executed but not separately inflated into that count.

Root separately reported the new name absent from the complete fixed parent aggregate. A peer's cache covered 51/64 units. Neither is relabeled as this component's complete reading of all 64 definitions/imports/exports. Final integration must do that collision check, whole aggregate/source82 inverses, original source gates and actual compiler/stack/link checks.

All 14 clients, numerical comparisons, test populations, original 14 limits, compiler/linker implementations and current execution paths are unchanged. No Actions log/artifact was fetched and no ref written. Prior 4396 qualification does not transfer to the new 4397-function result.
