# Rank-N singleton-axis views

Opcode `161`, version `1`, has four actions. Every command has eight u64
words. Signed dimension arguments use their two's-complement i64 encoding.

| Word | Unsqueeze (`1`) | Squeeze all (`2`) | Squeeze dim (`3`) | Squeeze dims (`4`) |
| --- | --- | --- | --- | --- |
| 0 | 161 | 161 | 161 | 161 |
| 1 | 1 | 1 | 1 | 1 |
| 2 | 1 | 2 | 3 | 4 |
| 3 | Public source Tensor handle | Public source Tensor handle | Public source Tensor handle | Public source Tensor handle |
| 4 | Dimension | 0 | Dimension | Dimension-list byte offset |
| 5 | 0 | 0 | 0 | Dimension count, at most 64 |
| 6–7 | 0 | 0 | 0 | 0 |

The dimension list contains consecutive i64 words within the request payload.
An empty list is distinct from squeeze-all: it removes no axes and returns a
fresh genuine view. A scalar accepts dimensions `0` and `-1` for squeeze-dim;
the empty-list and scalar cases still return distinct view descriptors.
Dimensions in a list are normalized against the original source rank before
any axes are removed. Duplicate normalized dimensions are refused. Only selected
dimensions whose size is one are removed. Remaining shapes and strides retain
their original order.

Unsqueeze normalizes a dimension in `[-rank-1, rank]`, inserts a size-one axis,
and preserves every original axis. Its inserted stride is one for an appended
axis, otherwise the adjacent source size times its stride using the existing
64-bit representation. A negative encoded stride is refused. Input and output
rank are bounded by 64; consequently successful unsqueeze requires input rank
at most 63. Existing geometry, storage extent and offset validation remains
mandatory before publishing a result.

Inputs are CPU strided F32, Bool, I64, F64, F16 or BF16 with no autograd state.
Each result has a fresh Tensor descriptor and private geometry, shares the
original Storage and Version, and retains the original root and its incarnation.
Chained views resolve directly to that root. A diagnostic base handle grants no
public lookup permission after the root's public reference has been released.
The existing base-release path performs final reclamation.

Success returns `(161, 0, handle, 0)`. Bad public handles use status 1; ordinary
dimension bounds use status 2. Unsupported rank, duplicate dimensions, nonzero
reserved arguments and unrepresentable geometry use status 7. Out-of-range
request payload uses status 100. Existing allocation failure and transaction
rollback rules are inherited unchanged. A failed transaction publishes no
partial result and retains the original committed Owner.

The recorded functional reference is limited to the frozen ordinary bounded
population. It does not exercise upstream malformed-geometry behavior or
qualify direct rank-N mutation, autograd, device kernels, or full PyTorch APIs.
