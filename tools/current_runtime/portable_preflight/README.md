# Relocate the frozen Common1217 compiler preflight

This tool makes the published Common1217 source admission reproducible without
the original machine's `/home/qq` directory. The candidate's Python, JSON, HIA,
compiler and source-contract bytes remain unchanged. A private Linux
Bubblewrap namespace presents verified copies at their original absolute
names. The host's original `/home` is never mounted, and networking is absent.

The scope is the fixed **1,217-function / 24-unit** compiler preflight for source
`00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084`.
The entry does not select arbitrary successors, replace the default runtime,
link an ELF, start two cold builds, run numerical qualification, or transfer
older runtime results.

## Why a capsule is necessary

The frozen preflight names its compiler through an absolute path. Its
production source verifier also reads absolute composition inputs, complete
component sources, the original composer/configuration, and four original
source-model reports with their recorded terminal responses. Replacing only
the compiler pathname would leave these dependencies unresolved.

The capsule contains the complete **1,413 original inputs / 93,823,152 bytes**
from the successful frozen preflight's input inventory. It also preserves that
entire original report and a mode-aware capsule manifest. There are 1,415
archived files and 96,950,442 uncompressed file bytes in total.

The original report is used to enumerate and pin inputs. Its old success is
not treated as execution of the relocated preflight. The original gate must
actually run again, and the separate reader compares the newly produced
compiler inputs and objects with all 24 original ordered records.

## Requirements

Use Linux x86-64 with Bubblewrap and enabled unprivileged user namespaces, plus
a standalone CPython 3.12 installation. The launcher checks the actual
interpreter version and records its executable digest and the Bubblewrap
digest. CPython's installation and host system libraries under `/usr`,
`/lib` and `/lib64` remain explicit external runtime dependencies. They are
not represented as capsule-owned source inputs.

Missing namespace support is an error. There is no fallback to running
against the host's original input paths.

## Restore and run

The complete compressed capsule is
[`evidence/common1217-inputs-v1.tar.xz`](evidence/common1217-inputs-v1.tar.xz).
Its SHA256 is:

```text
1f71f248b41a13b6f6751554b9bf2342013202669d9603dea73a0b04b9cffc9d
```

Verify the archive with `evidence/SHA256SUMS`, then extract into an empty
directory. Preserve ordinary file modes; the archive has no links or device
members. The complete archive member inventory is
[`evidence/archive.json`](evidence/archive.json).

The capsule manifest SHA256 used by all three commands is:

```text
95ad7ee07dc50dde6d572c12d0747bb20975de620cd5fbfe0d05b0a12b8f6310
```

Example, using explicit paths:

```bash
preflight_python=/absolute/path/to/cpython-3.12/bin/python3.12
preflight_capsule=/absolute/path/to/restored-capsule
preflight_output=/absolute/path/to/new-preflight-output
preflight_manifest=95ad7ee07dc50dde6d572c12d0747bb20975de620cd5fbfe0d05b0a12b8f6310

"$preflight_python" -I -S -B replay.py verify \
  --capsule "$preflight_capsule" --manifest-sha256 "$preflight_manifest"

"$preflight_python" -I -S -B replay.py run \
  --capsule "$preflight_capsule" --manifest-sha256 "$preflight_manifest" \
  --python "$preflight_python" --output "$preflight_output"

"$preflight_python" -I -S -B qualify.py \
  --capsule "$preflight_capsule" --manifest-sha256 "$preflight_manifest" \
  --directory "$preflight_output" \
  --output /absolute/path/to/new-readback.json
```

The preflight output directory must not already exist. The original preflight
runs unchanged inside the namespace, including its complete source input
verification, global SSA census, original parser/partitioner, and actual
native compiler execution on every physical unit. The copied native compiler
still has SHA256
`b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f`.

The reader starts no subprocess. It verifies the complete capsule, actual
launcher command and streams, original compiler report, all per-unit sources,
objects and process records, the complete current input inventory under one
explicit output-root relocation, and the physical copied compiler. Native
numerical, lifetime, resource and full-system qualification remain separate.

## Build a capsule from original inputs

`replay.py pack` accepts the exact original preflight report, pinned internally
to SHA256
`ebbd0f88d2272ad80bd51f8d36b3e2fe4633defb7f92416d821fb0adf9f14ef1`:

```bash
"$preflight_python" -I -S -B replay.py pack \
  --original-report /absolute/path/to/original-preflight-report.json \
  --output /absolute/path/to/new-capsule
```

The optional `--input-root` points to a relocated filesystem mirror. The
original names, byte hashes and file population cannot be changed through that
option. Every input must be a stable regular file without symlinks or hardlinks.

## Rejection controls

`test_replay.py` copies the capsule into a new test directory and exercises
real changed/missing source files, symlinks and hardlinks with equal bytes,
mode changes, an undeclared extra file, altered manifest/report bytes, six
invalid locators and an incorrect caller manifest pin. It restores and
reverifies the test copy, then verifies the original capsule again.

```bash
"$preflight_python" -I -S -B test_replay.py \
  --capsule "$preflight_capsule" --manifest-sha256 "$preflight_manifest" \
  --output /absolute/path/to/new-capsule-controls
```

These source-input controls do not launch the compiler or a runtime.

## Actual validation on 2026-12-11

The relocated original preflight completed with exit zero, complete stdout and
stderr, and no stderr bytes. It compiled every one of the 24 original physical
units. The independent reader passed all 1,413 input entries and all ordered
source/object/process records. Exactly 26 generated-input locators changed
from the old preflight output root to `/output/preflight`; every byte count and
SHA256 remained equal. The complete parser/partition report, original limits,
negative controls, global SSA and generic build summary were preserved.

The actual compiler execution used the retained
[`evidence/executed-replay-v1.py`](evidence/executed-replay-v1.py), SHA256
`f0e637c0e2f2f367fd4b2b4c3432fc01dcaebd8ff62c7fd40b6cac887113275b`.
The current launcher adds stricter final success predicates for outer stderr
and per-unit timeouts. Its full two-edit derivation restores the complete
executed launcher bytes. Those predicates accepted the actual 24 records and
rejected both altered outcomes; no compiler rerun is represented by that
follow-up check.

The 15 capsule rejection controls also passed.
[`evidence/complete-readback.json`](evidence/complete-readback.json) records the
actual complete independent result. The full new execution and readback are
preserved in
[`evidence/common1217-actual-preflight-v1.tar.xz`](evidence/common1217-actual-preflight-v1.tar.xz):
134 files / 25,078,059 uncompressed file bytes, with every archive member read
back and compared. The archive SHA256 is
`5e4c5431aee2c5677d76164ad94467cc3e188d57e06567d49858b022d109db04`.

This result closes the original-machine pathname dependency for this frozen
compiler preflight. The original source controls, two cold builds, original35,
runtime numerical/lifetime/resource gates and whole PyTorch acceptance retain
their separate requirements.
