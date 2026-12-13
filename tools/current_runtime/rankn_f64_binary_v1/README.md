# Native rank-N F64 add, sub and mul

Opcode165 extends the complete frozen F32 binary1525 candidate with fourteen
explicit HIA functions. Binary64 arithmetic, broadcasting, physical output
layout, allocation and ownership execute in the native image. Python composes
and checks source, bootstraps the external language tools and independently
collects or verifies evidence; it does not execute the application operations.

| Identity | Value |
| --- | --- |
| HIA functions / separately compiled objects | 1,539 / 29 |
| Complete HIA source SHA-256 | `0b0b425326662c7b559e8c252a75629490ed045bf35917b94b32847b2e4ad62a` |
| Complete ELF SHA-256 | `7a9138bf1f70de997143d7e43975be56c8cc614e3d925c15d710cdd1cd2f5ecd` |
| Partition manifest SHA-256 | `6cb6c1285aaf4e8dbf837e268cc4be196bfc7bd0719eb5f605042371118bc47b` |
| Entire parent1525 source SHA-256 | `d4288cae9147bc80a25cb0329390e742210a410690ae0d8baf9c588d4f1bc593` |

The complete source inverse removes the fourteen new functions and reverses
the one outer-dispatcher replacement to restore all parent bytes. The other
1,524 parent function bodies are unchanged. The source derivation verifies
every complete specialized body against its original F32 body. Data loads,
stores and byte strides use eight bytes; shape and stride words remain eight
bytes. Arithmetic calls the unchanged HIA `f64_scalar_binary` implementation.

## Scope

The new operation accepts live noAD CPU F64/F64 operands with rank0–64, exact
unit alpha and the parent's checked geometry limits. Scalars, broadcasting,
ordinary strided inputs, transposed/channels-last inputs, offsets, overlapping
and zero strides, empty outputs and retained-root views use the existing
admission and default output-layout rules. Output Tensor, Storage and Version
are independently owned, with offset zero and Version zero.

This profile does not add mixed dtype promotion, scalar conversion, arbitrary
alpha, out/in-place variants, gradients, another device or a public Python/C++
frontend. Nonfinite inputs reach the inherited scalar helper, which
canonicalizes NaNs; this component has not closed Torch backend NaN payload
selection. See the complete [wire protocol](PROTOCOL.md).

## Actual qualification

The [result record](evidence/results.json) binds the execution receipts. Every
row below describes an executed finite gate on the new1539 image, not inherited
qualification from its parents.

| Gate | Actual result |
| --- | --- |
| Two separate cold builds | Both compiled all29 objects and linked; every object and the complete ELF reproduced byte-for-byte; all60 process records and both streams independently checked |
| F64 native matrix | 512 recipes /1,536 add/sub/mul calls /11,814 logical result words; all65 ranks;3,616 frames and3,584 complete Owner observations from32 children |
| Numerical boundaries | All1,024 ordered pairs of32 finite IEEE boundary words, including signed zero, adjacent normal values, nearest-even ties, subnormals, cancellation, gradual underflow and overflow |
| Native/Torch comparison | Fixed actual Torch2.15.0+cpu AVX2/one-thread reference; all11 snapshot fields agree, including physical storage, strides, signed zero and output lifetime |
| Independent arithmetic | A second exact integer IEEE reader recomputes every native and Torch result, separately from the producer's dyadic integer oracle |
| Complete byte replay | Every original request, response, process/EOF record and complete Owner consumed;2,505,302,016 accumulated Owner bytes retained through lossless content-addressed blocks |
| Refusal/transaction controls | 53 version/action/reserved-word, handle, dtype, shape and late-transaction refusals; complete committed Owner rollback verified |
| Retained-root views | 15 binary calls using actual views at ranks0,1,4,8,64 after releasing public root permission; outputs survive final view/root reclamation |
| Resource controls | Three actual128MiB output-allocation failures under observed56MiB soft/hard `RLIMIT_AS`, complete rollback and three successful small recovery calls |
| Parent F32 regression | All unchanged496 parent recipes /1,488 calls execute on this new1539 image;3,503 frames /3,472 Owners and complete physical replay pass |
| Reference-reader controls | 16 corrupted byte, layout, dtype, identity, input-after and lifetime witnesses rejected |

