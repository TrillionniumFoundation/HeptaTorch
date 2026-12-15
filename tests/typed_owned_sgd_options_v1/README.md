# Typed owned SGD: dampening and Nesterov reference v1

This is an independent frozen population for genuine CPU
`torch.optim.SGD(..., foreach=False, fused=False, differentiable=False)`.
The population and collector are frozen before the first actual execution.
This checkpoint does not qualify a native runtime.

Population SHA256:
`aa6f04cdc268072a88c1de5f96acfe8782f208e6a0674efbe0c3e9ffce3242f0`.

## Population

| Category | Trajectories | Construction |
| --- | ---: | --- |
| Normal values and lifetime | 192 | 2 dtypes x 2 ranks x 6 lengths x 8 profiles |
| IEEE data | 64 | 2 dtypes x 4 lengths x 8 profiles |
| Alpha boundaries | 48 | 24 dampening, 12 Nesterov momentum, 12 Nesterov learning rate |
| Mixed groups and duplicate parameters | 16 | 2 failing dtypes x 2 lengths x 2 failure stages x duplicate on/off |

Dtypes are Half and BFloat16. Ranks are 5 and 64. Normal lengths are
0, 1, 31, 32, 33 and 65; IEEE lengths are 1, 31, 32 and 33.
Boundary lengths are 0, 1 and 33. Mixed groups use lengths 0 and 33.

All four scalar inputs are first fixed as IEEE F32 bits, then decoded to Python
floats for actual Torch. There are still six optimizer configuration fields.
The eight profiles are:

| Profile | Momentum | Dampening | Weight decay | Nesterov | Maximize |
| --- | ---: | ---: | ---: | --- | --- |
| damp-quarter | .9 | .25 | 0 | false | false |
| damp-decimal-decay | .1 | .1 | .1 | false | false |
| damp-one-maximize | .9 | 1 | .1 | false | true |
| damp-negative | .9 | -.5 | 0 | false | false |
| damp-over-one-maximize | .1 | 2 | .1 | false | true |
| no-momentum-damp-ignored | 0 | 2 | 0 | false | false |
| nesterov | .9 | +0 | 0 | true | false |
| nesterov-negative-zero-decay-maximize | .1 | -0 | .1 | true | true |

Normal learning rate is F32 .1. Alpha boundary trajectories independently
replace one coefficient. Dampening boundaries use Half
`c77fdf00/c77fdf01/477fe100/477fe101` and BFloat16
`ff7f0000/ff7f0001/7f7f0000/7f7f0001`.
The actual `1 - dampening` expression is evaluated by Python in double
precision. Nesterov momentum and learning-rate boundaries use each dtype's
largest finite value and the next F32 value.

Every trajectory has four real gradient installations, five defined step
attempts, three None steps and one `zero_grad(set_to_none=False)`.
All gradients come from actual backward on an identity `as_strided` view,
using an offset-1, stride-2 seed. Empty gradients are actual tensors.
Mixed-group trajectories have an earlier successful group, a failing group,
a later group, a permanently None parameter, optional repeated occurrences,
and a BF16 same-group prefix before Half failures. Each group's full
configuration overrides the defaults.

## Actual evidence contract

The collector retains parameters, every bound gradient, every publicly visible
momentum buffer and real identity views of parameters and buffers. Every event
records full raw16 physical and logical data, shape, strides, offset, Version,
view/base relations, storage alias classes and stable Tensor/Storage identities.
Optimizer state is read with `state.get`; absent state, an empty dictionary,
and a committed momentum buffer remain distinct. Actual state-key insertion
order and exact exception strings/tracebacks are recorded.

For each single-parameter defined step, a separate witness executes actual
Tensor operations on detached clones: negation, out-of-place weight-decay add,
first-buffer clone, or a separate multiply and add, optional Nesterov add, and
parameter add. Each stage records raw16 and Version. This is not a fused
arithmetic model. Witnesses never modify or replace Torch optimizer execution.
The optimizer's final parameter, retained buffer, Version deltas and exception
must agree with these separate actual operations. Mixed groups are observed
directly without a shadow group model.

This preserves first-clone behavior when dampening is extreme, the completed
multiply and Version +1 prefix when a later add raises, staged Nesterov
rounding, duplicate occurrence behavior, None skipping, true empty tensors,
and retained-object lifetimes. Zeroing duplicates is observed directly and
does not assume one Version increment per distinct parameter.

