# Complete1007 activation layout successor

This projection integrates the existing native Hard979 layout repair into the
complete1006 HIA runtime. It changes exactly one complete parent function,
`native_f32_hard_sigmoid_swish`, and appends the original
`native_hard_activation_output_layout`. All other **1005 parent functions and
their order remain byte identical**, including the shared dispatcher, autograd
graph hooks, ELU and Shrinks kernels. The mathematical Hard forward/backward
bodies are copied exactly from the original979 component.

The previous1006 image retained the observed Hard978 layout failure: an input
of shape `[2, 1, 3]` produced output strides `[3, 1, 1]` instead of the fixed
Torch result `[3, 3, 1]`. The added HIA layout function handles contiguous
singleton normalization, channels-last layout, dense layout preservation and
non-dense axis inference. The old1006 source and all failed evidence remain
unchanged. No earlier979 numerical result qualifies this new1007 executable.

## Source, builds and actual execution are distinct

`project.py` checks the exact complete1006 and979 source identities, reconstructs
the original1006 component sources, preserves every unrelated body, and recovers
all original1006 bytes from1007. The complete original1006-to972-to-fixed858
source proof remains required. The source contract binds the complete inherited
source closure and this successor's implementation and observers.

`source_controls.py` rejects twenty concrete layout, route, graph-domain, body,
ordering and input mutations. It also reverses every metadata/admission change
to the original Hard1044 observer and compares all **67 original assertion ASTs**.
`build_pair.py` uses the unchanged native compiler/linker pipeline twice in new
directories. `read_two_cold.py` reopens complete source, objects and ELF files,
verifies the recorded real child exits and both streams, and checks independent
physical output identities. These source/build checks execute no tensor matrix.

`qualify_hard1044.py` retains the full original 1044-case Hard matrix, 814 first
backwards, all 38 controls, four real allocation refusals with identical-request
recovery, and the actual972 predecessor refusal controls. Both independently
built1007 images and the true972 predecessor are mandatory. The original capture
implementation, fixed-wheel checks, comparison predicates and timeouts remain.
Its output is new1007 evidence; it never edits or relabels the old979 records.

`qualify_composition.py` adds 180 focused cases: all25 ordered pairs of the five
activation operations and five three-operation chains on six scalar, tail,
singleton, transposed, gapped and channels-last geometries. It checks every
intermediate output's exact words, metadata, ownership, composed first
cotangents, retained view gradients, unchanged source storage, and cleanup. It
records complete public frames and compressed physical Owners. Its eleven
reference metadata checks do not constitute a replay of complete wheel custody;
this focused result does not replace the original strict Hard1044 gate.

## Build and run

The parent source below is the complete immutable1006 aggregate. The Hard gate's
`--parent-source` is instead the complete original972 aggregate, because its
predecessor controls must execute the real unextended972 image.

```sh
python3 -I -S -B tools/current_runtime/canonical1007_activations/build_pair.py \
  --parent-source /absolute/path/parent1006.hepta \
  --fixed858-source /absolute/path/fixed858/aggregate.hepta \
  --compiler /absolute/path/stack-module-compiler \
  --linker /absolute/path/generator-session-linker \
  --output /absolute/path/new1007-cold-pair

python3 -I -S -B tools/current_runtime/canonical1007_activations/read_two_cold.py \
  --directory /absolute/path/new1007-cold-pair \
  --parent-source /absolute/path/parent1006.hepta \
  --fixed858-source /absolute/path/fixed858/aggregate.hepta \
  --ancestry-reader /absolute/path/HeptaTorch/tools/current_runtime/portable_ancestry/runtime.py \
  --expected-ancestry-sha256 APPROVED_ANCESTRY_READER_SHA256 \
  --expected-report-sha256 ACTUAL_REPORT_SHA256 \
  --output /absolute/path/new1007-cold-readback.json
```

Run the strict observer with the fixed CPython3.12/Torch2.15 CPU environment,
AVX2 and one thread, retaining its original installation report and wheel
custody. Run from the physical repository root; all output directories must be
new and outside the repository.

```sh
/absolute/path/oracle/bin/python -I -B \
  tools/current_runtime/canonical1007_activations/qualify_hard1044.py \
  --repository /absolute/path/HeptaTorch \
  --build /absolute/path/new1007-cold-pair/native-1 \
  --second-build /absolute/path/new1007-cold-pair/native-2 \
  --predecessor-build /absolute/path/native972 \
  --parent-source /absolute/path/parent972.hepta \
  --install-report /absolute/path/pytorch-install.json \
  --output /absolute/path/new1007-hard1044
```

## Remaining boundaries

The original ELU overlap-view backward operand-order failure is not repaired by
this layout successor. The canonical35 matrices, the wider extension matrices,
full public API and dtype/layout/device contracts still require their own
actual execution or implementation. This directory never grants canonical
credit or claims a complete PyTorch rewrite. Execution reports state which
matrix actually ran and retain every failed result.
