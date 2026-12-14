# Rank-N fill163 — inactive source proposal

This draft extends the existing rank-at-most-four in-place fill operation to the
existing CPU noAD rank-N descriptor domain. It is a complete source proposal, not
a SOURCE, compiler, Oracle, native or independent-replay result.

## Exact scope and protocol

The proposed request is eight u64 words:

`[163, 1, 1, input_handle, encoded_fill_word, no_grad, 0, 0]`

`no_grad` must be 0 or 1. Both autograd descriptor fields must already be zero.
The six admitted data dtype codes are F32=0, Bool=1, I64=2, F64=4, F16=5, BF16=6.
The fill word is the same pre-encoded destination scalar word used by wire100;
this proposal does not add a Python scalar-conversion or promotion interface.

Success returns `[163, 0, 1, 0]`. The third word is a scalar acknowledgment, as in
old typed_fill. It does not create, retain or publish another Tensor handle.
Errors return `[163, status, 0, 0]`.

Rank, shape, strides, storage offset, capacity and numel use the complete existing
rankn_descriptor_valid/rankn_geometry_count constraints, including rank0..64,
per-dimension maximum262144 and nonempty numel maximum16777216. Empty descriptors
keep their original geometry admission; no address calculation occurs for an
empty fill.

## Concrete existing gap

The complete parent wire100 route reaches public_node before typed_fill. Both
public_node and typed_fill's valid helper reject rank>4 with status7. The old
taddr also reads the fixed inline geometry slots. The separate opcode147 has six
actions—create, query, read, copy, release and detached alias—and no fill action.
These full bodies are included in origins/. This is a rank-N extension of an
existing operation, not a claim that fill_ was entirely absent.

## Source changes

The complete1487 parent is4,873,464 bytes, SHA256
`9ca6da259f4a0c11a9016f47700d56a0947ea22bc57abd1a2f2eae5dfc761bf1`.

Only command is replaced. Its complete prior body is preserved under
rankn_fill_previous_command. Six full functions are appended, producing1493
functions and4,886,611 bytes, SHA256
`69caa8db34ff3719730d3cc7a748e6dc9aa1964a4820b0ca764d6b3b4c64d93c`.
All1486 other parent bodies, including old typed_fill, all old wire dispatch,
entry, public transaction code and where promotion code, are byte-identical.

The full new rankn_fill_tensor reverses exactly three edits to old typed_fill:
the function name, the admission helper, and the address/store block. All old
encoded-word, Bool, no_grad and Version checks remain present. A checked rank-N
address is required before every store. Descriptor offsets are bytes; the base
already includes the storage offset, so it is not multiplied twice.

The original version_can_bump guard precedes all data writes. The original
bump_version call remains after the loop, including the zero-element path. This
is the inherited implementation proposal; actual fixed-wheel Version behavior
has not yet been observed for this new scope. No Tensor/Storage/Version record is
allocated or retained by these new functions. The existing public transaction
provides the surrounding rollback path; no new actual failure/OOM claim follows
from this static source.

## Provenance and verification boundary

parent-provenance.json binds the complete actual1467 Git source and complete124-
file1487 derivation artifact, then lists all1487 parent function pins. The
complete three-level parent reconstruction is retained. The only old constant163
occurrence is an inert numeric seed-table boundary, not a dispatcher. The new
opcode guard must preserve that reviewed distinction.

complete-body-derivations.json contains complete before/after texts and all
1/3/2/3 edits. Removing the six exact appended bodies and reversing command
restores the entire parent byte string.

static-report.json records local text composition, whole inverses, the complete
parent-body census, and block-local variable/call/branch type/arity checks for the
seven changed or added bodies. It is not the fixed HIA parser/SSA SOURCE gate.
compose.py is a standalone stdlib-only text composer; it has not been invoked as
a SOURCE controller. No H request is included or authorized here.

reference-plan.json freezes the observation questions and geometry families,
not outcomes or a pass count. The next reviewed Oracle must preserve complete
17-field snapshots, physical storage bytes, alias relations, initial/changed
Version and original exception messages. Existing195 qualification, default
runtime bytes and all closed evidence are unchanged.
