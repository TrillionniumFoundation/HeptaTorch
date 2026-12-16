# Native device value primitives

This package adds 22 pure scalar HIA functions and seven exported SysV entry
points to the unchanged 25-function dtype property source. The combined source
has 47 functions and 15 exports. It is a device value implementation for the
frozen Linux x86-64 release C10 semantics, with an immutable default PrivateUse1
name and C.UTF-8 input-byte classification.

The parser consumes one byte per native call and returns an opaque integer
state. The initial state is zero. Finish produces a descriptor or a typed error
code. Grammar errors take priority over index conversion errors; conversion
errors take priority over unknown device names. The accepted grammar is
`([A-Za-z_]+)(?::(0|[1-9][0-9]*))?`. Index text is bounded by signed int32
conversion before the release DeviceIndex low-eight-bit conversion.

All 21 DeviceType enum values have metadata and formatting. The string parser
accepts the original 20 names: Metal has an enum value and a type name but is
absent from the frozen string parse table. The native constructor can represent
all 256 index-byte values. Successful signed index properties use raw u64
two's-complement values; the C header documents this distinction from typed
error results.

String and repr formatting preserve their different frozen conversions.
For example, index byte128 produces `cuda:-128` as a string and
`device(type='cuda', index=65408)` as repr. Byte255 denotes no explicit index.
The explicit string/index overload first rejects an already indexed parsed
value, then applies the nonnegative int64 argument rule before narrowing.

The source contains no buffer access, native allocation, external call,
callback, mutable Owner field, process-global state or host semantic dispatch.
All classification, grammar transitions, index conversions, equality, hashing,
lengths and output bytes are computed in HIA. The host supplies bytes, preserves
opaque values and transports returned scalar results.

## Source checks

`compose.py` calls the complete inherited dtype-property source constructor,
compares all 25 original bodies, reconstructs both complete source inverses,
and verifies the full original scalar-model inverse. It binds the seven entire
frozen upstream Device/DeviceType files and derives the complete enum/parser
table agreement. The pure source model exercises 1,784 parser inputs and
52,561 top-level scalar results, including all 62 added blocks and all 40 added
directed edges. Six changed-source controls cover leading-zero rejection,
index overflow, negative-index repr, reserved descriptor bits, explicit negative
indices and unsupported ordering.

Source models are independent of native execution. New HIA compilation,
two complete shared-library builds, actual C/C++ foreign calls, fresh official
PyTorch/C10 reference observations and independent artifact replay are required
before runtime qualification.

## Integration scope

The old eight dtype exports and all 25 original bodies remain byte-identical.
Their complete runtime population must be executed again on this 47-function
image. Success from the earlier dtype image does not qualify this image.

Public Python/C++ object allocation, complete constructor argument dispatch,
warning-once state, context-manager/TLS state, PrivateUse1 registration and
renaming, serialization through the public module, and accelerator execution
remain separate integration work. Property8 identifies the mkldnn notice
source; it does not implement a warning registry. The native value ABI does
not promote any whole PyTorch schema or subsystem acceptance gate.

The frozen source derives from PyTorch commit
`31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`; the repository retains its
upstream license and notices in `third_party/pytorch`.
