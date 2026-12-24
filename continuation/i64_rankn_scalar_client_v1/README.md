# Rank-N I64 scalar arithmetic

The existing Tensor client rejects a Python integer before submitting high-rank int64 add, subtract or multiply, even though the HIA operation 150 kernel accepts a rank 0 right or left operand. This candidate connects those public scalar calls to the existing native kernel.

## Production change

The complete fourteen-file parent is the published rank-N Tensor/Tensor arithmetic client. Three literal changes affect only Tensor._binary. All thirteen other files and the existing Tensor/Tensor branch remain unchanged. The complete original and candidate Tensor files each have106,933 bytes; their contents and identities differ, and the entire old file is recoverable by the recorded inverse.

For an accepted signed I64 scalar, a high-rank request contains one atomic frame:

1. Operation 97 creates the rank 0 int64 literal.
2. Operation 150, version 1, actions 1/2/3 performs add/subtract/multiply, using the original in-frame result reference 1.
3. Operation 41 releases that temporary scalar.

The result is the second response, wrapped with the rank-N flag. Reverse subtraction preserves scalar-first operand order. An existing low-rank scalar call still produces the original operation 97/103/41 frame. The client performs input encoding; all Tensor arithmetic stays in HIA.

The complete ordinary frame has 296 bytes: 32-byte header, three 64-byte records, 64-byte scalar configuration and 8-byte signed scalar payload. The configuration begins at 224 and the scalar begins at 288. The original rankn_lookup resolves the same-frame reference through rankn_previous_public_node and resolve_handle.

## SOURCE validation

The executable SOURCE entry imports all fourteen exact original and candidate files using isolated CPython 3.12. It retains all 396 existing eight-operation routing observations and the original 101 Tensor arithmetic observations on their fixed original client. The 95 unaffected Tensor/Tensor and nondefault-alpha observations must remain exactly equal on both clients. Six original high-rank scalar refusals are deliberately expanded by this feature and replaced by the new scalar population.

The scalar controls cover 266 original observations and 302 candidate observations. They independently reconstruct every expected full request through struct packing, and compare it to the bytes emitted by the real original client encoder. They include minimum/maximum signed values, all three actions, public functions, methods, operators, reverse operations, rank-N flags on low-rank shapes, closed/released handles, unsupported scalar classes, overflow, six exact native error statuses and immediate successful continuations. Ten mutated client programs must be rejected, including missing/wrong version, wrong action, wrong result flag, reversed operands, omitted release and release of the wrong reference.

Fake transport exists only inside SOURCE control code. No numerical Tensor output, native execution, Owner observation or Torch reference result is inferred from those fixtures.

## Execution

The workflow .github/workflows/hia-i64-rankn-scalar-source.yml reads 25 complete fixed inputs plus its own YAML, runs the SOURCE entry once with a 600-second bound and retains the full result and stdout/stderr on failure. Its console emitter has the same complete 2 MiB budget as the original emitter and uses the I64-RANKN-SCALAR-SOURCE prefix.

Actual CPython SOURCE execution is pending at candidate publication. Actual HIA/Torch numerical validation is also pending. The native follow-up must compare complete scalar results and output geometry against a separately prepared fixed Torch reference, retain every complete input Owner and Storage, check exact rollback on native failure, and observe successful same-process continuation. Full PyTorch qualification remains unchanged.

This candidate is separate from the already queued fixed eight-operation native pipeline. Later client composition must apply the three scalar edits without losing the independently developed unary and comparison interfaces.
