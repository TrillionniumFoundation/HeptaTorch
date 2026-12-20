# NG3951 complete protected-field writer inventory

This is a complete static inventory of memory-writing source locations in the
fixed 31 compiled units, with full SSA typing, linked call targets, conservative
operand origins, and 18 source controls. It supplies the write obligations needed
by a separate owner/descriptor invariant proof. **It does not prove that the
protected fields are preserved.** Original source33 admission, original35 and
native numerical qualification remain false for this packet.

No native HIA body, executable, numerical assertion, population or original
GuardVM limit changes. Original GuardVM limits remain 4,096 steps and depth 128.

## Complete scope and identities

The exact 8,761-byte unit manifest is pinned by SHA-256
`4883fdc2533aed20be59469e994df3fa772f1aceaab243fa073f5dc2069e71d1`.
Every listed unit is read in full, with its original manifest SHA checked. The
compiled population has 3,775 local definitions and 3,769 distinct names. Symbols
are always keyed by **(unit, name)**. In particular, the private RNG `putw` and
`put4` bodies are retained separately from the runtime bodies bearing those names.
The larger aggregate's discarded definitions are not substituted for the actual
compiled-unit closure.

| Complete static population | Count |
| --- | ---: |
| Compiled units | 31 |
| Whole local definitions | 3,775 |
| Linked call sites with full argument/result type checks | 41,663 |
| Direct primitive byte-write sites | 65 |
| Local functions containing those primitives | 40 |
| Distinct names of those functions | 38 |
| Direct calls to those local writer functions | 3,151 |
| Combined complete static write cut | 3,216 |
| Functions transitively reaching a byte write | 2,710 |
| Allocation, borrow, loan-end and owner-drop sites | 66 |
| Functions receiving writer/lifetime operand-origin analysis | 1,012 |

These are static source locations, not native executions, test cases, or PyTorch
operator coverage numbers. A call may lead to several primitive writes; the cut
does not claim otherwise.

Every instruction and CFG edge in every compiled function is parsed and typed.
All external declarations match their unique linked definitions, including the
argument, result and effect signatures. No unreachable block or function is
removed from this inventory. Unknown operations or unresolved calls fail the
inventory instead of being classified as harmless.

## What is retained for each write

The complete inventory retains all `buffer.store`, `buffer.fill_range`,
`buffer.copy_range` and `buffer.move_within` sites, plus all direct calls into
their containing functions. This includes every runtime and RNG `putw`/`put4`,
every `so_uput`, and complete dynamic fill/copy paths. The lifetime operations are
listed separately; the packet assumes no automatic zero-initialization or
protected-field preservation from allocation or release.

Every writer row records its exact unit, function, block, instruction position,
complete instruction, linked target where applicable, argument references and
typed origins. All full source value equations and type maps are in the complete
originals. The original full type-map document is 209,443,209 uncompressed bytes;
its complete original gzip is retained, not a selected excerpt.

The origin analysis propagates unsigned constants and offsets at their actual
width, including u8/u16/u32 truncation and wrap. It joins all CFG incoming values
without branch pruning. Unsupported algebra and call results remain explicit
source-result occurrences. It never equates separate repeated calls merely
because their function and arguments have the same spelling.

A finite set of at most 32 origin terms is a precision bound for this separate
analysis, not an execution limit or an assumption about the number of live
objects. Larger joins become explicit unknown values. The monotone worklist has
an explicit finite bound based on its nodes and edges. The successful result
contains 7,885 such unknown value nodes. A potentially trapping checked operation
does not cause a later write to be discarded.

**All 3,216 write locations remain in the global invariant obligation. Zero
unknown addresses are excluded.** Each row retains an explicit false
protected-field separation/preservation flag.

## Protected-field search hints

The field inventory names descriptor byte offsets 40, 192, 216 and 224;
family-1 row offsets 16 and 24; and family-3 row offset 24. The searchable
`evidence/protected-hints.json` contains 125 source locations whose named word
writer offset expression has a recognizable descriptor/slot result plus a
relevant displacement, including partial word overlap.

Those hints rely on existing primitive and return-role contracts before they can
be used as memory facts. They are not a filter for the complete candidate set.
Descriptor copies, fills, pointer parameters, dynamic offsets and widened values
remain in the complete cut whether or not they produce a hint. In particular,
the hints do not close descriptor-to-family-1 version/storage relations,
family-3 liveness, allocator separation, or release/copy preservation.

## Controls and actual source executions

The 18 controls comprise 11 complete typed origin fixtures, six expected source
rejections and one check that both private/runtime `putw` targets remain distinct.
The fixtures cover a nonliteral 224-byte displacement, unsigned narrow overflow,
u32/u8 truncation, u64 wrap, checked narrow overflow/shift, repeated reads, a loop
that must become unknown, and a phi that retains both 216 and 224 offsets.
Rejections cover a mixed-width result, an out-of-range byte, a floating result,
an unreviewed writing primitive, a malformed phi edge and an unresolved call.

Each control retains its complete HIA source and detailed result. Rejected
variants also retain the original/changed whole bodies and complete traceback.
No native execution of these synthetic source controls is claimed.

The first complete inventory process exited 0 in 88.636 seconds with 1,227
stdout bytes and zero stderr bytes. The origin/control process exited 0 in
67.080 seconds with 1,525 stdout bytes and zero stderr bytes. Both requests,
controllers, complete streams, terminal records and all produced files are
preserved. Registered inputs were reread with unchanged bytes and modes;
individual reads checked stable filesystem metadata. These checks do not claim
an unrecorded continuous physical-identity observation between the reads.

The final source statuses are
`PASS_COMPLETE_TYPED_LINKED_WRITE_INVENTORY` and
`PASS_COMPLETE_CONSERVATIVE_WRITE_ORIGIN_INVENTORY`. Both retain
`source33_qualified=false`, `native_executed=false` and
`protected_field_preservation_proved=false`.

## Complete custody and reproduction

The container contains 120 complete original members totaling 27,878,139 bytes
in their original file formats, covering all 45 registered input identities.
Large proof files retain their original complete gzip bytes. The single CRC64 XZ
transport is 15,431,120 bytes with SHA-256
`0e9bbfb90e4d44eab1a36b05ba9c6aef997414399a06795bb920cea69d4bbc2f`.
All 322 base64 pieces are required for complete restoration.

From a checkout, run:

```sh
python -I -B tools/current_runtime/successor_admission/protected_field_writers_ng3951_v1/verify.py --output /absolute/new/output --replay
```

The reader verifies every encoded/decoded part, the whole container and index,
single CRC64 XZ stream, complete original bytes and modes, all registered input
references, and the public source copies. It launches the unchanged inventory
driver first, followed by the unchanged origin driver using that fresh
inventory's outputs. Each subprocess keeps the original 1,200-second bound.
All nine complete output documents are streamed and compared byte for byte
after decompression, as is the complete 18-control report. Requests, streams,
terminal records and full new outputs are retained under the new output root.

Omit `--replay` to restore and verify complete custody only. The publication
reader does not launch a tensor runtime or Torch, alter a historical request,
or produce a final source33 certificate.

The first publication-layout replay completed in 161.405 seconds. Both unchanged
source processes exited 0 with zero stderr; all nine complete output documents
and the complete 18-control report matched the originals byte for byte.
`evidence/independent-v1` preserves its complete requests, streams, reports and
control outputs; its output ledger points identical binary proof bytes to their
complete original archive members. This fresh replay has its own provenance.
