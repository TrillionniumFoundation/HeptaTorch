# Half arithmetic in the combined 1877-function image

The combined image passes the complete fixed F16/BF16 arithmetic population against actual pinned CPU Torch: **1208 recipes, 4832 arithmetic calls, and 2,186,480 output values**. The native comparison checks output bytes, physical layout, ownership, retained inputs, output lifetime, and reclamation. All tests use the original semantic predicates.

This is a bounded CPU arithmetic result. It does not establish complete PyTorch API coverage, autograd, mixed dtype promotion, CUDA, or a complete HIA rewrite. The frozen production profile continues to set `runtime_qualified: false` and `full_pytorch_rewrite_complete: false`.

## Image and command contract

The tested ELF is the actual second cold build at `builds/combined1877-cold2/native/heptatorch`:

- ELF SHA-256: `b0a77fd61837e66d1d20a2dfcdb9aaed347256801c3dc10193b3bde2f76cd239`.
- Aggregate HIA source SHA-256: `ef404b2fec21c5651c2dbdd9becf13a12781752759503385811e7c8912efb38b`.
- 1877 HIA functions and 34 compiled objects.
- The original complete cold-build reader verifies every source, object, linker request, output image, stack report, tool input, and retained native process record. The two actual cold builds have 109 byte-identical retained products and separate records for 35 native processes each. Retained copies are not counted as new builds.

Half arithmetic uses opcode 183 for F16 and 184 for BF16. The eight request words are:

```
opcode, version=1, action, left_handle, right_handle, 0, 0, 0
```

Actions 1 through 4 select add, sub, mul, and true_divide. Both operands have the selected dtype, ranks 0 through 64, and supported broadcast/view geometry. A successful operation creates a fresh Tensor, Storage, and Version; it does not mutate either input.

The Half runtime contribution lives in `tools/current_runtime/rankn_half_arithmetic_v1`. Its standalone source has 1677 functions after adding 17 functions to the fixed 1660-function parent. The results on this page apply to the **combined 1877-function ELF**, not to an untested replacement binary.

## Actual reference custody

The successful reference used the independently copied private prefix and the unchanged original complete environment verifier. It observed 12,567 immutable wheel members totaling 751,277,549 bytes, 4957 support files, and 17,525 total regular files including the lock.

The support and total counts are derived from the complete copied-member manifest and actual installed file set. They are not hardcoded to an earlier machine. The fixed full wheel member set, per-member SHA-256 and modes remain unchanged. Every actual private file has a full before/after identity record, and both complete inventories are equal. The helper checks the actual interpreter, `sys.prefix`, and imported Torch path against the private prefix.

The fixed wheel is 209,530,490 bytes with SHA-256 `0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3`. The observed Torch version is `2.15.0+cpu`, Git revision `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, using AVX2 with one intra-op and one inter-op thread.

`tests/rankn_half_arithmetic_v1/reference-manifest.json` freezes all five complete reference/custody files: report, compressed observations, copied environment manifest, and both complete private installation inventories. The population SHA-256 is `90b63d75db24f24ef97e0614f714855379d708992446dff2e86ec899f4e222b2`.

The first reference process ended with SIGKILL before any Torch output and before the execution service disconnected. Its empty streams and complete process receipt are retained separately. No accessible kernel OOM event establishes the cause. The successful second attempt uses the same fixed semantic and custody checks.

## Coverage and results

There are 604 recipes for each dtype. The population covers every rank from 0 through 64, scalar broadcasting, same-handle operands, noncontiguous and overlapping views, zero strides, empty/extreme-empty geometry, layout variants, special floating-point encodings, and all 65,536 encodings per dtype in fixed pairing patterns. It does not exhaust the Cartesian product of two 16-bit operands.

| Check | Observed result |
|---|---|
| Complete actual Torch reference | 1208 recipes; 4832 calls; 2,186,480 values |
| Complete combined native matrix | 1208 recipes; 4832 calls; 9740 frames; 9664 complete Owner observations; 76 sessions |
| Refusal and rollback controls | 128 transactions |
| Retained-view arithmetic controls | 40 calls |
| Actual resource controls | 8 allocation failures under observed limits; 8 later recoveries in the same processes |
| Complete control transport | 270 frames; 354 complete Owner observations; 4 sessions |
| Native matrix physical replay | PASS; all 9740 frames and 9664 Owner observations consumed |
| Control physical replay | PASS; all 270 frames and 354 Owner observations consumed |

All native processes finished with exit 0, complete stream closure, no unexpected stdout or stderr, and complete ownership records. The native matrix retained 6,755,367,936 cumulative raw Owner bytes through lossless content-addressed storage; it did not replace those observations with digests alone.

The adapter in `tests/rankn_combined_v1/half.py` replaces only the build binding dependency with the strict combined-image reader. The original standalone arithmetic suite is pinned byte for byte. Native and replay runs preserve source snapshots and verify that all bound source bytes remain unchanged.

## Evidence and reproduction

Compact reports are under `tests/rankn_combined_v1/reports/half-*.json`. Each summary identifies the complete original report by path, byte length, and SHA-256. They do not substitute for the original physical streams, complete owner store, or actual reference observations.

Successful raw evidence is under `builds/actual-torch1877/half-reference-r2`, `half-matrix`, and `half-controls`. Each stage also has its original supervised process directory. The raw evidence archive and its original-file manifest are separate artifacts. Archive readback checks every member against the captured originals. Extraction is a retained copy, not another native execution or cold build.

Use `half.py native`, `half.py controls`, and `half.py replay` with the actual combined build report, fixed reference directory, and new output paths. The qualification runs do not pass `--limit`. The source paths and full reference provenance must match the strict original reader; editing a manifest or relabeling a copied receipt cannot substitute for a fresh collector or native process.

