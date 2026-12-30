# Portable inspection-client v2 source entry

The new `tools/current_runtime/r54_inspection_v2.py` and `make r54-inspection-v2-source` prepare the exact client v2 from an already restored current R54 source tree. They require Python 3.12+, Linux, `-I -S -B`, a fresh output path and the pinned original loader, source index and complete four-step client inverse.

The entry checks every one of the 110 original files, all four whole-source edits and their reverse, all 43 Python members and all 110 resulting source files. It preserves the 109 unchanged members, retains explicit null qualification fields, fsyncs all staged files/directories and publishes with `renameat2 RENAME_NOREPLACE`. It never runs a native executable.

## Actual results

The original `r54.py --source-only` restored the 32,993,978-byte baseline successfully. The new direct CLI then prepared all 110 files / 32,996,973 bytes. A separate reader compared every resulting file with the independently frozen H materialization index; all 110 match exactly.

The real negative checks verified that a pre-existing 113-file output remains byte-identical, and that a changed original client is rejected before any output or staging directory is created. The original baseline remains byte-identical after both cases.

The full repository Makefile target also passed after restoring its ten existing include files into the isolated test layout. Its initial missing-include fixture failure and the corrected real invocation are both retained in `ACTUAL_EXECUTIONS.json`.

## Commands

```sh
make r54-source HT_R54_OUTPUT=/tmp/heptatorch-r54-source
make r54-inspection-v2-source \\
  HT_R54_INSPECTION_BASE=/tmp/heptatorch-r54-source/candidate \\
  HT_R54_INSPECTION_OUTPUT=/tmp/heptatorch-r54-inspection-v2
```

Fresh SOURCE admission, cold binding, original32 and original3043 are separate pending gates. This entry exposes the exact prepared input in a normal repository layout and does not promote its native qualification.
