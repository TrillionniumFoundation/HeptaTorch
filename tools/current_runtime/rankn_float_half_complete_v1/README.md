# Complete floating and half-precision HIA image

This image combines F32/F64 copysign, F16/BF16 comparison and F16/BF16 classification on the complete floating/empty-tensor base.

| Opcodes | Inputs | Actions | Output |
|---|---|---|---|
| 175 / 176 | F32 / F64 tensor pairs | copysign (1) | Same dtype |
| 177 / 178 | F16 / BF16 tensor pairs | eq, ne, lt, le, gt, ge (1–6) | Bool |
| 179 / 180 | F16 / BF16 tensors | isnan, isinf, isfinite, signbit, isposinf, isneginf (1–6) | Bool |

The added operations use CPU tensors, ranks 0–64 and fresh output Storage/Version objects. Binary inputs have the same dtype; broadcasting and default output layout retain the frozen standalone behavior.

## Complete source preservation

The 1,593-function base plus 10 copysign, 20 comparison and 23 classification functions produces **1,646 functions**. The original dispatcher changes; the other **1,592 base functions remain byte-identical**.

Only two added fallback bodies are adapted: `rankn_half_compare_previous_command` contains the entire copysign dispatcher under its alias, and `rankn_half_classify_previous_command` contains the entire half-comparison dispatcher under its alias. All 51 other added bodies remain byte-identical. The outer classification dispatcher falls back through comparison and copysign to the complete old dispatcher.

The composer proves exact whole-byte inverses to all three standalone images and the common base. It checks complete function populations, unchanged bodies, explicit routes, SSA definitions and source stability. Exact parent identities are fixed in `parents.json`.

- Complete source: `ea0df12e3cbebaaa08dd2ab016f2ee8d99cac01664e6538a466547f47ef3e4bc`.
- Profile: `e2c0deb7286695343de50c1715d00b890a926a265990e606e5bc40430e2b5164`.
- ELF: `a0ee517eae37f1c896462472d37ddb1b4e4a7f9c9133ef3b364c48f4c72c94f9`.

Two actual cold builds each compiled 31 objects. The unchanged complete pair reader checked 100 byte-identical files and 32 separate compiler/linker process observations. An earlier launch with unknown historical outcome was formally fenced and excluded.

## Build and acceptance

Run `build.py` with `python3 -I -S -B`, a fresh `--output`, and pinned `--compiler`/`--linker`. Omitting parent arguments reconstructs every standalone ancestry. Alternatively supply all three exact complete aggregates using `--copysign`, `--half-compare` and `--half-classify`; partial sets are rejected.

The registered profile is `float_half_complete1646`. Adapters in `tests/rankn_float_half_complete_v1` delegate only complete build-profile selection. Original input, reference, numeric/layout, lifecycle and physical replay functions execute unchanged from pinned bytes.

The three new families passed on this exact new ELF: **3,638 cases, 16,678 numeric calls, 31,459 frames and 31,230 complete Owner observations across 229 native processes**. All eleven literal fixed-Torch fields agree. Output coverage is 13,336 floating results and 23,668,944 Bool results. All physical replay completed.

The same image passed **372 refused transactions, 160 retained-view calls, 30 real allocation failures and 30 same-process recoveries**. Control replay consumed all 914 frames and 1,144 complete Owner observations from 12 additional native processes. Exact per-family reports and source bindings accompany `tests/rankn_float_half_complete_v1/qualification.json`.

These records qualify the explicitly executed finite new-family matrix on this exact ELF. Parent native acceptance is not inherited; older-family regressions have separate actual complete1646 reports. The build profile retains `runtime_qualified: false` and `full_pytorch_rewrite_complete: false`. Mixed-dtype promotion, autograd, other devices and full PyTorch compatibility are outside this extension's claim.
