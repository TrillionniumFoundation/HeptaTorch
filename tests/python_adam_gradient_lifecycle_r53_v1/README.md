# Native Adam and AdamW gradient lifecycle regressions

`run.py` executes 40 fixed cases against an explicitly selected complete
protocol client and exact HIA executable. Adam and AdamW each run twenty cases:

- Three actual updates with hidden, caller-held or shared gradients, including
  AMSGrad and nonzero AdamW decoupled weight decay.
- Repeated `zero_grad` in both modes with shared and independent gradient
  ownership, plus native detachment of tracked leaf and nonleaf gradients.
- No-gradient behavior with no lazy moment allocation.
- Initialization refusal and a real native moment-shape rejection, preserving
  parameter/state bytes and versions while dropping temporary optimizer handles.
- An enabled-gradient closure invoked from a disabled caller context, including
  its returned loss identity and independently retained gradient.

Expected updates use an independent exact rational closed form. With zero
betas and epsilon and positive gradients, Adam subtracts 1/8 per step; AdamW
with decay 1/2 multiplies by 15/16 and subtracts 1/8. The fixed values are exactly
representable in F32. No tensor arithmetic is implemented in the test runner.

The separate `truthiness.py` executes 26 cases: booleans, integers, None, lists,
strings, custom true/false objects, and a custom truthiness exception. It also
verifies that an absent gradient does not evaluate the option at all. The
original forty cases remain a separate unchanged population.

## Run

Build the [portable R51 source](../../runtime/retained_cast_r51/) and compose the
[matching optimizer successor](../../tools/current_runtime/adam_gradient_lifecycle_r53_v1/).
Use fresh output directories:

```sh
python3 -I -S -B tests/python_adam_gradient_lifecycle_r53_v1/run.py \
  --client /absolute/complete-client \
  --binary /absolute/r51-build/native/heptatorch \
  --expected-sha256 05ecd9764ade57fccade230ff378d6a9b9430b09993a2300c5b5bd57a33b7310 \
  --output /absolute/fresh-lifecycle-results \
  --label final-client
python3 -I -S -B tests/python_adam_gradient_lifecycle_r53_v1/truthiness.py \
  --client /absolute/complete-client \
  --binary /absolute/r51-build/native/heptatorch \
  --expected-sha256 05ecd9764ade57fccade230ff378d6a9b9430b09993a2300c5b5bd57a33b7310 \
  --output /absolute/fresh-truthiness-results \
  --label final-client-truthiness
```

Every run pins the fourteen client files, executable and runner. Each native
process retains the complete request/response byte streams, frame index,
terminal record and clean EOF. Gradient lifetime is checked with an independent
native weak reference and all eight Storage metadata words. After parameter and
caller references are released, the weak lock must fail with status 6, with
zero strong obligations and a released payload.

## Recorded executions

| Client and runner | Passing cases | Frame pairs | Record |
| --- | ---: | ---: | --- |
| Original R51, first version oracle | 12/40 | 5,051 | [Original first run](evidence/matching-before-v1.json) |
| Lifetime successor, first version oracle | 34/40 | 4,588 | [First successor run](evidence/matching-after-v1.json) |
| Original R51, corrected upstream version oracle | 14/40 | 5,140 | [Complete original failures](evidence/matching-before-v2.json) |
| Lifetime successor, corrected oracle | 40/40 | 4,700 | [Complete successor](evidence/matching-after-v2.json) |
| R52 SGD plus first Adam successor, new cold image | 40/40 | 4,700 | [First composition](evidence/matching-combined-fresh-v1.json) |
| R52 SGD plus final Adam successor, new cold image | 40/40 | 4,820 | [Final lifecycle run](evidence/matching-combined-final-v1.json) |
| Final client truthiness supplement | 26/26 | 1,162 | [Final truthiness run](evidence/matching-truthiness-final-v1.json) |

The first runner incorrectly expected one parameter version update in AdamW.
Frozen upstream performs both decoupled multiplication and adaptive addition.
The corrected runner preserves every case and changes only that version
expectation. The final optimizer also preserves original option truthiness and
missing-gradient behavior. All historical runner and client bytes are retained.

The [complete archive](evidence/COMPLETE_RECORDS.tar.xz) contains all seven
executions, executed clients, both original runner versions and the truthiness
runner. Its [manifest](evidence/MANIFEST.json) identifies every byte. The
independent reader checks every member, frame, status and EOF; it binds Storage
records and expiration decisions directly to native replies and checks the
reported values against complete logical-value replies:

```sh
python3 -I -S -B tests/python_adam_gradient_lifecycle_r53_v1/readback.py
```

This population tests the exposed CPU F32 lifecycle. Full optimizer, dtype,
layout, device and PyTorch rewrite acceptance remain separately tracked.
