# Inactive where conversion-layout successor

This independent 1512-function candidate derives from the explicit data-alias-fixed 1493 source 0433ad83. The current 247-source qualifier retains source69caa8 and ELF144944. No qualification transfers.

The original F32/F64 to F64 and I64/F32 to F32 promotions keep their value casts. New private geometry records represent the layout of the frozen upstream conversion. Data reads still use each original operand's address, stride and element width, and selected values undergo the existing single cast. Same-dtype opaque words and all original commands remain unchanged.

The original dense path remains. A newly admitted non-dense converted operand has at most262144 elements and retains the original rank/stride/width restrictions. Empty converted inputs use the original dense predicate. This is a bounded CPU noAD proposal, not the complete upstream dtype/schema domain.

19 functions are added and two complete bodies change;1491 other parent bodies retain exact text and order. All existing context fields and four rank-dependent arrays retain offsets. Private geometry adds192 fixed bytes and24 bytes per dimension:448+56r total,4032 bytes at rank64. No public Tensor/Storage/Version is added. Failure rollback still depends on the original public Owner trial; no direct-entry cleanup or OOM qualification is claimed.

The unchanged fixed builder parser and independent local SSA/call/branch typing checker have run. Those are static results only. No new SOURCE, compiler, Torch reference, candidate/native/pure execution or default entry has run. The first checker failed on its own bytes-versus-string signature representation; its full source and raw SDK remain. The corrected checker only decodes its local signature comparison representation.

Frozen upstream sources support this design, but real observations of newly admitted gapped, overlapping, zero-stride and empty promoted inputs remain pending. Original fixed48 cases44/45 are Torch broadcasting errors and remain refusals. No old expectation or observation is rewritten.
