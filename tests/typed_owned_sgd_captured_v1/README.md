# Captured typed SGD exceptions: fixed actual reference and native comparison

**Actual reference and native96: complete PASS.** After the
executor recovered, the unchanged collector completed all 96 cases in the
fixed actual Torch process: 72 caught RuntimeErrors and 24 all-None controls.
All 12,567 immutable installed members agreed before/after; the complete
209,530,490-byte official wheel and every bound input were rechecked. The
reference report and separate process receipt are retained under `records/`.

The first native2298-r2 run exposed a real empty-state publication bug:
opcode76 reports the correct `{}` after a caught error, but opcode77 returns
transport status1 instead of a read-only successful None result. That red trace
and the earlier four-case control remain preserved. Successor2299 fixes the
zero-node publication branch and has now passed the complete unchanged96:

- ELF: `89c26eeadfc56d7c0c41b321f5ea43c6bb085a65260c965b8382c1a79f38d61f`.
- HIA source: `ed8272fe5c1fd35f5cf494f69305d04eb237660f96dacd5d56c865bb52d3c0b3`.
- 960 exact tensor/state events and 384 complete optimizer step effects.
- 76 parameter updates, 296 None steps, and 72 captured RuntimeErrors.
- 1,512 complete native frame rollbacks across 13,206 frames.
- 23,596 complete Owner readbacks, totaling 16,494,170,304 physical bytes.
- Exact census of 530 Owner manifests and 638 blocks; a damaged private copy
  is refused while the original CAS remains unchanged.

All raw16 values, tensor metadata, retained identity, state maps and supported
exception strings matched the actual reference without a numerical fallback.
The complete native report, process receipt, readback and durable raw archive
receipt are under `records/`. This qualification is for the explicit mode1
population; it does not rename the preserved mode0 state-namespace differences
or claim completion of the full PyTorch rewrite.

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
Torch data; the projection is not a native execution. The separate `run.py`
executes this ABI, compares every observed tensor/state transition, and checks
the Python decoder's RuntimeError class and exact `c10::Half`/`c10::BFloat16`
message. Original mode0 errors and a later protocol error still require full
Owner rollback, including the original pointer. None/read-only operations
require equal complete Owner bytes and length, as in the frozen helper.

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

## Native comparison and complete evidence readback

```sh
python3 -I -S -B tests/typed_owned_sgd_captured_v1/run.py \
  --binary "$FRESH_ELF" --reference "$FRESH_REFERENCE96" --output "$FRESH_NATIVE96"
python3 -I -S -B tests/typed_owned_sgd_captured_v1/owner_replay.py \
  --records "$FRESH_NATIVE96" --output "$FRESH_OWNER_REPORT" \
  --negative-control "$FRESH_PRIVATE_CORRUPTION_COPY"
```

The runner supports repeatable `--case` selections, reports every unexecuted
case, and sets `complete96` only for the complete frozen population. It compares
all raw16 storage and logical bytes, rank/geometry, versions, true view roots,
retained identity and alias classes, every public group/state inventory, the
entire optimizer allocation, and the complete eight-table ownership census.
Uncommitted temporary buffers must be absent after a caught error. The final
release must leave only explicitly accounted descriptor arena pages.

The native state-key order check appends newly visible keys in group occurrence
order for this population; it does not claim a general public state iteration
API. State views use identity permutation with exact identity-as_strided
geometry; general as_strided support is not implied.

Two initial reader assumptions were corrected using the inherited wire
contract, without changing any frozen Torch input or observation. Opcode74's
header value is the group's parameter count. A stale mode0 optimizer reports
status1; a stale mode1 request follows the original unclassified-handler path
and reports status7. Both stale paths are now tested with complete rollback.
The earlier failed reader traces remain preserved independently from the real
opcode77 production failure.

Dependencies are the pinned original functional SGD transport/lifecycle class,
branching physical Owner reader, lossless CAS implementation, and their complete
declared dependencies; the actual decoder/protocol and all producers are
bound and rechecked. No arithmetic model or synthetic Torch fallback is used.

## Targeted ancestor regressions on the same2299 image

The same ELF above separately executed every original selected ancestor suite.
These runs reuse the frozen, previously executed actual Torch references;
`fresh_torch_execution` is false. Every original test producer and expectation
is unchanged. The view-lifetime suite is an explicitly native-only ownership
test and does not claim an actual Torch execution.

| Original suite | Cases | Result on2299 | Complete Owner readbacks |
| --- | ---: | --- | ---: |
| Momentum | 168 | PASS | 24,528 |
| Maximize | 96 | PASS | 14,016 |
| Weight decay | 216 | PASS | 33,264 |
| True momentum view lifetimes | 12 | PASS | 1,212 |
| Original alpha domain | 24 | 0 image differences; 16 preserved mode0 state gaps | 1,352 |
| Exact weight-decay range | 16 | 0 image differences; 16 preserved mode0 state gaps | 912 |
| Exact owned-SGD learning-rate range | 16 | 0 image differences; 4 preserved mode0 state gaps | 896 |
| Functional SGD learning-rate range | 8 | PASS | 448 |

Across these eight independently reported populations, all 556 cases completed
53,560 frames and 11,060 exact native rollback checks. All 76,628 recorded
Owners were read back, representing 53,555,373,888 complete physical bytes.
The 36 preserved mode0 state gaps retain their original OPEN status; the new
mode1 qualification does not rewrite those historical transaction semantics.

`records/ancestor2299-regressions.json` binds each complete report, process
receipt, actual reference, unchanged producer and dependency, CAS census, and
four durable raw archives. Previous2278/2269 results are not substituted for
these new2299 executions.
