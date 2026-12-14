# Common1988 bounded seeded Half/BF16 view VJP

This additive source candidate extends the exact common1972 image with opcode 212. It imports the original twelve VJP helpers from closure commit 2da292ac2fd80706cd7cdf8889141cf3e19b7738, three private original seed validation functions, and a complete parent dispatcher alias. Every other one of the 1971 parent function bodies remains byte-identical.

The composer reconstructs the complete original1555 source, checks its complete1542 and1554 inverses, checks every imported full function inverse, and recovers the complete common1972 parent byte-for-byte. Its dependency classification accounts for all109 borrowed helpers:106 match after explicit namespacing; the three differences are fully declared. Seed lookup, descriptor validation and element count use frozen private copies. The current shared GC and private-base gateway remain intact.

## Exact source identities

- Parent1972 SHA256: 958c40ceb7b00375969383b07f8d493b83082687b0a1926989bd3376f91f834a
- Original1555 SHA256: 44145f8cca9d538aaa0c6772f94e184d564df6d45a0370a8ba3dbcd2b69b2a82
- Common1988 SHA256: c6c9880b122da65632044173336de67908994b665be27f54fa2862b37c6f2da9
- Common1988 complete source: 6,252,402 bytes,1988 functions.
- Composition and partition have actually run on the full parent source:36 compile units.

## Numerical scope

The operation takes a real Half/BF16 differentiable view, its strict contiguous leaf base and an independent noAD seed of matching shape and dtype. Rank is5 through64; the nonempty base has at most262144 elements. Supported view geometry is injective, positive-stride and within the visible base. It allocates an independent contiguous noAD gradient of the full base shape, initializes it to zero, then copies original16-bit seed words to distinct base-relative positions.

It preserves the base, view and seed, does not write .grad, and does not consume the graph. This is an explicit single-edge seeded VJP. Automatic backward, multi-edge accumulation and full PyTorch closure are not implemented or qualified here.

## Cold build

Use isolated Python to run build.py with --repository pointing to a complete common1972 checkout, --parent pointing to its fully bound native/runtime.hepta, fixed --compiler and --linker tools, and a fresh --output directory. The builder validates the complete1972 ancestry before and after, reconstructs the source, compiles all36 units without object reuse, and binds all114 actual artifacts. A build result does not transfer either old1555 or parent1972 runtime qualification.

The original numerical gate remains24 cases:12 supported normalized exports and12 implementation-domain refusals,324 wire frames,1128 Owner observations,1452 ordered events,264 public snapshots containing4488 fields,84 native Tensor roles created and released, and12 late transactional rollbacks. Actual fresh reference, native execution and complete raw replay must all pass in the new scope before numerical qualification is claimed. No denominator has been reduced.
