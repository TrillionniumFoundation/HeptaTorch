# Actual 2776 GCD/F64 execution and portable complete-build reading

A validator checkout previously recomputed the admission record with the
validator's own composer path. A cold build from another checkout therefore
failed the exact saved-admission comparison before any numerical execution.
The reader now validates the whole original composer and checker bytes, loads
that originally recorded composer, and preserves equality with the **entire**
saved admission. No paths or proof fields are removed from that comparison.

The public CLI pins the corrected complete reader. Its actual new cold build
produced the same 10,489,856-byte native image
`6451b1a5da266abe0d9f5ca9ad16d08b9d0fb3922e7545151a3bb720567d49eb`.
All53 original objects and54 native compiler/linker processes are retained,
with16 outer inputs and3 outer stages. The7 existing selected CLI regression
methods passed; the complete logs and process terminals are adjacent.

## Actual numerical gates on that exact image

| Original gate | Actual result | Preserved evidence |
| --- | --- | --- |
| Focused I64 GCD/LCM |135 cases,270 calls,588 frames passed against fresh pinned Torch | `gcd-focused-actual-v1.json` and complete originals Library receipt |
| MIN40 GCD/LCM boundaries |20 pairs,40 calls;37 Torch returns matched and3 Torch SIGFPE outcomes retained | `min40-actual-v1.json`; full boundary parity remains false |
| F64 factory successor |4 cases,540 frames,1426 Owner reads,12 backwards,8 leaf-retain no-ops,26 rollback checks,26 stale refusals | `f64-actual-admission-v1.json`; original native and pure replay results are identical |

The adapters reversibly recover the complete original files. They keep the
original numerical comparisons, all84 descriptor words, all8 live object
tables, lifetime predicates, refusal outcomes, whole raw replay, and process
EOF checks. The F64 binding verifies the original20 HIA model functions and
both nested release-wrapper inverses.

Complete original executions are saved in Library with exact package hashes
in the adjacent receipts. The fresh CLI package contains326 files and
129,964,402 original bytes, including the full native objects, link request,
source records, tests, all referenced external input bytes, and cross-checkout
readback. Packaging added no numerical qualification.

The separate complete fixed-environment direct-view96 gate remains in
execution work. These results neither promote the canonical runtime nor
complete the full PyTorch contract. Function counts are not operator coverage.
