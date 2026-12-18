# Complete reference80 lossless readback

This directory preserves the completed fixed215 single-gradient F64 division reference. The original reference job is `1a289af51c1-774e-5a86`; its authoritative exit code is zero. No reference, native runtime, or Torch process is started by the independent reader.

## Actual result

The independent Python reader exited zero and restored all **46 original files, 30,888,964 bytes**, with every file mode and every original directory, including empty directories. The reconstructed original `complete-reference.tar.gz` is byte identical: **4,102,567 bytes, SHA256 a621fadd9a99856442d2ecace5a7b6f11edcab4fe0d9e0017da05b03636f8f0b**. Its members are rechecked in full after decompression.

The complete original numerical report is **4,475,640 bytes, SHA256 065898df1d27315cc41a43cef56c399f979e7780637726f64b8619f5e9906283**. All 80 cases, 240 events, 204 backwards, 20 actual errors, 24 mutations, and 12 releases pass the whole original pure reference functions. Eight actual released non-gradient operand observations remain `None`.

The reader preserves 50,309 numerical integers and 24 decimal literals using Python `int` and `Decimal`. It checks all 17,467 private installation records, 12,567 official-member comparisons, and 499 custody source records, including 35,932 custody integers above binary64's exact-integer range. Before/after custody files are byte identical, and every entry is compared.

The original PID, argv, cwd, process outcome, both complete output streams, source package, RNG state, Version observations, held objects, event order, and complete physical/logical tensor bytes are checked. The 11 recorded provenance relationships are independently recomputed from the original complete metadata. The full original pure source-admission function is also rerun on the restored 34-source package.

## Exact reconstruction

`portable-plan.json` identifies all 72 input bindings, backed by 71 unique Git blob objects. The 43 existing custody fragments are referenced by their original full hashes. They reconstruct exactly the same 12,636,109-byte custody file used by both original snapshots.

Download each listed Git blob as unmodified bytes into an object directory named by its 40-character Git blob SHA. The two programs under `tools/current_runtime/reference80_lossless_r155_v1/` then operate without a network or subprocess:

1. Run `restore-inputs.py` with the plan, its complete SHA256, the object directory, and a fresh output directory.
2. Run `readback.py` with the resulting `recovery-inputs.json`, `custody-inputs.json`, and another fresh output directory.

The recorded portable test actually reconstructs both exact frozen input envelopes and the full reader, verifies all Git blob identities, and exits zero. This does not rely on fetching the original compressed tar again.

## Preserved unsuccessful attempts

The first independent reader attempt omitted an empty original directory. The second preserved all files but used string sorting, which differs from the original `pathlib.Path` component sorting when ordering `source/` and `source-admission.json`. Both actual failures, their full code, and both complete source inverses are preserved. The final reader retains the strict original compressed-archive SHA check.

The first data-only H archive attempt `5ac5` has historical outcome **UNKNOWN**. Its same-request reconciliation and the tool's explicit future-launch fence are preserved. A separate bounded data-copy job `5af0` completed successfully. The original reference was not repeated.

## Scope

This qualifies the lossless transport and independent reading of those completed reference artifacts. It does not execute the original `read_reference` function, rescan the present private installation, execute any new numerical reference or native runtime, transfer numerical qualification to another source or image, or claim a complete PyTorch rewrite. Captured original device/inode/timestamp identities remain historical data; local restored files have new inodes.
