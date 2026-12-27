# High-rank F64 cast no-grad fill

This increment changes only native_f32_nograd_fill_admit_v1. After the existing no_grad, high-rank and requires-grad admission gates, it recognizes float64 cast nodes of kind43. The complete existing normalization_cast_graph_r46_v1 must return2, followed by the original whole-Owner audit, before the existing fill/version kernel runs. Other kinds and dtypes retain the prior path. No global structural validator, fill kernel, version writer, source-gradient path or client changes.

Original full3043:173 to175 matches, exactly two changed observations (2783/2785), all other3041 byte-identical, zero matched regressions. The original observer still exits1 for2868 remaining differences. The original full collector verified239635 frames,12957 complete Owner reads, all84 words/all8 tables and48 successful native/replay children. Original64 compilations plus linker pass; only resize_inplace_storage_v1 changes,63 objects remain identical. Image16769024 bytes retains all14 original limits.

## Reconstruct

```sh
python3 -I -S -B tools/current_runtime/highrank_f64_cast_nograd_fill_r47_v1/materialize.py --output /absolute/fresh/output
```

The frozen56-file sibling owned_rankn_existing_public_handle_r47_v2 and its published ancestors are required. The CLI checks the full parent, source82/client28 forward and inverse, the single new existing-module dependency, all14 bounds, five actual original stages and complete original3043 reports. Its declared budget is300 seconds/2 GiB; it executes no compiler, native binary or Torch. Raw wire/Owner files are indexed on the execution host, not embedded here.

Earlier static instruction-count metadata failure, cold-binding module-name failure and missing-parent-file delta failure are preserved in the evidence archive. The four missing B/D observation/difference files were restored only after complete old byte-count and SHA256 equality; the new candidate observations were not used. The successful delta uses the unchanged original comparer and original120-second/1-GiB bounds. Full SOURCE and full PyTorch remain open.
