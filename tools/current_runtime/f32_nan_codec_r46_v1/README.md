# Numerical F32 NaN codec increment

This package changes only the complete `heptatorch._tensor._pack` function in the active client14. It reconstructs the frozen SGD IEEE v2 public source first, applies the exact 500-byte before / 1,199-byte after function replacement, and writes all 14 reverse client files. Every other AST node and every other module byte is unchanged.

All 60 HIA source files and the existing native image remain unchanged: 4,068 functions, 42 units, 20,608 external calls, and all 14 limits. The native image is 15,409,152 bytes with SHA-256 `f4cdb5ac49be6803af722ee1a91e0883a3647d73111278ab12df61bfde1ba8b0`. This pure encoding increment starts no compiler or linker. Use the already qualified SGD v2 image and its complete build products/receipts.

The change consistently sets the F32 NaN quiet bit when encoding numerical F32/C64 inputs, preserving the encoded sign and remaining payload. Explicit raw byte imports bypass this encoder and retain every bit. Tensor arithmetic continues to run in HIA.

## Dependency and source entry

The immediate dependency is `tools/current_runtime/sgd_ieee_scalar_r46_v2`, identified by its 100-file INPUTS.json, SHA-256 `783ea49781591ed794f037ef08930941b7a5d7cfb518502073677bc2e2fa2f95`. Its complete source chain also requires the published cumulative4068 F64-training 140-file package, the Wire3/Complex 170-file package, the F64-training 58-file package, and the base4065 source60/client14. Exact dependency index pins are in CONTRACT.json.

Use fresh output directories. The source entry calls the unchanged SGD v2 public reconstruction entry and then applies the one-function codec transform. Its outputs are candidate, client14, reverse-client14, and REPORT.json.

```sh
python3 -I -B -S PACKAGE/reconstruct.py \
  --base-source BASE4065_SOURCE60 --base-client14 BASE4065_CLIENT14 \
  --sgd-package SGD_V2_100_PACKAGE --parent-package DA844_140_PACKAGE \
  --wire3-package WIRE3_170_PACKAGE --training-package F64_58_PACKAGE \
  --output FRESH_CODEC_SOURCE --inputs-sha256 OWN_INPUTS_SHA
```

For source-only follow-ups, reconstruct.py also accepts --source-inputs-sha256 with SOURCE_INPUTS.json instead of the complete INPUTS.json digest.

## Actual fixed qualification entry

The pinned native Python is 3.14.4 at /usr/bin/python3; the Torch oracle environment uses Python 3.12.16 and Torch 2.15.0+cpu. The entry checks these versions, the Torch source, the unchanged native image, all 46 full native products, and all 43 original cold process receipts. It does not rebuild HIA.

```sh
python3 -I -B -S PACKAGE/run.py \
  --native SGD_V2_NATIVE_DIRECTORY/heptatorch \
  --source FRESH_CODEC_SOURCE/candidate \
  --client14 FRESH_CODEC_SOURCE/client14 \
  --baseline-client14 FRESH_CODEC_SOURCE/reverse-client14 \
  --source-proof FRESH_CODEC_SOURCE/REPORT.json \
  --sgd-package SGD_V2_100_PACKAGE --wire3-package WIRE3_170_PACKAGE \
  --python314 /usr/bin/python3 --torch-python TORCH_PYTHON312 \
  --output FRESH_CODEC_ACCEPTANCE --inputs-sha256 OWN_INPUTS_SHA

python3 -I -B -S PACKAGE/evidence.py \
  --inputs-sha256 OWN_INPUTS_SHA --output FRESH_CODEC_EVIDENCE
```

The fixed original controllers, workers, case populations and predicates are unchanged. Every local-path/image/client rebinding has a complete inverse. The five factory runs execute baseline314, candidate314, baseline312, candidate312 and torch312. All native cases include full ownership observation and fresh byte-for-byte wire replay.

| Qualification | Required original outcome |
| --- | --- |
| Factory28 baseline, Python 3.14.4 | 20/28, original eight differences preserved |
| Factory28 baseline, Python 3.12.16 | 28/28 |
| Factory28 candidate, Python 3.14.4 | 28/28 |
| Factory28 candidate, Python 3.12.16 | 28/28 |
| Original scalar64 | 64/64 with complete ownership and fresh replay |
| Original IEEE96 | 68/96; original controller status SCALAR_IEEE96_GAPS_PRESERVED and exit 1 |

The public aggregate reports a bounded codec qualification. It verifies the exact per-case outcome maps, including all 28 remaining IEEE96 differences, and retains the original IEEE96 failure report and process exit code. It does not turn that diagnostic into PASS and does not claim that SGD or all PyTorch APIs are complete.

## Retained evidence

The original factory baseline20/28 and candidate28/28 reports, all original root codec reports and fixed controls, complete owner/replay reports and process streams, the source proof, original H authorities and full logs are preserved in lossless evidence archives. The root codec's full 7,153-file output inventory is retained. Large old raw frame files remain at their unchanged, fully pinned original paths; the new public execution writes its own complete fresh frames.

The older frozen SGD v2 IEEE96 38/96 report and original 96-case request are reused from the exact immutable SGD v2 evidence archive. Their raw bytes and archive manifests are checked before the public run; they are not duplicated here. The original signaling-NaN Python boundary probe and the SGD v1 56/64 history remain in that same pinned dependency.

This package includes no native SGD payload-priority fix. Remaining raw NaN payload differences are recorded in the original 96-case comparison.
