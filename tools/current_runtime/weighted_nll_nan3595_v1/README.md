# Weighted NLL and log-softmax NaN propagation correction

This source-only successor reconstructs the complete Saved3595 parent from its three complete source parents and preserves the original Saved correction inverse. It then changes exactly two whole functions, with forward and inverse byte equality and no new functions or public opcodes.

The reduced weighted NLL VJP places the already computed gradient first in the existing exact multiplication helper. The original division, negation, Saved access, index selection and gradient accumulation remain unchanged. Log-softmax backward summation uses the existing exact addition helper so a source NaN keeps its sign and payload. The global addf, mulf, divf, expf and fmaf implementations and all caller bodies remain byte-identical.

The complete local source gate passed for 3,595 functions, all original call/SSA/dense-parser checks, four original composition corruptions and nine new source corruptions. The resulting source is 11,610,551 bytes, SHA256 8f5728cdb9b1028a0e728cc9820d56316a74d99fe8a1e29e9fff99db900fe247. Native compilation and numerical qualification are pending. No prior image qualification transfers.

The original 96 cases, 192 backwards, 1,602 snapshots and 19,224 exact public fields remain fixed. The prior complete public traffic replay exposed sixteen NaN-field differences in four cases, preserved in commit dd52a18f7c657fcd1fb21c41d70e0b5d2af70a71. Finite arithmetic is unchanged except for the two commutative multiply operands. Exact NaN payload, sign, signed-zero and I64 comparisons remain required. The original fourteen-field/Owner qualification stays open; this package does not access child process memory.

The fixed PyTorch source is aten/src/ATen/native/LossNLL.cpp at d0f2af8b66b20da4baa50644c0cd3f887a2eae2e. Its source defines the weighted VJP formula; the original frozen normal public Torch traces supply the exact observed NaN selection on the fixed CPU profile. No new Torch observations were collected for this change.

The first local source attempt selected a stale pre-build copy of the parent composer and correctly failed before native execution. Its entire draft source and observed error are preserved under evidence/local-source-v1; the actual parent producer frozen in the complete old paired build is used by the final source closure.
