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
