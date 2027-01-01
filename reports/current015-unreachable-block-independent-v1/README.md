# Independent review of the 015 native refusal and unreachable-block repair

## Conclusion

**PASS: complete original-input/terminal readback and exact unreachable-block deletion proof.** The original complete native build remains a failure. The captured repaired helper probe is a separate successful compilation, with no qualification transferred to a complete runtime or application.

The independent reviewer executed only a read-only Python auditor, once in new local session **96000**, exit **0**. It completed **15,591 assertions over 318 complete files / 81,249,485 bytes**, with **3.277148016 CPU seconds** and **3.425395911999658 wall seconds** under its own 30 CPU / 60 wall / 512 MiB review bound. No compiler, linker, source VM, native application or network process was started.

Auditor: `READBACK_AND_REVIEW.v1.py`, 42,077 B, SHA256 `bd6ea983e6effbf610bb3ee53c35498a258c2e3130e0712448de3339273a3353`, Git `d05a1c27dd496e7584ab2b0717c7b376b085aac7`.

Actual report: `actual-v1/REPORT.json`, 60,516 B, SHA256 `166dc9103151266bdf637755172a876bae773ab3cfb9848387c89321550fae1a`, Git `051d4697ced300b3ce458c367b68b41a8f70a83c`.

## Exact original failure

The complete runtime is 15,789,215 B, SHA256 `015469e59111b68db0315fe26f6502682addf93eafcec70f1f54f522bdbe1095`. The failed unit is `scan3920v1_24`, 268,885 B, SHA256 `397383113207cd9f78605f5cb7c6cdcbbacf051e0cd28a63792b4b7477776057`, Git `cae0b21cd481128f2a7d72c676593ef707416dab`.

The original full build records **26 compiler processes**: the first 25 produced accepted relocatable objects; the 26th, unit24, returned **exit 2 with zero stdout and zero stderr**. The builder and outer execution both returned **exit 1**, with both streams fully ended. No link request or runtime image was produced. The complete 49,950-byte failed build record, 93,582-byte outer report, original stream files and original external execution receipts were joined by full hashes and actual bytes.

All **116 original pre-execution input bindings** still matched both their complete bytes and recorded physical identities. These contain the complete **113-file package**, compiler, linker and original wrapper. The original parser rechecked all 64 source units, all 4,539 core bodies, imports, signatures, effects, module DAG and all 14 unchanged caps. It reproduced the exact original 44,723 blocks and 210,816 instructions. All 64 emitted source copies, the runtime and manifest were also read and compared. Every byte of the 25 original successful objects and the zero-byte refused object was read against the original process/build records.

The actual snapshotted compiler and original compiler were identical: **729,088 B**, SHA256 `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f`. The original linker identity was also fully checked. No old execution was repeated.

## Fourteen isolated original-body probes

The complete original unit was compared with its independently Git-read parent unit. The difference in defined-function names is exactly the 14 functions in the diagnostic.

For every probe, the independent checker reconstructed:

1. Its exact diagnostic source envelope and sole export.
2. Every direct callee's complete original signature and effects, converted only from a local definition header to an external declaration where required.
3. The entire original function body, byte for byte.
4. Its complete stdin pin, stdout/stderr files, original terminal JSON, population report and external execution receipt.

The 14 original terminals contain **13 exit-0 successes** and exactly one exit-2 refusal: `r57_sgd_lowp_node_valid_v5`, case 11. All 14 have complete stream EOFs, no retries and no timeout. The original per-tool 10-second wall / 30-second CPU / 4 GiB address-space settings and 180-second diagnostic wall declaration were retained. These bounded probes are not a new full64 build or an aggregate cgroup-qualified stage.

All 13 successful object bodies were completely parsed as x86-64 relocatable ELF files. The independent reader checked complete section-table extent through EOF, every symbol and direct-call relocation, exact defined-function symbols, exact imported-symbol sets and original source-call order. This is a bounded object-structure read, not a new machine/stack qualification.

## The exact repair

The old probe is **4,079 B**, SHA256 `9a2fb9a57eaa7f6d7463ada8067d73bb338fe3c386b0646ab94f19c33d0eed44`, Git `79fd6bc400fafc18e7aa915670ff04934c8ce67c`.

The candidate is **3,945 B**, SHA256 `12abc9821a8a7d9a3c810cd4b6aa4fe7247f00f58efbaaff149b4f1f3edfb85c`, Git `7c76ed82f7efce64ba9ae5482849c4d3488ba77e`.

The entire difference is removal of the **134-byte** `old` block at offset **1,183**. The function still enters `start`; that block still performs the same two reads and scalar operations, then unconditionally jumps to `extended`. The unused `inline` comparison does not select the deleted block.

The independent CFG parser checked every complete instruction and terminator, local SSA binding, call signature/result, branch condition, and full parallel edge parameter type/arity. It established:

- The original function has 14 blocks; `old` is its sole unreachable block.
- No block has an edge to `old`, and the function entry is not `old`.
- After deletion, all remaining 13 blocks are reachable in the syntactic CFG.
- Every remaining block's complete text, ordered instructions, calls, variable uses, terminator and typed edges is identical.
- No deleted variable or block target is referenced afterward.
- Every import, export, function signature and entry declaration is unchanged.
- The `r43_sgd_node_valid_v2` external declaration remains; only its unreachable call disappears.

Fourteen actual in-memory negative controls were rejected: entry into `old`, new incoming edges, a self-predecessor, a removed-variable use, missing target, wrong edge arity, non-Boolean condition, changed reachable call/constant, extra import deletion, another block deletion, duplicate block and no deletion. These checks ran without invoking the compiler or VM.

The successful original repair probe returned **exit 0**, both EOFs and empty stderr, with **7,848 B** of ELF output, SHA256 `019e42072882d6445610023ca214ebfec6b662155986782497c036c0f736d46c`, Git `89d97e752a7029eb47580ad35dbb7787335caa49`. Its full object contains **3,366 text bytes and 12 direct-call relocations**, matching all remaining source calls in order. Its original external execution receipt was fully joined to its report and raw streams.

The exact content change is sufficient for acceptance by the same captured compiler. Because exit 2 supplied no diagnostic text, this review does not assert a broader compiler-internal failure rule.

## Evidence custody and scope

`actual-v1/ORIGINAL_CRITICAL_FILES_CARRIER.json` preserves **87 complete original files / 1,163,567 B**: all 14 probe sources, outputs and terminal records, the repaired probe and full relation, original control code and receipts, critical complete package/source inputs and the original failure records.

The carrier's entire 351,614-byte gzip was checked through CRC, ISIZE and EOF with no trailing data. Its decoded container is **1,581,140 B**, SHA256 `719b1f8beb7231d7971b8b8015d7b5b6f7755362ff320d2b218d5828fecf16fd`. Every contained file was decoded and compared with its original bytes and all three pins.

The separate full census also binds the complete compiler/linker and 25 earlier successful native objects; those large bodies are not duplicated in this carrier. This delivery does not claim full custody of a new complete native archive.

The original failure remains unchanged. The independent review neither ran nor qualified root's subsequent repaired complete113 package, fresh65 build, whole-image reader, public native cases, numerical behavior or full Owner. No original source file, production default, cap, registry or main/ref was modified.
