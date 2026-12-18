# Actual fixed-PyTorch reference for F32 nonleaf16

This source package executes the same sixteen literal rank5/rank64 cases as the
native F32 observer. It uses actual float32 tensors, matmul, sigmoid, tanh and
two real backward cycles followed by an after-free error. The original tensor
observer is unchanged; no gradient or numerical result is supplied by the host.

The complete original F64 driver, worker, coordinator, literal cases and source
index are retained as basis files. The derivation changes dtype and scope
identity, and adds an observed seed-after snapshot. Every original source byte
is recoverable through the recorded inverse. The original eleven provenance
predicates, private interpreter, wheel and official source custody checks,
strict-oracle.lock, original child supervisor, RNG checks, CPU AVX2 profile and
one-thread setting remain unchanged. The complete file inventory is pinned.

Reference execution alone does not qualify a native image. Every native result
must be joined to this reference using all fourteen original tensor fields,
while preserving actual refusals, failed observations and independent Owner
lifecycle evidence. This package contains no expected native output values.
