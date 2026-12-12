# Opcode 150: I64 broadcast arithmetic with fixed-Torch default layout

This version adds a separate CPU, no-autograd I64 interface to the exact
1,365-function parent. Opcode 149 keeps its explicit C-contiguous contract.
Opcode 150 implements the default output-layout decisions of the fixed
PyTorch `TensorIterator.cpp` within the checked geometry domain below.

## Request and result

```text
[150, 1, action, left_handle, right_handle, 0, 0, 0]
```

Actions 1, 2 and 3 are add, left-minus-right and multiply, respectively. The
numeric operations use the I64 bit patterns modulo 2^64. The request accepts
rank 0–64, dtype 2, no-gradient operands that satisfy the unchanged opcode-147
descriptor and Storage bounds. Both operands remain unchanged, including equal
handles and distinct aliases of the same Storage.

Success returns `[150, 0, fresh_handle, 0]`. Opcode 147 queries and reads the
result. Every result has offset 0, a fresh Tensor owner, data Storage and
Version, and Version value 0. High-rank geometry has its own private hold and
Storage. A fresh result does not retain an input history or ownership edge.
Empty results also receive fresh owners and do not access input element data.

The right-aligned broadcast shape, dimension limits and maximum nonempty
element count (16,777,216) are the same as opcode 149. Size 0 combined with size 1
produces size 0. No division, scalar promotion, alpha, in-place, out argument,
mixed dtype, autograd or GPU semantics are included.

## Fixed output-layout rules

The source reference is
[`aten/src/ATen/TensorIterator.cpp`](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/TensorIterator.cpp)
at Git commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, blob
`427a732b852ce00864bbfbf3bc5e3ac2233555fd`, file SHA-256
`a71a7ec9ba0532bf1380aa8ebc92975e4acb31414cd4b8eeeba650afe9e4490c`.

For equal input shapes, the following fast paths apply in order:

1. If both inputs are C-contiguous, use standard C strides. Empty input
   tensors are contiguous; strides on size-1 axes do not constrain contiguity.
2. If both inputs have rank 4 and channels-last contiguity, use canonical
   channels-last strides. For shape `(N,C,H,W)`, these are `(C*H*W,1,C*W,C)`.
3. If both inputs are non-overlapping and dense and have identical strides,
   preserve those exact strides, including size-1 axes.

Otherwise, expand each operand's strides to the output rank. Missing leading
axes and expanded singleton axes have byte stride 0. Other input element
strides are multiplied by 8 modulo 2^64 and compared as signed 64-bit words.
This conversion matters for admitted large strides on singleton or empty axes.

The axis permutation begins with the fully reversed axis order. Insertion
sorting compares the left operand first and then the right operand. A zero
byte stride makes that operand's comparison ambiguous. Unequal nonzero byte
strides use signed order; equal strides swap only when the first output extent
is larger. An unresolved comparison continues to earlier positions without
moving the current cursor. A strict smaller decision ends that insertion.

If the final permutation is still fully reversed, use standard C strides.
Otherwise, assign byte stride 8 to the first axis of the permutation, then
multiply by each actual extent to obtain the next byte stride. A zero extent
therefore makes later strides zero. Divide the assigned byte strides by 8 to
obtain output element strides. This is not replaced with C layout after a
different permutation has been selected.

## Checked output-stride domain

All output metadata must remain representable by the existing opcode-147
geometry contract. The C fast path and fully reversed permutation use the
existing signed-64 element-stride checks. The dense fast path copies already
admitted input element strides. The channels-last products are bounded by the
validated nonempty element count.

For a genuinely reordered allocation, every byte stride that will be assigned
to an output axis must be nonnegative and at most `INT64_MAX`. Before computing
the next needed byte stride, the implementation checks multiplication by
division. If it would overflow that domain, the operation refuses with status
2. It does not clamp, wrap or silently substitute C strides. An actual zero
extent produces zero by multiplication as specified above. The unused product
after the final assigned axis is not required to be representable.

This rule makes the finite boundary explicit when the upstream implementation's
signed byte-stride multiplication would overflow. Such cases must retain their
actual Torch outcome separately in reference evidence; ordinary successful
reference cases do not establish behavior outside this checked domain.

## Addressing and ownership

Both input reads reuse the parent's checked broadcast-offset helper with each
actual live Storage span. The output store separately calls the validated
rank-N linear-offset helper with the result's real strides and live Storage
capacity. Thus arithmetic is written to the correct physical layout; no
post-hoc metadata-only restriding is used.

The fallback sorter allocates at most 512 bytes for an axis permutation. Its
private hold is captured immediately and released before result construction
on success. Output geometry uses the parent's at-most-1,088-byte scratch
allocation. Failure at any point uses the existing packet transaction to
restore the complete Owner state.

## Errors and precedence

The command validation body is an exact copy of the opcode-149 body except for
its name and two handler names:

| Stage | Status on failure |
| --- | --- |
| Version, action 1..3 and final three zero words | 7 |
| Left handle, then right handle | 1 for invalid/stale/wrong-kind; 9 for invalid descriptor |
| Left dtype/no-gradient state, then right | 7 |
| Scratch geometry allocation | Existing resource status 3 |
| Broadcast shape or count | 2 |
| Fast-path stride check, or fallback permutation allocation | 2 for stride domain; existing resource status 3 for allocation |
| Fallback checked byte-stride domain | 2 |
| Result allocation | Existing resource status 3 |
| Internal Storage, checked address or output-descriptor invariant | 9 |

The first recorded error remains authoritative. Geometry scratch allocation
can fail before shape validation, and permutation scratch allocation can fail
before fallback stride validation, in an exhausted runtime. Failure returns
`[150, status, 0, 0]` and restores the packet's committed Owner state.
