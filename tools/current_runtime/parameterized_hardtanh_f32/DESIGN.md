# Parameterized F32 Hardtanh design

Status: design plus a real locked-Torch observation. No new native candidate
has been built or qualified. Existing 919 sources and tests remain unchanged.

## Interface and storage

Proposed wire record: (3, 65540, input_handle, min_binary64, max_binary64).
The selector is compared as a complete 64-bit word. The remaining three words
are reserved. Existing records already contain eight u64 words, so neither
framing nor handle representation needs expansion.

Proposed graph operation: 61, pending final collision verification and
coordination with parallel work. The parent descriptor is 672 bytes.
Operation-private words at offsets 176 and 184 will save the original
binary64 min and max. Existing LeakyReLU uses 176 for its own operation;
record_body treats 184 as a parent-list pointer only for graph37/38. Its
normal unary path does not modify 176/184. This design needs no larger
descriptor, additional owning tensor or new allocator ABI.

The initial scope is F32 tensors, rank0–4, and binary64 floating scalar
bounds. Arbitrary Python Scalar object types, exact integer scalar precision
beyond binary64, other tensor dtypes, in-place execution and higher AD are
outside this interface.

## Minimal source transitions

The command unary call currently is:
~~~text
v494:u64 = call(v469,v474,v475) {"function":"unary"}
~~~

Replace this single call with a new bridge receiving the request read buffer
v467, state v469, record offset v470, operation v474 and resolved input v475.
For exact selector65540 the bridge reads scalar words at record+24/+32.
For every other complete operation word it calls the unchanged parent unary.
Existing command_argument marks unary argument2 as a tensor; its argument3
bitset does not mark command3, so the first raw bound is not interpreted as a
handle.

Add a graph61 partial_apply_node branch with a preserved previous dispatcher,
and add graph61 to the existing record_body input-save, gradient_direct and
to_original_incoming_describe owned-contribution hooks. Every other parent
body remains byte-identical. The projector must prove a complete inverse to
the exact 919 parent and pin all inherited inputs and reused helper bodies.

Reuse native_clamp_empty_layout, native_clamp_activation_vector_lane,
wrapped_f64_to_f32, valid_f32, tnew/tget/taddr, record and gadd. The existing
wrapped_f64_to_f32 performs integer-bit RNE conversion, including subnormals,
signed zeros and NaN quiet/payload conversion. A separate finite-range guard
is required to reproduce checked Scalar.to<float> rather than ordinary
rounding-to-infinity behavior.

## Actual 720-case oracle probe

probe_bounds.py executed 40 bound pairs × nine lengths
(0/1/8/15/16/17/31/32/33) × mixed/all-signaling-NaN input families.
All 11 oracle identity checks passed for torch2.15.0+cpu, build commit
d0f2af8b66b20da4baa50644c0cd3f887a2eae2e, AVX2 and one thread.
Output is parameterized-hard-bounds-probe-v1/report.json, outside the checkout.
The report explicitly says OBSERVED_NOT_NATIVE_QUALIFICATION.

Observed behavior requires preserving the original binary64 parameters:

- Functional Hardtanh rejects min>max before F32 conversion, including empty
  tensors and reversed bounds that round to the same F32. Equal bounds are
  accepted. This is the functional.py precheck, not a claim about every
  lower-level aten entry point.
- Infinities are accepted. Finite bounds just beyond F32 max magnitude reject,
  even where normal RNE conversion would round back to F32 max.
- Either NaN bound makes forward fill canonical positive quiet NaN before
  converting the other bound.
- NaN together with an out-of-range finite other bound therefore succeeds in
  forward but rejects in backward. Empty tensors have the same phase split.
- Scalar backward uses the literal predicate self<=min or self>=max, while
  vector backward uses self>min and self<max. NaN bounds make these predicates
  differ. Scalar handling must not be implemented as a negated vector mask.
- Active lanes pass incoming seed words unchanged; masked lanes produce +0.

Implement ordered binary64 min>max by exact bit classification/comparison
(NaNs unordered; signed zeros equal). Forward then handles NaN fill before
checked conversions. Otherwise use sequential lower then upper F32 comparisons.
Backward validates saved input versions and converts the original saved
bounds again, before iterating even an empty tensor. Use the qualified
grad-first vector-lane helper and owned contributions. Parameter refusal and
backward conversion refusal must use native transaction rollback.

## Acceptance work still required

Build two cold complete candidates, source inverse and strict input controls.
Keep the current 852-case matrix, independent176/96 witnesses and all30
inherited contracts. Add an independent parameter matrix from the720 probe
cases plus rank/stride layouts, conflicting seeds, retained gradients,
multiple nodes with different bounds, fanout, repeated backward, release/
lifetime, mutation, exact selector rejection and real OOM refusal/recovery.
Fix the count from the implemented matrix before declaring any gate complete.
Expected values must come from fresh locked-Torch execution; no host numerical
implementation may substitute for native results.

The parent is examining an existing strict F64 consumer failure. A concrete
repair there can take priority; this design and observation require no changes
to the qualified919 baseline.

## Source identities and references

31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457 is the repository's upstream source
reference. d0f2af8b66b20da4baa50644c0cd3f887a2eae2e is the distinct executable
wheel build identity. The fetched Hardtanh construction/backward spans were
identical at those two commits; no complete-tree equivalence is asserted.

- Functional validation:
  https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/nn/functional.py
- Construction and iterator order:
  https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/Activation.cpp
- Scalar/vector backward:
  https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/Activation.cpp
- NaN-bound handling:
  https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/TensorCompare.cpp
- Scalar clamp:
  https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/native/cpu/TensorCompareKernel.cpp
