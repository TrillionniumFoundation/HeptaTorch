# Complete captured Owner: independent lossless decode

## Result

The immutable failure contains the complete original Owner. A pure ECMAScript decoder read all 670 gzip bytes, verified the entire member's CRC32 and ISIZE, and reconstructed all 436,880 Owner bytes. Git blob SHA-1, SHA-256, and length exactly match the original diagnostic. No host codec, Python interpreter, HIA interpreter, native child, Actions log, artifact download, or storage request is used by this review.

The captured eight-table count is **[0, 1, 0, 0, 0, 1, 0, 0]**. The unchanged final all-eight-zero condition therefore correctly fails. The sole remaining allocation is **descriptor page 0**.

| Actual field | Exact value |
| --- | --- |
| Complete Owner Git blob | 7963ee4d79b54244cc23fca39c4a2b80afa1186d |
| Complete Owner SHA-256 | 8be2434f2891fa3103b81bd74566a628de51bf51bacaa0d5c8014f510dcce208 |
| Complete Owner bytes | 436880 |
| Complete gzip Git blob | 5e2a4fc7488454b1d01ce955059039c6ccf73ae3 |
| Complete gzip SHA-256 | 82c4df862ba212e88baf50f2a11c0bdbab218e6b659be575544545e5be0f3e9e |
| Complete gzip bytes | 670 |
| CRC32 | 11a34ded |
| ISIZE | 436880 |
| Slots per table | 64 |
| Arena start / capacity | 174736 / 262144 |
| Directory at 4096, page 0 pointer | 9223372036854775808 (arena tag plus offset 0) |
| Directory at 6144, page 0 Hold | 4395630593 |
| Storage token referenced by that Hold | 4328521729 |
| Storage byte length / capacity | 172032 / 172032 |
| Storage strong / implicit weak / expired | 1 / 1 / 0 |
| Hold ownership fields | 1 / 0 (ordinary allocation Hold, not geometry Hold) |
| nextnode, global offset 8 | 3 |
| reset epoch / reset boundary, global 32 / 40 | 0 / 0 |
| incarnation counter, global 120 | 2 |
| GC queue head / tail, global 3968 / 3976 | 0 / 0 |

The Storage table's complete live row at byte 143488 is:

```json
["1","1","0","172032","172032","1","1","0"]
```

The Hold table's complete live row at byte 159872 is:

```json
["1","1","4328521729","1","0","0","0","0"]
```

**4328521729 is the Storage token; 4395630593 is the page's Hold token.** They are separate typed tokens.

The allocator free-extent count is 1. Its complete active entry starts at physical byte 172160 and describes arena range [172032, 262144), length 90112. This range and the live page Storage [0, 172032) cover the entire arena, with no overlap or gap.

## What was independently decoded

The findings contain every row of all eight 64-slot tables, all 256 page-directory pairs, both complete allocated 84-word descriptors, and a scan of all 256 descriptor positions within page 0. Node 1 and node 2 retain old descriptor bytes and incarnations 1 and 2, but their public count, graph references, Tensor-row live flag, node live flag, gradient references, Saved references, GC links, and history Hold counts are all zero. No descriptor in page 0 has either live flag set. Geometry Hold enumeration is empty.

`complete-original-owner.base64` is the whole raw binary carrier, with one final newline. Decoding it yields the exact original Owner three identifiers. `complete-original-owner-u64.json` contains **all 54,610 little-endian unsigned 64-bit words as decimal strings**. The replay converts them back to all 436,880 bytes and compares every byte. BigInt is used for every 64-bit value, token, address calculation, and field comparison. A JavaScript Number is used only after checking bounded physical offsets or when extracting a single byte.

The gzip member is one final dynamic-Huffman DEFLATE block: 61 literal emissions and 1,738 backward-copy operations, maximum distance 28,648. The full bit extents and complete code-length tables are retained in the findings. Eighteen small decoder controls cover six positive cases and twelve refusals, including a standard CRC vector, exact u64 maximum and 2^53+1, stored/empty members, invalid base64, wrong gzip method/flags, CRC/size errors, truncation, trailing bytes, exact output bounds, stored-length mismatch, and a reserved block type. These are codec controls, not HIA qualification.

