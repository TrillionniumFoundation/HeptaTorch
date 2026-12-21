# F64 MSE none and sum: source candidate

This package adds public reduction dispatch to the HIA Float64 MSE successor.
The native component is in
`tools/current_runtime/main3908_f64_mse_reduction_component_v1/`.
The candidate Python files perform ownership checks, command dispatch and result
metadata validation. Tensor values and gradient arithmetic remain in HIA.

| Reduction | Public operation | Result | Backward seed |
| --- | --- | --- | --- |
| mean | Original opcode 16 | Scalar | Original scalar behavior |
| none | Opcode 60121, version 1, format 1, reduction 0 | Canonical contiguous tensor with the input shape | Same-shape explicit seed; implicit seed only when numel is 1 |
| sum | Opcode 60121, version 1, format 1, reduction 2 | Scalar | Scalar seed |

The new public entry accepts equal-shaped, contiguous Float64 operands of rank 0
through 4. It binds both operands to the same Owner and checks that their complete
metadata and Versions survive the forward operation unchanged. The result owns
its Storage and Version, starts at Version 0, and captures the gradient flag from
either operand. Empty none results retain their shape and canonical strides;
empty sum results are scalars.

The HIA successor retains the original lane-4, single-thread sum order. Both new
gradients evaluate `(2 * difference) * upstream`; the target uses its own reversed
subtraction. The two Saved bindings remain at offsets 280/288. Internal node modes
0/1/2 mean mean/none/sum, separately from the wire's none/mean/sum values 0/1/2.

## Source and execution status

The complete native component has five function replacements and six additions.
Its finite JavaScript SSA/typed-call review passed 11,356 checks. Root independently
matched every replacement to its complete original unit range, replayed all eight
literal edits in both directions, and checked the six complete added bodies.
The original public Runtime mean method is retained verbatim under the private
name `_mse_mean`; the dispatcher defaults to that method.

`candidate/heptatorch/` is a source candidate. Installation and native admission
require the complete 3997 source successor and its actual native gates. The
current 3991 installer does not install this directory.

The Python SOURCE workflow includes 31 controls that execute the actual candidate
method AST with explicit synthetic transport and metadata doubles. They exercise
wire fields, Owner checks, output geometry, independent Storage/Version, failure
closure, cleanup attempts and Module dispatch. Execution is pending in this
source publication. A counted operation is the MSE command, not the real metadata
query frame population. A cleanup attempt does not establish native release or
rollback.

Completed prior checks are retained in `continuation/ci_b556_source_v1/`.
At b556725, Python compiled 99 files and passed 23 Saved controls and the 126 SOURCE
gate. Standalone reporting passed 17 reporting controls, 31 consumer checks and
its full SOURCE command. The 3991 pipeline then passed SOURCE, 242 receipt controls
and 232 admission controls. At bcd7970, the repaired 3963 SOURCE path passed the
original 14 counter, 16 activation, 4 dispatch and 5 identity controls, plus public
SOURCE and native preparation. Native compilation, numerical comparisons and
complete archive outcomes remain separate pending stages.

Full upstream acceptance remains HOLD. These finite source and interface checks
do not add completed operators, derivatives or subsystems to the formal ledger.
