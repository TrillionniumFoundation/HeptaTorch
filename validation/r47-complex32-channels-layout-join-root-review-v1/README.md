# Exact C32 and C2 channels-layout join

This review compares the original `1301fec9…` C32 source110 with the separately constructed `b5abc742…` C32-plus-C2 parent. The two complete indexes have identical byte counts and SHA-256 pins for 107 of 110 files, including both complete fourteen-file clients. The only differences are the aggregate runtime, its manifest, and `f64_normalization_low_r46_v1.hepta`.

Both complete 194,492/194,748-byte physical owner units were read with immutable versions. Replacing exactly the previously validated 5,924-byte layout function with its 6,180-byte C2 body transforms the first whole unit into the second; the inverse restores every byte. The manifest changes only the candidate label, six instructions, and the two corresponding SHA-256 values. The total remains 4,461 functions, 44,278 blocks and 64 units.

The whole unit inverse and full manifest endpoints are included. The two large aggregate runtime files were not fully reread by this review; their recorded identities are retained rather than promoted into a whole-runtime inverse claim. This join adds no query page-cache optimization and inherits no numerical or complete SOURCE result. In particular, the separately frozen original257 run continues to bind the original `1301fec9…` / `d9e4b4e7…` source/image pair.
