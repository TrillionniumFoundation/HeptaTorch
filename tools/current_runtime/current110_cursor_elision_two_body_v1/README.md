# HIA cursor and storage-word compaction

This candidate changes two complete existing functions in the composed Scalar / bulk Owner runtime: `so_uget` and `to_view_sync_requires`. All other 4,480 runtime functions, 64 module identities, original imports and signatures, support units, clients and fourteen limits are retained.

`so_uget` computes the first 64-bit-target address once and advances by one byte, retaining all eight loads in their original order. Its static instruction count falls from 67 to 48. The cursor function removes five loop-carried logical-address parameters and reconstructs the same wrapped address from the previous descriptor. The whole page/tag guard, memory operations and mutation/refusal suffix are preserved. The complete source relation includes all fifteen cursor edits and their verified inverse.

## Actual semantic verification

The original, unchanged 205-function parser and VM executed every one of the original 289 cases. All 431 full input/output containers, 58 first traps, 152 write cases, ordered memory events, return values and call multiplicities match the frozen original observations. All ten original mutation purposes and witnesses remain rejected. The additional storage-word checks cover 108 cases and three actual rejected mutations. The run passed in 23.047899535 seconds under the original 60 CPU-second / 90 wall-second / 1 GiB and 12,000,000-instruction-per-case bounds.

The separate exact bit-dependency and affine-address checker covers arbitrary `u64` offsets and byte-buffer contents for `so_uget` on the 64-bit target. It proves the same eight ordered read addresses, first bounds trap and every returned bit. This universal claim applies to that isolated getter. The cursor evidence is the full original finite corpus plus the explicit source relation.

The complete model proof is 6,423,981 decoded bytes, preserved in five lossless transport parts with a 2,057,187-byte gzip. All old corpus parts, full original VM, new sources, checker code, process exit and complete stdout/stderr are included. The report and every memory event are retained in full.

## Actual compiler result

The unmodified source checker accepted the complete candidate runtime (4,482 functions / 44,494 blocks / 210,545 instructions). The exact original compiler then compiled both changed units successfully. `scan3920v1_00` loses 331 `.text` bytes and `scan3920v1_25` loses 172, for an actual total of 503 bytes. Both complete new ELF objects, source units, stderr streams and section tables are preserved. The diagnostic took 5.432932193 seconds. It did not invoke the linker or an application, and it does not count as a fresh65 build, runtime admission or a native performance measurement. The original combined build's 5,576-byte code-layout excess still requires further compaction and a successful new full build.

## Replay the complete model

From the repository root, copy only the inputs and runners into a fresh directory. The runner preserves its full process streams and creates a new `actual-model` directory:

```sh
TASK_MODEL_SOURCE=tools/current_runtime/current110_cursor_elision_two_body_v1
TASK_MODEL_OUTPUT=$(mktemp -d /tmp/heptatorch-cursor-model-replay-XXXXXX)
cp -R "$TASK_MODEL_SOURCE/source" "$TASK_MODEL_SOURCE/parent-transport" "$TASK_MODEL_OUTPUT/"
cp "$TASK_MODEL_SOURCE/CHECK_MODEL.py" "$TASK_MODEL_SOURCE/RUN_MODEL.py" "$TASK_MODEL_OUTPUT/"
python3 -I -S -B "$TASK_MODEL_OUTPUT/RUN_MODEL.py"
```

The native diagnostic additionally requires the exact restored composed package and fixed compiler at the explicit input paths in `COMPILE_TWO_UNITS.py`. Its full original input identities are checked before either compilation. The existing original profiles and production qualification counters are unchanged: 2,590 declarations, 688 derivatives and 17 subsystems remain the fixed full target.
