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

`--with-alias-seed` uses the full public descriptor validator for external F64
seeds, preserving the existing storage, root, geometry and version checks. The
retained-gradient capture path accepts this separately validated external input
while retaining its original internal-gradient check. Capture gathers logical
elements for its own output; VJP reduction still sees the original physical
seed strides. Internal ownership validators are unchanged.

The v15 cold image (`85fc1e170adb7dee27199b36dcfd43b40f489aa9e1d9929418988d5f5883cc6c`)
passed all original 32 numerical/lifetime and eight multi-view cases. Its added
controls remained incomplete: 12/16 independent, 4/6 external seed, and 4/16
self-multiply. These results identified missing public-descriptor routing for
self-multiply and the retained capture input restriction. Both are development
fixes awaiting the next complete native execution. The six seed controls also
verify that logical NaNs are rejected, NaNs confined to storage gaps are ignored,
out-of-domain strides are rejected, and a refused seed leaves the graph usable.

The v16b cold image (`a9e2ef468179b93d57a456b2d7d9ec1eb18294d5cee1cb60f90cd425a061ad85`)
passes all six external seed controls, including lifetime and wire replay. The
independent and self-multiply populations each pass 14/16, with every lifetime
and wire replay check passing. Their remaining two cases share the F64 rank-N
root `no_grad` fill admission blocker. `fill_patch.py` adds the bounded, fully
validated root path while preserving the original writer and version machinery.

Complete v14/v15 failure observations, v15 original 32/8 qualification, the v15
reversible source package and six original-reference reduction observations are
retained in [development-v15.tar.gz](evidence/development-v15.tar.gz).
The archive has 1,408 files, 1,589,378 bytes and SHA-256
`ea6fa40247cd66e76103a279bf572215145eee326fa2f14ff691e46d11d06b93`.
Its internal index binds every evidence member; an exact extraction round trip
passed before publication. This development archive includes failed cases.

The previous v13b observations were 12/16 independent semantic controls and 2/6
seed controls, with lifetime and replay checks passing for those populations.
Noncontiguous external seed admission and the protocol entry for self-multiply
were still blocking positive tests. Those original uncommitted raw traces were
lost when the executor workspace was replaced. They are not reconstructed or
represented as newly executed evidence. All candidate acceptance must be rerun.

The published v12 complete evidence archive remains in Git. Whole-PyTorch
replacement remains HOLD; a source reconstruction or isolated build is not an
end-to-end qualification result.
