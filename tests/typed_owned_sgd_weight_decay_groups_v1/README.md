# Actual grouped weight-decay and duplicate-parameter regression

Six fixed-Torch cases cover Half/BFloat16, counts 0/1/33 and ranks 5/64.
Each has three parameter groups: a repeated parameter with momentum and
weight decay, an unbound parameter with a very large decay coefficient,
and a plain maximized parameter added through opcode 79.

## Run

Fresh reference and native comparison:

```sh
python -I -S -B tests/typed_owned_sgd_weight_decay_groups_v1/run.py \
  --binary /absolute/native/heptatorch --output /absolute/fresh-evidence \
  --torch-python /absolute/cp312-venv/bin/python \
  --wheel /absolute/torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl \
  --require-torch
```

Alternatively pass `--reference /absolute/previous-reference`. Exactly one
reference source is required. Reuse reports
`actual_torch_executed_this_run=false`; failed Torch execution never falls
back to a model. The actual producer checks the fixed official Torch
2.15.0+cpu wheel and all 12,567 installed members before and after, under
AVX2 with one thread and foreach/fused/differentiable disabled.

## Contract

Gradients come from real identity-as-strided backward. The first step
snapshots two absent momentum buffers for the duplicate parameter; its
final buffer is the second clone at Version 0. On the next step both
occurrences reference the existing buffer, giving Version 4. The separate
actual producer supplies these expectations.

The native gate compares every raw16 element, shape, stride, offset,
storage size, Version, requires-grad, leaf/view and base flag for parameters,
retained gradients and momentum. Every public read also agrees with
independent physical Owner decoding and the full eight-table census.
It exercises default/group refusals, refused group addition, None skips,
duplicate-state publication, late rollback, retained state after optimizer
destruction and complete reclamation.

The complete population has 288 frames, 84 exact Owner refusals,
30 reference-image events and 36 parameter updates. Workers run serially
with a 512 MiB address-space limit. The selected ELF, source, build inputs,
producers and reference files are identity bound.

## Limits

This gate does not replace the separate 216-case numerical population or
24 alpha-domain observations. Overflow exceptions leave an empty Torch
state dictionary while old mode 0 rolls the native Owner back; that
exception-state difference remains OPEN. The additional strict alpha-range
blocker found above the largest finite Half/BFloat16 scalar also has its
own unchanged reference and corrective successor. Passing these six cases
does not cover either difference, promote a default or establish full
PyTorch equivalence.

An earlier handwritten duplicate-buffer expectation was wrong. Its failed
script and raw record are preserved separately; this maintained gate uses
the independent actual observation and changes no runtime or old oracle.
