# Complete original sub36 runtime archive

The actual F64 two-leaf subtraction execution and its complete original raw-frame Replay both passed all 36 cases on source `8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d` and native `feed4de3dc2072c1a2b739df7e6eba9a6a244ced5b608f971186a54768fe3819`. Their original job was `1a288cd461b-774e-50a5`. The complete original reports retain 114 fixed-reference events, 108 backwards, 6,987 frames and 19,275 Owner reads.

This package retains every byte of the original runtime artifacts. All 108 archive chunks were read from the same immutable existing file, checked independently, stored as complete Git blobs and read back. The complete gzip is 7,051,711 bytes with SHA-256 `a1485d17ae79f98fb9a7ada6f24acce5dab93f964a7a8907b9bdf5d11be6aba1`.

## Actual independent restoration

The frozen Python reader in `restore.py` completed with exit code 0. It checked full gzip CRC and EOF, every one of the 3,288 original files (108,697,571 bytes), every original file mode, and all 849 complete decompressed Owner images (554,150,736 logical bytes). Every file was reread after restoration. Each of the 72 independent native/pure case reports equals its original aggregate row. The original source/image identity and complete outer, actual and Replay report hashes are all bound.

`report.json` is the entire 880,938-byte restoration report, SHA-256 `25c2885627247fe1452d61fa184b4b79477b5a5d0b44e7425e023c608c87d556`. It contains the complete 3,288-file and 849-Owner verification tables. `execution.json` contains the exact invocation and complete local execution results. The read-only archive verification attempted no child process, Torch import or network operation.

The already completed native program, reference and raw-frame Replay were not rerun. All earlier failing 4dd/49e case results and the original shared-parent Version mismatch remain preserved in their separate predecessor archive. Successful 8773/feed evidence does not replace those failures.

## Reconstructing

`portable-index.json` supplies complete Git blob identities, byte lengths and SHA-256 hashes. The 108 `chunks/` files contain the original archive transport envelopes. The four `manifest-chunks/` files reconstruct the exact original 855,108-byte manifest. All required runtime artifact bytes are present; the separately built compiler/runtime image remains bound by the existing cold-build package.

Use Python with `-I -S -B`. The exact successful configuration is `config.json`; its `input_root` records the original local execution directory. To run from a different checkout, derive a new configuration changing only `input_root` to this package's absolute directory. Preserve all other fields and all original files, compute the new complete configuration SHA-256, and pass it as `--config-sha256`:

```text
python3 -I -S -B restore.py --config relocated-config.json --config-sha256 <whole-config-sha256> --output <new-empty-output-directory>
```

The result places all original files in `artifacts/` and writes the complete manifest, archive and verification report beside it. Existing output directories are deliberately rejected.

## Scope and related evidence

The fixed215 reference remains the same complete 2,700,729-byte report from commit `a12415a095faaccd0339e2d2e43e20b452d273da`. The original observer capsule is preserved at `98515eab6529fbbf0783d85e03e730d25428f419`; the complete successful cold-build metadata is at `449c26486e8e2e48c48b46cb2484be43ef71c368`; complete original terminal records are at `ece5a2cda2aeac3e9837e5be5fbf640584cd4c3c`. The separate independent typed JSON reconstruction is at `5c15776cc27b164dddbbf81e0cea389d34c4d6b8`.

This package proves full restoration and complete Owner bytes; it does not replace the independent physical Owner semantic decoder. It does not promote the default runtime, change global accepted counters, transfer qualification to another image, or claim a full PyTorch rewrite.
