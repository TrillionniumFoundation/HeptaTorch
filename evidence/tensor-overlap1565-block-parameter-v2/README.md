# Overlap view VJP1565 block parameter correction

ROOT retrieved both complete actual aggregates (5,119,652 and 5,119,719 bytes), applied the eleven frozen edits and reversed them exactly. Only rankn_overlap_view_vjp_fill changed among 1,565 complete function bodies. Other bodies, command and function order remain identical.

The unchanged 10,026-byte verifier checked all ten blocks and twelve edges, including six exact parameter projections. Original ok0/ok1 have 17 parameters; corrected blocks have 16 under the unchanged backend limit. Two scalar calls recompute width from the same dtype. Both complete helper bodies establish width 4 for dtype0, 8 for dtype4, 2 for dtype5/6 and zero otherwise. The original checked division precedes the loop. Every old instruction, mutable-buffer/Owner operation, rounding step and error path remains unchanged; broad effect declarations remain intact.

The source package contains the full revised runtime, before/after bodies, unchanged helper bodies, fixed builder/partitioner, complete inverse, verifier and result. ROOT also reproduced the original block-bound failure and corrected structural parse using the reviewed V8 port. Actual Python SOURCE, cold compilation and native numerical qualification remain pending. Historical unknown model sessions and missing SSA evidence remain unknown.
