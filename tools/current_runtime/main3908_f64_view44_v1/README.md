# F64 opcode17 strict kind44 constructor component

The current candidate is `function-component-inline.json` and `view.hepta`: one replacement for the actual public opcode17 `view`, no added function, no moved function. The earlier two-body component and `functions.hepta` are preserved historical inputs.

The existing `valid` and `is_contiguous` checks run before selection. The unchanged `f64permview_source_v1` predicate admits only its original tracked F64 leaf/clone domain, with dense layout, no existing view flags and at most 256 elements. All other inputs continue through the byte-identical original descriptor/count/pointer/kind16 suffix.

The selected path allocates `typed_descriptor(dtype=4, requires=0, own=0)`. This avoids the F32 gradient fields that the original tracked descriptor would allocate. It checks the same output element count, calls the original `bind_alias` once, sets the self-base and requires flag, and calls the original kind44 record, root retention and strict validator. In the original record chain, only kinds10/16 execute the alias-binding branch; kind44 does not bind twice.

The deterministic inline has 83 instructions, 20 blocks and highest SSA slot136 under the existing SOURCE reviewer. Final whole-image call counts, placement, native typechecking, ELF, stack, Owner behavior and numerical qualification are separate gates.

The finite NON_NATIVE evaluator executes the candidate and 25 complete original HIA bodies, including descriptor allocation, aliasing, the record chain, root retention and strict view validation. It uses explicitly declared word-memory, slot/Storage/Version, base-validator and Owner substitutes. Its 26 scenarios produce 58 complete observations. It checks the complete modeled state against the historical two-body form and original fallback paths. It does not establish real Owner rollback, native addressing, graph release or backward arithmetic.

Scalar61 cases46/47 remain unchanged. Both compare a scalar -2 with its own equal-value view, so their MSE gradients are zero. They exercise construction, sharing and traversal, not nonzero view VJP correctness. An actual nonzero seed/reshape diagnostic remains necessary; it must not replace or alter the 61-case population.

Use the fixed SOURCE replay program with complete physical pin reads and a capture callback that retains each full original return before comparison. The author's one replay explicitly reused already whole-verified immutable caches; it was not a fresh GitHub read or Python/native run.
