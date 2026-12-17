# Initial typed leaf gradient Version successor 2876

The exact actual2873 layout candidate produced the correct first hole-layout gradient values but the wrong Version: the fixed Torch reference produced 0, while HIA produced 1. The full original Version assertion rejected the fifth of 24 sessions. All failure streams, Owner captures, and complete build bindings are preserved separately.

This successor changes two existing functions and adds one helper plus two complete original-body aliases. For a newly selected leaf layout, the helper preserves the gradient allocation distinction: dense and empty layout copies increment the initial Version; a contiguous clone for a positive-stride hole layout leaves the new Version at 0. All unselected preexisting paths retain the original bump. Later in-place accumulation and clearing continue through the complete original functions.

The helper is called from identity-gradient creation and direct-view backward. All allocation, layout, address decoding, typed reductions, Store/Version binding, retain, release, and Owner primitives remain unchanged. The entire 2,873-function parent is independently reconstructed from the 2,876-function result, including the complete previous public bodies.

This change is motivated and checked by the fixed 24-session population: four nonempty and two empty geometries, both Half/BF16, identity and direct-view graphs, hole-layout seeds, retained clone gradients, repeated accumulation, held old gradients, clear, and release. The upstream accumulator also has a steal-and-detach branch conditioned on external input layout and reference counts. This candidate does not claim a universal Version contract for all arbitrary external seeds or reference configurations.

The build uses the original compiler and image16 linker, all fifteen outer input files, three outer processes, and the complete original native artifact reader. The actual build has 55 objects and 56 compiler/linker processes. Partition name: `typed-leaf-version2876-v1`; prefix: `hialeafversion2876`.

Frozen aggregate: 9,389,554 bytes, SHA256 `66b5d07bdb2cb62f62792309db95ba9d0e7d2a0cef1437fa8347beb4b1c85c95`. Actual cold ELF: 10,813,440 bytes, SHA256 `7aa92416175c82e04c621855e0eb8781fb8a65325446c0b3d086e0fb263c2a30`. Cold build admission is separate from all native numerical and inherited regression results.
