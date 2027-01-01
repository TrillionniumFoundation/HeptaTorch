# Install the Adam38 compact HIA runtime

This offline Linux x86-64 package combines source38b5a8b2, the self-hosted MOV32 compiler's 16,441,344-byte executable, and the complete14-file client validated for high-rank Adam and AdamW. It contains113 source files,14 public client files,the executable,LICENSE andNOTICE:130 files /50,370,719 bytes.

Run from the repository root with fresh destination directories:

```sh
python3 -I -S -B runtime/current38b5_mov32_release_v1/INSTALL.py --output "$PWD/.heptatorch-38b5"
python3 -I -S -B runtime/current38b5_mov32_release_v1/ENTRY.py --package "$PWD/.heptatorch-38b5/package" check
python3 -I -S -B tools/current_runtime/current38b5_mov32_release_v1/CHECK_INSTALL.py --installed "$PWD/.heptatorch-38b5" --entry "$PWD/runtime/current38b5_mov32_release_v1/ENTRY.py" --output "$PWD/.heptatorch-38b5-smoke"
```

The installer verifies all47 transport parts,the entire9,197,598-byte archive,every member's CRC/SHA/Git identity and executable mode. It needs no network or historical external artifact. The check reads the complete installed source and performs two real F32/BF16 SGD updates.

The exact compact image separately passed all28 Adam/AdamW cases and252 fixed-reference stages,84 updates and20,363 full frame pairs. The installed client and image also passed all48 F32/F64 SGD cases with the unchanged exact dyadic oracle,5,640 frame pairs and88 updates. All original resource bounds and failed historical records are retained. Formal CI for this release is a separate pending step; the repository's full PyTorch target remains in progress.

Load the installed public client by adding `.heptatorch-38b5/client` to `sys.path`,and create `heptatorch.TensorSession` with `.heptatorch-38b5/bin/heptatorch`. The repository README contains a complete example. See [Checkpoint208](../../reports/checkpoint208-root-review/ROOT_REVIEW.json) for original execution identities and complete evidence locations.
