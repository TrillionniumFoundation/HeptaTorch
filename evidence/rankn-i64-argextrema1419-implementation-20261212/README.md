# I64 argmin / argmax: HIA implementation and cold build

This increment publishes the complete 22-file HIA implementation and complete 11-file fixed-reference source. Ten new HIA functions extend the exact 1,409-function parent. The resulting 1,419-function source SHA256 is `7d7526ee525d9b328f3fa4fcc0bbf0877f626875310438cec4cb48c58e6c5910`. Internal function counts do not measure PyTorch API completion.

## Implemented behavior

Opcode 153 provides CPU I64 argmin and argmax for rank 0 through 64, optional signed dimensions, negative-axis normalization and keepdim. It traverses C logical order through the checked stride-aware accessor, keeps the first index on ties and compares signed I64 values without floating conversion. Fresh independent I64 results have C strides, offset zero and version zero. Empty selected axes are rejected; empty outputs caused by another zero dimension are valid. Existing allocation, ownership, release and transaction machinery remains intact.

## Actual completed evidence

| Stage | Original job | Actual result |
| --- | --- | --- |
| First SOURCE guard | 1a2695f0d88-10ced-d77c | Failed before partition: one literal 153 in an unchanged numeric seed lookup. Original failure retained. |
| Complete parent literal review | 1a269603bbd-10ced-d792 | Exactly one complete 16,731-byte lookup function, no calls or protocol reads. V2 pins the complete body and literal census. |
| V2 SOURCE | 1a269620f22-10ced-d7b2 | Passed: 1,408 unchanged parent bodies, complete parent inverse, six variants / twelve refusals, SSA/ABI and 27 partitions. |
| Fixed-reference SOURCE | 1a26948c42c-10ced-d54f | 85,072 inputs frozen before candidate execution. |
| Actual fixed PyTorch reference | 1a2694da6c0-10ced-d5d9 | 56,076 successes and 28,996 IndexError results; 1,462 geometries, ranks 0–64, six layouts. Original eleven provenance and all 12,567 installed-file checks passed before and after observation. |
| Whole observation census | 1a26950fec0-10ced-d63e | All 252,411,564 observation bytes hashed and all 85,072 rows consumed. Every successful output version was zero. No Torch or native execution here. |
| Fresh native cold build | 1a2696302a3-10ced-d7c6 | Passed: 27 fresh objects and one actual link, all 28 processes successful. ELF 5,984,256 bytes, SHA256 `0ef1f1459f766336205a768b64249b33ec9f0933f9d29eab74fed956272d013e`. |

All original object, link, stack and ABI ceilings remain unchanged. No object reuse was used. The complete build report retains compiler/linker identities and all per-process outcomes. Source proof and cold compilation do not establish numerical behavior of this new image.

## Remaining qualification

Native numerical, protocol, rollback, independent replay, resource recovery and regression qualification for this exact 1,419-function image remain pending at publication. Parent-image numerical evidence is not transferred. The reference covers every legal axis through rank 8 and representative axes above rank 8; it is not exhaustive over all high-rank inputs. No out, other-dtype, autograd, accelerator, full public API or default-runtime promotion is claimed.

The fixed inventory target is PyTorch 2.15.0 commit `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`. The actual 2.15.0+cpu wheel build remains separately pinned as `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. Full closure remains 0 / 2,590 schemas, 0 / 688 derivatives and 0 / 17 system contracts; canonical800 is unchanged.

## Published records and archive scope

The selected-file manifest covers every complete production file and the exact SOURCE, cold-build, fixed-reference and census reports/authorities in this increment. Original H JSON texts preserve 64-bit values. Both SOURCE inputs/controllers retain the failed first attempt and full composer inverse. Implementation origins retain the exact former composer, numeric seed and H diagnosis.

The 252 MB fixed observations, 1.93 MB premeasurement list, generated source, objects, native image and other large build payloads remain at their pinned original paths. Their complete sizes and hashes are recorded in the source/reference/build contracts. A self-contained raw archive is not claimed here; its transfer remains pending. Included upstream source excerpts retain the exact upstream LICENSE.
