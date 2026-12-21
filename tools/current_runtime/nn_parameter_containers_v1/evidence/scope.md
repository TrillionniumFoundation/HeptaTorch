# ParameterList and ParameterDict scope

This increment adds two Python registries to the existing native-backed `nn`
module. Tensor-to-Parameter conversion, storage/version sharing, gradient
execution, and release use the existing `Parameter` and Tensor implementation.
No HIA function, compiler, native image, or numerical kernel changes here.

The final `nn.py` is 30,446 bytes with SHA256
`034362afb664cfb9100533a1e17b59d4e1ec4ee008b426d04ce63c57e88e4049`.
The whole-file inverse returns the 21,911-byte ModuleDict baseline
`426408214320cfe0e4c341d021dca2cf9430331a4f6ecd4a9b04e9183ad15f93`.
All ten previous classes and previous global functions have unchanged ASTs;
the other ten binding files are byte-identical.

## Registered behavior

ParameterList uses integer indexing and subclass-preserving slices, shares
existing entries in slices, converts ordinary Tensors through the existing
Parameter constructor, and increments its size before append conversion and
registration. Ordinary non-Tensor values remain ordinary attributes. An
extend failure retains its successful prefix and any already-incremented size.

ParameterDict records a key before conversion or assignment. Plain mappings
are merged in sorted key order; ordered mappings and iterable pairs preserve
their order. Keys are a live dictionary view. Items and values are one-shot
generators. Invalid pair lengths evaluate the original second length callback
when constructing the error. Sharing, copy/fromkeys, unions, deletion,
pop/popitem, and state_dict follow the fixed upstream operations within the
recorded ordinary-input scope.

Both containers keep the project's existing acyclic child-module restriction.
Two separate controls exercise that restriction; they are not Torch parity
claims. The existing F32/F64 Parameter domain remains in effect. This package
does not add complex/integral trainable Parameters, devices, hooks, scripting,
serialization, arbitrary user subclass behavior, or a new arithmetic backend.

## Actual comparison and the preserved first failure

One fixed Torch 2.15.0+cpu reference captured 136 API and eight F32/F64 Tensor
cases. The reference was not recaptured after the local implementation fix.
The first native candidate produced all eight clean Tensor sessions and 1,332
frames, but its comparison passed only 135 of 136 API cases. The sole failing
case was `api.dict_set_reserved_module`: assigning a child module to the
ParameterDict key `update`.

The exact fixed upstream Module.__setattr__ child-module branch removes the
corresponding ordinary/parameter/buffer registries and writes the child
registry directly. The project's existing Module.__setattr__ instead calls
add_module, which additionally rejects an existing class-method name. The
final increment supplies this direct child-registration branch only through
ParameterDict's new local assignment helper. Existing parameter-slot error
priority is preserved, and the existing acyclic check is retained. The old
Module class is unchanged.

The final actual run passed all 136 API cases and all eight Tensor cases:
6,758 exact normalized-field comparisons, zero differences, eight clean
sessions, and 1,332 complete frames. The complete independent record reader
replays both candidates: 16 sessions and 2,664 frames. Original request and
response bytes, every frame record, terminal metadata, and the first failed
comparison remain included.

## Explicit remaining difference

General `Module.__setattr__` behavior for a child module whose name shadows a
class method remains OPEN. This container-local correction does not establish
general Module parity or change old classes. Fixed upstream global module
registration hooks are not a new supported project feature.

The reference environment pins the interpreter, Torch module and extension,
their unchanged physical observations, and Torch version/git identity. It
does not qualify the complete installed distribution. No source33, original35,
default-runtime, or full-rewrite qualification is granted by this finite API
increment. The native image is an explicit unchanged external input.
