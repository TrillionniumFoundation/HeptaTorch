# Shared native Hardtanh and ReLU6 image

This gate adds the complete F32 Hardtanh/ReLU6 component to the exact 909-function
Half-log/LeakyReLU image. The candidate has 919 HIA functions and 17 native
compilation units. Its arithmetic, strided reads, storage allocation, saved-input
version checks and first reverse derivatives execute in the native HIA image.

The complete 30-matrix execution passed on 2026-12-08. Both cold builds produced
source `04fbb49dc6502aa1ff217c8e91d48fdefb293b7b5330e1975045f1ca1058a9bb`
and ELF `d7ef73c6150ede03d70831d449b1cc63a38f87bd7ce437166d891c8ec376fd9b`,
with identical identities for all 17 objects. The durable coordinator exited
zero with complete output; a separate read-only audit checked all 30 original
reports, their inherited 29/27/19 report chain, 291 top-level source inputs,
282 new-matrix inputs and 55 pairs of child-process logs. The original reports
and archive-publication status are recorded under
[`evidence/native-execution-20261208`](evidence/native-execution-20261208/).

The two new unary operations are 65538 for default Hardtanh `[-1, 1]` and 65539 for
ReLU6 `[0, 6]`. Their graph operations are 59 and 60. The complete 64-bit operation
word must match; the original round operation 27, parameterized LeakyReLU 65537
and every earlier dispatch path remain available. Detailed IEEE, TensorIterator,
ownership and unsupported-scope rules are in the
[component documentation](../clamp_activations_f32/README.md).

## A complete shared-image gate

`ci.py` requires all 29 existing extension matrices and then the complete new
Hardtanh/ReLU6 matrix on the same two cold-built candidate images. The inherited
matrices cannot be replaced with results from the older 909 image or standalone
component images. All 17 object identities, complete HIA source and the ELF must
match between the two cold builds and remain unchanged through execution.

The new component requires 852 cases, 622 backward executions, 282 view-backward cases,
368 direct-leaf cases, 101 geometries, both activation kinds and 38 protocol,
ownership and allocation controls. Those controls include four real allocation
refusals followed by recovery of the identical request, saved-input mutation,
released inputs, independently strided seeds, fan-out, composed operations,
output mutation, invalid types, noncanonical operation words and actual refusals
by the 909 predecessor. All eleven locked Torch provenance checks are mandatory.

The original 29 gate is retained byte for byte except for its report destination
and schema. Its complete inverse is checked by `inherited29.py`. The earlier 27
replay adapter changes only source-function inventory metadata from 909 to 919;
its parent identity and whole-file inverse are recorded in
`adapter-lineage.json`. Numerical expectations, case counts, resource failures,
old refusal controls, wire-frame accounting and object checks remain intact.
The shared-source adapter constructs the complete new source independently from
all three original historical entry stages. Actual old abs, activation and 898
predecessor executables remain separate, and the new component additionally
builds and executes its exact 909 predecessor.

`source_controls.py` reruns all 70 original 909 source controls, the complete new
component controls and ten integration refusals. Source checks are labeled as
such and do not count as native numerical execution.

## Run

Prepare the pinned parent and native tools with
[`unified_autograd/prepare.py`](../unified_autograd/prepare.py), then install the
official CPU wheel and NumPy named in
[`pytorch-oracle-lock.json`](../../../compatibility/pytorch-oracle-lock.json)
and [`pytorch-reference-requirements.txt`](../../../compatibility/pytorch-reference-requirements.txt).
Keep the actual pip installation report. Run:

```sh
python3.12 -I -S -B tools/current_runtime/clamp_activation_integration/ci.py \
  --prepared-runtime /absolute/path/to/fixed858 \
  --oracle-python /absolute/path/to/oracle/bin/python \
  --install-report /absolute/path/to/pytorch-install.json \
  --output /absolute/path/to/new-clamp-integration-output \
  --oracle-lock /absolute/path/to/oracle.lock --jobs 1
```

The interpreter path preserves a virtual environment's entry point. All
outputs must be new and outside the checkout. `--observer-output` can place raw
wire and owner observations on a separate filesystem. `--oracle-lock` allows
cooperating validations to share a fixed oracle without overlapping its stages.
Every stage retains stdout, stderr, actual exit status, timeout state and hashes.
A failed gate retains a terminal failure record and never qualifies the image.

## Scope and status

Native build success, source-control success, the standalone 852-case gate and
the complete 30-matrix gate are separate outcomes. Execution results must be read
from their source-bound reports; this document does not turn a pending gate into
a pass. Full binary32 input/seed enumeration, custom Hardtanh bounds, other
dtypes, in-place operations, higher derivatives and accelerator execution are
outside this component's qualification.

This projection does not replace canonical 800 or its separate 35-group and F64
view qualification. `canonical_credit` and `full_pytorch_rewrite_complete` remain
false. The full target is still 2,590 native declarations, 688 derivative
declarations and 17 complete system contracts.
