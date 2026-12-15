# Triangle graph command 60011, revision 1

The existing HTORCH03 framed Owner protocol carries eight little-endian u64
words per command:

| Word | Meaning |
|---:|---|
| 0 | 60011 |
| 1 | Version 1 |
| 2 | 1 for lower triangular (tril), 2 for upper triangular (triu) |
| 3 | Existing live public Tensor handle, including a valid request-local reference |
| 4 | Complete two's-complement signed-int64 diagonal bit pattern |
| 5 | Reserved, zero |
| 6 | Reserved, zero |
| 7 | Reserved, zero |

The success record uses the original 32-byte response encoding. Its opcode is
60011, status is zero, value is the new public Tensor handle, and payload length
is zero. Metadata and numerical data are read through the existing public
commands; no second output format is added.

Version, action, and all three reserved words are validated before handle
lookup. A malformed header returns status 7 even if its handle is invalid.
An absent, stale, or unresolved handle returns status 1. F32 ranks below 2
return shape status 2; ranks above the public F32 graph's four-dimensional limit
return status 7. Other dtypes return status 5. Allocation failure uses existing
status 3. An internal violated ownership/graph invariant uses status 9.
Any failed frame is subject to the inherited complete Owner transaction.

For F32 rank 2 through 4, the output has the input shape and fresh contiguous
Storage. Contiguous strides multiply max(extent, 1), including empty outputs.
The diagonal comparison is exact across the complete signed-int64 domain.
Excluded positions contain all-zero F32 bits; selected forward bits are copied
unchanged. Empty outputs do not evaluate any division by an empty extent.

If the input does not require gradients, the output does not require gradients.
If the input requires gradients, the output records graph operation 60011 and
retains the original graph parent. Existing command
(57, result_handle, seed_handle, retain_graph) performs ordinary graph
backward. Existing command 93 retains a nonleaf gradient, 59 reports whether a
gradient exists, 91 exports its public Tensor object, 70 clears a gradient to
None, and 41 releases a public Tensor reference.

The backward action applies the same triangular mask to the incoming gradient
and passes each contribution to the existing graph accumulator. A numerical
input/output value is not saved by this operation. Source and output Version
counters are independent; source views retain their original shared Version.
Checks belonging to other graph nodes are inherited unchanged.

This entry does not admit other dtype graph families, rank 5 through 64 AD,
in-place triangular mutation, an out= destination, or higher-order
create_graph. Entry 60010 remains the separate frozen six-dtype rank-N
forward operation and continues to refuse AD.
