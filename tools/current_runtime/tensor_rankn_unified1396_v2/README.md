# Unified Rank-N core and I64 operators — source only

This independent candidate preserves all 1,346 non-command bodies of the complete
own 1,347-function runtime. It replaces only the outer command body and appends
49 final bodies from commit 1110ffa8ef60523d25792768381390ec83fb693f.
Of those, 48 bodies remain byte-identical; rankn_i64_default_layout has exactly
one callee name normalized to the preserved own helper. Both complete bodies
and the failed v1 source identity remain in the exact inverse proof.
The complete original dispatcher remains the first previous-command alias.

The external 1,396-function source is recovered byte for byte by a two-body
copy-helper symbol/binding bridge and that single caller-name restoration.
Its five composition layers are also fully
reversed, including the latest empty-result stride correction. The independent
own inverse removes the exact ordered suffix and restores the old command,
then recovers all bytes of the common 1,317-function source.

## Interface boundary

147 remains the original rank 0–64, six-dtype, no-AD constructor/query/read/C-copy/
release/detached-alias interface. Its zero-aware constructor is unchanged:
a trailing zero dimension can make a shape admissible even where PyTorch rejects
an earlier overflowing constructor prefix. This known domain difference remains.
The internal geometry hold, reverse audit, release and legacy lookup guards
are unchanged.

148 adds all-element I64 sum/product/amin/amax; 149 adds explicitly C-layout I64
broadcast add/sub/mul; 150 adds default-layout versions; 151 adds single-axis I64
reductions. These complete source bodies include the 1110 empty-output stride
repair. No previous numerical or native result transfers to this new candidate.
Opcode 152 has no top-level dispatcher in this source. A matching constant in
the inspect encoder is an output-field offset; its complete body is retained.

## Portable source APIs

project.py exposes compose(parent_path=None), verify_inputs(),
verify_source(candidate, bind=None), recover_parent(candidate),
recover_own(candidate), recover_external(candidate), recover_common1317(candidate).
All execution inputs are relative to this directory, including the complete
own parent. Provenance paths in origins are documentary and never dereferenced.
The supplied parent option must be byte-identical to that local pinned parent.

Run project.py with --output pointing to a new directory, or run
source_gate.py --output NEW_DIRECTORY for original full-function parser/ABI/SSA,
13 complete-source mutations, and the unchanged original source partition.
The source gate does not invoke a compiler, executable or Torch. The original
build_portable.py and partition_portable.py are included unchanged for a later
separately authorized build. Full PyTorch compatibility and new-image numerical
qualification remain unestablished.
