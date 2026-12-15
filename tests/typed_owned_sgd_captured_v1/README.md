# Captured typed SGD exceptions: oracle source checkpoint

**Execution status: PENDING.** The executor disconnected while reference.py was
being written. No actual Torch process for this 96-case population has started,
and no native captured-exception comparison has been run. These sources are
saved for a fresh execution after recovery.

The independent input digest is
`cbffdc485f7550144b767974e33e8179b4f45470d913704e88dfc0485f1832b2`.
It defines 48 single-parameter controls, 24 same-group prefix cases, 8 repeated
parameter prefix cases, and 16 multiple-group cases. Counts are 0/1/33, failing
dtypes are Half/BFloat16, and momentum is zero or original-F32 0.1. Weight-decay
and learning-rate coefficients use the first F32 above the appropriate dtype
maximum. There are 24 all-None attempt controls and 16 successful bootstrap
cases intended to create earlier state or updates.

The collector uses real `torch.optim.SGD(..., foreach=False, fused=False)`.
It records each original RuntimeError string and traceback, complete parameter
and retained gradient/buffer images, true views, Version counters, storage alias
classes, ordered state keys, and absent/empty-dictionary/buffer state entries.
The schedule includes a completed bootstrap where prescribed, a caught attempt,
gradient clearing, a subsequent None step, and optimizer drop while tensors
remain externally retained. No analytic arithmetic model supplies expected
values.

The cases specifically distinguish:

- No-gradient skips from defined empty gradients.
- Earlier groups whose newly allocated buffers are committed before a later
  group raises.
- Earlier parameters updated inside a group which eventually raises.
- Existing momentum buffers mutated in place before an exception.
- New buffers which are not committed when the current group fails.
- Repeated occurrences of one parameter and lazy state keys prepared for later
  parameters in the current group.
- A later group which has not yet been entered.

The intended native ABI is independent opt-in mode1:
`(72, optimizer, 1, 0, 0, 0, 0, 0)`. Transport status0 is not enough to indicate
optimizer success. Value1 and words `[1,0,0,0,0,0,0,0]` represent success.
Value0 represents a caught RuntimeError, with eight words
`[1,1,1,error_code,group_index,local_occurrence,dtype,original_f32_coefficient]`.
Error code1 denotes weight-decay alpha and code2 denotes learning-rate alpha.
The actual reference projects this declared ABI separately from its observed
Torch data; it does not claim that the native API has executed. Native wiring
and the native comparison runner are still pending.

The original mode0 transaction contract and the original 216/24/16/LR16
populations remain unchanged. Empty state exposed through opcode76 is intended
to retain its real parameter key and report
`[parameter_incarnation,1,0,0]`; opcode77 returns zero without allocation.

## Fresh reference command

```sh
"$TORCH_PY" -I -B tests/typed_owned_sgd_captured_v1/reference.py \
  --wheel "$OFFICIAL_WHEEL" --output "$FRESH_REFERENCE96"
```

The helper checks the complete fixed official Torch wheel and all 12,567
installed members before and after execution. It reuses the pinned 1MiB
streaming hash loop and changes one original wheel-identity expression, with
an exact full-function AST inverse check. All seven file metadata checks,
whole-file byte counts and hashes, original CPU AVX2 setup, and actual Torch
execution remain required. Source files and all input bytes are rechecked.

This checkpoint is not a completed compatibility gate.
