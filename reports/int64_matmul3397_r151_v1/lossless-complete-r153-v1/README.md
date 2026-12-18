# Complete original Int64 94 lossless readback

This package independently reconstructs and rechecks the existing completed a38/37a original Int64 suite. The original native job is `1a288340cbd-774e-4acb`. No native program, PyTorch reference, or private environment scan was rerun to create this package.

## Actual result

The Python reader completed with exit code 0. It processed the complete 21,779,022-byte native report, 341,615-byte original pure replay report, 434,965-byte strict report, 44,225,222-byte complete source/case/stream bundle, and 12,636,109-byte original custody manifest. All 33 original compressed transport chunks passed their whole-file SHA-256, gzip CRC, and EOF checks.

The original population remains 80 numerical forward cases (351 values), 11 matmul refusal controls, 2 resource controls, and 1 UInt64 factory-only control. The fixed reference population remains 92. All 262 snapshots and 3,668 original comparison fields matched with no differences. The original execution contains 1,725 frames and 3,450 Owner endpoints.

Python exact integers and Decimal preserved 1,175 actual integer tokens above 2^53. The complete original 3,987-byte reference validation block and 6,086-byte numerical comparison block were executed unchanged. All 188 individual native/pure case reports matched their respective aggregate reports, and the complete original request, receipt, stdout, stderr, and EOF evidence for all nine processes passed. All 681 complete text artifacts and the 2,160-entry original physical census were checked. The original physical Replay itself was not rerun here.

## Files

- `report.json` is the full 302,756-byte final report, SHA-256 `7046e31cabb86af303f4413f4b8c492fc17dd002eb4026c6746c08aa1ee87c89`.
- `restoration-report.json` is the full successful reconstruction report.
- `portable-index.json` records the complete bytes, SHA-256, and Git blob for every packaged file.
- `inputs/` contains all 116 original inputs, including the full compressed transport envelopes, original fixed215 reference sources and process records, the complete source capsule, strict comparator, and all 43 original custody parts.
- `restore.py` and `readback.py` are the exact successful programs; their frozen configurations retain their actual execution paths. Source files and complete inverse checks remain intact.
- `execution/` preserves the full local tool results, including exit status and complete emitted summaries.
- `attempts/` preserves the earlier data-only helper failures. One expected an object where the bundle was a list; the other searched only top-level functions for an original nested helper. Neither failure executed native code or PyTorch. The successful versions correct these reader assumptions while preserving the original predicates.

## Reconstructing the recorded inputs

Each entry in `inputs/` is stored as its exact original UTF-8 bytes, including trailing whitespace. The restoration program consumes a transport envelope at `<input_root>/<name>.json` whose exact content is recorded by the original configuration; it contains one `text` member holding that original file. Use the configuration's raw and envelope hashes to check reconstruction. Run both programs with Python `-I -S -B`, their recorded `--config`, the complete configuration SHA-256 via `--config-sha256`, and a new `--output` directory. For relocation, change only the local input/restoration roots and then bind the resulting complete restoration report in the reader configuration; keep all source, original input, reference block, and numerical block pins unchanged. The original configurations and actual reports in this package must remain unmodified.

This establishes the complete readback for a38 source `a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569` and native `37a0ae3f3efbc56c7343628eefe16fc4e7feaa8ba4e0c40f97f25c65c7bd95b3`. It does not transfer a38 numerical qualification to another image, change the default runtime or accepted counters, or claim completion of the full PyTorch rewrite.
