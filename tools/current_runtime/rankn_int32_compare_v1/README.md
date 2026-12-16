# Private Int32 comparisons on the complete acquire2440 source

This additive native layer extends the existing opcode153/version1 entry with
signed Int32 eq, ne, lt, le, gt and ge. It appends four complete HIA functions
and changes exactly one callee in the complete original comparison command.
The predecessor is the entire reconstructed acquire2440 image, not a profile
selected by function count alone. The full application composer must rerun
the original source admission before passing its complete bytes and identity
to patch.apply(parent_bytes, whole_parent_identity).

The input dtype is7 and its physical words are4 bytes. The output dtype is1
(Bool), with one-byte canonical0/1 values. Dimensions, strides, offsets,
handles and all request fields remain64-bit. Signed ordering uses the
32-bit raw value XOR2**31 and unsigned comparison; equality compares raw
values. No floating-point conversion or arithmetic is involved.

The three numeric bodies are complete specializations of the original I64
comparison bodies. The public command keeps every original header, reserved
field, handle lookup, status, response, publication and rollback instruction;
only its tensor callee changes. If the left input has any dtype other than7,
the dispatcher invokes the complete unchanged original I64 implementation.
Both Int32 operands must satisfy the existing complete Int32 admission and
the private copy of the actual current view policy. Gradient-bearing inputs
retain the original explicit refusal policy of this integer path.

The existing F32-named layout helpers are raw four-byte operand-order
functions. Their complete source identities are required, including the
complete Bool output layout and its original huge-empty behavior. There is
no use of the unrelated eight-byte I64 data-layout threshold for Int32
operands. Output storage still follows the original one-byte Bool layout.
The complete original I64 comparison math and Bool-layout functions remain
unchanged. All64-bit geometry and the existing nonempty2**24 element limit
are retained.

source-edits.json records every complete original body, every exact literal
edit, all original and derived identities,12 complete original I64
comparison functions,7 raw-layout/constructor bodies and19 fixed helpers.
Static admission replays the existing complete unary admission and its
private-view derivations. Composition compares all current receiving
bodies, checks the complete original parent inverse, every function's SSA,
the full native call audit and actual outer-dispatch reachability. The
new source adds no external runtime dependency.

Static source checks include nine deliberate source corruptions plus all
seven original unary source controls. Their success is a source result.
It is not a compiler result, native numerical result, Torch result, or a
claim that all PyTorch APIs are implemented.

The complete numerical receiving suite must retain every original I64
comparison input and action, all eight raw-record corruption controls,
all six actual memory-failure/recovery actions, original independent raw
replays and private reference custody. New Int32 gates must cover signed
32-bit extrema and equality, all original broadcast and layout cases,
rank0 through64, huge-empty geometry, Bool storage/layout, same and shared
handles, input/output lifetime, format/type/shape refusals and whole Owner
rollback. Each gate is bound to the newly compiled same image; no old
numerical qualification is transferred by this source layer.
