# Genuine triangular backward and owned SGD trajectories

The fixed population contains 48 finite F32 trajectories: lower and upper
triangles, ranks two through four, contiguous diagonals -1/0/1 and transposed
diagonal 0, and momentum 0 or 0.5. The learning rate is 0.25. All parameter
layouts in this population are non-overlapping. The population SHA256 is
`b1bbad1129baa243c100c099fba62b899d04ef014504741af7b9c3172094f543`.

Each actual PyTorch trajectory performs an initial optimizer step with no leaf
gradient, followed by four cycles of triangular forward, backward with a raw
seed, SGD step, `zero_grad(set_to_none=True)`, and another no-gradient step.
The expected census is 192 backward calls, 192 parameter updates, and 240
no-gradient steps across 432 optimizer calls. These are population definitions;
only a retained successful actual reference establishes observed results.
The collector never assigns a supplied value to the parameter's gradient.

`observe.py` records complete physical Storage bytes, Tensor identities,
Versions, gradient bindings and optimizer state after every transition.
`reference.py` derives the entire pinned original actual-reference collector
with reversible changes to this population and observation routine. It retains
the complete wheel, immutable installed-member, process, source and before/after
custody checks. `reference_rows.py` similarly preserves the complete original
pure reader and delegates the new state-transition validation to
`observed_rows.py`. Neither pure reader computes a numerical SGD reference.

The native target is the common 2322-function HIA executable, using its existing
F32 owned optimizer kind 0. This is separate from the previously qualified
typed kind-3 public mode-1 interface. Native results must establish that the
gradient was created by backward, then consumed directly by the owned optimizer.

## Actual reference and complete custody

Run in the fixed, fully private CPython/PyTorch environment prepared by
`tools/strict_private_reference_v1`, retaining complete environment and dependency
reports before and after the observation process:

```sh
PRIVATE_PYTHON -I -B tests/triangle_owned_training_v1/reference.py --wheel PRIVATE_WHEEL --output EVIDENCE/owned-reference
python3 -I -S -B tests/triangle_owned_training_v1/reference_rows.py --reference EVIDENCE/owned-reference --output EVIDENCE/owned-reference-read.json
python3 -I -S -B tests/triangle_owned_training_v1/reference_custody.py --evidence EVIDENCE --output EVIDENCE/qualification.json
```

The reference-only CI preserves all observations, producer sources, custody
records, process streams and failures. Its qualification establishes actual
reference provenance. Native execution and comparison have separate gates.
The finite, non-overlapping F32 population does not qualify other dtype,
optimizer, accelerator, or complete PyTorch contracts.

The [independent reference run 49594125769](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49594125769)
has completed successfully at source commit
`87bfd278af4c42fce57566876f75d6215efbdadf`. The actual collector, complete pure
reader, unchanged private environment/dependencies and custody binder all pass.
The original artifact is retained separately from any later native comparison.

## Native capture, complete replay and comparison

The native gate creates the leaf and its original kind-0 owned optimizer, then
uses operation 60011 followed by real operation 57 backward. The resulting
native leaf gradient is consumed directly by operation 72. No parameter
gradient is manually installed by the test. Every parameter, gradient and
momentum observation includes complete physical bytes, layout, Version and
identity relationships; the independent decoder accounts for all eight live
Owner tables and the entire optimizer allocation.

The initial capture and complete pure replay pass all 48 recipes: 192 backward
calls, 192 parameter updates, 240 no-gradient steps, 432 optimizer calls,
7,494 frames, 4,560 complete Owner observations and 480 whole-Owner rollbacks.
The pure reader consumes all 6,317 original files and 3,187,549,440 logical
Owner bytes. Separate complete private copies with a changed gradient claim or
a changed total count are both rejected, while all original bytes are retained.
This capture alone does not establish numerical equivalence to PyTorch.

The original low-level kind-0 mode-0 protocol acknowledges a successful step
with the integer word 1. This gate qualifies Tensor and optimizer state; it does
not claim that this low-level response is Python `None`. The earlier public
kind-3 mode-1 interface has its own return-value and exception qualification.

Run the actual comparison and full pure replay in fresh output directories:

```sh
python3 -I -S -B tests/triangle_owned_training_v1/native.py --runtime COMMON_ELF --build-report COMMON_PAIRED_REPORT --reference ACTUAL48 --output NATIVE48
python3 -I -S -B tests/triangle_owned_training_v1/replay.py --native NATIVE48 --runtime COMMON_ELF --build-report COMMON_PAIRED_REPORT --reference ACTUAL48 --output REPLAY48
python3 -I -S -B tests/triangle_owned_training_v1/negative.py --native NATIVE48 --runtime COMMON_ELF --build-report COMMON_PAIRED_REPORT --reference ACTUAL48 --output CONTROL48
```

The native runner explicitly records capture-only versus actual-reference mode.
The pure reader requires the same mode and replays the complete original native
semantic checks over every retained frame and Owner. All final Tensor and
optimizer ownership is reclaimed, including stale-handle refusal checks.

## Completed actual comparison

All 48 trajectories now pass the actual fixed PyTorch comparison on the common
2322 ELF, without changing HIA, the frozen population or numerical predicates.
Every parameter, genuine gradient and momentum snapshot matches in physical
and logical bytes, layout, Version and required identity relationships. Complete
pure replay and both changed-gradient/count controls also pass. The native
record is bound to SHA-256
`4f80c0d97e293148f29f948bc27ec3016b1d9f1bd73122d96fc5f111c84fc5c4`.

The [separate public F32 step gate](../triangle_owned_training_public_v1/README.md)
additionally executes 432 actual `step()` calls returning Python `None` and
48 stale-handle controls while preserving every original Tensor/state predicate.
Its own complete pure replay and changed-return-claim control pass. This adds
public return-value qualification without changing the original low-level
mode-0 report or its acknowledgment semantics.
