# Public F64 SGD with binary64 learning rates

`heptatorch.optim.SGD` admits F32 and F64 leaf parameters in the same native
session. F64 updates use native opcode `60130`, version `1`, carrying the full
binary64 learning-rate word. This avoids the previous command-9 conversion of
`0.1`, `1e-3`, and other Python scalar rates to binary32 before F64 arithmetic.
F32 parameters retain their existing command-9 numerical contract.

One `step()` sends every participating F32/F64 parameter update in one native
atomic frame. Parameter groups, scheduler-style rate edits, configuration
state dictionaries, closure returns, and `zero_grad` retain their ordinary
public entry points. Gradient absence skips an update. An existing gradient
can update an F64 leaf whose `requires_grad` flag has subsequently been disabled.
Parameter arithmetic, gradient reads, versions, and Storage writes execute in
HIA; the Python frontend only validates options and encodes the command.

The current merged client passes **82/82 exact differential cases** and the
**25/25 mapped original regressions** on native image
`828fbac5e34f94d353310a9852c1b50faed88418490418dd65405f2f46fbdb65`.
These final executions retain 6,460 and 734 complete frames, respectively.
The [native report](evidence/native.json), [independent reference](evidence/reference.json),
and [original-population report](evidence/original25.json) are published with
the [complete execution archive](evidence/execution-records.tar.gz).
Its [inventory](evidence/records.json) binds all 1,735 files, including both
tested client versions, original and final test sources, complete streams, and
the earlier F32 rate-admission regression failure before its declared successor.

The [native source and reproducible build](../../tools/current_runtime/sgd_f64_scalar64_v1/README.md)
provide the opcode implementation and its separately executed protocol controls.

The exposed optimizer remains plain SGD: momentum, dampening, weight decay,
maximize, differentiable, foreach, and fused execution are separate work.
Parameters use the native rank-zero-through-four F32/F64 domain. F64 updates
retain the native kernel's layout, resource, and gradient limits. Rates must be
finite and nonnegative, including signed negative zero. F64-only groups retain
finite binary64 rates outside the binary32 range; a group containing F32 still
requires a finite binary32 rate.

## Differential execution

`run.py` contains 82 fixed cases. Its 72 trajectory cases cross nine layouts
(scalar, vector, matrix, rank three, rank four, transpose, offset, stride two,
and empty) with eight learning rates. Each trajectory performs three updates
with independently prescribed gradients. The remaining ten cases exercise
mixed dtypes and groups, live scheduler edits, state restoration, adding a
group, closures, genuine forward/backward training, absent gradients, disabled
leaf tracking, both gradient clearing modes, and invalid later-group preflight.

Reference execution runs in a separate PyTorch 2.15.0 CPU process. The recorded
reference checks the pinned wheel build commit and official metadata, and binds
the interpreter, SGD sources, native libraries and loaded Torch mappings before
and after execution. Comparisons
require exact complete tensor bytes, shape, stride, storage offset, versions,
gradient values, leaf state, and retained storage identity. No tolerance is
derived from native observations. Every native case uses a fresh process and
retains complete request/response frames, terminal status, and image identity.

```sh
ATEN_CPU_CAPABILITY=avx2 /path/to/torch-python \
  tests/python_sgd_f64_v1/run.py --mode reference --output /new/sgd-reference

python3 -I -S -B tests/python_sgd_f64_v1/run.py --mode native \
  --reference /new/sgd-reference/reference.json \
  --binary /absolute/path/to/scalar64-native/heptatorch \
  --expected-sha256 ACTUAL_NATIVE_SHA256 --output /new/sgd-native

python3 -I -S -B tests/python_sgd_f64_v1/regressions.py \
  --binary /absolute/path/to/scalar64-native/heptatorch \
  --expected-sha256 ACTUAL_NATIVE_SHA256 --output /new/sgd-original25
```

The regression runner preserves 23 original functions in
`tests/native_python_optim_v1/run_native.py`. One declared successor replaces
the old F64-constructor refusal with an actual F64 update and preserves that
case's nonleaf, integer, and Bool rejections. The second preserves all old rate
errors and permits only read-only dtype metadata queries when deciding whether
a rate outside binary32 range belongs to an F32 or F64 parameter. It verifies
unchanged parameter bytes and metadata; all dtype-independent errors still send
no requests. The historical test file is
unchanged. These finite checks do not close the complete optimizer contract.
