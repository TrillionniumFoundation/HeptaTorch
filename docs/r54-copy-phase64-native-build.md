# Combined copy/phase64 native build

The complete source materializer, original compiler controls and actual records are in `tools/current_runtime/r54_copy_phase64_source_v2/` and `tools/current_runtime/r54_copy_phase64_supervised65_v1/`.

The HIA copy entry preserves version 1 for no-gradient requests and introduces explicit version 2 for gradient-aware copies. Both public Tensor.to call sites select that version. The phase64 Hardswish body reuses an identical complete F64 implementation through a typed call. All 64 unit ABIs, the module graph and the original 14 limits remain intact.

The actual source construction completed as job `1a2c6d3c0d1-49c7-21c89`: 110 members, 6 changed, 104 unchanged and 120 complete outputs. Imported-call occurrences were recomputed from all original/current bodies: 26,480 becomes 26,477 in both indexes. The earlier preparation retaining the old count was not executed. The resulting source has 4,470 functions, 44,359 blocks and 211,317 instructions, with runtime SHA256 `1cf8f396d9e480e1ff2436d54e042daa4ed3f01b18b06ea3abc283431c50a755`.

The eight-file control installation passed as `1a2c6dd2ad7-49c7-21e52`. ROOT checked all file identities, 20 whole-controller inverse steps and three byte-identical original computation blocks.

Actual build `1a2c6dec577-49c7-21ea4` then completed all 64 compilations and the link with exit 0, no timeout and both streams at EOF. All 65 products and children are recorded with original argv/cwd/environment and the original 600-second / 4-GiB / nice-0 limits. Recorded elapsed time is 19.93913904996589 seconds. Full reports, product manifests, exact bounded read pages and original process replies are included.

The new native image is 16,773,120 bytes, SHA256 `a124e74ce721726eecc800a92857529f5876d44f2dccd92e1b7634392947734b`. Its observed margin under the unchanged 16,777,216-byte limit is 4,096 bytes.

Independent machine/stack verification, all original 731 and 1,068 numerical cases, public copy controls and the full 208-case Hardswish contract remain required for this image. The separately merged graph client needs explicit same-image and SOURCE validation. This build grants no native numerical, full SOURCE or full PyTorch qualification.
