# Rank-N F32/F64 copysign in HIA

This extension adds same-dtype, CPU tensor/tensor `copysign` with broadcasting for ranks 0 through 64. It preserves the parent's default output-layout rules and returns independent output Tensor, Storage and Version objects.

The record is eight unsigned 64-bit words: `(opcode, 1, 1, left, right, 0, 0, 0)`. Opcode 175 selects F32 and 176 selects F64. Only action 1 is admitted. Mixed dtypes, other actions and nonzero reserved fields are rejected transactionally.

The shared HIA scalar leaf uses `left ^ ((left ^ right) & sign_mask)`: three word operations and a return. Only the sign bit changes; every left exponent and payload bit remains intact, including signaling-NaN bits. No floating operation is used in this leaf. The independent Python test oracle uses an AND/OR mask formula and Cartesian addresses; the fixed Torch collector supplies literal complete physical snapshots.

## Complete source and build identity

The source adds 10 functions to the complete floating/empty-tensor parent. Only its command dispatcher changes; the other 1,592 complete parent functions stay byte-identical. The original entire dispatcher is retained as a fallback. The composer checks the exact inverse to the complete parent aggregate, all added function bodies and full SSA definitions.

- Parent source: `33b011029198fe8d4101315839be541b3e21343d5e3315472c4220249f5ce3cf`.
- Complete 1,603-function source: `3dd1877bddfb1f4d6b45ca06f2dd8a5b0e1e508643ffc8fc5d10a601ec4e7e23`.
- Profile: `54aa8b3b1fa7f57f5769b365bc1228e89d4def7b43ef1ac28cbba21f9aca5ea1`.
- Manifest: `84d5eeb3feee1387773a9176124c24498f53bc4f1a73629720590bffda8f019c`.
- ELF: `d3b05761790fc0cfea925da56b002f3f7e63109239f8b02ce94e7d9003689e27`.

Two independent builds have completed with 30 newly compiled objects each, 97 byte-identical files and separate compiler/linker process records. Build profiles explicitly retain `runtime_qualified: false`; numerical qualification comes from separately executed tests.

## Reproduction and finite scope

Run `build.py` using `python3 -I -S -B`, a fresh `--output` directory, and the pinned `--compiler` and `--linker`. Omitting `--parent` reconstructs the entire source ancestry. Supplying `--parent` accepts only the exact complete parent SHA above.

Tests live in `tests/rankn_float_copysign_v1`. Their population includes 1,030 tensor pairs and 13,336 output elements: all ranks, 32-by-32 special-word pairs, arbitrary and single-bit payload patterns, vector tails, non-contiguous and zero-stride layouts, ordinary empty shapes and 18 huge-empty broadcast cases.

Native controls and their complete physical replay have passed: 94 rejected transactions, 40 retained-view calls with simultaneously independent outputs, six real allocation failures under a 24 MiB address-space limit, and six smaller recoveries in the same processes. All 280 control frames and 324 complete Owner observations are consumed by replay.

The complete numerical matrix and physical replay passed on the same new ELF: 1,030 calls, 13,336 output elements, 5,215 frames and 5,150 complete Owner observations across 65 native processes. All 11 literal fixed-Torch metadata/byte fields agree. The reference used a fully independent installation of the fixed wheel; all 12,567 immutable members (751,277,549 bytes), installed modes and copied Python/support dependencies were verified before and after collection. The private installation and its private lock are distinct from the occupied public reference environment.

The first reference attempt exposed a huge-empty coordinate-pool allocation in the inherited snapshot helper. The new collector preserves its metadata and physical-byte fields and skips Cartesian pools only when the actual tensor has zero elements. A second attempt correctly refused an occupied public lock before running any cases. Both actual failures are retained; the shared helper and public lock were not changed. No parent-image runtime qualification is inherited. Compact completed-run reports and exact source bindings are in `tests/rankn_float_copysign_v1/qualification.json` and its adjacent `reports` directory.

This is a finite CPU F32/F64 copysign extension. It does not establish autograd, other devices or dtypes, mixed-dtype promotion, unrelated operator acceptance, or a complete PyTorch rewrite.
