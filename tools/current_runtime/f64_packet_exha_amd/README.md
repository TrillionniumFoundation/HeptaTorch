# Original F64 packet protocol with an explicit AMD EXHA profile

This component connects the original strict55 F64 packet protocol to the existing
pure HIA EXHA square-root implementation. It reuses all seventeen actual933
objects and compiles the missing numerical-profile bodies as four additional
units plus one packet adapter.

## Recorded status

| Gate | Recorded result |
| --- | --- |
| Complete original packet projection | PASS_SOURCE_ONLY; 46 functions and a whole-file inverse |
| New native build | PASS_NATIVE_BUILD_ONLY; 22 linked objects; twelve actual compiler/linker processes |
| Source and profile negative controls | PASS; six changed-packet controls and ten changed-admission controls rejected |
| Ryzen scalar RSQRT measurement | PASS for all 16,777,216 inputs; all 32,768 table bytes equal the original profile |
| Ryzen packed RSQRTPS measurement | PASS for all 16,777,216 inputs against that same table |
| First strict55 attempt with the original EPYC guard | FAIL before numerical comparison: this host's CPU model did not match |
| New strict55 worker with the explicit Ryzen guard | PASS; all 55 original cases, 74 native child processes and 58 reference batches |
| Original strict55 CI reader | FAIL retained; it requested an unproduced metadata path after the worker passed |
| Explicit custody-layout successor reader | PASS; all original comparisons and 13,062 complete input bindings replayed |
| Separate mathematical RNE observations | FAIL retained; all 4,008 observed positive-finite deviations are included |
| Full PyTorch rewrite | Not complete; no full declaration, derivative or subsystem credit is assigned |

The original failed strict55 consumer report remains unchanged. Its four sqrt
cases contained 1,984 strict Torch word differences while the old implementation
passed its mathematical RNE checks. This component does not reclassify that report,
change the original RNE kernel, or transfer the earlier component's numerical
qualification to the new image.

## Source and native construction

The original packet source is
`tools/dtype-f64/f64.hepta`, SHA256
`44a6ff00413829d3cf8f7fbd91fb96a6baf090c3c754882d4361f49ed85a2e56`.
The complete projection changes exactly one mode-four call in the original
entry. The other thirteen original function bodies, including the old
`sqrt64`, remain byte-identical. It appends the existing RNE envelope helper
and all thirty-one EXHA functions with their complete original bodies.
The standalone 46-function projection is a source proof, not the image executed
by this qualification.

The builder requires the actual complete933 source
`54809adc2c64a2738d87da5aea8b1c25deceec8b8e5656641a28673a6c8e6b10`,
native ELF
`955800948b326b5457cc9b2e2b30cbeaa5d136799a4bb669c6c0675462a02284`,
and cold-build receipt
`f66caa7e62d22c01b0e5cfeaf1dbbf36401ab939310b76b44fe3f84020c22df5`.
It reads the complete predecessor admission and source inverse chain.
All eleven reused arithmetic/support bodies must equal the original packet
bodies and the actual933 bodies.

The thirty-two added functions were absent from the actual933 image. Their
aggregate profile has 3,348 basic blocks. A single-unit compile returned exit 2.
The successful builder uses the existing runtime partition bounds of 3,600
instructions, 1,000 blocks and 65 functions per unit, with a closed topological
call order. All complete bodies are retained across four disjoint profile units.
The pinned native compiler and linker are unchanged.

Four profile modules and the three-function packet adapter are each compiled
twice. Two complete links contain the original seventeen objects and all five
new objects. The reader reconstructs every request, output, object inventory,
source transition, selected entry and whole-program stack graph. It checks all
twelve tool processes and their complete stdout/stderr EOFs.

The resulting packet ELF is 4,800,512 bytes with SHA256
`5a379a69206d2a84099b7f756a535b5d9c3c40d63d08a492fe3fd3278ab78ac0`.
Its build receipt has SHA256
`7634d69c2a68fc51df946560f5327c8d5fb75c7f61b48a444a124a7a407d57ea`.
This builds and selects a packet entry. It does not qualify the entire933 public
tensor dispatcher or add a public tensor operation to that image.

## Explicit CPU and dispatch admission

The original numerical component was measured on
`AMD EPYC 9V74 80-Core Processor`. The current execution host is
`AMD RYZEN AI MAX+ 395 w/ Radeon 8060S`. The first attempted worker correctly
refused that difference before producing a strict55 report.

`measured-profile-contract.json` derives a separately named host profile.
Its complete bytes differ from the original contract only at that CPU model
string. The new `profile_guard.py` has exactly two path-binding changes so it
uses this contract and the original primitive probes. The complete guard
inverse retains every CPU, library, environment, dispatch, table and exhaustive
primitive predicate. `profile_admission.py` independently checks both complete
source inverses. No original guard or contract is modified.

On this Ryzen host, actual scalar RSQRTSS and packed RSQRTPS measurements each
covered 16,777,216 inputs. Every generated primitive-table byte matched SHA256
`bfe0c1a13d19d64e9d49e98acffd3a7ba93f89e6a578f81a9f003c6e174955e7`.
The C programs measure the independent hardware primitive and call no Torch
square root. They provide qualification data; the HIA numerical application
does not invoke C, hardware floating-point square root, Torch, Python or MKL.

