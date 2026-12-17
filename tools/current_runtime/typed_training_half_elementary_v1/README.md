# Half neg/square AD on the combined 2962 parent

This independent layer composes the complete original Half/BFloat16 implementation over the exact 2962 parent. The resulting source contains 2,975 functions and is 9,697,002 bytes, SHA256 `7b3ba582690c50f446621e1a20852ad20011735a10994d7e26934e06733ad674`.

The actual parent is 9,649,970 bytes, SHA256 `4b7aa8d03b681fa8e8ca3e2647ff43a33f09895171c3ead79e5591c21254d4ac`. Its F64 clone and elementary AD additions remain present. The new Half wrapper saves the complete current F64 `unary` body as `halfgraph2914_previous_unary`; the other six replaced Half/GC bodies are byte identical to their original 2914 versions.

## Complete derivation

`adaptation.py` pins and reconstructs the complete four frozen original Python files in `tools/current_runtime/lowrank_half_unary_ad2914_v1`. Every specialization has an exact occurrence count and a complete reverse transformation. The original Half arithmetic, Saved handling, graph validation, gradient layout, and release bodies are retained. The new layer changes the explicit parent identity, function census and report names, and adds complete source derivation/capture checks.

The entire current 2962 source can be recovered byte for byte, including separators, by removing the 13 appended helpers/aliases and restoring the seven complete original bodies. The original public command, binary, F64 graph, low rank leaf and retained-gradient implementations remain unchanged by this layer. Current dependencies comprise 637 complete function bodies; the parent dependency inventory comprises 2,492 complete bodies.

## Actual source result

The original source supervisor executed two fresh stages. Freeze completed in 3.133 seconds and the complete source gate in 15.486 seconds. Both exited zero with empty stderr, both EOFs, no forced cleanup and no remaining descendants. The complete original strict source parser, block/SSA/call ABI checks, DAG validation, original readonly closure checks and the added complete readonly closures passed.

All five actual source corruptions were rejected: missing original unary fallback, wrong Saved slot, wrong square derivative scalar, changed original Half numeric guard, and changed original command admission. Complete source identity was rebound for each corruption. The final full report is retained in `evidence/actual-primary-source-v1/source-admission.json`.

The initial file transfer added one extra terminal LF to each of the five authored Python files. A byte comparison rejected this before freeze or source admission. All five original transferred files and the failure record are retained in the evidence directory. The exact authored bytes were then restored; the complete four-file inverse and actual source gate passed.

## Entrypoints

```bash
python3 -I -S -B tools/current_runtime/typed_training_half_elementary_v1/compose.py \
  --parent /absolute/path/to/complete-2962.hepta \
  --repository /absolute/path/to/HeptaTorch \
  --output /fresh/source-output

python3 -I -S -B tools/current_runtime/typed_training_half_elementary_v1/build.py \
  --repository /absolute/path/to/HeptaTorch \
  --parent /absolute/path/to/complete-2962.hepta \
  --compiler /absolute/path/to/fixed-compiler \
  --linker-image16 /absolute/path/to/fixed-linker \
  --output /fresh/cold-output
```

The builder preserves the complete original image16 build driver through a separate full-file inverse. It requires actual fresh objects, complete compiler/linker processes and source/ABI/stack checks. No native identity or unit count is predicted.

This publication establishes source admission only. It contains no new native execution, numerical qualification, fresh Torch capture, or transfer of qualification from the earlier 2914, 2927, 2962, or archived diagnostic images. The original 12-case and 48-case numerical and Owner contracts require actual execution on the separately identified final candidate.
