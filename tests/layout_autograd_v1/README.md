# Interleaved layout and automatic backward

```sh
python3 -I -S -B tests/layout_autograd_v1/run.py \
  --binary /build/layout/native/heptatorch --output /new/mixed-results
```

Six scenarios cover Half/BFloat16 at ranks 5, 17 and 64. Each uses the unchanged
shared-parent branching scenario and its exact quarter-unit gradient model.

After each of seven backward calls, the test expands a zero-stride seed,
repeats the expanded alias into independent storage, checks complete logical
data and output metadata, and releases both temporary outputs. It first
attempts the same operations followed by an invalid command and requires the
entire committed Owner and pointer to remain byte-identical.

The underlying branching reader then checks the unchanged live tensors,
private parents, published gradients, complete ownership tables and final
reclamation. Counts are 42 backward calls, 42 successful layout transactions,
42 additional complete rollback checks, and the original 54 branching rollback
checks. All six scenarios passed locally over 492 native frames.

The test saves its actual wire frames, Owner observations, producer identities
and report. Its result is a native mathematical/ownership regression. It does
not import Torch or claim that expand/repeat have automatic gradients.
