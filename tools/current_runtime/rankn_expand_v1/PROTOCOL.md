# Native rank-N expand and expand_as

Opcode **225**, version **1**, uses the inherited 64-byte records and complete
transaction/response envelopes.

| Word | Action 1: expand | Action 2: expand_as |
| --- | --- | --- |
| 0 | 225 | 225 |
| 1 | 1 | 1 |
| 2 | 1 | 2 |
| 3 | Public source Tensor handle | Public source Tensor handle |
| 4 | Byte offset of signed-64 size list | Public shape-provider Tensor handle |
| 5 | Requested rank | 0 |
| 6–7 | 0 | 0 |

Size lists must be eight-byte aligned, after the command table and completely
inside the request, including an empty list. Handles support earlier same-frame
result references. Success returns [225, 0, result_handle, 0]. Opcode 147
queries, reads and releases the true resulting view.

## Geometry and admission

Output rank is between input rank and 64. Sizes align from the right. A -1
preserves an existing axis and is invalid for a new leading axis. Other sizes
must be nonnegative. An axis changes size only when its old size is one,
including one to zero. Zero cannot change to nonzero.

Unchanged axes preserve their exact source stride. Changed singleton axes have
stride zero. A prepended singleton receives the following output axis's
size-times-stride product; other prepended axes have stride zero. Scalar
expansion has zero strides on all axes.

For example [3]/[2] expanded to [1,3] gives strides [6,2];
[1,1]/[7,9] to [1,3,1] gives [0,0,9]; [0]/[7] to [1,0] gives [0,7].

Supported CPU strided dtype IDs are F32=0, Bool=1, I64=2, F64=4, F16=5, BF16=6.
Source and shape provider both require no-gradient view admission. Gradients,
operation history and incompatible retained roots are refused before geometry
allocation. There is no implicit detach. expand_as reads only the other's
shape; its data, dtype and ownership do not become part of the output.

Each dimension is at most 262144, logical count at most 16777216, and strides
must fit nonnegative signed 64-bit values. Leading singleton products are
checked before multiplication. Empty results do not fail because of a large
intermediate bounded logical count.

## Ownership and transactions

The view shares source Storage, Version and offset, retains the actual root
and creation incarnation, and flattens view chains to that root. Public root
release revokes lookup without invalidating existing aliases. Final release
uses inherited collection. Rank above four has fresh private geometry.

Validation precedes allocation, then native fill and the unchanged
rankn_shape_views_descriptor, rankn_index_views_finish, rankn_make_descriptor
and to_view_root_retain create the view. Complete inherited descriptor and
ownership validation remains mandatory.

| Status | Meaning |
| --- | --- |
| 1 | Invalid, missing or released public Tensor handle |
| 7 | Unsupported header, gradients, shape, rank or representability |
| 9 | Internal descriptor or ownership invariant failure |
| 100 | Invalid size-list alignment or complete payload range |

Allocation failures retain inherited status. Any failure rolls back the whole
request, including successful prefix commands, and publishes no partial result.
There is no new autograd formula, accelerator implementation, Python binding or
full PyTorch API qualification.
