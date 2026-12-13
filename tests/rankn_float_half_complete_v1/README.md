# Complete1646 acceptance adapters

These adapters run unchanged copysign, half-comparison and half-classification tests on the registered `float_half_complete1646` image. They delegate only the original controller's build-reader selection to `tests/rankn_float_integration_v1/build_binding.py`. Numeric, reference, layout, lifetime, refusal and replay predicates are preserved.

`pins.json` fixes original program/source inventories, complete reference directories and environment sidecars, and registry SHA `db1f70b5184783ce703a316b17a5951e288d0600d9b3c88521dec0bf15dc5aca`. All 50 producer/adapter source inputs are checked before/after execution. Original source copies are checked against complete SHA when creating the contract. New executions retain original inputs/report plus separate `adapter.json` and `adapter-producer` files.

The fixed Torch input populations and their original reference provenance are reused. The new ELF is actually executed and its new frames and whole Owners are replayed; no parent native acceptance transfers.

## Required full matrix

| Family | Cases | Calls | Result elements | Frames | Owners | Native children |
|---|---:|---:|---:|---:|---:|---:|
| Copysign | 1,030 | 1,030 | 13,336 floats | 5,215 | 5,150 | 65 |
| Half comparison | 1,894 | 11,364 | 22,849,896 Bools | 19,059 | 18,940 | 119 |
| Half classification | 714 | 4,284 | 819,048 Bools | 7,185 | 7,140 | 45 |

All eleven literal Torch metadata/physical/logical-byte fields are compared. Half populations include every 16-bit input word per dtype with the original finite pairings/actions. Rank 0–64, broadcasting, zero strides, non-contiguous layouts, huge-empty/extreme-stride cases and special IEEE bits retain their original recipes.

| Controls | Refusals | View calls | Real OOM | Recoveries | Frames | Owners |
|---|---:|---:|---:|---:|---:|---:|
| Copysign | 94 | 40 | 6 | 6 | 280 | 324 |
| Half comparison | 172 | 60 | 12 | 12 | 346 | 474 |
| Half classification | 106 | 60 | 12 | 12 | 288 | 346 |

Replay consumes every original frame and complete Owner CAS block with independent wire/physical decoders. Its semantic predicates are shared with the live controller; it is not a second independent numerical oracle.

The three new families passed on this exact new ELF: **3,638 cases, 16,678 numeric calls, 31,459 frames and 31,230 complete Owner observations across 229 native processes**. All eleven literal fixed-Torch fields agree. Output coverage is 13,336 floating results and 23,668,944 Bool results. All physical replay completed.

The same image passed **372 refused transactions, 160 retained-view calls, 30 real allocation failures and 30 same-process recoveries**. Control replay consumed all 914 frames and 1,144 complete Owner observations from 12 additional native processes. Exact per-family reports and source bindings accompany `tests/rankn_float_half_complete_v1/qualification.json`.

## Reproduction

Use `python3 -I -S -B`, a fresh output and the exact pinned reference. FAMILY is `copysign`, `half_compare` or `half_classify`. Every command includes `--family FAMILY --profile float_half_complete1646 --build-report BUILD/native/build.json`.

- `matrix.py --binary BUILD/native/heptatorch --reference REFERENCE --output MATRIX`
- `matrix.py --replay MATRIX --reference REFERENCE --output MATRIX_REPLAY`
- `controls.py --binary BUILD/native/heptatorch --output CONTROLS`
- `controls.py --replay CONTROLS --output CONTROL_REPLAY`

All scripts are under this directory. The wrappers expose no smoke limit and require the complete fixed counters. `check_build.py` exposes the unchanged complete cold reader with this image's fixed profile.

The first pin-writer assumed original controls had a separate producer tree. The comparison controller retains the same bytes in its matrix producer tree. The corrected writer reads that existing copy and still requires its whole SHA to equal the control's recorded SHA and current source. No controller or prior receipt changed. The failed setup receipt is retained separately from native acceptance.

The new-family qualification covers only the recorded complete1646 image. Older-family acceptance has separate actual reports. Full PyTorch rewrite completion remains false.