The actual strict55 worker checked the pinned Torch/MKL library, CPU detector
result, selected EXHA dispatch entry, environment and both exhaustive primitive
probes before comparing all original packet cases. It recorded 1,968,156 exact
non-NaN comparisons and 66,910 original NaN-classification checks. A different
model or dispatch still requires a separately measured profile.

## Original strict comparisons and separate RNE observations

The worker uses the complete, pinned original `tests/f64_oracle.py` comparison
body through the original `support.comparisons()`. Its expected denominator
remains 55, including all sixteen malformed-packet cases. The original
reference function is extracted in full and has a complete text inverse.
All eleven original reference provenance checks and the actual installed-wheel
custody checks remain required.

Non-NaN results use the original strict bitwise comparison. Original NaN
classification rules are retained. No numerical tolerance replaces a failed
strict comparison.

The worker separately applies the original exact integer square-root checker
and its eighteen controls to every captured sqrt input. It saves every
positive-finite mathematical RNE deviation to
`observed-rne-deviations.jsonl`. Matching this measured Torch profile can still
produce an RNE observation status of FAIL. That status stays visible and does
not alter either strict55 or historical RNE outcomes.

The original `readback.py` requested `reference-provenance.json`, which the
successful original support module does not emit under the worker\'s custom
run name. That CI result remains FAIL. The actual complete provenance was
already captured in `reference-custody/reference-inputs.json`.

`validation/readback_custody_layout_v1.py` changes exactly two source locations:
its own directory binding and the provenance file role. Its complete text inverse
recovers the frozen original reader. All comparison and custody predicates are
retained. The actual fresh reader passed the complete original55 comparisons,
all 74 native request/response/EOF records, 58 reference batches, all 12,567
installed-wheel members, both primitive probes and the separately reconstructed
4,008-line RNE deviation record. It runs no native image, compiler, Torch import
or hardware probe. The complete 3,549,109-byte physical report and its 13,062
input bindings are preserved in the new evidence capsule.

The CI freezes all nine component implementation files plus the original
custody helper. Waiting for the shared oracle lock is excluded from the
900-second reference-process budget. It rechecks the entire native build and
source identities before and after actual execution. Independent freeze
evidence is a separately scoped validation result; a source-integrity pass
does not indicate that numerical execution has finished.

## Reproduction

Use an existing, admitted complete933 cold build, the pinned flat linker, and
the original historical143 source as a separate input file. The retired
`src/heptatorch.hepta` is not restored into this checkout.

```sh
python3 -I -S -B tools/current_runtime/f64_packet_exha_amd/builder.py \
  --current-build /absolute/path/to/actual933/native \
  --admission-runtime /absolute/path/to/frozen/canonical933_admission/runtime.py \
  --historical-canonical /absolute/path/to/legacy143.hepta \
  --flat-linker /absolute/path/to/stack-linker-runtime \
  --output /new/absolute/path/to/packet-build

python3 -I -S -B tools/current_runtime/f64_packet_exha_amd/ci.py \
  --consumer-build /absolute/path/to/packet-build \
  --oracle-python /absolute/path/to/pinned-torch/bin/python \
  --oracle-lock /absolute/path/to/shared-oracle.lock \
  --output /new/absolute/path/to/strict55
```

The historical143 source is the complete
`be44d3c77c1e3da1e2c859eaf6581ac98ffbfa4d:src/heptatorch.hepta`
object, SHA256
`264e9c5c4e8ea1834724cc0d8d859952016daffe4af330a8daa7745e7a5e5233`.
The fixed original observer and all numerical donors are checked by full
file and function-body identities.

The retained CI invokes the original reader and therefore still reports its
recorded metadata-layout failure. After an actual worker completes, run the
explicit successor against that same unchanged directory:

```sh
python3 -I -S -B tools/current_runtime/f64_packet_exha_amd/validation/readback_custody_layout_v1.py \
  --directory /absolute/path/to/strict55 \
  --output /new/absolute/path/to/strict55-physical-readback.json
```

See `evidence/strict55-20261209/README.md` for the actual completed results,
lossless complete reports, source inverse, original failure and terminal receipts.

## Preserved development failures and evidence scope

The first builder failed a source admission because the thirty-two EXHA
functions were not already present in actual933. The second failed a module
parser assumption before a native compiler was invoked. The third recorded an
actual native compiler exit 2 for the single large profile unit. Their source,
failure receipts and stderr are retained independently. The fourth build
completed and passed its physical build readback.

The original first strict55 attempt remains FAIL/NO_REPORT with the CPU-profile
refusal. Its CI `executed` fields record launched child processes; they must
not be read as completed strict55 comparisons. The complete failed-worker
stderr, reader stderr and CI receipt are retained.

The evidence in this directory distinguishes complete serialized reports,
source proofs, hardware measurements and actual process receipts. A serialized
report verifier checks that report's complete bytes; it does not replace
physical native/process readback or a complete raw-execution archive.
