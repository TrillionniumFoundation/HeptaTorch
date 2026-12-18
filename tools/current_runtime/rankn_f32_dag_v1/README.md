# Typed F32 graph helpers

`words.hepta` provides `ranknf32dag_words`, a whole HIA function for copying or accumulating matched F32 logical tensors. It validates every operand's shape and dtype, accepts action0 for copying and action1 for addition, reads through the original strided linear-word helper, uses the original F32 bit-preserving scalar addition and writes with dtype0.

The caller owns allocation, aliasing, private-gradient lifetime and the public transaction. The helper is derived from the complete original F64 function by six exact changes: a new name, three F32 operand gates, the F32 store tag and the existing F32 addition callee. Its source has9 blocks,43 instructions and12 calls. The original strict typed-block/SSA/call reviewer passed every block and transfer; both addition functions have the same complete ABI.

The full source derivation, old body, all six edits, global and coordinate inverses, all callee ABIs and complete typed review are in the accompanying report. This initial helper is awaiting integration into the graph constructor and ordinary backward57 scheduler, followed by actual source/native execution.
