# Native logical axes, independent opcode 231

This profile extends the exact logical2322 source whose complete inverse is the fixed options2317 source. It adds nine HIA functions and one preserved dispatcher alias, giving 2332 functions. It does not redefine opcode 230 or change any inherited operator body.

## Request

The existing command envelope carries eight little-endian unsigned 64-bit words:

| Word | Meaning |
| --- | --- |
| 0 | Opcode 231 |
| 1 | Wire version 1 |
| 2 | Action: 1 any, 2 all, 3 count_nonzero |
| 3 | Public input Tensor handle or a valid earlier same-frame result reference |
| 4 | Dimension count; 18446744073709551615 means None |
| 5 | Byte offset of the dimension payload |
| 6 | keepdim, exactly 0 or 1; action 3 requires 0 |
| 7 | Reserved, exactly 0 |

None and the explicit empty tuple have no payload and require offset 0. The empty tuple uses count 0. Counts 1 through 64 reference that many little-endian signed int64 dimension words. The existing rankn_wire_range validator requires the complete aligned payload to lie after the entire command table and inside the request buffer.

The dimension count sentinel is a wire distinction, not a negative axis. Python integer and single-element tuple forms share the same native representation; the fresh Torch reference observes both forms.

## Dimensions and output geometry

None selects every input dimension for each action. For any and all, the empty tuple selects no dimensions and produces a fresh elementwise Bool result of the input shape. For count_nonzero, the empty tuple selects every dimension, matching the pinned upstream sum-based implementation.

Axes normalize against rank, with scalar inputs using an effective rank of one for validation. Scalar dimensions 0 and -1 are accepted. Duplicate axes are rejected after normalization, including 0 with -rank and scalar 0 with -1. A dimension outside the signed valid range is rejected.

With keepdim false, selected dimensions are removed. With keepdim true, selected dimensions have size one and the original rank is retained. Scalar results retain rank zero. The result has fresh canonical C strides, storage offset zero, an independent Storage and Version, no view relationship and no autograd node.

The inherited checked shape/count/stride helpers bound allocation. For example, shape [0,4097,4097] is a valid empty input, but removing dimension zero requires 16785409 outputs, which exceeds the inherited 16777216-element allocation bound and is refused before a large output allocation.

## Values and dtypes

The admitted input dtypes are F32 (0), Bool (1), I64 (2), F64 (4), F16 (5), and BF16 (6), with rank 0 through 64. any/all produce Bool; count_nonzero produces I64. Integer truth is nonzero. Floating truth recognizes signed zeros as false and every nonzero value, infinity and NaN as true. Every stored Bool result is canonical 0 or 1, including noncanonical Bool inputs.

Output elements initialize to false for any, true for all, and zero for count_nonzero. The kernel then reads every source logical element through rankn_checked_linear_offset and accumulates into the surviving-dimension index. Empty inputs never attempt a source Storage read. If an unselected dimension is empty, the output is empty; if all empty dimensions are selected, the remaining output cells contain the operation's identity.

Input handles first pass the unchanged public resolver and ordinary descriptor validator. A rejected ordinary descriptor is checked through unchanged view_ro211_lookup(action2), including its complete typed public-state and view Version checks. The helper preserves the saved view version. A live result and status0 are required before reduction. The change is scoped to this command; global lookup, validators and graph rules retain their bodies. Logical outputs are nondifferentiable. The finite suite retains and compares leaf/view graph, gradients, versions, complete physical bytes and lifetime behavior before and after reduction. Typed grad leaves and views use existing opcode211/action4 for cleanup; detached results use opcode147/action5.

## Response and errors

The existing response framing is retained: opcode 231, inherited Owner status, the fresh public Tensor handle, and payload length zero. A failed result returns no handle or payload. The inherited transactional frame owns rollback, including earlier successful allocation, release, alias creation and gradient state changes.

Malformed version/action/keepdim/reserved fields or invalid payload framing return status 7. Dimension count outside 0..64 and the None sentinel, invalid or duplicate normalized axes, and output count overflow return status 2. Invalid public handles and descriptor failures retain the existing status 1 and 9 behavior. The entire inherited dispatcher remains available through the preserved alias.

## Binding and qualification

Composition admits one exact lineage: options2317, 7205603 bytes, SHA-256 1d5ea872f0d76a484ebfbffaec91534f512e6d07fa2b64469ce9439237e83820, followed by the complete pinned logical230 router and kernels. The composer proves this with a byte-for-byte inverse and forward recomposition, scans inherited dispatch bodies for opcode 231 collisions, verifies every reused helper body and all new native function/branch arities, then proves a complete logical2322 inverse.

Source validation alone does not qualify runtime behavior. Fresh compiler, native execution, actual Torch collection and complete retained-evidence replay must all succeed. Neither a passing finite gate nor this document declares a complete PyTorch rewrite.