The resource recovery uses smaller requests after releasing the large broadcast
inputs; it does not claim that the same128MiB request succeeds under a56MiB
limit. A first control-harness attempt passed the53 refusals, then supplied the
observer's owned/public population arguments in reverse. Its original failed
stream and exact pre-fix harness are retained. The corrected harness changed
only those two argument orders; the native source and image did not change.

The Torch producer retains complete input snapshots and identities after each
actual call. The independent reader verifies them against the initial inputs,
in addition to output lifetime and final weak-reference reclamation. Exact
official wheel bytes and three loaded core files are checked with before/after
process maps; this particular reference reader does not claim to validate every
installed dependency. The toolchain setup separately validates the repository's
fixed installation lock.

Original35, all other inherited operator families and canonical promotion remain
separate open gates for this successor. The unchanged parent F32 regression
does not transfer unrelated parent qualification. The profile intentionally
keeps `runtime_qualified: false`; canonical800 remains the default. Complete
PyTorch closure stays0/2,590 native declarations,0/688 derivative declarations
and0/17 full subsystem contracts.

## Reproduce

Use the [portable fixed toolchain](../rankn_toolchain/README.md) to obtain the
pinned native compiler/linker and independent Torch environment, then:

```sh
python -I -S -B tools/current_runtime/rankn_f64_binary_v1/build.py \
  --compiler /absolute/stack-module-compiler \
  --linker /absolute/generator-session-linker --output /absolute/fresh-cold
python -I -S -B tests/rankn_f64_binary_v1/native.py \
  --binary /absolute/fresh-cold/native/heptatorch \
  --build-report /absolute/fresh-cold/native/build.json --output /absolute/fresh-native
python -I -S -B tests/rankn_f64_binary_v1/collect_reference.py \
  --python /absolute/pinned-python --wheel /absolute/pinned-torch.whl \
  --lock build/strict-oracle.lock --output /absolute/fresh-reference
python -I -S -B tests/rankn_f64_binary_v1/compare_reference.py \
  --execution /absolute/fresh-native --build-report /absolute/fresh-cold/native/build.json \
  --reference /absolute/fresh-reference --wheel /absolute/pinned-torch.whl \
  --output /absolute/comparison.json
```

The reference lock must already exist. All concurrent reference producers must
coordinate on the same lock or an encompassing shared lock. The reference runs
with isolated Python, explicit raw-source compilation and no sibling cached
bytecode. Neither a selected native case nor a partial reference can pass the
complete comparison. `controls.py`/`controls_replay.py` retain and consume the
failure/view/resource streams. `parent_f32_regression.py` provides separate actual
execution and `--replay` modes while pinning the entire unchanged parent checker.

## Complete retained records

The [archive manifest](evidence/archive.json) binds all 23,371 original files,
129,830,709 uncompressed bytes, including both cold build trees, complete native
wire and Owner records, both actual Torch captures, the initial control-harness
failure and its exact source, corrected controls, unchanged F32 regression and
the source files used by their checkers. Nine parts, each at most 2 MiB, contain
the complete 16,871,512-byte xz archive. Its SHA-256 is
`906b35378e7ba54aa40c52a36fd33eb92cfa0224d76fd54acf4790dd82e6ba62`.

Restore into a fresh directory with the repository's common restorer:

```sh
python -I -S -B tools/restore_retained_records.py \
  --manifest tools/current_runtime/rankn_f64_binary_v1/evidence/archive.json \
  --output /absolute/restored-records
python -I -S -B \
  /absolute/restored-records/source_files/tests/rankn_f64_binary_v1/compare_reference.py \
  --execution /absolute/restored-records/native \
  --build-report /absolute/restored-records/cold1/native/build.json \
  --reference /absolute/restored-records/reference \
  --wheel /absolute/pinned-torch.whl --output /absolute/restored-comparison.json
```

The official 209,530,490-byte Torch wheel is the only separately supplied
evidence input; its complete SHA-256 is
`0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3`.
Neither command executes Torch, the compiler, linker or native candidate.
The [restoration receipt](evidence/restoration.json) records physical readback
of every member. The restored comparison, controls and F32 replay receipts are
also included beside the archive manifest. These replays establish that the
retained observations are complete; they do not claim a fresh native execution.
