# Bounded F32 two-matmul design

The current proposal changes only the two explicit F64 dtype selectors in the existing bounded two-matmul implementation. Every other condition in those complete bodies is retained. The original direct and incoming-held validators keep the two-level domain, both Saved rows, dtype/shape/gradient flags and full incoming census. Active nonleaf retained gradients remain outside this extension.

The existing arithmetic and accumulation generators already dispatch dtype0 to F32 operations and four-byte storage; the current3348 layer supplies F32 private partial-backward seed, allocation and addition. Ordinary57 must preserve whole Saved preflight and atomic failure; partial58 must preserve its original ready-heap order and local Saved checks, including earlier gradient side effects on failure. Tests must distinguish those two public semantics.

This is a source design, with complete selected body provenance. The actual full3395 source must be read and all proposed old bodies matched before emission. No new code was emitted, no new reference was collected and no native was executed by this design. The ongoing original16 strict3395 acceptance is the execution priority.
