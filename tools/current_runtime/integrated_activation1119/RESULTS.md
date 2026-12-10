# Candidate 1119 source and model results

This record covers the completed source/model stages. The unique cold chain
was launched after those stages passed. No 1119 native numerical result is
claimed by this source-only record.

## Actual completed stages

| Stage | Actual result |
| --- | --- |
| Frozen original parser and physical partition | PASS; the original 16-parameter limit and 17-parameter refusal are preserved |
| Complete source SSA and native call/block interfaces | PASS, all 42 new or shared PReLU/NanToNum functions |
| Original PReLU arithmetic interpreter | PASS, 1176 rows and 62916 word comparisons |
| Original PReLU forward phase interpreter | PASS, 360 cases and 18960 comparisons |
| Original PReLU backward/layout interpreter | PASS, 126 cases, 1206 gradient words and 126 layouts |
| Original NanToNum arithmetic/initial layout models | PASS, 384 arithmetic cases, 20160 words, 585 layouts and 1755 layout comparisons |
| Additional NanToNum layout model | PASS, all 6920 layouts and 20760 comparisons |
| Complete original 800 source inverse | PASS, 811 physical source inputs |
| Local complete-source mutation gates | PASS, 285 damaged programs and 570 production refusals |
| Actual combined membership and incoming routing | PASS, 2106 assignments and 324 routes; three damaged incoming predicates also refused |
| Inherited early-refresh and metadata guards | PASS, 3084 and 1548 cases |
| Native compiler/linker or numerical execution in the stages above | Not executed |

Both NanToNum model transcripts equal the frozen component's complete
transcripts. The original numerical comparisons and interpreter bodies were
preserved, with explicit source/path/count binding edits and complete inverses.
These are source-interpreter results; they are not native results.

## Durable process evidence

- Preflight/model job: 1a260cf7de5-10ced-4e8a, authoritative succeeded / exit 0,
  9522 bytes stdout, zero stderr, both streams complete and durable.
- Source seal/controls job: 1a260dfd503-10ced-4f5a, authoritative succeeded /
  exit 0, 5206 bytes stdout, zero stderr, both streams complete and durable.
- The complete source seal took 280.4015018409118 seconds. The local 285/570
  source controls took 829.0227010902017 seconds.
- The one new cold chain is 1a260f365c8-10ced-507f. Its directory is
  /home/qq/heptatorch-work/20261210-96be4b2d/integrated-activation1119/cold-v1.
  This publication does not infer its terminal outcome from its launch.
- Its actual initial resource admission recorded 67401441280 available disk
  bytes, 14756622336 available memory bytes and 32 available CPUs, above the
  unchanged 16-GiB disk and 8-GiB memory requirements.

## Report identities

| Record | SHA-256 |
| --- | --- |
| Source/model preflight report | 7d19bc1903216a5c8271e732f12f6ec6d4d9461ab8f65c321f67e4284e53474e |
| Complete source-stage report | 7d847892a2e6a0adcf4a9282db9bad90c7458ec8f8a2add3dd06306c042a3fff |
| Complete source proof | 55ecd555ee45ef58ab6a7039521d63d8a0949ac8b0755e240a307c9dc3b95bfb |
| Complete source-input manifest | cc285bee126f9b166ff16f1dd7454adb097f8603add4af2968f1628c1634ee7a |
| Local source-control report | adedd38f094caaa4b3021114f6260f68211e17285db7590c8645c7dd9c49f268 |
| Original-parser/partition report | 92e02bd9189fa3e4eb9d0d00d9610873bc7a9a16e2159c993d9730895b9b28f6 |
| Source-stage authoritative terminal | 44ec250852ac7f6ce9f6f61a933e0f8f2f3e3a551424861b0e8d9438aac69c99 |
| Preflight/model authoritative terminal | 80df260175a0578a27d1e90be4475ed9a54bcfca268f176a49ad0dcf3a55db21 |

All original source, cold-failure and model-failure records in the predecessor
layers remain separate and unchanged. This result neither reclassifies those
failures nor claims that the complete PyTorch rewrite has been achieved.
