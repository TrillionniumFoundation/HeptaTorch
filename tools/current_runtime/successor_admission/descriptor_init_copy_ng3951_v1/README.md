# NG3951 descriptor initialization and copy sublemmas

This packet contains the final v5 source reader, its complete successful proof, all 34 exact native source inputs, and all 17 semantic negative controls. The result is **PASS_CONDITIONAL_DESCRIPTOR_INIT_COPY_SUBLEMMAS**. It establishes 29 local conclusions from 38 finite source projections, with 30 whole SSA type maps and a 10-function read-only closure. It does not establish the global descriptor-kind invariant, general memory separation, final source33 admission, or original35 numerical qualification. No native process is run by these proof tools.

## Fixed source and actual proof

The projected source is 11,882,484 bytes / `0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3`. Its full aggregate is 13,023,463 bytes / `7076f5fee64719658bf2f2f39ced8962a4fa249bb5e3a37ae01165e5500af235`. All 31 actual compiler units are included. Their 3,775 unit-local definitions, 3,769 distinct names, and external resolutions are checked without merging private RNG functions merely because their names match. Every one of the 3,747 projected functions is checked against its complete compiled definition.

The original v5 proof is 5,593,065 bytes / `2c65e59bb6d9c617f154740e641eacd84cf02fd24498e39230b9dafbe9af2a8d`. The original v5 report records success with every input byte and mode unchanged. The 17-control report is 11,349 bytes / `463cd03f4e6b42a57be5b018d96dee3e5931873c00bf752b1204652709500d41`. Each negative control bypasses identity locks deliberately and is rejected by a semantic source check; its complete original function, mutated function, replacement text, and rejection are preserved.

## What is proved

The local reader checks full 672-byte descriptor clearing, all subsequent direct field writes, typed wrapper writes, the exact 19-field history capture map, zero-filled allocation ranges, descriptor page geometry, full-owner copy, and the exact slot-row/data mapping during owner migration. Kind is the little-endian 64-bit interval `[40,48)`. History transfer copies the old kind to the snapshot and then clears the old descriptor's kind.

Every selected function has complete typed SSA validation before path exploration, including instructions in unreachable blocks. Arithmetic is accepted only for same-width `u64` or 64-bit `usize`; narrow arithmetic is rejected. Integer constants, casts, comparisons, select arms, call signatures, block arguments and returns are checked. Both a valid `u8` wrapping addition and a valid `u32` wrapping addition are rejected when they would otherwise be interpreted with 64-bit semantics. NaN and out-of-range integer constants are also rejected.

The finite projection limits are 200,000 states per projection and 12,000 instructions per path. They belong only to this independent modular reader. The original source33 Guard budgets of 4,096 / 128, its assertions, and all native limits remain unchanged.

## Explicit remaining premises

The complete proof enumerates global validity, freshness, ownership, nonaliasing, nonwrapping address arithmetic, and pre-existing NONSCAN-kind assumptions. It also retains 13 modular callee obligations: allocation/page freshness; accumulator target/retain and retained target behavior; captured-edge rebinding; hold release; extent allocation/release; slot lookup/new/drop; and storage-capacity migration. These premises are not silently promoted to proven facts. The separate root address-isolation and command-constructor work must discharge them before any overall source33 claim.

## Recovery and historical gaps

A Primary execution-host restart erased the old `/run` archive during Git upload. This package honestly distinguishes recovered bytes from uninterrupted custody. Exactly 213 of the former 231 indexed members, totaling 59,028,540 bytes, were recovered and checked against their already-frozen SHA-256, byte length and mode. The archive additionally includes seven complete recovery records/scripts, plus 68 complete files from a fresh source replay and container readback, for 288 members total.

The final v5 proof, all inputs, all current code, all 17 negative controls, the prior v2/v4 proof results, and the initial reader failure are complete. Some negative-control bodies and per-case JSON were regenerated from complete preserved source and explicit preserved replacement records; each regenerated member matches its original frozen full SHA. No old workload was replayed or assigned a new success.

Eighteen older diagnostic members remain unavailable: the incomplete failed-publication XZ and its attempt report, five earlier source snapshots, ten exploratory probe gzip files, and one probe summary. `evidence/recovery-ledger.json` lists every missing member with its original identity and every successful recovery operation. `recovery/original-231-member-index.json` preserves the full former index; its former all-member readback flag is historical, and does not assert that all those bytes survived. The final current package explicitly reports `original_history_complete=false`.

Earlier models permitted narrow typed SSA operations without validating instruction widths. Their results remain marked `SUPERSEDED_MODEL_TYPE_ADMISSION_GAP` in the qualification ledger. The initial `so_uput` return-value assumption failure is also retained. Missing history does not disappear from the ledger.

## Reproduce

From this directory, choose new output directories and run:

```sh
python3 verify.py --output /absolute/new/copy-restore
python3 run_proof.py --basis /absolute/new/copy-restore/restored/inputs/native --output /absolute/new/copy-proof
python3 run_negative_controls.py --basis /absolute/new/copy-restore/restored/inputs/native --output /absolute/new/copy-negatives
```

The verifier checks every encoded and decoded part, the whole container identity, XZ CRC64 and a single complete stream, every tar member's bytes/mode, and the explicit gap ledger before restoring files. The fresh proof JSON should equal the frozen proof byte for byte; the fresh control summary should likewise equal the frozen 17-control report. Fresh input-path records and elapsed-time reports describe the new execution and are not the historical reports. The two proof runners never start the native image or a Torch oracle.

A fresh execution after recovery independently restored the archive, ran the unchanged v5 proof reader and all 17 controls, and reproduced both complete proof/control JSON files byte for byte. Both processes exited 0 with empty stderr. The complete new requests, streams, source snapshots, input registries, and outputs are included under `fresh-source-readback/`. This is explicitly a new source-only validation; it does not replace any old execution identity.
