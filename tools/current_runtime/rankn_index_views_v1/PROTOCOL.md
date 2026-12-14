# Rank-N select, narrow and slice, opcode 160

The inherited transaction and response framing are unchanged. Commands contain
eight little-endian 64-bit words:

| Action | Command words |
| --- | --- |
| `select.int` | `[160, 1, 1, source, dimension, index, 0, 0]` |
| `narrow` | `[160, 1, 2, source, dimension, start, length, 0]` |
| `slice.Tensor` | `[160, 1, 3, source, dimension, start, end, step]` |

Dimensions and index arguments use signed 64-bit two's-complement encoding.
Sources are live public Tensor handles or ordinary backward references to an
earlier result in the same frame. Unused words must be zero; there is no external
argument payload. A success record contains opcode 160, error zero, a fresh
Tensor handle and payload length zero. Existing opcode 147 queries, reads,
copies and releases consume the result.

## Domain and indexing

The inherited view admission accepts CPU F32, Bool, I64, F64, F16 and BF16
(codes `0,1,2,4,5,6`), with no gradient buffer, requires-grad flag or operation
history. Existing views are admitted only when their complete retained root
also satisfies the parent's noAD and ownership checks.

Input ranks are one through 64. Select removes one dimension and may produce
a scalar. Narrow and slice preserve rank. Scalar input is refused: select and
slice return status 2; narrow returns status 7. Negative dimensions normalize
against the source rank.

Select normalizes a negative index by adding the dimension size and requires
the resulting index inside that dimension. It advances the Storage offset and
removes the selected dimension/stride. An empty selected dimension is refused.

Narrow requires nonnegative length, normalizes a negative start and requires
the full interval to fit. Start may equal the dimension size for zero length.
It advances the offset, changes one dimension length and retains its stride.

Slice requires a strictly positive signed step. Start and exclusive end are
normalized and clamped into the selected dimension. An end before start gives
an empty result. Callers encode omitted start as zero and an open end as
`INT64_MAX`; this protocol has no optional-object encoding.

Final shapes and addresses retain the parent's bounds: dimensions at most
262144, at most 16777216 logical/Storage elements, nonnegative signed-64 strides
and offsets, and supported ordinary byte offsets. Offset arithmetic requires
an exact supported byte representation. Final stride words and complete result
geometry are validated before publication. Signed slice-length overflow is
refused. Upstream invalid shape observations remain documented differences and
are never admitted as native tensors. Encoded large-empty-offset ABI is outside
this profile.

## Ownership

Each result has a fresh descriptor and geometry while preserving dtype, payload
bits, data Storage identity and shared Version identity/value. No element data
is copied or changed. Extended-rank views own independent geometry allocations.

The inherited `to_view_root_retain` directly retains the original nonview root
with its incarnation. Releasing intermediate views does not break the chain.
Public-root release revokes public lookup while dependent views keep the actual
root, data and geometry alive. Query word 11 reports that root's non-owning
Tensor identity; it does not renew public permission. Last-view release permits
the existing collector to reclaim the retained root and all remaining owners.

## Refusals

| Status | Relevant meaning |
| --- | --- |
| `1` | Invalid, stale or nonpublic handle through inherited lookup |
| `2` | Invalid dimension, select index or narrow start; scalar select/slice |
| `7` | Unsupported version/action/admission, nonzero reserved words, invalid narrow length, nonpositive slice step, scalar narrow or unsupported result geometry |
| `9` | Invalid internal descriptor/ownership invariant |

Resource and framing errors retain their existing statuses. The parent's whole
trial transaction must undo earlier successful commands when a later command
fails, preserving the complete committed Owner, pointer, extent, data, geometry
and reference counts. Runtime qualification requires actual execution and
independent archive replay. This protocol does not establish a Python `torch`
namespace, autograd, other devices or the complete PyTorch API.
