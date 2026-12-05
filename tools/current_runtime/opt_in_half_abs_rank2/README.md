# Native CPU half ABS for nonempty row-major matrices

This opt-in successor of the exact #142 ELF adds native HIA wire
`3/26` for F16 and BF16 rank-2 tensors with positive element count,
strides exactly `(columns, 1)`, at most 32,768 elements and no
gradient tracking. The existing descriptor allocation and AVX2
word/tail semantics are unchanged. The stride test applies to the
descriptor, not just the visible shape: a real F32 permutation
cast to either half dtype remains refused.

Two independent 16-object cold builds produced the same ELF
`2561f21a761ae9b19ccb83b1e2c646c6be4407aa2a937e7ec32a75c8867b53f2`.
Pinned eager PyTorch matched 394 newly admitted inputs and 412,138
output words, including all bit patterns for each dtype in vector
positions and boundaries before and after vector tails. The exact
predecessor refused all 394 setups without changing its owner bytes.
Output reads confirmed shape, strides, fresh storage and version,
preserved inputs and actual output bytes after releasing the input.
Both dtypes passed a valid-then-stale whole-frame rollback; rank 3,
empty and oversized matrices, and cast permutations remain refused.
Ten original scalar/rank-1 cases matched the predecessor and PyTorch.

The dedicated recovery job cold-builds the exact predecessor and both
candidates, runs the focused comparison, and replays the four inherited
matrices on that same image. It retains build products and original
wire streams. No default routing, other AVX profile, arbitrary layout,
autograd, throughput, or full PyTorch compatibility claim is made.
