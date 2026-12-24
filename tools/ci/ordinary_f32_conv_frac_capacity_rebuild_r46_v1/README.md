# Ordinary F32 Conv2d, Frac and capacity: all 3,822 records and exact cold build

This gate locks all 121 source-package files at commit `d3cc3b2f1795a02c0d556d883f56ea853dc44849` in `tools/current_runtime/ordinary_f32_api_conv_frac_capacity_r46_v1`: 41,021,900 bytes, 58 shards, 1,294 restored members and 606 unique content blobs. It reconstructs all 82 current source files and 14 client files and four complete component parents: base 4b2f, capacity d9ff, Conv2d 365c and Frac 5323.

The runtime has 4,364 HIA functions in 64 units, with 24,071 external call relocations. The exact 16,756,736-byte executable has SHA-256 `92205736850da46b66498565526833c6dab8a41975eac8ffb17e9e6bd68000d5`, leaving 20,480 bytes under the original image limit. All 14 limits remain fixed.

## Checks

Every published file is checked by complete bytes, Git identity and mode; every restored member is checked again. The source verifier reconstructs each complete parent tree in both directions and verifies all original owners, typed ABIs, module dependency edges and explicit client changes.

The gate recomputes all 18 frozen comparison groups: 3,354 original observations, 168 Frac observations and 300 Conv2d observations. All 3,822 existing records pass on this exact image. Each original numerical and metadata policy remains unchanged. The old Frac 89/168 stage is recomputed and its 79 repaired cases are checked for the exact original incoming-alias version difference.

A fresh build executes 64 compiler processes and one linker. All 65 ELF products must match the original bytes and hashes. The complete link request and all 24,071 relocations are independently reconstructed.

This gate recompares existing actual observations and compiles source. It does not execute fresh native or Torch behavior, transfer Adam or Dropout qualification, promote the default runtime or establish full PyTorch acceptance.

## Run

Use Linux x86-64, the Python standard library and enabled Python assertions:

```sh
python3 -I -S -B tools/ci/ordinary_f32_conv_frac_capacity_rebuild_r46_v1/run.py \
  --repository /absolute/path/to/HeptaTorch \
  --output /absolute/path/to/fresh-validation \
  --lock-sha256 0e90bdafeaf6fbab37a44f82238d5b8bf50d9051dc1af6b524f04618704d810f
```

The workflow uses pinned actions and read-only repository permissions. Its artifact retains the restored files, complete process streams, comparisons, cold objects and executable. `VALIDATION.json` records the completed local execution of this exact gate and lock.
