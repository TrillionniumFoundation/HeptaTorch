# Native F32 Softmin composition

This isolated extension targets explicit-dimension, non-inplace F32 Softmin.
It adds selector 65563 to the fixed final1177 dispatcher and invokes the existing
native Neg (graph 6) followed by Softmax (graph 20). The reserved number 84 is
not installed as a new autograd node. The original numerical, backward,
Storage, Version, SavedTensor, and transaction bodies remain byte-identical.

The public command is an eight-word record:

    (3, 65563, input, signed_dimension_as_raw_u64, 0, 0, 0, 0)

The four unused words are required to be zero. The existing command handler
resolves the public input handle. The extension checks F32 admission, refreshes
view history before its first allocation, computes the hidden negation, and
then lets the original Softmax validate the dimension and allocate its output.
A valid input therefore reaches Neg before a dimension refusal, matching the
fixed Torch composite order. The implementation neither publishes nor manually
releases the hidden negative tensor.

## Exact source ancestry

The parent is the complete final1177 source
9e65a4c25fd460a340ff76867eb41c07ae8d00bc1a04f8c4c5bd77ad73d6fe36.
The extension changes one original function, native_parameterized_elu_unary,
by retaining its complete body under softmin_previous_parameterized_unary and
adding a guarded dispatcher. native_f32_softmin is the second addition.
The resulting aggregate has 1179 functions. recover_parent removes the exact
two-kernel suffix and restores the entire original function name, then demands
the exact complete parent SHA256. verify_source continues the original full
inverse chain to canonical800 and captures every actual source input.

The original physical parser/partition program is retained in
framework-original/generic_preflight.py. Its derivative changes only the two
output names and the exact candidate function count. The complete edit list and
reverse reconstruction are in native-framework-derivation.json. The original
16-parameter limit and actual 17-parameter rejection remain intact.

## Frozen real reference

The eight premeasurement reference inputs are bound by
reference-input-contract.json. They were frozen before the actual isolated
CPython3.12 and official Torch run. The reference executes torch.nn.functional.softmin
and independently executes (-input).softmax(dim), comparing complete captured
output, direct-gradient, first-backward, and repeated-backward records.
Actual public grad_fn and next_functions are inspected separately from metadata.

The actual reference execution completed 1576 main cases: 1440 forward
successes, 136 dimension refusals, 1296 direct gradients, 1296 first backwards,
1296 repeated backwards, and 144 no-autograd forwards. It also completed all
110 lifecycle cases. All 11 original oracle provenance gates and all 12567
installed wheel members before and after the run passed. The complete actual
Torch functional source and dispatch traces were saved.

Actual reference report:
softmin-native-draft-v1/reference-execution-v1/report.json
SHA256 684fc10043065f0ee05e2df283166d8c6469a3f44ffb5a7e64e98ed94bf45abc.
The public recorded graph is SoftmaxBackward0 followed by NegBackward0.

These are real Torch reference results, not native Softmin qualification.
No standalone Softmin ELF, cold pair, native numerical matrix, Owner lifecycle
qualification, resource qualification, or pure native replay has been produced.
A future native run must retain the complete frozen case denominator and the
original raw-word, layout, Version, alias, error-priority, and rollback checks.

## Source checks and explicit limits

source_model.py interprets the actual two new HIA bodies across raw64 dimensions,
all dispatch-reserved fields, inherited selectors, and failures from each
original primitive. Original tensor primitives are explicit boundary stubs;
this model does not execute their allocator or numeric implementation.
source_controls.py demands rejection by both complete-parent inverse and
independent forward projection, and additionally rejects semantic mutations
using those actual HIA bodies. The full frozen parser and SSA/branch/call ABI
checks apply to the complete aggregate, not just the two additions.

seal.py captures all complete source bytes and modes, emits the full aggregate,
runs the source controls and frozen physical parser/partition, and invokes the
original complete actual-to-canonical800 inverse. A source-only report must not
be treated as native numeric success. See ALLOCATION_LIFETIME.md for the
precise static lifetime argument and outstanding physical gates.

Unsupported by this bounded interface: dim=None inference, dtype override,
in-place Softmin, arbitrary unbounded rank, higher-order derivatives, sparse,
CUDA, or a claim to rewrite all PyTorch.
