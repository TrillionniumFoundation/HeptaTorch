# F64 mean AVX2 reduction-order successor

This is a distinct source candidate for the already composed typed-permute and F64 mean AD runtime. It addresses the three recovered severe-cancellation mismatches against the fixed Torch wheel while retaining the existing mean domain, AD validation and recording, Owner/Storage behavior, legacy routes, and both original native qualification suites.

The preceding mean source produced 0.125, 0.0625, and 0.03125 in the original severe-cancellation-8, -16, and -32 cases; the fixed Torch comparison produced 0.25 in each. The complete original comparison projection is bound through the immutable mathematical bundle and authored fix plan. Those prior failures remain evidence for the prior source. This candidate has not yet run under CPython, the HIA compiler, native execution, or Torch.

## Implementation

Both original complete reducers, f64mean_noad_reduce_v1 and f64mean_ad_reduce_v1, now call the same sum helper. Their argument/result/effect ABIs and their domain, allocation, division, recording, and legacy boundaries remain intact. Seven shared helpers reproduce the fixed Torch source's layout and AVX2/scalar reduction order. They read elements through the original tget path and introduce no Owner/Storage allocation calls.

All seven helper definitions reside in the existing unit57. Only f64mean_avx2_sum_v1 is exported. Unit58 contains the two complete reducer replacements. The other 62 physical units remain byte-identical to the preceding typed-permute/mean union. The candidate retains exactly 64 units.

The mathematical sources are immutable copies of pytorch/pytorch commit d0f2af8b66b20da4baa50644c0cd3f887a2eae2e, the source commit of the fixed 2.15.0+cpu AVX2 wheel. The bundle includes the complete upstream license. The source review and symbolic operation-tree checks are not native numerical qualification.

## Derived source facts

| Fact | Main runtime | Separate qualification probe |
| --- | ---: | ---: |
| Core functions | 4019 | 4019 |
| Native definitions | 4047 | 4048 |
| Global exports | 4024 | unchanged main providers |
| Actual source call sites | 45456 | 45464 |
| External calls | 31867 | 31874 |
| Physical units | 64 | 64 |

The main runtime has 9771 signatures and 5724 external declarations. Unit57 has 53 definitions, 222 signatures, 852 blocks, and 3984 instructions; unit58 has 67 definitions, 253 signatures, 699 blocks, and 2345 instructions. Every original function, unit, SSA, provider-order, and strict external-call limit is retained.

The complete aggregate is 13396449 bytes, Git blob 71227ddd093529ef2ff642cb6550646218dc04dc, SHA256 14e1d1975333f9586a18204b1ee163d6c0ea9118dc1e79870c718f92b9a2e897. It is reconstructed from complete units and function order; no large logical aggregate blob is created or fetched.

## Complete source evidence

construct-complete-source.js performs exact packing, full typed call/result ABI checks, complete earlier-provider bindings, local and global acyclic dependency traversals, complete SSA declaration and edge checks, and the original resource bounds. Its source validation completed 2,521,287 checks. This is hosted JavaScript source work only.

The component contains the cumulative original 13 replacements and 14 additions, while separately identifying the two numerical replacements and seven newly introduced helpers. complete-function-forward-inverse.json and construction.json preserve four complete routes: corrected base, original typed parent, original mean parent, and the preceding typed-permute/mean union. Every route recovers all complete units and its aggregate byte for byte.

complete-replay-inputs.json lists all 120 complete immutable inputs for independent replay. The sole identity-only input is the unchanged composed qualification Owner source; it is an explicit logical input for blob replay and is reconstructed from original production Owner/probe sources by the CPython admission path. It must not be invented as a checkout path. Upstream Torch checkout uses only whole_copy paths in this repository.

The complete graph is stored as 20 ordered physical parts, each at most 600000 bytes, with a full logical identity. Every new physical file is at most 1 MiB and was created and entirely read back with byte count, SHA256, and Git blob verification.

## Qualification boundary

The original 71 mean cases and 14 controls and the original 70 typed cases and 15 controls remain unchanged, including comparators and tolerances. The CPython source checker and native build/qualification bindings are separate successor work in native-qualification-v1. Public import/source bindings belong to public-interfaces-mean-source-v1. The parent agent owns public-native-qualification-v1 for actual public collect/child drivers and the public heavy workflow.

No prior native acceptance transfers to the new source, and no old profile is a permitted fallback. Full PyTorch acceptance remains unestablished; these HIA function counts are not accepted PyTorch operation counts.
