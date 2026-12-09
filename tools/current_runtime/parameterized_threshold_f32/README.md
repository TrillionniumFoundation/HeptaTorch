# Native F32 threshold with binary64 parameters

This component extends the exact repaired933-function runtime with out-of-place
F32 threshold forward and first-order backward. It adds five HIA functions and
changes five existing graph/dispatcher hooks, for938 functions and17 native
objects. The complete source inverse restores every byte of the repaired933
predecessor.

## Public request and graph

The eight-word wire request starts with:

    (3, 65542, input_handle, threshold_binary64_word, replacement_binary64_word)

Selector65542 is compared as a complete64-bit word. Threshold and replacement
are raw binary64 parameter words, including NaN payloads, signed zero and
infinity. They are not request-local handles. Differentiable outputs record
graph63; offsets176 and184 preserve the original threshold and replacement
words. Backward uses the saved threshold only, with an F32 +0 replacement.

The forward rule is input <= threshold ? replacement : input. The first-order
input gradient is input <= threshold ? +0 : incoming_gradient. These predicates
are ordered comparisons: a NaN input or NaN threshold selects the original
input/incoming word. The HIA implementation preserves that selected raw F32 word,
including signaling-NaN payloads and signed zero. Binary64 parameter conversion
quiets signaling NaNs as observed in the locked Torch runtime.

Both forward parameters are converted to F32 even for empty tensors; threshold
is converted first. Finite binary64 magnitudes beyond exact maximum finite F32
are rejected, including magnitudes that a rounding conversion alone could round
back to a finite F32 value. Infinity and NaN are accepted. A NaN threshold does
not bypass conversion of an overflowing replacement. A successfully recorded
backward converts only its saved threshold.

## Source and reference identity

The predecessor aggregate SHA256 is:

    54809adc2c64a2738d87da5aea8b1c25deceec8b8e5656641a28673a6c8e6b10

The938-function candidate aggregate SHA256 is:

    57d17f8fdd266ebb7aaf3800a04b1387a9a6433b5d73b9d21dd9f8ff33a6a409

The first completed native cold-build ELF SHA256 is:

    bc97f4451b33b138d61349d9f5b28556e066ed19ef07d9941f0063ab3cf673e6

Behavioral source references were read from official PyTorch commit
31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457:

- aten/src/ATen/native/Activation.cpp
- aten/src/ATen/native/cpu/Activation.cpp
- tools/autograd/derivatives.yaml

The actual reference wheel is separately locked to Torch2.15.0+cpu, built
from commit d0f2af8b66b20da4baa50644c0cd3f887a2eae2e, using AVX2 and one thread.
The cited source commit and installed wheel build commit are distinct identities.
Each executed reference qualification verifies all11 oracle custody checks.

project.py exposes project(fixed858), predecessor(fixed858),
apply_extension(complete933), verify(fixed858,candidate) and
verify_inputs(repository). The exact source contract pins all363 predecessor
inputs, six repository inputs, five local harness inputs, three HIA files and29
native dependencies. No old933 source file is edited.

## Completed observations and current gate

The actual Torch parameter probe observed7776 cases over48 threshold words,
48 replacement words, empty/scalar/vector inputs and rank0–4 strided layouts.
It reported1632 forward conversion errors,870 direct threshold-only backward
conversion errors, and762 cases where replacement overflow prevented forward
but the independent threshold-only backward succeeded. This is reference
observation, not native qualification.

The initial native witness completed791 cases,495 backward calls and84 forward
refusals against the immutable probe observations. Its report explicitly states
that Torch was not executed again. The preceding incomplete build launcher
failed before compilation because it omitted --source-root; that failure is
retained separately from the subsequent successful17-object cold build.

The complete new qualification is declared, but its PASS is established only by
a successful ci.json and qualification/report.json produced by the command
below. It re-observes Torch and runs:

| Family | Cases |
|---|---:|
| Original parameter-probe declarations |7776|
| Eight parameter pairs ×101 shared geometries ×two grad modes |1616|
|48 words in each parameter position ×three no-grad shapes |288|
| Total |9680|

The fixed expected results include6952 successful backward cases,1660 retained
view-gradient cases and1668 forward conversion refusals. All physical outputs,
logical outputs, root gradients and retained gradients are compared byte for
byte. Reference frames and full native request/response streams are retained.

The158 additional runtime controls cover all existing activation selectors,
round opcode27, request-local parameter words, atomic error rollback, saved
input versions including empty inputs, four independent seed layouts, repeated
backward, released public roots, retained views, fanout, composed graphs, mutable
outputs, unsupported dtypes, noncanonical operation words, stale handles,
actual RLIMIT_AS allocation refusal and recovery, and actual933 predecessor
refusal. The source gate requires454 explicit rejection controls.

One inherited constructor boundary remains explicit: the public F32 view
constructor rejects an empty high-offset view accepted by Torch. Two controls
record that original refusal; they do not claim the threshold operator executed
or that this component closed that boundary.

## Reproduce

Use the locked Python3.12 installation, fixed858 preparation, original compiler
and current entropy linker. Put all output outside the checkout:

~~~sh
python3.12 -I -S -B tools/current_runtime/parameterized_threshold_f32/ci.py \
  --prepared-runtime /absolute/fixed858 \
  --oracle-python /absolute/oracle/bin/python \
  --install-report /absolute/pytorch-install.json \
  --oracle-lock /absolute/oracle.lock \
  --output /absolute/new-threshold-run
~~~

The CI performs454 source controls, builds the actual933 predecessor, performs
two fresh938 cold builds, compares source/ELF/all17 objects, and executes the
entire9680-case fresh-oracle matrix plus158 runtime controls. The shared oracle
lock is acquired before the numerical subprocess starts, so lock waiting is
outside its5400-second execution budget. Every stage records exit status,
complete stdout/stderr hashes, waiting time and execution time. The whole
input set is checked again before a PASS can be written.

qualify(args, source_admission=None) and its run alias allow a successor
integration to provide its complete-source admission while retaining the
unchanged numerical observer and its actual933 predecessor test. This component
does not claim inherited32 reexecution, canonical qualification, higher-order
autograd, unsupported dtypes, or completion of the full PyTorch rewrite.
