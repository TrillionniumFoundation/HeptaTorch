# F64 scalar seeds for tracked rank-N F32 mean: source candidate on 3714

## Result

The unique SOURCE job `1a2d7ac4217-2493-2e78` passed the unchanged 113-file, 64-unit gate. It exited 0 with both streams complete and durable. The constructor recorded 2.168663465 CPU seconds and 2.2620199009979842 wall seconds before final output; the original 10 CPU / 15 wall / 20 outer seconds, 256 MiB and nice 19 controls were retained.

- Runtime: 16,563,035 bytes; SHA256 `12b5cf78d7eff6f6d8263946cf9d57afc8032d1b3750e0b8040b6ae7b6ba0555`.
- PROFILE: 83,002 bytes; SHA256 `9c249038e369430f4f1893b2393e84b779c4363e97c502dd1bb840fce5517ca7`.
- Logical census: 4,755 functions, 46,096 blocks, 219,479 assignments, 64 units.
- Physical unit census: 4,785 definitions; 28,344 imported call occurrences.
- The changed layernorm unit has 196 declarations. The core query still has 2,044 value names. All 64 units pass the fixed compiler's 2,048-name and no-empty-line checks.
- All original 14 limits, compiler/linker identities, 4,754 old ABIs, 4,753 other old bodies, 63 other units and all 16 client files are preserved.

This is SOURCE qualification only. No new candidate compiler, linker, MACHINE, HIA VM, Torch or application process was launched by this delivery. The original 2c2f application failure remains unchanged. Its five F64-seed cases and its separate F32-transpose Owner failure are not marked repaired by this source result.

## Change

The frozen 3714 clone candidate is the exact parent. In `mean32_rankn_backward_v1`, one seed callee now invokes the new `mean32_rankn_scalar_seed_v2`. The complete original mean forward, output-parent admission, expansion, gradient accumulation, retirement and finish bodies remain unchanged.

For an explicit nonzero seed, the helper invokes the original complete `valid(seed)` before any newly added `dptr/getw`. Its invalid branch returns the original zero result. After that check, dtype 4 selects the narrow new path: complete existing F32-target/F64-seed shape equality, rank 0, count 1, requires-grad 0 and kind 0. Conversion uses the original target-shaped private `normalization_cast_copy_r46_v1`. Implicit and other-dtype seeds delegate to the complete original seed function. No shared validator or floating-point implementation changes.

The earlier prepared patch `c0b264ee5f349738886cc13d542b945d99e9b945` and its full unit relation are retained. V2 moves validity ahead of dtype inspection and exports the new core function as required by the unchanged builder. Neither prepared V1 nor the frozen explicit-None candidate was executed.

## Original source and inverse

The actual package is retained read-only at:

`/home/qq/HeptaTorch-work/source-mean-f64-scalar-seed-on3714-r75-v1/result-v1/package`

Its adjacent `ENTRY.py`, `CLIENT16_MANIFEST.json`, complete source/profile relation, complete runtime/unit relation and all compiler census files are included as original bytes in this delivery.

The complete 113-file inverse is relative to the immutable 3714 parent, whose full source relationship is Git `40eae14f51ffe0bed92b7803f317188fd28cd996` and source ledger is `c29c945d23aa795fd4a2110914f2da12e4c8c31f`. The candidate changes exactly runtime, layernorm unit, manifest and PROFILE in that envelope. ENTRY changes only its profile binding. Client16 is byte-identical. The runtime relation contains every old function identity, the complete one-body edit and new helper, the entire old/new physical unit, and the complete old/new manifest. The full source relation contains all 113 before/after identities and complete PROFILE/ENTRY/client inverse.

## Custody

The 33 selected original core members total 7,155,990 bytes. They include the source controls, raw reports and two durable H job records. The exact 1,425,421-byte ZIP is represented by all 30 canonical base64 parts. Every part was uploaded and read back from immutable Git. An independent V8 reader checked the full ZIP local and central structures, all member CRC/SHA256/Git identities, modes and raw DEFLATE EOF. The original JSON bytes, including 64-bit timestamp and request tokens, were not reserialized.

All original core texts are also whole-Git blobs. This capsule is the complete declared core set; it is not described as a standalone archive of all 113 parent-derived files.

## Next integration boundary

Root owns the next native build. This candidate must be combined with the separately prepared clone version-publication repair and Precision's F32-transpose Owner repair using full before/after bodies. The original 12-case/96-stage tracked-mean reference and resource contract remain fixed. Explicit `dim=None` / MeanBackward1 work is independent and remains unexecuted.
