# Preserve incoming layout through Half clone backward

The retained-gradient sum needs the original incoming gradient's layout. The
ordinary Half/BFloat16 backward path copied that gradient into a canonical tensor
at every clone edge. Values remained correct, but a later retained sum lost the
incoming strides used by the native TensorIterator layout selection.

The actual failing example has shape `[2, 1, 3]`, a leaf with strides `[3, 0, 1]`,
and an incoming gradient with strides `[1, 2, 2]`. The first retained gradient is
contiguous. On the second backward, Torch's out-of-place sum selects strides
`[3, 6, 1]`. Runtime2909 selected `[3, 3, 1]`. Both dtypes failed, including held
references to each old retained-gradient object.

This successor preserves the incoming tensor through identity clone edges. It
still makes a separate contiguous copy for the first retained gradient and a
separate copy obeying the leaf's layout contract before leaf accumulation. A
later retained sum allocates a fresh tensor, obtains its layout from the existing
two-input native `integer_pointwise_layout`, and runs the existing exact Half or
BFloat16 arithmetic. Public input seeds remain unchanged and are never rebound
as `.grad`. The original command collector releases temporary owned copies.

## Exact source and native image

Run `compose.py --parent <exact2909 aggregate.hepta> --output <fresh directory>`.
The composer changes `halfclone2806_backward`, `halfclone2806_step`,
`halfclone2806_accumulate` and `halfclone2806_retained_sum`, adds one incoming-layout
helper and preserves four original bodies as unused aliases. It checks the whole
parent inverse, unchanged remaining 2,905 bodies, call arities and the call DAG.

The actual 2,914-function source is 9,503,602 bytes with SHA256
`78fcc927f4f2cd40cf4244fc085511f8648797c6a3386a8459b68bb47b46539e`.
The actual cold native image has SHA256
`964eb056eb817cfa15735104d48c1a6a078b42a344fba5afc92cae9fd4c9f3d1`.

## Same-image validation

All three populations passed on this exact image:

| Population | Cases | Native frames | Complete Owner observations |
| --- | ---: | ---: | ---: |
| Original normal108 | 108 | 21,060 | 42,120 endpoints |
| New layout96 | 96 | 23,424 | 46,848 endpoints |
| Original typed leaf-layout24 | 24 | 1,008 | 3,816 snapshots |

The first two gates compare all fourteen Tensor fields, raw logical and physical
bytes, Version values, TensorImpl/Storage alias relationships, repeated backwards,
gradient clearing, retained old gradients and final ownership cleanup. Every
case passed with zero differences and native child exit 0. The normal108 and
layout96 references are fresh actual Torch observations, each executing the
complete original oracle's eleven provenance checks in the same process.

The96 population covers both dtypes; scalar, permutation, holes, arbitrary
singleton strides, zero singleton strides, empty rank-one/rank-four tensors and
expanded leaves; contiguous, transposed and hole seeds; and retained/non-retained
clone chains. Runtime2835 had 48 failing cases with 972 stride differences;
runtime2909 reduced this to two failing cases with 60 differences; runtime2914
passes all96. The archived earlier failures remain available.

This closes the four demonstrated ordinary clone-layout/Version defects. It does
not claim complete PyTorch compatibility. The separate true-view to ordinary
clone/backward bridge is developed and qualified in a following successor.
