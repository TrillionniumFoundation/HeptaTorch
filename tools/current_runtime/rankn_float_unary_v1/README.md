# Native rank-N F32/F64 negation, absolute value and sign

This module adds actual HIA implementations of CPU `neg`, `abs` and `sign`
for binary32 and binary64 Tensors. The output is directly compiled machine
code. Python authors/checks source, orchestrates builds and provides independent
external tests; it does not calculate runtime Tensor results.

Twelve functions extend the entire frozen F64-division1545 parent. The only
changed parent function is the outer dispatcher; all other 1,544 parent bodies
remain byte-identical. The composer verifies complete source-file inventory,
exact checked specialization and the whole byte inverse to its parent.

## Fixed candidate and executed results

| Artifact | Identity |
| --- | --- |
| HIA functions / native objects | 1,557 /29 |
| Complete source SHA256 | `e2536fd5c8c29b1628fb8b756172474d1ce9fdf8ff7b4c4e7f58e5e0ed758167` |
| Manifest SHA256 | `1fc2e5321f889c1203fb7aab980a9a4c9598d7b623e19fb41cf7968c8be9004e` |
| Native ELF SHA256 | `d6d70c2f7a227e8c2a1d17ea155c78cbad2267bab81331abca4258bac3f15ef1` |
| Native ELF bytes | 6,344,704 |

Two independent complete cold compilations produced byte-identical results
for all 29 objects and the ELF. Every actual compiler/linker process, input,
output, stderr and EOF is retained and independently bound.

The original input population contains 570 cases and 1,710 actual fixed Torch
unary calls. Of these, **564 inputs /1,692 native unary calls /16,308 result
words** are admitted by the inherited constructor and match all eleven actual
Torch output fields: dtype, shape, strides, offset, element count, width,
storage size, physical bytes, logical bytes, Version and view status.

These native cases execute in 36 processes with 3,984 frames and 3,948 complete
Owner observations. All ranks 0–64, gapped/overlapping/zero strides, dense
permutations, channels-last and empty layouts are represented. Scalar and
vector boundaries include signed zeros, subnormals, finite extrema, infinities,
signed quiet/signaling NaNs and deterministic raw-word populations. Actual
Torch input/output lifetimes and input immutability are recorded independently.

**Six original inputs remain open constructor differences.** Torch accepts the
large empty shapes documented in [PROTOCOL.md](PROTOCOL.md); unchanged opcode 147
refuses them with status 2 before unary execution. Their original recipes and
all 570 Torch observations are preserved. The initial native failure and a
separate six-case physical refusal replay are retained. They are never removed
from the reference population, counted as unary calls or described as matched
PyTorch behavior.

| Additional executed gate | Result |
| --- | --- |
| Protocol/dtype/transaction refusal | 76 cases, entire committed Owner unchanged |
| Retained-root view operations | 10 view cases /30 unary calls, including rank 64 for both dtypes |
| Real allocation failure | 6 refusals under actual 56 MiB address limits; F32 asks for 64 MiB, F64 for 128 MiB |
| Same-process recovery | 6 smaller unary calls after failed allocations and owner cleanup |
| Source admission controls | 8 mutated source populations rejected |
| Independent reference-reader controls | 10 altered records rejected, including physical bytes, aliasing, missing cases and process/loaded-library identity |
| Complete byte replay | All original native frames, complete Owners, lifetimes, failures and child EOFs consumed |

The reference uses the fixed official PyTorch 2.15.0+cpu wheel, AVX2 and one
thread. It verifies the complete wheel plus three actual loaded core files
before and after execution and retains process maps. This is the declared
three-file loaded-member check, not a claim of complete installation provenance.

## Reproduce

Use the fixed compiler/linker described by `build.py`. The optional parent
argument accepts only the entire SHA-pinned division1545 aggregate; omitting
it reconstructs the complete parent chain.

```sh
python3 -I -S -B tools/current_runtime/rankn_float_unary_v1/build.py \
  --parent /absolute/division1545.hepta \
  --compiler /absolute/stack-module-compiler \
  --linker /absolute/generator-session-linker \
  --output /tmp/unary-cold

python3 -I -S -B tests/rankn_float_unary_v1/native.py \
  --binary /tmp/unary-cold/native/heptatorch \
  --build-report /tmp/unary-cold/native/build.json \
  --output /tmp/unary-native
```

`collect_reference.py` runs the actual source-bound reference under the shared
`build/strict-oracle.lock`. `compare_reference.py` first independently replays
all native traffic and complete Owners, then compares every admitted result
against all eleven fields in that reference. `controls.py` and
`controls_replay.py` execute/read the refusal, six open constructor boundaries,
retained-view and actual resource/recovery cases. `test_validation.py` checks
source and reference-reader refusal without executing native or Torch code.

The [qualification record](evidence/qualification.json) and
[complete original-byte archive](evidence/archive.json) retain actual builds,
source snapshots, all successful and failed executions, the reference, independent
reader results and mutation controls. Restore every member with:

```sh
python3 -I -S -B tools/restore_retained_records.py \
  --manifest tools/current_runtime/rankn_float_unary_v1/evidence/archive.json \
  --output /tmp/unary-records
```

This bounded CPU API has no autograd, device, dtype-promotion, out/in-place or
public-frontend qualification. The full original 35/F64 gates, canonical runtime
promotion and complete PyTorch declaration/system contracts remain separate
requirements. Parent numerical qualifications are not transferred to this ELF.
