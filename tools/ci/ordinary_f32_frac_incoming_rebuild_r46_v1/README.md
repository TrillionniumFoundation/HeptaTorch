# Ordinary F32 Frac: cumulative source, all 3,522 records and cold build

This gate locks all 62 source-package files at commit `2e009a0fee5f64a6bd5f58cbbf950a1b88ca7974` in `tools/current_runtime/ordinary_f32_api_frac_incoming_r46_v1`: 33,794,361 bytes, 49 shards, 1,191 restored members and 481 unique content blobs. It reconstructs all 82 current source files and 14 client files, the complete 4b2f parent and all four of that parent's complete ancestors.

The runtime has 4,352 HIA functions in 64 units, with 24,060 external call relocations. Its exact 16,764,928-byte executable has SHA-256 `5323657cd92c0805eb6cb0ec5cf954b6588abfa261692fe24e229945a91b5963`. All original resource limits remain fixed.

## Checks

Every published file is verified by complete bytes, Git identity and mode. Every restored member is checked, and the source verifier reconstructs each whole parent tree, verifies original owners and typed ABIs, and confirms that all 14 client files are unchanged from 4b2f.

The gate recomputes all 17 original comparison groups: 3,354 original observations plus 168 Frac observations, all 3,522 passing on this candidate's stored records. It also recomputes the old Frac 89/168 stage and verifies that exactly its 79 failed cases changed only the observed incoming-gradient version from 0 to 1. The native source implements real incoming alias propagation; it does not rewrite recorded versions or other semantics.

A fresh build runs 64 compiler processes and one linker. All 65 ELF products must match the original bytes and hashes, and the full linker input with all 24,060 external relocations is independently reconstructed.

This is comparison of existing actual records and fresh source compilation. It does not execute fresh native or Torch behavior, promote the default runtime or establish complete PyTorch qualification.

## Run

Use Linux x86-64, the Python standard library and enabled Python assertions:

```sh
python3 -I -S -B tools/ci/ordinary_f32_frac_incoming_rebuild_r46_v1/run.py \
  --repository /absolute/path/to/HeptaTorch \
  --output /absolute/path/to/fresh-validation \
  --lock-sha256 dd1302122e8e31c531d3c3983dba2616f4e93d1b5a8a89140ecc529cfe9ae270
```

The workflow uses pinned actions and read-only repository permissions. Its artifact retains the restored files, complete process streams, comparisons, cold objects and executable. `VALIDATION.json` records the completed local execution of this exact gate and lock.
