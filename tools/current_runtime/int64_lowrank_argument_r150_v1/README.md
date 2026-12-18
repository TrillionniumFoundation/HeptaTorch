# Restore low-rank integer argument routing

The complete `ranknmm_restore_v1_previous_argument` body now reads the rank of a successfully resolved dtype2 operand. Ranks0..4 delegate to the existing complete previous argument chain; ranks greater than4 retain the existing complete descriptor admission. Other opcodes, argument positions, dtypes, and failed initial lookups preserve their existing routes.

This corrects an early descriptor admission in the low-rank argument wrapper. The unchanged integer matrix kernel still checks both operand dtypes, both complete descriptor/admission/view paths, operand ranks, contraction extents and output rank before its first allocation. The complete170-function admission closure is unchanged. The actual kernel CFG proves both admissions and the shape checks dominate allocation. The prelude has only the existing error-word writes through terror.

The parent source is `dd5b20e3d5f43402fd264d8d754c30267640ea8448a54a83a2012e2ad5ddeb4a` (11,126,583 bytes). The new source is `a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569` (11,127,081 bytes), with the same3397 declarations and all3396 other complete function bodies unchanged. The full one-region inverse and the entire parent-source inverse are checked.

The original source/SSA, call-arity/acyclic-DAG, native SSA-slot and dense source parsers all executed on the complete new source and passed. The local process exited0. All complete inputs were reread unchanged. Full source gates, all3397 before/after function pins, and a portable complete source archive are in [the report directory](../../../reports/int64_lowrank_argument_r150_v1).

For malformed mixed operands, moving low-rank descriptor admission to the kernel restores the kernel's existing dtype-first error ordering: dtype mismatch can report7 before descriptor error9. The change is not claimed to preserve the premature error ordering on every illegal state.

This checkpoint is a real source implementation and source/static admission. The new source requires its own paired cold build, complete argument-domain proof, and native regressions. Qualifications of the prior dd5/e60 image remain scoped to that image. The default runtime and global registry are unchanged.

To reconstruct and check this source, run `python3 -I -S -B compose.py` from this immutable input directory. The program verifies the entire package, decompresses the original parent, applies the one exact function replacement, runs the unchanged original static checkers, and writes the full source and evidence under `out/`.
