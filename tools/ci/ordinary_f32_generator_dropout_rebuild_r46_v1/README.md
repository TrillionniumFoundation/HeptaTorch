# Ordinary F32 Generator and Dropout: source, 326 records and cold build

This gate locks all 80 source-package files at commit `c0056ed92001747102dd6c5df97810c5b53d1472` in `tools/current_runtime/ordinary_f32_api_generator_dropout_r46_v1`: 28,797,902 bytes, 41 shards, 10,209 restored members and 4,004 unique content blobs. It reconstructs all 82 current source files and 14 client files, and all three complete source and client parent trees.

The runtime has 4,366 HIA functions in 64 units, with 24,160 external call relocations. Its exact 16,777,216-byte executable has SHA-256 `0574231ffe127e3457754194e557ee8ec1f0350824ade6818d0bb40c55bc5e4d`. All original resource limits remain fixed.

## Checks

Every published file is verified by complete bytes, Git identity and mode. Every restored member is checked. Whole-parent inverse verification preserves each existing owner and typed ABI and the complete module dependencies.

The gate reruns the frozen comparer on all 326 existing observations: 54 Generator and 272 Dropout cases. It preserves the original 304 passing cases and the 22 repaired failures, all 9,483 actual files, 111,652 complete wire-frame pairs, 2,238 Owner reads and 693 distinct decoded Owner extents. The recursive privacy verifier checks the decoded evidence as well as the source package.

A fresh build runs 64 compiler processes and one linker. All 65 ELF products must match the original bytes and hashes, and the full linker request with all 24,160 relocations is independently reconstructed.

This gate recompares existing actual records and compiles source. It does not execute new native or Torch behavior, promote the default runtime or establish complete PyTorch qualification.

## Run

Use Linux x86-64, the Python standard library and enabled Python assertions:

```sh
python3 -I -S -B tools/ci/ordinary_f32_generator_dropout_rebuild_r46_v1/run.py \
  --repository /absolute/path/to/HeptaTorch \
  --output /absolute/path/to/fresh-validation \
  --lock-sha256 8c66c8491682d1ed1e96770f0df86a77f26f266545e17a548fa1cc6a1b5b7947
```

The workflow uses pinned actions and read-only repository permissions. Its artifact retains the restored files, complete process streams, comparisons, cold objects and executable. `VALIDATION.json` records the completed local execution of this exact gate and lock.
