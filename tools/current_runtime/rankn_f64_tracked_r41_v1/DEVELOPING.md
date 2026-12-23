# F64 rank-N development continuation

The seven release inputs and `QUALIFICATION.json` in this directory still describe
the published v12 native implementation. Development helpers below are separate
from those frozen inputs until the complete candidate qualification passes.

`generate_from_core.py` reconstructs the subsequent development source from the
exact capacity basis and the v12 applied source. `--verify-v13b` reproduced both
the aggregate SHA-256
`244cbc41388115f19554fa13b2edecf4673f99b20c89e53f81bc8f3f47333ae8`
and manifest SHA-256
`1c18b9c33d655b5ff3f2780a4437e4811ac96f732d6a037c58b011ac835c8cf8`
after recovery into a new checkout. That source has 3,963 functions, 42 units,
and 32,728 external calls under the unchanged 32,768-call limit.

The recovered fragments add explicit F64 seed handling, a reduction using the
seed's actual physical strides, and a narrowly scoped tracked-view self-multiply
operation. `--with-protocol` additionally applies the dedicated opcode-2 operand
admission path. `freeze_candidate.py` prepares a fresh reversible release package;
it does not update or qualify the published package automatically.

The previous v13b observations were 12/16 independent semantic controls and 2/6
seed controls, with lifetime and replay checks passing for those populations.
Noncontiguous external seed admission and the protocol entry for self-multiply
were still blocking positive tests. Those original uncommitted raw traces were
lost when the executor workspace was replaced. They are not reconstructed or
represented as newly executed evidence. All candidate acceptance must be rerun.

The published v12 complete evidence archive remains in Git. Whole-PyTorch
replacement remains HOLD; a source reconstruction or isolated build is not an
end-to-end qualification result.
