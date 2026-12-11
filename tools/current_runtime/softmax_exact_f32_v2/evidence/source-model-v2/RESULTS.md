# Exact F32 Softmax 1247: source and model evidence

This increment publishes 91 complete production files: 34 in softmax_exact_f32_v2 and 57 in its strict serialized protocol parent. The candidate is 241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6, with 1247 complete functions. It has no native qualification in this publication.

## Actual results on the same source

| Model | Complete fixed scope | Actual result |
|---|---|---|
| Geometry and protocol | Five geometries; 205 full HIA frames with metadata, complete Owner and owned-reference checks | PASS |
| Saved and lifetime | 40 Saved-alias cases plus 110 lifecycle cases | PASS |
| Forward matrix | 1576 ordered cases: 1440 successful forwards and 136 exact dimension refusals | PASS |
| Axis semantics | 36 cases plus one actual wrong-branch semantic refusal | PASS |

The 1576 entry is a forward and refusal matrix, not a complete backward matrix. The four reports, actual H terminals and complete stdout/stderr are published. Their 69 enumerated original input files are archived. HIA interpreter results remain separate from native ELF execution.

## Implementation scope

Wire 140 mode 0 avoids graph history while preserving input requires_grad; mode 1 follows the ordinary operation. Wire 141 supports only the recorded same-canonical-edge domain, returns correctly owned seed aliases and does not accumulate public .grad. It does not implement the full torch.autograd.grad API. Saved geometry comes from the actual saved/private source.

The mathematical layer changes four complete bodies and adds 14 private helpers. Original global add/sub/mul/div/exp helpers and LogSoftmax operation 21 remain unchanged. This is an actual mathematical change to admitted Softmax/Softmin paths; complete before/after bodies and normalization inverses are retained.

Last-axis selection uses normalized axis + 1 == effective rank. Reductions, invalid cases and NaN operand order are bound to fixed official source and the physically checked AVX2 library. Full-vector and partial-tail multiply operands differ in that image. The bounded matrices do not claim every possible float or NaN-payload combination.

## Source evidence

The strict 1233 parent whole-800 seal completed in job 8ed8; its proof and input manifest are archived. Current local controls actually passed 46 damaged sources, 92 production refusals and 32 separate receipt refusals.

This increment does not include the terminal of candidate SOURCE job 1a2654939e4-10ced-9428, a cold build or a native result. Combined cold must execute 1030 variants/2060 production refusals: 861 + 65 + 58 + 46, with original 111 exactly once. All original budgets remain explicit.

## Preserved failures

Original 8bfd and 8c90 parser failures include complete launch identities, terminals and streams. The serialization correction removes 16 inter-function line feeds, has a complete inverse, and preserves all 1233 function bodies. Short job suffixes are not unique identities.

Installer 93b4 failed before new production writes on the __debug__and lexical typo. The failed source and full inverse to successful 93d0 are retained. Observer failure 911d used the wrong Softmax wire. The earlier 1576 report's 418 failures include 136 observer status mismatches and 282 mathematical word mismatches; they are not all labeled HIA defects. Original expectations and strict comparisons are unchanged.

## Archive boundary

complete-members.json enumerates every selected original by path, size, physical mode and SHA256. archive-index.json binds ordered deterministic CAS parts. restore.py verifies the exact member census and restores every selected original; the packager compares all restored bytes and modes with the unchanged originals.

The archive includes complete production, enumerated model inputs/reports, source inverses, parser/installer evidence and parent seal proof/manifest. It does NOT include all per-case output directories or every historic parent-800 snapshot. Their physical roots are explicit in scope.json; no upload or complete-run archive claim is made for them. The 440280512-byte official Torch library and existing pinned repository ancestors remain external dependencies.

Packaging restarts no numerical run, source qualification, compiler or native process. Root alone owns commits and refs.
