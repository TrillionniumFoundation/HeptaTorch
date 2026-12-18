# Actual BF16 empty-view backward on non-overlapping dense transposed leaves

The original fixed-reference job `1a28681bba5-774e-39e7` completed all 120 cases with exit code 0, no timeout, 314 bytes of stdout and an empty stderr. Its original durable request, launch, child, start, terminal and witness records and complete streams are retained under `original-job/`.

The complete original report is 2,720,361 bytes, SHA-256 `a3f65a62a1c13db1ab55b349e93128d5a2c523a3c020f81bb0ee08ac8eda3a97`, Git blob `233266d650b2a404f1b7d2ce8f0f408bc96f4458`. The actual executed source is 9,021 bytes, SHA-256 `e283e1ad1acb0f76d2fbc8402cc537a7769c4c09677ebd0982ec15bab03181e3`. The raw report and source have not been rewritten or normalized.

## What actually ran

Each case first backpropagates a precisely specified BF16 seed through a preserve-format clone of a detached leaf. It then backpropagates an empty seed through a clone of an empty as-strided view of that same leaf. A read-only leaf hook returns `None`, retaining only ordinary shape, stride, offset, storage-size and element-word data. It does not retain any Tensor object or replace the propagated gradient.

There are ten leaf layouts: `(2,n)` with strides `(1,2)` for n = 16, 17, 32, 33, and `(3,2,n)` with strides `(n,3n,1)` for n = 31, 32, 33, 63, 64, 65. Every layout is exercised with empty shapes `(0,)` and `(2,0,3)` and six exact seed patterns. Those patterns cover both signs of signaling NaN, quiet NaNs, a quiet payload, and mixed NaN, infinity, signed-zero and finite values.

The stored gradient retained the leaf's non-overlapping dense strides in every case. Its versions were 1 after the first backward and 2 after the second. The actual second incoming gradient was always a contiguous, row-major all-zero tensor with the complete original leaf shape.

## The shared inner segment controls the NaN conversion path

| Saved leaf layout | Actual arithmetic NaN result for the all-NaN pattern |
| --- | --- |
| `(2,n)`, strides `(1,2)` | Every element uses scalar `0x7fc0`, including n = 32 and 33 |
| Outer transpose, common inner length 31 | Every element uses scalar `0x7fc0` |
| Common inner length 32 | All 192 elements use vector `0xffff` |
| Common inner length 33 | Each of six inner segments has 32 vector elements and one scalar tail |
| Common inner length 63 | Each of six inner segments has 32 vector elements and 31 scalar tail elements |
| Common inner length 64 | All 384 elements use vector `0xffff` |
| Common inner length 65 | Each of six inner segments has 64 vector elements and one scalar tail |

The report also contains an actual counterfactual control that adds `zeros_like(leaf)` to a preserve-format copy of the saved gradient. That control materializes the incoming zero contribution in the leaf's layout. It differs from the real backward in 94 of the 120 cases. For inner lengths 33 and 65, equal total counts of vector and scalar NaN words can hide incorrect scalar positions. The complete per-element positions are therefore retained and checked.

`verification.py` independently checks the exact case population, every one of the 23,088 logical result words, complete incoming-gradient geometry, actual initial and final versions, dense address mappings, and all materialized-layout counterfactual words. It also reverses the entire source change back to the previously published 228-case source. This verifier imports only the standard library and launches no Torch or HIA workload.

## Fixed reference and complete transport

The actual reference identified itself as PyTorch `2.15.0+cpu`, git `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, AVX2 and one intra-op and inter-op thread. The complete 209,530,490-byte wheel SHA-256 was `0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3`. The original source checks seven complete installed core files against their exact wheel members and preserves the complete physical identity and hash records in the report. It does not claim complete reference-environment qualification.

The original raw report was compressed by the separate standard-library preservation job `1a286878990-774e-3a65`; no numerical workload was repeated. The 29,448-byte gzip SHA-256 is `05cb9dd040fd2cd85c103e02954dd445b6071d2ab8d26e7aece4e957855ced70`. The entire gzip was read to EOF, its checksum and complete decompressed bytes checked, and the full raw JSON independently parsed. After the cloud execution environment recovered, the gzip was read again under the same immutable version and decompressed locally to the same complete raw SHA-256. The preserved numerical job was not restarted.

## Scope

This is a reference-only regression population. It identifies why empty-view accumulation must use the logical row-major contribution layout even when the HIA temporary contribution uses the leaf's layout. A revised HIA binary must still pass the actual native regression, the unchanged original special4 and original 876-case populations, and the separate full original35 chain. These reference observations grant no native or full-PyTorch qualification.