## Source-grounded GC review

Whole fixed source packets were read and each complete function body was rehashed. The packet bodies are root-provided exact projections from aggregate 6fa07727fc7e885894116b6521361646363eee58. This review does not claim a new whole read of that 14.59 MB aggregate. The independent additional original unit01 was read in full (525330 bytes), and its unique 14798-byte `scalar_previous_typed_descriptor` was rehashed as 97470a57d16d2ea2dccddc7a6a0fb4fe270f856e / 835a48e7d9c3ec75233dbc8138f7a9b1129612098fb9bee2dff740170b8b00ff.

The semantic review concentrates on the eighteen complete functions listed in the findings. The remaining packet bodies are checked for complete identity, consistent duplication, and source intervals, without claiming a transitive semantic audit.

1. `descriptor_page` explicitly allocates 172032 bytes and records both the arena pointer and the allocation Hold. This exactly matches the captured page.
2. `dptr` reads the existing directory and adds an in-page descriptor offset. It does not call `descriptor_page`, allocate a missing page, or reject a zero directory. Clearing page 0 while leaving old-node traversal unchanged is not an established safe repair.
3. `drop_tensor` calls `graph_collect`, which delegates to `graph_collect_since`. The complete original collector has no direct page-Hold release. `graph_reset` has its own epoch/boundary contract and frees pages after the highest retained page; even highest node 0 starts that page loop at page 1. The captured ordinary cleanup does not prove graph_reset ran.
4. `so_slot_drop` preserves the generation word and clears the remaining 56 bytes. `so_slot_new` increments the generation and refuses generation exhaustion. A repair must preserve these generations and the public token checks. Clearing whole tables would defeat stale-token protection.
5. Descriptor creation separately checks/increments global 120 and writes descriptor+320. This incarnation counter is not global 8 (nextnode). Resetting nextnode, incarnation, or global32/40 is not interchangeable. The complete ua2019_state_header requires boundary40 < nextnode8, and epoch32 == 0 implies boundary40 == 0. Therefore setting nextnode to 1 while keeping a nonzero boundary is a concrete invalid-header state. Public token rejection alone does not prove that raw-node and reset protocols remain unchanged.
6. `hold_release` releases the referenced Storage and then its Hold slot. The Storage release uses the original aligned extent manager, including overlap checks and adjacent-extent coalescing. A repair must preserve these ownership and free-list effects, rather than merely clearing table or directory words.

The root-provided direct-GC index has 41 caller functions. This replay checks every indexed call against the complete corresponding body. Its separate exact-address index is limited to intrablock constant-address accesses; it is not an exhaustive interprocedural analysis. In particular, an so_uget argument of 32 addresses the object subsystem relative to BASE, not runtime global32. The public Tensor path first runs so_tensor_live, whose complete 6543-byte body starts with type-1 so_slot_lookup and preserves its live-generation refusal.

The repair author still needs a concrete safe call boundary, complete live/dead and frame-scratch conditions, stale-token and reallocation tests, multi-page coverage, and reset/epoch compatibility. This package does not choose or implement that HIA patch.

## Reproduction and authority

Load the fixed `review_entry.js` and call `runCompleteOwnerDecodeEntry(IO,H)` with the existing immutable repository IO and byte identity helpers. The entry reads the complete fixed review program, runs its whole decode and comparisons, then reads and compares the complete sealed findings. There are no external downloads, no ref writes, and no live-process dependencies.

All codec and replay execution claimed here is hosted ECMAScript. The original failure is actual native evidence, but this review does **not** rerun that native process, execute Python, establish a repaired eight-zero result, or grant numerical/PyTorch qualification. The closed original CI job is not queried again. All original producer, observer, HIA, and suite files remain unchanged.