No native wire outcome is projected by this reference. Native protocol,
ownership rollback and exception payload qualification require separate
execution against a named runtime.

## Reproduce actual reference

Use the pinned venv executable path directly; resolving a symlink can bypass
the venv. The official wheel is required.

```sh
/path/to/pinned-venv/bin/python -I -B tests/typed_owned_sgd_options_v1/reference.py \
  --wheel /path/to/torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl \
  --output /new/reference320
```

The existing `tests/unified_owned_sgd_v1/gate_support.py:supervise` must record
the actual child exit, stdout and stderr when the result will be consumed by
`run.py`; the native reader requires its `capture-process.json`. The collector checks the whole
209,530,490-byte official wheel, all 12,567 immutable installed members both
before and after execution, and all complete input bytes and metadata.
The captured-suite bounded custody helper is pinned to
`9648e86f93d7bce352e560d5111bf01c520a60105cc928f82da24836c65bd575`.
The unchanged tensor/snapshot helper is pinned to
`e69372ae94d2c646d00a33e31522a49180e201b8c3467b210ba628fc0b1a12f4`.

Successful collection means all 320 actual trajectories and their observations
were retained with full custody. It does not mean every optimizer step
succeeded, that mode-0 atomic rollback equals a caught PyTorch exception, or
that the full PyTorch rewrite is complete. Earlier reference168, maximize96,
weight-decay216, captured96 and their original failures remain unchanged.

## Recorded actual run

The first frozen collector executed all 320 trajectories successfully with a
real child exit code of 0. It recorded 2,560 optimizer calls, including 164
actual exceptions. Its 1,520 separate actual-operation witnesses produced
10,200 comparisons with zero differences. Eighty exceptions retained a
completed momentum multiply and a Version increment of one. All 12,567
official installed members matched before and after, and all 211,850,588
input bytes were rechecked, including the complete official wheel.

The original observations, source and custody files are preserved as the
17-file Library archive `typed-owned-options-reference320.tar.gz`, SHA256
`70f63f3c5cf5edec5113d9bdff061e081c6d9564445c3ce76bcb313c1c05d4e2`.
The full report and actual child receipt are in `records/`; the Library receipt
identifies the persistent original. Native options qualification is still
pending at this checkpoint.

## Native comparison and complete Owner replay

`run.py --binary /fresh/heptatorch --reference /original/reference320
--output /new/native320` executes the same 320 trajectories through kind-3
owned SGD and the explicit caught-exception mode. Run it with Python
`-I -S -B`. An optional repeated `--case ID` selects diagnostic cases and
cannot claim complete320.

The new runner inherits the entire pinned captured2299 reader, public Tensor
metadata checks, physical Owner predicates, optimizer allocation checks,
eight-table census, true momentum-view lifetime checks and complete final
reclamation. Its parent SHA256 is
`21d34283924777fde54f7a56c2e2b988b26a1b73ad01a29aa648f7377327d7d0`.
Only the independent input schedule, gradient round selection, new actual
event/step schema and new exception projection are implemented in the subclass.
All 19 events and all 8 step effects are compared with the original reference.

The disclosed exception payload uses original F32 coefficients. Error codes
1/2 remain weight decay/learning rate; 3/4 identify dampening/Nesterov momentum.
The location and coefficient projection is checked separately from the genuine
Torch observations. A successful transport carrying a caught error is never
counted as an optimizer success. Each actual exception also exercises the old
mode-0 atomic refusal, whose entire Owner must be unchanged; this deliberately
does not claim mode-0 exception-side-effect equivalence with PyTorch.

`owner_replay.py --records /new/native320 --output /new/replay.json` reads every
full Owner through the pinned lossless CAS, verifies all SHA/lengths, and checks
the exact complete manifest/block census. Optional
`--negative-control /new/private-damaged-copy` proves corruption refusal without
changing an original block. The reader is the full captured reader with only
its description and two result-schema/status labels changed; reversing those
three replacements reproduces parent SHA256
`f73bc0cfcc5726419776203e7c89d4ac77dddc0abf4775772cfbced0d9a55566`.

## Interrupted native attempt

The first case on options2317 passed 178 frames and 22 complete Owner rollback
checks. The subsequent full run was last observed at 65 completed cases before
the execution host disconnected with HTTP 502 and its process session could
not be recovered. Its final exit and complete320 result were not observed; no
full native qualification or final Owner replay is claimed. The original
320-case actual reference remains fully preserved in Library. A fresh full
native run is required unless the original final evidence is recovered.
