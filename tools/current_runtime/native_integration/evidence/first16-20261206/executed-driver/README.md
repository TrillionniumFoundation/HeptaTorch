# One native image for strided unary and Half abs

This composition combines the existing native F32 strided sign, trunc, floor,
ceil and frac implementations with F16/BF16 AVX2 abs, including bounded
row-major and dense transposed matrices. The underlying arithmetic, tensor
iteration, graph recording, allocation and ownership remain HIA code.

`project.py` reconstructs the exact fixed858 parent through the existing
sign/frac and integral extensions, then the three existing Half abs
projections. It applies the two reviewed F32 strided function replacements
to that complete source. Every component is fixed by `input-pins.json`.
The original half source digest is required, all function names and
unrelated bodies must remain identical, and reversing the two replacements
must recover the entire original half candidate byte for byte.

## Current validation status

The original six-suite invocation completed successfully on the combined
image. The complete scalar-Half and row-major-Half observers have now also
passed on that same source and ELF, including all four explicit refusal
successors. Their [component evidence index](evidence/half-complete/index.json)
records 4,816 additional numeric cases and 807,398 words, the scalar
observer's two real allocation refusal/recovery controls, and the
row-major observer's ten retained cases and ten remaining refusal records.

**One complete eight-suite invocation has not yet passed.** The index
maps each verified suite to its actual execution; it does not convert a
failed invocation into a pass. Run 3 retained seven successful observer
reports but failed when the mixed-gradient process received signal 9.
Run 4 exhausted filesystem space and produced no complete observer
reports. Run 5 recorded three signal-9 failures and was cancelled with
tool exit status 130. Their original records, including zero-byte files
and incomplete status snapshots, are preserved. Separate external
termination receipts describe the incomplete runs without rewriting them.

## Execute the combined candidate

Prepare the fixed parent and the locked Torch interpreter as documented by
the existing native recovery workflow, then run:

```sh
python3 -I -S -B tools/current_runtime/native_integration/ci.py \
  --prepared-runtime /absolute/path/to/fixed858 \
  --oracle-python /absolute/path/to/pinned-torch/bin/python \
  --install-report /absolute/path/to/pytorch-install.json \
  --output /absolute/path/to/new-integration-output
```

The output must be new and outside the source checkout. The coordinator
cold-builds the complete candidate twice and verifies identical source,
all sixteen application objects, and the final ELF. It separately
cold-builds the three original Half predecessors for the observers'
original refusal controls.

All eight required observers run the same new candidate ELF:

| Observer | Required scope |
| --- | --- |
| Strided F32 unary | All 970 cases, 97 geometries, 485 view-backward cases |
| Scalar and vector F16/BF16 abs | All 4,422 cases, 395,260 words and two physical resource refusal/recovery controls |
| Row-major F16/BF16 abs | All 394 cases, 412,138 words and the original ten retained cases |
| Transposed F16/BF16 abs | All 36 cases, 67,952 words and the original over-cap refusals |
| Original sign/frac qualification | Original forward, backward, integer and actual allocation-recovery controls |
| Original mixed gradients | Original chain, fanout and retained-gradient cases |
| Original retained gradients | Original retained intermediate and repeated-backward cases |
| Original seed layouts | Original strided incoming-gradient cases |

The last four retain their combined 59,810-frame denominator. The first
and last four observers are imported from their pinned source bytes and
receive only a stricter source-admission callback for the complete
composition. The transpose observer has one source-admission assignment
replaced, with a byte-exact inverse required. Its numerical oracle,
requests, geometry, ownership checks, original predecessor and refusal
controls are unchanged. Original observers remain available in their
original directories.

The scalar and row-major observers each need one exact refusal successor
because later Half extensions support requests that their predecessors
refused. The scalar observer keeps the original `(1, 1)` input; the
row-major observer keeps the original F32-view/preserve-cast `(3, 2)`
input with strides `(1, 3)`. The old ELF still rejects each request for
both dtypes. The combined ELF must return the exact Torch bytes, shape,
strides and fresh ownership, leave its input unchanged, and keep its
result valid after releasing the input chain. The direct Half-view
constructor and all original over-cap, empty-rank-two and rank-three
refusals remain required. `half_replay.py` binds each complete original
observer, changes exactly four named source sites, and requires reversing
those changes to recover every original byte. The original numeric case
matrices remain unchanged; four explicit successor observations are
reported separately.

Every subprocess retains its original stdout, stderr, exit code and
timeout outcome. All observers must finish successfully, bind to the same
source and ELF, and retain all eleven existing locked-oracle provenance
checks. A failed suite makes the whole composition fail while the other
submitted suites finish and preserve their evidence.
The default is one oracle process at a time to retain memory headroom for
the complete inherited matrices; `--jobs 2` explicitly enables concurrency.
When several native tasks share a machine, pass the same absolute
`--oracle-lock` path to each task. Only the observer subprocess holds this
lock; cold native compilation can continue while another task observes
Torch. The run and process receipts record the actual lock path and wait
time. The coordinator requires 512 MiB free before starting, reserves one
MiB for a terminal failure receipt, and replaces JSON records atomically
so an exhausted filesystem does not truncate a prior valid record.
On a machine where compilation and Torch together exceed available
memory, wrap the entire invocation with `flock /absolute/shared/lock` and
omit `--oracle-lock`; acquiring the same lock again inside the coordinator
would block its own observer. The retained local failures show that
serializing only observers can be insufficient on a shared machine.

`native-recovery.yml` includes this composition as its own required matrix
job. The individual recovery jobs remain independent regression evidence.
This candidate does not replace the canonical runtime or establish full
PyTorch declaration, derivative, platform or subsystem qualification.
New extensions require an explicit composition and their own unchanged
or successor observers before they can receive combined qualification.

## Recorded six-suite execution

The [local execution index](evidence/index.json) binds the actual successful
six-suite run and its two complete cold-build reports. The 860-function,
16-unit source is `9daaa3b1eda3241bfcf5a896737708995efb1dd92717442de554a45d22f23f27`;
the shared ELF is `13f8e5485f18a978863617cc91006b6eed03fa0c7eda9451f0ac6e4c0840df74`.
The complete original reports are retained alongside the index. Raw native
streams remain in the recorded execution directory and will also be
uploaded by the CI job when it runs this exact tree.

The recorded run includes 970 unary cases, 36 transposed-Half cases,
518 original AD cases with 2,072 seeded backward rounds, 154 no-gradient
cases, nine actual resource failure/recovery controls, 912 mixed-gradient
cases, 48 mixed retained cases, four dedicated retained cases and 32
seed-layout cases. The dedicated scalar-Half and row-major-Half complete
matrices are not part of this earlier six-suite record. The current
eight-suite driver requires both in addition to these six; their
independent recovery jobs also remain in CI.

The earlier attempt remains failed: its original qualification process
received signal 9, and its summary reader incorrectly expected the
retained observer's source identity at the top level. The original
reports and process receipts are retained unchanged. The coordinator now
reads that observer's complete nested source admission, records terminal
failure status, and defaults to serial oracle execution. The successful
run started over with two new cold builds and all six observers.

The same evidence directory retains an independent audit of the existing
F64 trunc profile selector: the locked oracle selected `preserve` across
all seven probe shapes and all eleven provenance checks; explicitly
requesting `quiet` failed before any native execution. No numerical
expectation or selector behavior was changed by this integration.
