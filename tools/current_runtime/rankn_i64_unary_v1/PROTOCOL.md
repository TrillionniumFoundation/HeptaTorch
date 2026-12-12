# Rank-N I64 unary operations: protocol 157 version 1

Each request uses the existing eight-word, 64-byte command record. Words are
little-endian unsigned 64-bit values.

| Byte offset | Meaning |
| --- | --- |
| 0 | Opcode `157` |
| 8 | Version `1` |
| 16 | Action `1` neg, `2` abs, `3` sign, `4` bitwise_not |
| 24 | Existing public Tensor handle or an earlier same-frame result reference |
| 32, 40, 48, 56 | Reserved; all zero |

A success returns opcode157, status zero, a fresh public Tensor handle and zero
payload bytes. Query/read the output with protocol147. The surrounding runtime
rolls back an entire failed frame and publishes no partial results.

## Domain and semantics

Inputs are live CPU I64 Tensors without gradients, rank0–64. Checked source
geometry supports noncontiguous, overlapping and zero-stride layouts, nonzero
element offsets and empty shapes. Nonempty output is limited to16,777,216
elements; original allocator, request and response bounds remain in force.

Negation, absolute value and bitwise inversion operate on all64 bits. Negation
and absolute value of INT64_MIN return INT64_MIN, matching the pinned CPU
reference. Sign returns I64 -1,0 or1. Inputs remain unchanged. Each output owns
fresh Storage and Version, starts at offset zero and uses the measured default
unary output strides.

The checked TensorIterator layout planner receives the same source geometry
twice. The independent collector additionally calls actual torch.add(x,x) to
test that layout premise. Unary expected values come from actual torch.neg,
torch.abs, torch.sign and torch.bitwise_not. All5,148 successful unary outputs
in the recorded matrix had identical default layout to the repeated-input
binary result.

Empty shapes still pass inherited output-layout checks. The reference and HIA
both reject32 operation requests with huge-empty output-stride overflow; these
refusals remain in the original reference and native streams.

| Status | Meaning |
| --- | --- |
| 1 | Missing, stale, wrong-kind or invalid same-frame Tensor handle |
| 2 | Shape, output-count or output-layout rejection |
| 3 | Actual allocation failure |
| 7 | Invalid version/action/reserved word or unsupported dtype/gradient state |
| 9 | Internal descriptor or checked-access inconsistency |

Version, action and reserved words are checked before handle lookup. The
single-input wire handler retains the inherited reduction validator and
result-publication semantics; the operation and response opcode change.

Other dtypes, autograd, accelerators, out/in-place variants and complete public
Python/C++ schemas are outside this opcode. Its finite CPU qualification does
not close full PyTorch declarations or system contracts.
