# Native rank-N mixed-dtype cat and stack

This extension makes existing opcode 156 cat/stack accept mixed inputs from
Bool, I64, F16, BF16, F32 and F64. Promotion and element conversion execute in
the native HIA program. Python is used to compose source, build the executable,
collect actual Torch observations and inspect native protocol results.

The same-dtype implementation remains present verbatim under
`rankn_join_promoted_original_tensor`. The public `rankn_join_tensor` first
validates the complete input list with the inherited handle, noAD and scalar-cat
admission order, folds the input dtypes, and selects the original or promoted
path. All other parent functions remain byte-identical. The composer checks the
complete inverse back to its explicitly SHA-bound parent.

## Promotion and storage

The six supported dtypes follow Torch promotion: Bool yields to numeric types;
I64 yields to floating types; F16 with BF16 produces F32; F32 and F64 widen the
result as appropriate. One-dimensional empty inputs skipped by cat still
participate in dtype inference.

The promoted path retains the original shape checks and output layout selection,
including channels-last layouts. Each source scalar is read through the checked
rank-N storage offset, converted, and written into the fresh output allocation.
There are no temporary converted Tensor identities. Bool-to-numeric conversion
normalizes noncanonical true bytes. I64-to-F64 uses the existing direct integer
conversion without a narrowing F32 intermediate.

F16-to-F32 NaN bits follow the pinned Torch CPU AVX2 copy behavior: for a
C-contiguous output slice, groups of eight retain quieted sign/payload and the
scalar tail produces `0x7fffffff`; other output slices retain the quieted
payload. The slice test ignores singleton dimensions and accounts for stack's
inserted axis. The fixed actual-Torch matrix checks lengths on both sides of
the vector boundaries, including gapped and zero-stride inputs.

## Build

```sh
python -I -S -B tools/current_runtime/rankn_join_promotion_v1/compose.py \
  --parent /absolute/path/to/common2019/aggregate.hepta \
  --output /absolute/path/to/new-source-directory
```

The exact common2019 parent has SHA256
`0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6`.
An explicitly SHA-bound cumulative parent can be supplied with
`--expected-parent-sha256`; its inherited join bodies must still match the
complete original bodies. The extension adds 12 functions, producing 2,031
functions over common2019. `rankn_extensions_v1/build.py` composes it after the
rounding extension and builds the combined 2,035-function image.

## Qualified scope

The finite qualification in `tests/rankn_join_promotion_v1` compares 658 actual
Torch cases: all 36 ordered dtype pairs; input ranks 0 through 64 within the
admitted output rank; scalar stack; noncontiguous, overlapping and zero strides;
empty inputs; multiple-input promotion; channels-last layouts; shape and axis
refusals; and raw floating-point/Bool payloads. Success requires exact metadata,
logical bytes and complete physical storage, unchanged input-owned bytes, fresh
output Tensor/Storage/Version identities and clean release.

Additional native checks cover 37 protocol, handle, precedence and transaction
rollback cases; six output-lifetime cases; and six actual allocation failures
under a 24 MiB address-space limit, each followed by a successful recovery.
The explicit rank-65 output refusal is a native-limit control, separate from
Torch differential parity.

Scope remains CPU, noAD, six dtypes and output rank at most 64. This does not
implement autograd, `out=`, other dtypes, other backends, or the whole PyTorch
contract. No default runtime is changed by this package.

The initial combined build correctly refused an unreachable obsolete format
block after the dtype restriction was removed. The emitter now removes that
block, and a fresh native build and differential run replace that failed
candidate. The failed attempt remains preserved as a failed attempt.
