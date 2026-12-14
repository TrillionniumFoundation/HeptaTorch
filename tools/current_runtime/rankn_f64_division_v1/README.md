# Native rank-N F64 true division

This profile implements CPU binary64 tensor/tensor true division in HIA,
including broadcasting, default output layout, fresh Storage and Version,
retained-root views and rank 0–64. It has passed actual native execution,
fixed official PyTorch comparison and complete retained-byte replay.

Six HIA functions extend the complete frozen binary1539 source. Only the
outer dispatcher changes; the other 1,538 parent functions remain byte-identical.
The composer proves a byte-for-byte inverse to the entire 1,539-function parent.
The numerical path uses the existing HIA integer IEEE division implementation
with explicit NaN quieting, payload selection and negative indefinite handling.
Python is used for build orchestration and independent external tests.

## Fixed candidate

| Artifact | Identity |
| --- | --- |
| Functions / compiler objects | 1,545 / 29 |
| Complete HIA source | `a64f272ce653d54fb2248182114d5cdfeb8d0f2f75da4f8acd654c1cfa99d3c8` |
| Partition manifest | `ead18318e61d7e0b5f06c040cc801a1b03ebe6d6657194212ca77913783af071` |
| Native ELF | `66a3bf783f59b60dc77ff0610ed0356cda4937d7fa39595c8aee4e657af22d05` |
| ELF bytes | 6,311,936 |

## Actual checks

| Check | Executed result |
| --- | --- |
| Two independent cold builds | Every one of the 29 objects and the ELF byte-identical; no object reuse |
| Division | 588 cases, 588 calls, 8,562 logical result words |
| Native processes / frames / complete Owner observations | 37 / 2,977 / 2,940 |
| Actual Torch comparison | All eleven output fields agree with the fixed 2.15.0+cpu, AVX2, single-thread reference |
| Refusal and rollback | 33 protocol, dtype, handle, shape and transactional cases |
| Retained-root views | Five cases, including rank 64, after release of the public root |
| Real allocation failure | 128 MiB output refused under an actual 56 MiB address limit; a smaller request then succeeds in the same process |
| Original F32 parent population | Unchanged 496 cases / 1,488 add-sub-mul calls; 3,503 frames and 3,472 Owner observations replayed |
| Original F64 parent population | Unchanged 512 cases / 1,536 add-sub-mul calls; 3,616 frames and 3,584 Owner observations replayed |

The division population preserves all 512 parent geometry/value recipes and
adds two 31-by-31 special-value matrices, both scalar directions for every
special value, and twelve 65-element finite raw-word populations. It includes
signed zero, gradual underflow, overflow, infinity, quiet and signaling NaNs.
The eleven compared fields are dtype, shape, strides, offset, element count,
width, storage bytes, physical bytes, logical bytes, version and view status.

Expected values use exact integer ratios and round-to-nearest ties-to-even.
A separate mathematical review checks 59 hand-derived boundaries, 1,521
special pairs, 50,000 raw-word pairs against another implementation, 5,000
finite quotients against exact Fraction midpoint intervals, and twelve invalid
word inputs. This mathematical review is recorded separately from actual
native and Torch execution.

The Torch collector checks input bytes and identity again after the operation
and records input/output lifetime observations. The retained initial input
snapshots are not a separate archive of every after-operation input snapshot.

## Reproduce

The fixed compiler and linker identities are in `build.py`. `--parent` accepts
only the complete SHA-pinned binary1539 aggregate; omitting it reconstructs
that complete parent from its frozen sources.

```sh
python3 -I -S -B tools/current_runtime/rankn_f64_division_v1/build.py \
  --parent /absolute/path/to/binary1539.hepta \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/generator-session-linker \
  --output /tmp/f64-division-cold

python3 -I -S -B tests/rankn_f64_division_v1/native.py \
  --binary /tmp/f64-division-cold/native/heptatorch \
  --build-report /tmp/f64-division-cold/native/build.json \
  --output /tmp/f64-division-native
```

`collect_reference.py` records a fresh fixed-wheel reference under an explicit
shared lock. `compare_reference.py` consumes every native frame and Owner,
revalidates the actual reference and compares all eleven output fields.
`controls.py` and `controls_replay.py` run and replay the error/view/resource
cases. `parent_regression.py --dtype f32|f64` runs the unchanged parent
checkers on this exact successor, with its own complete source inventory.

## Complete original records

[evidence/qualification.json](evidence/qualification.json) summarizes the
actual results. The ten parts declared in
[evidence/archive.json](evidence/archive.json) retain 30,819 original files,
146,761,563 uncompressed bytes, with exact lengths, modes and hashes.
Compressed size is 19,358,912 bytes; archive SHA256 is
`49ec4ee52c8f20007cf4103a0f04aa74e59feecfcfed0434bedb3b6bcafbbf7a`.

The archive contains both cold builds, all native frame and Owner records,
both parent regressions, the actual Torch reference, source snapshots and the
complete parent aggregate. The official wheel remains an explicit external
fixed input. Every member was restored and physically read back. The restored
source and data then independently passed the entire division/Torch comparison.

```sh
python3 -I -S -B tools/restore_retained_records.py \
  --manifest tools/current_runtime/rankn_f64_division_v1/evidence/archive.json \
  --output /tmp/f64-division-records
```

This profile has no dtype promotion, Python scalar conversion, `out=`,
in-place division, rounding-mode argument, GPU or autograd qualification.
The original35 gates, canonical promotion and full PyTorch declaration and
system contracts remain separate qualifications.
