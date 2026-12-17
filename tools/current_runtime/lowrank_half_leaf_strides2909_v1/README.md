# Preserve singleton and empty leaf gradient strides

The ordinary Half/BFloat16 clone backward path allocated a dense leaf's gradient
with the pointwise-result layout helper. That helper returns immediately for
contiguous inputs, including tensors whose unused singleton or empty strides are
nonstandard. The gradient consequently lost those original strides.

For example, a leaf of shape `[1, 2, 3]` with strides `[99, 3, 1]` requires a
gradient with the same strides. Runtime2833 and the combined2908 lineage returned
`[6, 3, 1]`. Empty shape `[0]` with stride `[7]` similarly received stride `[1]`.
All values were correct; the strict metadata contract was not.

This successor copies each declared leaf stride directly after the existing
`is_dense` admission. That includes empty tensors and singleton strides of zero.
The allocation still owns exactly `numel * element_size` bytes at offset zero.
Active dense dimensions fit that extent; unused dimensions do not address any
additional bytes. Hole/overlap leaf gradients and nonleaf retained gradients keep
their previously selected contiguous allocation.

`compose.py --parent <exact2908 aggregate.hepta> --output <fresh directory>` changes
only `halfclone2806_empty_like` and preserves its old body as an unused alias. The
complete parent inverse and all other 2,907 bodies are checked. The 2,909-function
source is 9,490,088 bytes with SHA256
`950051d1ef70821d56a4707aed7b13bfa17e0291189f69321ffb1cdc0063c031`.
The actual cold native image has SHA256
`86707098419308af3aefae04fce58cc1b7de239b4c3d895002a584afab5ba12c`.

Four targeted cases fail on the actual old2833 native image and pass on2909.
The fresh normal108 strict comparison also passes: 108 cases, 21,060 frames,
42,120 complete Owner endpoints, zero field or identity differences. The unchanged
rank-N leaf-layout24 fixture passes on the same2909 image: 24 cases, 1,008 frames,
3,816 complete Owner snapshots.

The larger96-case layout population retains a distinct remaining failure in
repeated retained-gradient addition: shape `[2, 1, 3]`, a transposed incoming seed,
and retained clone gradients. The sum must preserve TensorIterator's singleton
stride choice `[3, 6, 1]`; the ordinary path still returns `[3, 3, 1]`. This successor
does not hide that failure or claim general layout/full PyTorch closure.
