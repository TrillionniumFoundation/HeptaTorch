# Actual strict LogSigmoid main matrix and independent physical replay

The exact native1029 source
`f57a127a2dea80fbb9877dde2a5d7db9d04e7482c5bb33572ed63ca050091864`
was freshly cold-built twice at the actual continuation paths. Both builds
produced ELF `c3cf04c1670c1de8babe8e0a6b0bf2be2a16ce56fdd635987d4a6591d1af3527`.
The original strict main matrix and independent complete physical reader passed.

| Observed denominator | Completed |
| --- | ---: |
| Original cases | 2,376 |
| First backwards | 1,192 |
| Direct-leaf cases | 928 |
| Native processes | 149 |
| Complete protocol frames | 39,951 |
| Compared numerical words | 318,536 |
| Exact zero-sign checks | 27,265 |
| Complete Owner files independently replayed | 13,739 |

The compared finite values had zero observed absolute and relative error in
this matrix. NaN classification and infinity checks also passed. This bounded
observation does not claim bitwise equality of all NaN payloads or of all possible
inputs. The strict producer recorded the pinned independent CPU wheel custody
before and after execution, all native process terminals, the actual outer
supervisor terminal, and complete streams. The physical reader executed neither
PyTorch nor the native image while replaying every original request, response,
Owner byte and numerical predicate.

`summary.json`, `execution-spec.json`, `execution-seal.json`, and
`physical-readback.json` expose the exact small records. `archive-manifest.json`
contains the complete main archive census of **18,037 files and 314,451,437
uncompressed bytes**, each fully reread with its original mode. The independent
reader's complete input-file census is inside the archive. `cold-archive-manifest.json`
retains the separate actual cold-build archive inventory.

## Exact complete archives

The binary archives are stored as lossless ordered parts. The existing checked
assembler validates every part's length, SHA-256 and Git blob identity, then both
whole-archive digests. Run from the repository root with fresh output filenames:

```sh
python3 -I -S -B tools/current_runtime/logsigmoid_f32/assemble_evidence.py \
  --manifest tools/current_runtime/logsigmoid_f32/evidence/strict-main-v2-20261210/main-multipart.json \
  --output /tmp/logsigmoid-strict-main-v2.tar.xz
python3 -I -S -B tools/current_runtime/logsigmoid_f32/assemble_evidence.py \
  --manifest tools/current_runtime/logsigmoid_f32/evidence/strict-main-v2-20261210/cold-multipart.json \
  --output /tmp/logsigmoid-actual-cold-v2.tar.xz
```

The complete main archive is **70,442,288 bytes**, SHA-256
`d9dc69aa99027ad11a728ed0ca4e23d6ae3b58534585e04dbc7c00ecf949bddd`.
The actual cold archive is **18,936,176 bytes**, SHA-256
`4d545c4c023cea752bd4bcabaa5e0f23ca40090fab6afff0fa622091f1ea368c`.
The original absolute paths remain part of the execution record. Reproducing a
new execution requires fresh builds and fresh receipts at its actual paths.

## Remaining qualification

This evidence qualifies the complete strict main matrix and its physical replay
on the exact1029 image. Lifecycle, actual forward and backward allocation failure,
and their independent readers require their own successful captures on that
same image. A combined1036 successor requires fresh execution. Canonical runtime
and full PyTorch declaration/system closure are not granted by this result.
