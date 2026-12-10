# Native F32 Softsign over the integrated 1027 runtime

This candidate adds command 3 / unary selector **65551** and first-order graph
operation **72** to the exact integrated 1027-function parent. It preserves the
SiLU, Softplus and LeakyReLU repairs in that parent. Six original functions change
at declared routing and ownership sites; seven native function names are added.
The result contains 1034 functions and has a full byte inverse to the parent,
followed by the parent's independently checked original800 ancestry.

The native forward is `x / (abs(x) + 1)`. The backward follows the actual
PyTorch composite graph: with `d = abs(x) + 1`, it computes `dy / d` and
`(-dy) * ((x / d) / d) * sgn(x)`, then adds the contributions. It deliberately
preserves the F32 operation order and nonfinite behavior. The formulas execute
in HIA without Torch, Python, libm or a host arithmetic fallback.

Graph72 records two real parent edges pointing to the original input. The two
backward contributions enter separate native edge workspaces; the existing
gradient machinery merges them in order. Its second merge adds into the owned
incoming Storage and increments that Storage's actual Version entity. A
compatible first leaf gradient adopts that entity, while later backwards add
to the existing leaf gradient. No exported metadata counter is adjusted to
simulate the effect. The 1034-function v2 attempt combined the two numbers
before edge submission and failed direct-leaf case1441 because its gradient
Version stayed zero. That complete sealed attempt and failure are retained
under `evidence/direct-leaf-version-failure-v2/`.

Output layout follows the same composite graph. The new descriptor first
receives the absolute-value layout, then the scalar-add dimension order, then
the binary division layout with the original input taking operand priority.
The scalar addition disables TensorIterator's same-shape fast path. For example,
shape `(2, 1, 3)` with input strides `(1, 100, 2)` produces strides `(1, 6, 2)`.
The original 1033-function attempt incorrectly preserved the singleton stride
100; its failing case, original source contract and source bytes are retained
under `evidence/initial-layout-failure-v1/`. The input matrix and tolerances were
unchanged for the repair. No temporary tensor or extra tensor allocation is
needed to infer the final descriptor.

The full 2376-case input matrix includes 1192 seeded backwards, 928 direct-leaf
cases, the existing 720 input/seed geometries under both gradient modes, signed
zeros, subnormals, infinities, signaling and quiet NaNs, cancellation around
unit inputs, large-magnitude reciprocal cancellation and overlapping views.
All logical values, full output and retained-gradient storage, metadata, input
immutability and terminal Owner state are checked against actual Torch.
Direct leaves remain direct leaves in both implementations.

Seventeen additional lifecycle/refusal cases cover repeated view backward,
root release before backward, saved-version rejection, five unsupported
dtypes, and repeated scalar, 17-element and empty direct-leaf backward. The
direct-leaf cases retain the first public gradient alias into the second
backward and check shared Storage/Version identity, the real Version change,
source/seed immutability and complete cleanup. A separate process drives a
real address-space allocation refusal, verifies whole-Owner rollback, then
restores the limit and executes the same request and backward successfully.

Finite tolerance is frozen before native measurement at relative 2e-6 plus
absolute 2e-7. NaN class, infinity sign, zero classification and zero sign are
separate exact checks; tolerance cannot turn a zero/nonzero discrepancy into
success. NaN payload bitwise equality, other dtypes, higher-order AD and full
PyTorch declaration equivalence are outside this candidate's contract.

Source integrity controls, two actual cold builds, the strict numerical
matrix, all lifecycle/resource cases and the separate pure numerical/physical
readback passed. Read RESULTS.md for the exact executed identities, preserved
failures and bounded scope; this result is specific to this 1034-function source.
The original 1009 production candidate and its existing gates are unchanged.

Primary semantics are pinned to the official PyTorch wheel build commit
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`:
[Softsign](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/nn/functional.py),
[division backward](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/autograd/FunctionsManual.cpp),
and [absolute-value derivative](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/tools/autograd/derivatives.yaml).
Layout rules follow the same pinned
[TensorIterator implementation](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/aten/src/ATen/TensorIterator.cpp).
The two-edge accumulation follows the pinned
[InputBuffer](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/autograd/input_buffer.cpp)
and [AccumulateGrad](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/csrc/autograd/functions/accumulate_grad.h)
ownership rules. This candidate covers the declared CPU F32 cases up to rank
four; arbitrary ranks, dtypes and higher-order gradients remain separate work.

## Reproduce the declared gates

Run from the repository root. `PARENT_SOURCE` is the exact integrated 1027
aggregate with SHA256 `43ac7a862950364431fa48dac5147676fdb6288b46a213d805499672dc45b5e4`.
The original fixed858 source and compiler/linker are the same pinned physical
inputs required by the parent. Choose fresh output directories outside the
checkout. The checked-in source contract is already sealed; do not run `seal.py`
over that existing contract.

```bash
python3 -I -S -B tools/current_runtime/softsign_f32/build_pair.py \
  --parent-source "$PARENT_SOURCE" --fixed858-source "$FIXED858_SOURCE" \
  --compiler "$COMPILER" --linker "$LINKER" --output "$OUTPUT_ROOT/two-cold"
```

The numerical driver requires the original Python 3.12 oracle environment and
the complete strict reference custody inputs in this checkout. When those
inputs already exist in a verified reference checkout, materialize them with
the unchanged custodian. Use the oracle interpreter, without `-S`, because
preparation verifies installed distribution metadata without importing Torch.
All concurrent oracle consumers must use the same `ORACLE_LOCK`.

```bash
"$ORACLE_PYTHON" -I -B tools/current_runtime/successor_admission/prepare_reference.py \
  --source-repository "$REFERENCE_REPOSITORY" --candidate "$PWD" \
  --oracle-lock "$ORACLE_LOCK" --output "$OUTPUT_ROOT/reference-preparation.json"

ATEN_CPU_CAPABILITY=avx2 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
"$ORACLE_PYTHON" -I -B tools/current_runtime/softsign_f32/qualify_main.py \
  --build "$OUTPUT_ROOT/two-cold/native-1" \
  --second-build "$OUTPUT_ROOT/two-cold/native-2" \
  --output "$OUTPUT_ROOT/numerical" --oracle-lock "$ORACLE_LOCK" \
  --expected-first-build-sha256 "$FIRST_BUILD_REPORT_SHA256" \
  --expected-second-build-sha256 "$SECOND_BUILD_REPORT_SHA256" \
  --expected-qualifier-sha256 0fa0a0eff8d5416c248ecceef100f54e17ec12c252cc086300058ebf556972f4

python3 -I -S -B tools/current_runtime/softsign_f32/read_record.py \
  --directory "$OUTPUT_ROOT/numerical" \
  --expected-report-sha256 "$NUMERICAL_REPORT_SHA256" \
  --output "$OUTPUT_ROOT/readback"
```

The two build-report hashes come from the completed two-cold report; the
numerical-report hash identifies the complete actual numerical report.
Readback consumes the original byte streams and physical Owner snapshots and
reexecutes the frozen main-matrix predicates. It does not launch another
native child or import Torch. Lifecycle/resource frames receive complete
physical-chain and rollback readback, while their numerical predicates remain
the original actual-execution checks.
