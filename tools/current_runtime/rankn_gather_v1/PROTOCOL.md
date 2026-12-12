# Rank-N ordinary gather, opcode 162

This isolated HIA profile adds ordinary CPU gather to the frozen 1,498-function
shape-view source. The complete result contains 1,505 functions. Opcode 155
retains its previous unimplemented identity; gather uses opcode 162.

## Request and result

| Word | Meaning |
| --- | --- |
| 0 | `162` |
| 1 | Protocol version `1` |
| 2 | Action `1`: gather |
| 3 | Public source Tensor handle or an existing backward frame reference |
| 4 | Public I64 indices Tensor handle or an existing backward frame reference |
| 5 | Signed dimension encoded as a 64-bit two's-complement word |
| 6 | Reserved, zero |
| 7 | Reserved, zero |

A successful response contains opcode 162, the new public Tensor handle, and no
payload. Existing opcode 147 metadata and logical-data reads expose the result.
The output has the source dtype and exact indices shape, fresh Tensor, Storage
and Version identities, offset zero, contiguous strides, and no view base. Its
storage remains live after both inputs are released.

## Finite supported domain

The source storage dtype is F32, Bool, I64, F64, F16 or BF16. Indices use I64.
Both inputs must be CPU noAD descriptors with rank at most 64 and admitted
nonnegative geometry. The dimension is normalized against
`max(source_rank, 1)`. For nonempty indices, `max(source_rank, 1)` and
`max(index_rank, 1)` agree; every nonselected index extent fits the source
extent. Every selected index is nonnegative and below the selected source
extent. Scalar/vector combinations use the same effective one-dimensional rule.
Empty indices produce an empty output retaining their shape.

Each logical index position is decoded independently. Its selected coordinate
is replaced by the stored index, then the source descriptor's actual strides
and offset determine the value address. Dense, permuted, gapped and zero-stride
inputs therefore use the same HIA implementation. The output is independent
storage. Bool writes are canonical zero or one; other dtypes copy the selected
stored word in this implementation.

Ordinary defensive admission and range checks precede result completion. The
inherited transaction layer owns error propagation and allocation rollback.
The qualification population contains valid ordinary inputs only and does not
establish new failure-path or resource-exhaustion qualification.

## Qualification limits

The fixed 4,710-case reference uses finite floating-point words and canonical
Bool. It does not qualify all F16/BF16 NaN payload routes, noncanonical Bool,
AD, dtype promotion, non-CPU devices, Int32 indices, sparse layouts, `out=`,
or the complete public PyTorch API. Its inputs are detached roots. The
implementation admits genuine noAD views, but source-view/index-view gather
and their retained-root lifetimes require separate ordinary interoperability
records.
