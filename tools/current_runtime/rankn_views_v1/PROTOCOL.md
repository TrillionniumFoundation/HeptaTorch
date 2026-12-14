# Rank-N transpose and permute, opcode 159

This independent native profile extends the complete frozen kernels1466 source
`d764c800fd50f693ae33e65999eb9603399e2245952535eda51eaca0240ed180`.
It does not change that profile or the current default. This document describes
the implementation contract; native qualification is recorded separately.

## Requests and responses

The existing transaction frame, command table, 64-byte commands and response
prefix remain unchanged. The two commands are:

```
[159, 1, 1, source_handle, dim0, dim1, 0, 0]          # transpose
[159, 1, 2, source_handle, axes_offset, axes_count, 0, 0] # permute
```

The source accepts a live public Tensor handle or the existing reference to an
earlier command result in the same frame. Signed dimensions use their complete
64-bit two's-complement representation. Transpose normalizes each dimension
against the source rank; for rank zero only `0` and `-1` are valid.

Permute requires exactly `rank` signed dimensions. Every normalized dimension
must be unique and in `[0, rank)`. The axes payload is an array of 64-bit words
at an absolute, eight-byte-aligned offset after the entire command table. The
complete range must fit the request. These offset rules also apply to the empty
axis list for a scalar; `axes_count=0` is valid at a legal payload offset.

The response prefix is `[159, status, result_handle, 0]`. A successful result is
a fresh real type-1 Tensor handle. There is no inline data payload. Existing
opcode 147 query, logical read, detached alias, copy and release commands can
consume the result. Identity permutations, same-axis transposes, scalars and
empty tensors still produce a distinct view Tensor.

## Scope and refusal behavior

The implementation admits CPU F32, Bool, I64, F64, F16 and BF16 (public dtype
codes `0,1,2,4,5,6`), ranks zero through 64, and sources with no gradient buffer,
requires-grad flag or operation history. Existing real noAD views are admitted;
their retained base must also satisfy the noAD admission. This operation does
not establish autograd, sparse, complex, quantized, device or distributed
coverage.

The source geometry keeps the existing checked bounds: dimensions at most
262144, at most 16777216 logical elements and Storage elements, nonnegative
signed-64 strides and offsets, and an ordinary byte offset at most 1073741824.
All actual addresses and geometry products retain the parent checks. Empty
offsets may exceed Storage length only in the parent's supported ordinary empty
case. Encoded large-empty-offset ABI is outside this profile.

Status 7 reports unsupported version/action/dtype/noAD state, nonzero reserved
words, a wrong permute dimension count, or duplicate dimensions. Status 2
reports an invalid dimension. Status 100 reports a malformed axes payload
range. Existing handle and resource failures retain their parent status; an
invalid internal ownership or geometry invariant is status 9. Argument
validation precedes geometry allocation. Any failed command uses the original
whole-Owner trial transaction, including undoing earlier successful view
creation in the same failed frame.

## Data and geometry ownership

Only shape and strides are reordered. No element is converted or copied, so
floating-point payload bits and noncanonical Bool bytes remain in the same
physical Storage. Storage offset, dtype, element count, Storage identity and
Version identity/value are unchanged.

A result owns its own Tensor descriptor. Rank at most four retains inline
geometry. Higher ranks own an independent `64 + 16 * rank` byte geometry
allocation with the parent's exact private-hold tag, descriptor incarnation,
shape, strides, count and reverse ownership association. A source and any two
views may share data Storage; they never share a private geometry allocation.

The implementation calls the existing `to_view_root_retain` after constructing
the alias descriptor. It retains the original nonview root directly. A view of
a view therefore points to the same root instead of retaining an intermediate
view. Descriptor fields use their existing meanings:

| Descriptor word | Byte offset | Meaning |
| --- | --- | --- |
| 26 | 208 | Internal node reference count |
| 51 | 408 | View flag, set to 1 |
| 75 | 600 | Number of retained incoming base references on a root |
| 77 | 616 | Temporary dtype-audit reference counter; zero at boundaries |
| 80 | 640 | Original root descriptor node |
| 81 | 648 | Root creation incarnation |
| 82 | 656 | Shared Version snapshot at view creation |
| 83 | 664 | Retained-base flag, set to 1 |

The view retains both its ordinary Storage/Version owners and one internal root
reference. Releasing the root's public reference revokes public lookup while
keeping the actual root descriptor, data and private geometry alive. Releasing
the last dependent view releases that retained edge; the existing collection
and retained-row release paths then reclaim the root and its geometry. Version
snapshots must never exceed the current shared Version. No new backward edge
or operation record is created.

## Query base identity

The parent query document named word 11 `base_handle`, but its implementation
copied descriptor word 83, a retained-base flag. This profile corrects that
single field to report the actual root descriptor's type-1 Tensor handle.
Nonviews report zero. Word 10 remains `is_view`.

The returned base handle is a **non-owning diagnostic identity**. Reading it
does not create, retain or renew a public reference. After public release it
still identifies the root held by views, but a public lookup using that stale
handle is refused. The root node/incarnation, full root geometry and shared
Storage/Version must also be bound independently in physical-memory replay;
the flag alone is not a base identity.

## Exact parent changes and invariant separation

The composer carries complete before/after bodies for `command`,
`rankn_descriptor_valid`, `to_view_base_node`, `to_view_base_release` and
`rankn_write_query`. Every other one of the 1461 parent functions is preserved
byte for byte. Removing the eleven added functions and reversing the five
changes must reproduce the complete 1466 source, including all non-function
bytes. The original global `private_tensor`, `public_node`, legacy rank guards,
allocation, retain/release, collection and audits are unchanged.

The complete original geometry validator is inherited with only seven
zero-accumulator terms separated: offsets 208, 408, 616, 640, 648, 656 and 664.
The regular extended descriptor check requires zero audit scratch, exactly
matching internal/retained base-reference counts, and either entirely absent
view metadata or a complete retained root with matched dtype, Storage,
Version, incarnation and strictly older creation identity. Extended view
descriptors have no incoming base references because chains flatten to roots.

Only the two existing base resolution/release functions use the new scoped
private-base reader. Rank at most four still calls the original private reader.
An extended root must pass the complete geometry/noAD checks, have no view/base
fields itself, have positive equal internal and retained-base reference counts,
and have an audit scratch count no greater than that count. Allowing this
bounded scratch value is necessary while the existing dtype audit enumerates
multiple views of one root; its final check independently compares and clears
the count. This does not open the general legacy private Tensor gateway to
rank-N operands.
