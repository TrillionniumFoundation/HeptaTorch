# Native CPU half ABS for dense transposed matrices

This opt-in successor adds only no-grad F16/BF16 rank-2 descriptors
with both dimensions greater than one, exact physical strides
`(1, rows)`, and at most 32,768 elements. It preserves the physical
permutation with the existing integer pointwise layout allocator.
The kernel uses the same vector-group and scalar-tail distinction as
half negation, then clears the result sign bit. Row-major and scalar
admission is unchanged. Non-dense layouts are not included.

Two independent cold builds produced the same 16 objects and ELF
`97491bb81ed5ead0a9fb020f3283454925194662d310806dcd4599e3ade83a79`.
The exact predecessor refused every new setup with full owner rollback.
The locked eager PyTorch oracle matched 36 cases and 67,952 words in
both physical and logical output order, including signed NaNs,
subnormals, infinities, 31/32/33-element vector boundaries and the cap.
Test inputs came from actual F32 views and preserve casts, then exact
half-word writes verified against the backing store. Both dtypes
passed valid-then-stale rollback and retained over-cap refusal.
Logical reads follow release of all three input handles; fresh storage
and version IDs and unchanged input bytes were checked separately.

The dedicated recovery lane cold-builds these exact images and runs all
four inherited matrix observers on the same candidate ELF. This is not
a change to default dispatch and does not qualify general Half views,
autograd, other AVX profiles, or full PyTorch compatibility.
