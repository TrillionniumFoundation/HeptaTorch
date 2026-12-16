# Int32 bitwise command contract

## Existing record

The extension uses the original eight-word record:

    (158, 1, action, left_handle, right_handle, 0, 0, 0)

Each field is a 64-bit protocol word. The final three reserved fields must all be zero. Version must be 1. The original command validates the header, resolves both public handles, calls the tensor implementation, publishes the result through rankn_created_result and emits the existing response. The only changed call is rankn_i64_bitwise_tensor to rankn_int32_bitwise_dispatch.

| Action | Operation |
| --- | --- |
| 1 | bitwise AND |
| 2 | bitwise OR |
| 3 | bitwise XOR |

The original command rejects actions outside this range and malformed version or reserved words with its existing format-error path.

## Private Int32 route

A left input with dtype identifier 7 enters the new private Int32 tensor. Both inputs then pass the existing rankn_int32_unary_admit function. This preserves the same-dtype, no-gradient policy and the complete private descriptor and storage checks. Other left dtypes enter the unchanged original I64 bitwise tensor; unsupported dtype pairs retain its existing refusal behavior.

Input and output data elements occupy four bytes. Shape and stride arrays, rank, storage offset and all geometry calculations retain eight-byte words. Maximum rank is 64. The inherited bounded nonempty output population is limited to 262144 elements; existing checked shape, storage capacity and allocation rules still apply.

The new operation retains the current Int32 binary broadcasting and output layout. Empty tensors use the corrected four-byte modular stride path and shared signed-stride normalizer. Geometry metadata is never narrowed to the data width.

## Arithmetic and output ownership

The raw four-byte load produces a word in [0, 4294967295]. Bitwise AND, OR and XOR of two such words remain in that range, so the existing I64 bitwise combiner preserves the intended 32-bit pattern without floating-point conversion or a new arithmetic helper. The output descriptor retains Int32 dtype 7 and the existing four-byte store writes the exact resulting bit pattern.

The existing constructor creates the output storage and descriptor. Input ownership, public handle resolution, result publication, release paths and frame transaction behavior are unchanged. Failed admission, incompatible broadcast, invalid storage or exhausted capacity must retain the original diagnostic and rollback behavior. These requirements must be checked through actual raw Owner snapshots and same-process recovery tests.

## Qualification boundary

The source contains three new private functions and one changed command function on the fixed complete acquire2440 parent. The full parent and complete source inverse are required before assembly. Two cold builds, current source/artifact binding, original I64 populations, the complete new Int32 matrix, lifecycle and resource tests are required before a native result can be accepted.

The source workflow runs Python source admission and negative controls. It does not run PyTorch, assemble HIA, execute a native image, establish universal dtype promotion or close a public Python API.
