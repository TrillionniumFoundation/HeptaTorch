# Finite nonzero F64 view diagnostic

This separate five-case population exercises the actual public Tensor.view
(opcode 17) and existing MSE/backward routes on two independently constructed
cold Owners and the original fixed Torch worker. It leaves the original
135/126/21/shared/19/scalar61 cases and the inline view component unchanged.

| Case | Original root | View | Loss and upstream |
| --- | --- | --- | --- |
| 0 | tracked scalar 2 | [1] | none; independent target -1; seed -0.75 |
| 1 | tracked scalar 1.5 | [] | none against three independent values; asymmetric three-element seed |
| 2 | tracked [4] | [2,2] | mean; independent target and negative scalar seed |
| 3 | tracked [4], then clone17 | [2,2] | sum; independent target and non-unit seed |
| 4 | tracked empty [0] | [2,0] | sum; tracked empty target and negative scalar seed |

All tensor arithmetic and gradients come from the supplied actual Runtime or
fixed Torch. The source files contain input binary64 words, not numerical
answers. The actual reference must confirm nonzero root/view VJPs in cases0–3.
Every case retains the view and loss gradient; the clone case additionally
retains the clone gradient. Root/source/view/target values, layout, Storage and
Version relationships are observed before and after the actual operations.

The complete native readback delegates to the existing Owner parser and
snapshot binder, then binds every view17, clone18, retain93, MSE16/60121 and
backward57 command. Counts per cold process are 5/1/11/5/5 respectively.
The comparison uses all five cases in both cold processes (10 comparisons),
with no new numeric tolerance. Native transport identities remain preserved
in full and are excluded only from the cross-backend numeric projection.

The supervisor retains the original three-process isolation, 600-second limit,
eleven fixed-wheel provenance requirements, AVX2/thread1 profile, full original
reference reader, clean stderr, EOF and exit status, unchanged full installation
and native image admission, and complete failure/cleanup records. It does not
execute or replace the original scalar61 acceptance population.

## Execution binding

The final tools/public_tensor_f64_view_numerics_v1/execution.json is deliberately
not generated until the new public contract, scalar execution contract, native
template, SOURCE contract and actual whole view unit are available. The builder
requires those five complete physical bodies plus eight fixed roles. It verifies
the exact inline view body in the authoritative64-unit roster, whole source
identity, installed immutable template and scalar profile.

Run buildF64ViewNumericsExecution(input, bodies, H) from build_execution.js.
input.schema is heptatorch.f64-view.nonzero-five.execution-builder-input.v1;
input.roles supplies full path/Git/bytes/SHA pins for every role;
input.source_publication_commit is the actual source publication commit.
bodies has the corresponding complete UTF8 strings. H is the original identity
helper. Pending values and the old view implementation refuse; there is no
fallback to an earlier image.

Actual CLI after D has been generated:
python3 -B tests/public_tensor_f64_view_numerics_v1/view_run.py
  --contract-sha256 <actual new public contract SHA256>
  --execution-sha256 <actual scalar61 execution SHA256>
  --diagnostic-sha256 <actual view5 declaration SHA256>
  --installation <absolute installation.json>
  --build <absolute native build>
  --dtype-runtime <absolute admitted dtype runtime>
  --repository <absolute active native repository>
  --reference-python <absolute fixed private reference Python>
  --output <fresh disjoint directory>

The script location fixes the immutable SOURCE root; --repository is the active
native repository. All prerequisite paths and output must remain disjoint.

## Honest terminal states

MATCH_OBSERVED_DIAGNOSTIC_ONLY and SEMANTIC_DIFFERENCE_OBSERVED preserve all
actual observations and exact comparison rows. Neither grants broad numerical
or full PyTorch qualification. A source, process, Owner, custody, cleanup or
persistence failure remains a failing process.

The SOURCE check compiles four new executable Python files, checks complete
input words and the inline body, and runs five explicitly NON_NATIVE rejection
controls: three population mutations and each actual declaration checker with
a pending image. It runs no Torch, Owner, HIA or native process.

python3 -B tests/public_tensor_f64_view_numerics_v1/check_source.py
  --repository <immutable checkout> --report <fresh report path>

Shared-view repeated-backward accumulation and arbitrary noncontiguous views
remain separate future cases. Original scalar61 cases46/47 have equal operands
and zero MSE gradients; they are not a replacement for these nonzero tests.
