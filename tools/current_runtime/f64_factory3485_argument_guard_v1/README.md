# Original-rank command-argument guard

This layer changes only command_argument after the eight-function FE repair. Opcode 3, position 2 now reads the resolved descriptor rank after successful public lookup. Ranks 0–4 continue through the original four-argument resolver. Higher ranks retain the complete original graph, arguments, return values and effect order after two read-only operations. Lookup failures and all other original blocks remain byte-for-byte unchanged.

Parent: 11,581,825 bytes; SHA-256 d21a92777d4be709d05872a6d7d838bc8c2016c4106ab634923ce6bcb4b15787.
Result: 11,582,508 bytes; SHA-256 8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f.

Run source.py with isolated CPython 3.12 and -I -S -B, --parent pointing to the full FE source and --output to a fresh directory. The producer checks the complete header, function order, 3484 unchanged bodies and whole-source inverse. inputs.json fixes ten dependencies. Source and report outputs are written only after all original static gates and rank relations pass.

The actual producer exited 0: all 3485 functions passed unchanged SSA, strict dense parsing, call arity/DAG and slot gates. Highest SSA slot 1504 remains under 2047; block parameter limit 16 is unchanged.

The relation reader checks all 58 functions in the graph call closure. Its sole write is the fixed original terror→putw error-word update; original live descriptors must not alias that word. It does not assume graph prechecks pure. The graph necessarily returns zero at ranks 0–4, covering 36 complete result/dtype partitions. Four rank-prefix cases preserve opaque fallback results and exact ordered calls across low/high rank intervals.

Actual controls exited 0: one positive, 18 internal semantic refusals, two whole-parent refusals. Internal cases bypass the outer source pin to exercise rank boundaries, arguments, effects, retained blocks, graph necessity and read primitives. Full mutated functions and tracebacks are preserved.

Reports under reports/f64_factory3485_argument_guard_v1/actual-v2 include complete source and parent archives, complete reports, actual request/terminal responses and all prior failures. Concatenate gzip parts in manifest order; every compressed and uncompressed byte was read back and checked.

The earlier source failed the original SSA checker in two FE functions. That full failure remains preserved. The independent reader initially rejected the existing void buffer.store syntax; its correction accepts only that exact line in the whole-hash-fixed putw. The shared parser was unchanged.

This is source admission, not a native execution or original35 qualification. Complete original parameter-domain checks, independent cold builds and same-image numerical acceptance remain required. Full PyTorch rewrite acceptance remains open.
