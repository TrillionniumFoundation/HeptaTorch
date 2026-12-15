# Native triangular coordinate generation

This opt-in HIA extension adds CPU Int64 `tril_indices` and `triu_indices` to
the exact combined triangular/captured-training 2305 source. Seven native
functions and an inherited outer-router alias produce a 2313-function image.
Every inherited function except the outer router remains byte-identical; the
complete original source is recovered by the checked inverse. Existing
triangular materialization and optimizer entries remain reachable through the
unchanged fallback.

The kernel computes the number of coordinates in constant time, allocates only
the returned `2 × N` tensor, and emits coordinates in row-then-column order.
It never allocates or scans a `row × col` input matrix. Empty leading rows are
skipped, and generation takes time proportional to the number of output pairs.
All count arithmetic is bounded before multiplication. Negative diagonal
magnitudes are represented as unsigned words, so the full signed64 diagonal
range can be handled without signed negation overflow.

## Native protocol

A request is one existing 64-byte command record containing eight little-endian
unsigned 64-bit words:

| Word | Meaning |
| --- | --- |
| 0 | Opcode 60012 |
| 1 | Version 1 |
| 2 | Action 1 for lower indices or 2 for upper indices |
| 3 | Nonnegative signed64 row count |
| 4 | Nonnegative signed64 column count |
| 5 | Signed64 diagonal, encoded as its two's-complement word |
| 6 | Dtype 2, the existing native Int64 dtype |
| 7 | Reserved zero |

The response uses the existing `(opcode, status, handle, payload_bytes)` header.
Success returns a fresh independent Tensor, Storage and Version, no payload,
shape `[2, N]`, offset zero and contiguous strides. For `N = 0`, strides are
`[1, 1]`. The first output row contains row coordinates and the second contains
column coordinates. A lower pair satisfies `column - row <= diagonal`; an
upper pair satisfies `column - row >= diagonal`.

The inherited application bounds the output to 16,777,216 elements, giving a
limit of 8,388,608 coordinate pairs. Negative dimensions and outputs beyond this
declared capacity return status 2. Invalid version/action/dtype/reserved fields
return status 7 before dimensions are evaluated. Actual allocation failure
retains the inherited status 3 and full frame rollback. No Tensor is published
until the descriptor and complete output have been checked.

## Count construction

For the lower triangle, each row contributes
`clamp(row_index + diagonal + 1, 0, column_count)` entries. The count is the sum
of an increasing arithmetic sequence and any final full rows. The two regions
are bounded against the output limit before multiplication. Upper counts use
the equivalent transposed lower-coordinate count with the diagonal sign
represented by a separate flag and unsigned magnitude. Coordinates are still
generated in the required original row order.

The output tensor uses the existing allocation, descriptor, public-handle,
Version and collection machinery. The implementation has no host numerical
fallback, Python execution or Torch dependency.

## Building

```sh
python3 -I -S -B tools/current_runtime/rankn_triangle_indices_v1/build.py \
  --parent COMPLETE_TRIANGLE_CAPTURED2305_SOURCE \
  --compiler PINNED_NATIVE_COMPILER \
  --linker-image16 PINNED_IMAGE16_LINKER \
  --output FRESH_OUTPUT
```

Omit `--parent` and supply the pinned `--linker` to reconstruct the complete
shared parent through its original historical source chain. Both successor
builds start from fresh native objects. The builder compares every complete
source, object, copied tool, link request and executable, then rechecks all
bound inputs and child reports. The original paired builder is identified in
`build-origin.json`; its process and artifact verification helpers are retained.

## Current qualification boundary

The initial implementation has completed two native cold builds with all 133
products identical, and an eight-case native smoke run including empty outputs,
rectangular matrices and empty signed64 extremes. Those checks establish an
executable implementation; the full declared population, actual fixed-Torch
reference, lifetime/rollback/resource checks and complete raw replay have their
own recorded gates. No parent numerical result is transferred to this image.

This entry implements CPU Int64 coordinate generation. Int32 output, accelerator
devices and Python-facing factory integration are separate contracts. The
mathematical signed64 boundary checks are identified separately from actual
Torch comparisons. This package does not promote the default runtime or change
the whole-PyTorch HOLD decision.

Upstream public definitions:
[tril_indices](https://docs.pytorch.org/docs/stable/generated/torch.tril_indices.html)
and [triu_indices](https://docs.pytorch.org/docs/stable/generated/torch.triu_indices.html).
