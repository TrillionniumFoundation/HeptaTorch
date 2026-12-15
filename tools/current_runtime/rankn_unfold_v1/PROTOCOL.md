# Native Tensor.unfold protocol

Opcode **227**, version **1**, adds the no-gradient CPU strided view operation.
It uses the inherited HTORCH03 whole-request transaction and eight-word record.

| Word | Meaning |
| --- | --- |
| 0 | 227 |
| 1 | Version 1 |
| 2 | Action 1: unfold |
| 3 | Public source Tensor handle |
| 4 | Dimension, signed 64-bit two's-complement |
| 5 | Window size, signed 64-bit two's-complement |
| 6 | Window step, signed 64-bit two's-complement |
| 7 | Reserved; zero |

There is no auxiliary payload. The source can be an earlier same-frame result
reference. Success returns [227, 0, result_handle, 0]; opcode 147 queries,
reads and releases the resulting real view.

## Shape and stride rules

For a non-scalar source, dimension is valid in [-rank, rank-1]; negative values
wrap once. Let n and t be the source size and stride on the selected axis, w
the window size, and p the step. Valid arguments require 0 <= w <= n and p > 0.

The selected output axis has size floor((n-w)/p)+1 and stride t*p.
The appended final axis has size w and stride t. All other shape and stride
entries stay unchanged. The storage offset is unchanged.

Scalars accept dimension 0 or -1, window size 0 or 1, and any positive signed-64
step. Their output shape is [w] and stride is [1]; scalar stride is not
multiplied by the step.

| Source shape / stride | Dimension, size, step | Output shape / stride |
| --- | --- | --- |
| scalar / [] | -1, 1, 9 | [1] / [1] |
| scalar / [] | 0, 0, 9 | [0] / [1] |
| [5] / [2] | 0, 3, 1 | [3,3] / [2,2] |
| [5] / [2] | 0, 2, 2 | [2,2] / [4,2] |
| [0] / [7] | 0, 0, 2 | [1,0] / [14,7] |
| [2,3] / [3,1] | -1, 2, 1 | [2,2,2] / [3,1,1] |

A zero window is valid and produces an empty result. Its selected axis still
follows the window-count formula; step one gives n+1 positions. A selected
source axis of size zero accepts only window size zero.

These rules follow the complete pinned
[TensorShape.cpp](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/TensorShape.cpp),
Git blob 99e06c707bca016f1989af21f5cec0a4b380c9a2. The complete source and
its license are tracked in the upstream directory.

## Native representation and admission

Input rank is 0 through 63; output rank is 1 through 64. Input descriptors must
pass inherited CPU strided admission. Supported dtype IDs are
F32=0, Bool=1, I64=2, F64=4, F16=5 and BF16=6.

Output dimensions are at most 262144, logical count at most 16777216, and each
stride fits a nonnegative signed-64 integer. The stride product is checked
before multiplication, including on empty and singleton axes. Output shape
prefix products must fit unsigned 64-bit integers, matching inherited geometry
validation, even when a later zero makes the result empty.

These are native representation restrictions, not claims that PyTorch rejects
the same operation. Examples include rank 64 becoming rank 65, a zero window
creating dimension 262145, an overflowing stride product, and an overlapping
view exceeding the logical work bound.

Public lookup enforces no-gradient admission before full descriptor validation.
Requires-grad, stored gradients, operation history and incompatible retained
roots receive status 7. The operation adds no autograd formula and never
silently detaches a differentiable source.

## Real ownership

The result owns a fresh public Tensor descriptor. Its data Storage, Version
and offset are the source's actual shared objects. No data is copied or
converted; raw Bool bytes and floating-point NaN payloads remain intact.

The result retains the actual original root and its creation incarnation.
View chains flatten to that root. Public root/source release revokes lookup
permission while a live view preserves the root and its storage. Mutation
through overlapping or zero-stride windows reaches the corresponding shared
elements and increments the shared Version once.

Ranks above four own independent private geometry; lower ranks use the
inherited inline layout. Unchanged descriptor, root-retention and collection
helpers validate every reference and reclaim the objects after final release.

A first fill pass validates the whole prospective geometry without writing
or allocating. Only then does the operation allocate geometry, fill it, and
construct the retained view. Full inherited storage-span and ownership
validation remains mandatory.

## Errors and rollback

| Status | Meaning |
| --- | --- |
| 1 | Missing, wrong-kind, invalid, stale or unresolved source handle |
| 7 | Unsupported header, gradient/history, argument or native representation |
| 9 | Inherited internal descriptor/ownership invariant failed |

Allocation failures keep their inherited allocator status. Errors roll back
the entire request, including successful earlier view creations or releases,
and publish no partial results. Every expected native error is checked against
the complete committed Owner bytes, length and pointer.

This bounded native protocol entry adds no Python API binding, accelerator
kernel, general autograd rule or complete PyTorch contract qualification.
