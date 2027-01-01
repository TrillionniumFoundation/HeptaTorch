# Adam Half NaN result repair v6

This additive HIA successor is runtime 96c6d961ac8c1817d3a9738ea0d92b6b65fcc826dafab9e006eac627209451f5. Its exact 113-file parent is 8b83. The existing Half/BFloat16 ranks 0 through 4 and Float/Double ranks 0 through 64 domains are unchanged.

The prior 4c985 native layout32 identity remains FAIL: 18 complete cases passed, 14 Half cases failed, and all 580 recorded differences were NaN sign/payload bits. Only 190 of 288 stages were recorded; the 98 later stages were not executed after their case failures. All raw reports and complete carriers remain in delivery 2938d33eaf134ff51e88f739326c4fdfc052dcd8.

The fixed round_f16 provider already preserves Half sign and payload. The shared arithmetic providers canonicalize NaNs. Five private Adam scalar functions now keep their original arithmetic calls and pass the resulting words through a private Half-only result selector. Four private helpers implement this selection and a private clone of the existing lerp path. Complete before/after bodies and exact inverse edits are supplied. No global round/math function, SGD/RMSprop body, metadata gate, memory operation or Owner counter is changed by this successor. BF16 receives the original result and its original complete lerp path.

For Half, the selector quiets and preserves the first applicable NaN operand; absent NaN operands, an original NaN result becomes negative indefinite. Operand priority is explicit and follows the fixed local IEEE helper conventions. These scalar rules do not prove complete hardware/FMA equivalence; the unchanged full native cohorts remain required.

Unique source run 33387 passed complete 113-file binding, the original 64-unit parser and SSA checks, complete runtime/unit/profile inverse, and all original fourteen limits. Population: 4580 functions, 44684 blocks, 211154 instructions, 64 units. Child CPU 9.400777 seconds and wall 9.553465 seconds were inside the original 60 CPU / 90 wall / 2 GiB source limits. Raw request, streams, terminal and report are preserved. The complete 3581942-byte source relation has a lossless zlib carrier with full checksum and EOF verification.

A separate original-VM pure scalar check executed 12360 cases covering all 2046 Half NaN encodings in operand positions, sign/payload, signaling operands, arities, finite/infinite results and BF16 identity. Seven pure-source mutants were rejected. No Owner or wire was created. The original v1 checker failure is retained: its mutation subset omitted its already-declared signaling-F32 rows. Version 2 adds exactly those rows to the mutation subset; HIA and the positive population are unchanged. The new checker passed at 2.215957 child CPU / 2.312299 wall seconds, with actual double EOF, reap and complete cleanup. Complete scalar observations are also preserved.

Reconstruct using prepared-source-v6/PREPARE_COMPLETE113.py --package <exact 8b83 complete package> --frozen prepared-source-v6/frozen --output <new directory>. The resulting complete package is <new directory>/package. The wrapper retains original limits and terminal obligations.

New native65/MACHINE and native inline8/layout32 results are separate identities and separate deliveries. This source/scalar ledger gives no new application, universal Owner, aggregate cgroup or full SOURCE qualification. Existing failures are not promoted or replaced.
