# Ordinary F32 BatchNorm branch-only source capsule

This namespace reconstructs one complete BatchNorm function on the fixed, published 3e37 parent. The default command restores and verifies source only. It preserves the 14 original limits, all 4374 function ABIs and owners, all 14 client files, and every operation in the original BatchNorm body. Four instruction-free blocks and seven forwarding terminators are transformed with full arbitrary-value boundary proofs; the original F32 rank 2–4 gates and all actual callers are checked.

## Reproduce

Keep the fixed parent namespace `ordinary_f32_api_conv_frac_adam_r46_v1` beside this namespace, using commit `35c164a75f5e97e9920a5a6d2776e875879300bc`. Run:

```sh
python3 -I -B -S rebuild.py --output fresh-batchnorm
```

For a parent stored elsewhere, add `--parent-namespace /absolute/path/to/ordinary_f32_api_conv_frac_adam_r46_v1`. The program verifies all 144 parent files, restores all 2113 recorded members, checks all nine complete parent source/client inverses, then reconstructs and verifies this increment's complete 82 source files, 14 clients and whole parent inverse. An existing verified restoration may be supplied with `--parent-restored`; it is still reverified. Output must be a fresh directory. Assertions must remain enabled.

`--build-native` is an explicit optional cold-build command. It uses the unchanged compiler/linker bundled with the fixed parent, enforces the original limits and compares all 65 products and the complete link request to the recorded identities. It does not run the resulting runtime or Torch. Publication validation used source restoration only and reread the already completed original cold build; it did not repeat compilation.

## Evidence and limits

The original independent cold build measured **−2260 bytes of .text**, **0 bytes of image reduction**, and **0 bytes of image headroom**. The native identity is in `COLD_MEASUREMENTS.json`; all 63 other object files are byte-identical. These are this donor's measurements, not additive savings or a combined-runtime result. No behavior qualification is claimed or inherited from the parent.

The complete function, original effect proof, all scope helpers and caller identities are public. `HISTORY.json` retains the original intake failure and all five original completion identities by hashes; complete raw operator records remain private. Any private path projection is explicitly recorded with old and new hashes and a complete private inverse. `REBUILD_WHOLE_INVERSE.json` reproduces the four exact edits from the fixed published runner, and `LOCK.json` fixes the exact public members and modes. No frozen controls, numerical tolerances, generic guards or stopped scopes were changed.
