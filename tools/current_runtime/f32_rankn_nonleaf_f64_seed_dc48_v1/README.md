# F32 rank-N nonleaf views with explicit F64 seeds

This isolated candidate is based on frozen 4a70. Its actual original complete113/64 source check passed. The new fixed Torch reference passed 12 cases and 48 stages after a distinct new execution identity. No native execution of the dc48 source is claimed by this delivery.

## Source change

The only changed old body is backward_command. Its strided_execute block calls seed64_f32_view_backward_v1 instead of stridedretain60025_backward. The other 4,722 old bodies and all 4,723 old ABI headers are preserved exactly. Three private helpers are added to layernorm_interface_r46_v1; the other 63 complete units are unchanged.

The dispatcher limits selection to clean status, valid retain, explicit seed, F32 rank5..64 kind44 views. Other cases call the original stridedretain60025_backward. The checked helper retains the complete original view, retain, external-seed, finite scan, refresh, root, accumulation and finish sequence. Its only two callee replacements select the existing private F32/F64 shape equality and a new contribution helper. The original strict shared shape/dtype validators remain unchanged.

The contribution helper allocates a separate dense F32 temporary, calls the exact existing C7 checked F64-strided-load / wrapped_f64_to_f32 / F32-store implementation, invokes the original strided contribution algorithm, then retires the temporary with the existing private gradient retirement function. Original seed and input storage remain read inputs. The saved original command cleanup and failure path remain in force. Source checks and static inspection do not establish new numerical, first-exception, or full Owner qualification.

## Exact candidate

Runtime: 16,428,463 bytes, SHA256 dc48e98f983949d8e3a25a4d311a8bd6898a54bd5eef4664a7f963668610874f.
Population: 4,726 functions, 45,791 blocks, 217,513 instructions, 64 units.
The complete source census records 27,949 imported call occurrences.
PROFILE: 35,622 bytes, SHA256 15c17f7ca54115a3d7f8d8690bce724ab4effc504dfaaca9cc7d19b80d019b44.
ENTRY: 11,421 bytes, SHA256 78f35c11304beb84e43b63dc5254bf41427aa24cd1669d779f88b32c9992498b.
All fourteen original source/native caps are retained.

The actual source job 1a2d5ec51b1-2493-135d passed in 1.472924227 CPU seconds and 1.5815330329933204 wall seconds, under the original 10 CPU / 15 wall / 256 MiB source limits. All113 final complete input reads and the original parent/candidate source gates passed. This is a source-only result.

## Complete preservation and reconstruction

source-custody-v1/INDEX.json is the exact original index. Twenty-three complete base64 carrier JSON files recover the 533,421-byte ZIP, SHA256 41a0cd6ae394de35fe8049850bde108ed7ed9d9bccd10268261cacfa8bab7bd0. All carrier originals were created and read back from Git; their decoded concatenation was checked against this whole ZIP digest.

The ZIP contains 21 complete source/control/proof originals: PATCH, all new bodies, whole old/new backward_command, both complete source relations, the complete changed unit, manifest, PROFILE, ENTRY, source reports and complete64 imported-call census. Original capture and independent restoration both passed with complete member/CRC/readback checks. The independent restorer restores those21 original files; it does not claim a second construction of all113 source files. The recorded full source transformation and its inverse apply to the fixed 4a70 parent113.

Whole raw REPORT, INDEX and terminal objects retain original physical timestamps. This ledger copies no parsed physical arrays or nanosecond fields. Use exact raw pinned objects for physical identity.

## Reference and preserved failures

The frozen new plan uses F32 differentiable leaf bases and nonleaf as_strided views at ranks5,6,17,64, with exact same-shape F32 controls and F64 seeds. It includes offsets, gaps, broadcast strides, singleton axes, rounding boundaries, empty shapes, two backward accumulations, optional retained view gradients and explicit gradient clearing. Complete base/input/seed/view-gradient/base-gradient bytes, dtype and metadata are observed at four stages.

Original preparation v1 had a Python keyword-spacing syntax error before its body executed. The one-token corrected preparation v2 and full inverse are preserved. Original reference17235 then ended worker exit -9 with no final REPORT or case file. Its complete terminal and streams are preserved; cause remains UNKNOWN. No timeout or supervisor kill is inferred from that signal.

After recovery, independent preparation50712 verified all15,400 fixed-site files /794,430,212 bytes and the original physical identities. Reference53672 used the identical worker/plan and limits, changing only output, persistent_report and worker_report_path. It passed12/48, outer child CPU22.284874, wall22.69025455400697, exit0, double EOF and cleanup. The full fixed site was audited before and after in that reference. Torch remained2.15.0+cpu/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e, AVX2, one intra/inter-op thread.

Original reference and native limits remain90 CPU /120 worker /150 outer /2 GiB/nice19. The source candidate has no native65, MACHINE or public-application result in this ledger. Root alone dispatches those later identities. Existing4a70 native baseline and dc48 native application controls are subsequent independent deliverables.
