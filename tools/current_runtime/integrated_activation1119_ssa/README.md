# Complete 1119-function SSA correction

This layer fixes an actual fixed-compiler rejection in the previous 1119-function candidate. It preserves every instruction, literal, call target, branch target, effect, ABI, block order and numerical formula. The correction deterministically renames 12 local bindings in 11 functions; all 1,108 other complete function bodies remain unchanged.

## Exact source identity

| Item | SHA-256 |
| --- | --- |
| Failed parent HIA | a34c68c178956dab15d130ace1fae98b6465c6548ab255b6a80409e48e3d2a17 |
| SSA HIA | 10b46f82f7a34641d0250c28812f70105190fe30ca95a0b9ab0e25164fd19d71 |
| Project | 94315de3466c3b51801b507a8b44ec2758ea44402cdcf3ad1710e95db5a3af53 |
| Source contract | 1010913e2193a082581e4b37dabc08ba0e14af361714bf19b18df7aba0d3282a |

There are 1,119 functions and 15,715 blocks. No new runtime operation is introduced by this layer.

## Observed failure and correction

The original unique cold job 1a260f365c8-10ced-507f failed during the first actual compiler build. Its source controls and source projection had completed; physical unit activation1119_02 was rejected with exit 2. No linker, second cold build or numerical qualification ran.

An actual fixed-compiler isolation of all 65 functions in that unit narrowed the rejection to to_original_incoming_describe. A separate causal experiment changed only the repeated local binder names and caused both the isolated function and complete physical unit to compile successfully. The subsequent all-function census identified the same defect in 11 functions, including block parameters. All eleven isolated original bodies were actually rejected by the frozen compiler.

alpha.py now treats all block parameters and instruction results as function-wide binders, while replacements remain local to their original block. It rejects ambiguous same-block definitions, forward/free uses and cross-block free references. Complete inverse mappings restore every original byte. Typed call and branch interfaces are checked against the original aggregate and the 43 fixed runtime support declarations.

## Completed source validation

- All 23 physical source units actually compiled with the original fixed compiler. Each output satisfied the existing complete x86-64 relocatable-object checks. Those objects are preflight evidence and are not reused by a cold build.
- The original parser, partition and 16-parameter restriction remain unchanged; the original 17-parameter rejection remains.
- The complete 822-file source admission recovered the original canonical 800-function source.
- All 61 new complete-source corruptions were rejected by both production checks: 122 refusals. The original inherited 396/792 controls are retained in the new cold chain, with the inherited 111-control execution occurring once.
- An independent review checked all 1,119 functions, all entry formals, all 12 renames and complete call/branch/literal/attribute/order equivalence. Its seven negative controls passed.
- The original1092 producer and independent pure reader completed source binding, their whole immediate-parent inverses and all 57 original controls.
- Mish completed its whole original qualifier/reader inverse, all 27 original source controls and 11 additional immediate-parent inverse refusals. Its original 2,632 cases, 26 lifecycle cases and forward-allocation refusal remain unchanged.

The earlier preflight/review harness failures are retained alongside their corrected runs. They are not counted as successful native runs.

## Runtime boundary

The sole corrected cold job is 1a2615b1f54-10ced-552c. At preparation of this source publication, it was still running the complete inherited source-control chain. This package does not claim two-cold, linked-runtime or numerical PASS for the corrected candidate.

Every dependent numerical gate requires the original authoritative successful terminal, the exact source and project contracts, both complete build receipts and the same complete ELF identity. The Mish dependency is 1a2617124b6-10ced-55a8. Original1092 and its pure reader use explicit new source contracts; a source-only null native hash is never admitted as an actual image.

## Evidence

Small original reports and raw terminals are in evidence/source-only-v1. The separate complete archive contains the original failed cold build, every isolation/causal compiler input and output, all preflight attempts, the independent review, the complete source closure, all 61 original compressed mutants and both qualification source-binding records. Its catalog binds each original regular file by complete bytes, SHA-256 and mode; an extra MANIFEST.json inside the tar records that catalog. Archive transport and Git publication are reported independently.

These results do not close the full PyTorch rewrite contract and do not replace the default canonical800 runtime.
