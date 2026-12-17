# Registered unified3128 build entry

`tools/current_runtime/rankn_current/build.py --profile unified3128` now selects this complete source profile. The original canonical entry completed source reconstruction and a full native cold build, producing the exact source and image below. All prior profiles and the `integrated1409` default are preserved byte for byte by the recorded inverse.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| Complete HIA source | 10,215,323 | `957b0f7dea1b1acfc70182a81a8f11dcf57781705129a6861513253176afb342` |
| Native image | 11,694,080 | `e65ff30adedb248158b15a8d89f07d5ce0e8645befd93fc2c2e7eec170e54e85` |
| Canonical registry | 305,262 | `e48584cd18c6959415683b179b61fd0ff5f7111520706058056ba8e91152f5fc` |

The registered composer checks the complete 501-input source reconstruction. Run from a complete checkout with original source modes preserved:

```sh
python3 -I -S -B tools/current_runtime/rankn_current/build.py \
  --profile unified3128 \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session \
  --output /absolute/path/to/new-output
```

The compiler and linker must match the toolchain pins in the profile. `--check-only` performs the source checks without the native build. Direct composition remains available through `tools/current_runtime/registered3128_v1/compose.py --output NEW_DIRECTORY`.

The original canonical process exited 0 with complete stdout and stderr EOF. All 914 original files (358,963,885 uncompressed bytes) are retained in `HeptaTorch_Registered3128_CompleteFullCold_r118_v1.zip`, SHA-256 `e26edffba453e34e91e4a7371202874687b5d915f4ff2765d2717e2806db6fec`. The successful Library receipt, complete member manifest, actual process record and registry inverse are in `reports/registered3128_integrated_r121_v1/`; the first interrupted Library attempt is preserved as unsuccessful history.

This entry establishes the exact canonical build. Numeric results must identify their own complete source and ELF. The image identifier 3128 is its function count; it is not a PyTorch API coverage count. PyTorch-wide rewrite and subsystem closure remain separate, incomplete work.
