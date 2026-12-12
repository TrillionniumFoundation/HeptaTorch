# Native rank-N I64 unary and bitwise records

This package retains the actual cold builds, complete independent Torch
references, native request/response frames, selected full physical snapshots,
controller outputs and pure-reader results for two distinct 1440-function HIA
images. Each runtime qualification belongs to its own complete image.

| Component | Native image SHA-256 | Actual independent reference | Native and pure replay |
| --- | --- | --- | --- |
| Unary neg/abs/sign/bitwise_not | `71668280df69fe3bb0c9b1408be6db2bce821d514d406c447d5110220fbcf06d` | 1295 inputs / 5180 calls; 5148 outputs / 32 errors | 4006 frames, 4 real allocation failures / 4 recoveries |
| Bitwise and/or/xor | `c9e398936f24edadef2f5bbee9ea9e00ff1f06fac93efd0651eeb7b3d6861fa8` | 2559 pairs / 7677 calls; 7485 outputs / 192 errors | 8109 frames, 3 real allocation failures / 3 recoveries |

Both components have two independent cold builds with every one of 28 objects
and the complete executable identical. Their actual input/output layouts and
bytes, ownership, lifecycle and rollback predicates passed. Original35/F64-view
and complete PyTorch API/system acceptance remain open for these new images.

## Complete retained records

The logical `records.tar.gz` contains 1946 regular files and 232363040
uncompressed file bytes. Its exact 37123004 gzip bytes are stored in five
consecutive files, `records.tar.gz.part-000` through `records.tar.gz.part-004`,
so each uploaded file is at most 8 MiB. Concatenation reconstructs the original
archive without recompression; its SHA-256 remains
`d5c6eba4f3fcbda85481e40bd0be03f51a3691494f21562039d41b9bbf3059de`.

`manifest.json` records every original path, size, mode and SHA-256. All files
under its source/partition/native/run/reference roots and the contemporaneous
producer source are retained. Repeated files remain separate path entries;
the cold-build roots include the full source, runtime, object, tool and image
files.

```sh
python3.12 -I -S -B evidence/rankn-integer-kernels-20261212/verify.py
python3.12 -I -S -B evidence/rankn-integer-kernels-20261212/verify.py \
  --restore /absolute/new-records
```

The verifier checks each part's declared offset, length and SHA-256, then the
reconstructed original archive and every retained file. The reusable v2
manifest keeps the logical `archive`, `archive_bytes` and `archive_sha256`;
its ordered `archive_parts` entries contain `name`, `offset`, `bytes` and
`sha256`. Part names are single local filenames, offsets are contiguous, and
each part is nonempty and at most 8 MiB. The verifier also accepts a v1
manifest containing one archive file.

Restoration requires a new directory. `records/` holds original relative
working roots and `producer/` the new production/test files. Point the pure
reader to the restored native and reference directories. All frames are
retained; physical snapshots cover the explicitly reported subsets: 80 unary
and 172 bitwise matrix cases, plus lifecycle/refusal/resource observations.

`unary-qualification.json` and `bitwise-qualification.json` are exact copies
of the original reports. Reference identity checks cover three loaded
official-wheel members; complete installed-package provenance remains open.
The archive verifier establishes retained bytes and performs no new native
numerical execution.

## Recovery and publication identity

An executor replacement erased the temporary checkout before its unpublished
local commit `74b9c6cf92e1f9d2df5fc6cf226dc3e95c7c3516` reached GitHub. All
original gzip bytes had already been buffered and uploaded as Git blobs. The
complete archive and all 42 original producer files were recovered and checked
against their previously recorded Git object identities. The five-profile
builder was independently recovered byte-for-byte from the remote source
snapshot. `original74-file-identities.json` preserves the observed 53-file
commit inventory, and `recovery.json` lists exact matches and recovery edits.

This publication is a new recovery commit on the original parent. Documentation,
the archive verifier and the source-profile checker are recovery revisions.
The five source profiles were actually rechecked after recovery; their fresh
`source-profiles.json` records source admission, dispatch routes and refusal
controls, without claiming native runtime execution. The retained numerical
qualifications still refer to the original exact source and image bytes.
