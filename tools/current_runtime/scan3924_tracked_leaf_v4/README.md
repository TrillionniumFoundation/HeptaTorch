# Dense tracked rank-N descriptor admission

Direct opcode 147 construction of a rank-five F64 tensor, followed by
`requires_grad_(True)` and `cumsum(-1)`, returned native status 9 in the
e9aeb056 image. The object audit still succeeded. The existing rank-five
view-based scan matrix did not exercise this direct dense constructor.

The refusal was in `rankn_lookup`: `rankn_descriptor_valid` admitted scan
nodes, supported views and gradient objects, but its inherited fallback did
not admit the dense tracked F64 leaf. The successor inserts the existing
strict `scanad3845_chain` predicate after the existing gradient branch and
before the unchanged inherited fallback. The same predicate already admits
tracked scan parents and checks complete geometry, initialized Storage,
Owner identity, version, generation and gradient binding.

Only `rankn_descriptor_valid` changes. The other 3,923 full-source bodies and
3,719 retained bodies, their placement, and all imports remain byte-identical.
Unit 04 keeps its original 256 signatures. The added predicate call is local
to that unit: external calls remain 31,898, with 870 entries of headroom.
All original source, grammar, SSA, namespace controls and capacity limits are
executed through the complete predecessor chain. Both the source checker and
paired builder have complete reversible source derivations.

The initial complete v4b source phase passed with exit 0, complete stdout and
stderr EOF, under the original 1,200-second limit. Its full report is included.
The preceding v4 attempt incorrectly expected 31,899 external calls; that
failure is retained and corrected by the actual call census. An earlier
concurrent source attempt was terminated with signal 9. Neither attempt is
treated as a passing source gate.

The separate one-unit diagnostic image passed actual direct rank-five
F32/F64 construction, cumsum, backward, gradient read and release; I64 and
Bool construction, read and release also passed. That image reused 30 object
files and is explicitly not a cold-build qualification. Complete new paired
cold builds and the unchanged 480-case scan regression are separate gates.

The full PyTorch rewrite and all broader subsystem acceptance contracts remain
open. This package does not transfer old physical qualification to new files.
