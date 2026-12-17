# Actual Bool/I64 in-place unary discovery

The fixed PyTorch 2.15.0+cpu reference was actually called 1,156 times over 289 complete recipes: both logical_not_ and bitwise_not_, twice per recipe. The original input population includes every raw Bool byte from 0 through 255, nine signed I64 boundary patterns, scalar/strided/empty/channel-last geometries, shared storage, rank16 and rank64, zero-stride expansion and two nonzero-stride overlap layouts.

## Observed behavior

All 1,140 successful calls returned the identical Tensor object and kept its Storage identity, exposed the same complete bytes through a detached alias, and increased the shared version by exactly one. Empty successful calls also increased the version. All 578 final aliases survived release of the original Tensor, base and Python backing object with complete storage bytes unchanged.

The 16 actual errors were the two nonempty zero-stride expansion layouts for both dtypes and both operators, on both attempts. Their entire Tensor and alias snapshots, physical storage and versions remained unchanged. The two nonzero-stride overlap layouts actually succeeded; they must not be rejected by a stronger non-overlap approximation. Bool results canonicalized the addressed result bytes, while I64 logical_not_ and bitwise_not_ retained their distinct actual semantics.

## Complete originals

The bounded discovery process took 37.49801949399989 seconds, exited zero with both streams at EOF, empty stderr and no remaining child processes or forced cleanup. The full loaded Torch Python module, extension and CPU library were hashed before and after the actual calls. This capture does not independently repeat the separate whole-installation proof.

The archive HeptaTorch_Inplace_Not_289_Actual_Reference_20261216.zip contains all 20 original files, totaling 502,497 uncompressed bytes. Its 64,479 complete bytes have SHA256 b39a3eeec90fbd731352b8a3507d1d0e4ee5caed3f3943cd03a1a51e72227f80. The original create ACK and independent Library recovery checked every archive member, SHA, POSIX mode and ZIP CRC. The IDs and exact identities are recorded in evidence/discovery-library-v1.json.

The initial resource-launch preparation failed before Torch started because the complete process supervisor dependency had not yet been copied into the new source root. That original failure and the original wrapper are retained. The next wrapper checks the full pinned dependency before creating a control directory; the successful run used a fresh v2 output. No reference predicate was relaxed.

## Qualification boundary

This is the actual reference and a complete preserved discovery result. The new HIA implementation, its full cold build, native comparison, complete Owner and version checks, malformed-request rollback and raw pure replay must pass separately. The original common2778 image and other images receive no new numerical qualification from these observations. The full PyTorch rewrite remains open.
