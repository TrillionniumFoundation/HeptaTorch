# Current3390 non-retaining public source regressions

Seven of the seventeen original finite cases have completed actual HIA source-model execution. Cases 00–06 cover left/right inner nodes, distinct inner nodes in both creation orders, one inner node used on both outer edges, two inner nodes sharing a required leaf, and one required leaf used on both inner edges. The current complete source is 11,114,946 bytes, SHA-256 `f4539917249bb2449ceeda894c4b279ffd68af88a96025bac85f30e4a72022d0`.

The published runs contain 718 public commands, 725 original entry attempts, and 366 complete Owner states. Each original case and independent integer-bit reference is preserved. Public query 94 returns the default false value without changing Owner; setter 93 is never called. Both original backward passes succeed, complete leaf-gradient bytes and shapes match the original reference, and backward on the freed graph returns the original error 7 without changing Owner. Final live node sets are empty.

Every report retains complete source execution histories, response frames, states and state deltas, all 84 words of each observed tensor descriptor, and the original reference. The independent data audit reconstructs every declared state and checks every frame and tensor-to-state binding. The complete case reviewer additionally checks fixture/reference identity and all gradient/lifetime predicates. Cases 03–06 have the combined full review alongside their reports; cases 00–02 retain their earlier published full audits.

`index.json` records the exact completed population and remaining indices. `complete-case-locators.json` contains immutable report and execution-receipt locators; ordered parts bind the complete report when transport cannot return one large blob. The two JavaScript review files are the exact sources used for these data audits.

Cases 07–16 remain pending. These are source-model runs; native execution and Torch execution are false. They do not qualify the full PyTorch rewrite, the current3391 candidate, or the final default runtime. Qualification remains HOLD.
