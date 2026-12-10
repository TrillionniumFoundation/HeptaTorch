# SELU F32 source and strict reference results

## Completed

The source preparation job `1a2600153b7-10ced-3b89` exited 0 with complete stdout/stderr. It verified the entire source inverse to original800 and rejected all 40 locally corrupted candidates through both production readers (80 refusals). The source seal subprocess took 162.5001759189181 seconds.

A separate static HIA check verified 39 native calls, the entry/block argument types, every block edge, and SSA name scopes across all six added functions. It exited 0. This is a static check, not compilation or numerical execution.

The strict reference-only probe `1a25ffbe456-10ced-3b20` exited 0 with complete output and no stderr. Its complete report is 8,908,248 bytes with SHA256 `50aa03111fd7b170aee8bd37353cba2334bbf037757a13c39052d7e812689560`. The reference was PyTorch `2.15.0+cpu`, build commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, fixed CPython 3.12, AVX2 selection and one thread. All original provenance and before/after installed-member custody checks passed.

The code is derived from the pinned upstream commit `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`. The source preflight verified the complete Git blob identity and SHA256 of all three copied upstream CPU/native files.

## Not yet measured

No SELU candidate ELF has been built or executed. No native numerical, lifecycle, resource or pure physical replay result is claimed for this candidate. The standalone source-control entry retains all 111 parent controls, but this preparation job executed only the 40 new controls. The shared successor will rerun the parent controls once and execute every component gate on its actual new image.

The full PyTorch rewrite remains incomplete.

## Physical locations

Source-only outputs remain at:

`/home/qq/heptatorch-work/20261210-96be4b2d/selu-source-v1`

The exact HIA source and full original800 proof are in `sealed-v1/aggregate.hepta` and `sealed-v1/aggregate.source-proof.json`. Source snapshots, the coordinator report, the static check, and complete seal logs remain beside them.

The successful reference-only output is:

`/home/qq/heptatorch-work/20261210-96be4b2d/selu-reference-probe-v4`

The earlier observer failure retains its original output at `selu-reference-probe-v3`. The syntax failure and the retired unobserved launch are preserved in `evidence/source-audit-v1`. The retirement receipt explicitly leaves historical effects unknown; the original request was not replayed.

Source, reference, and archive manifests distinguish complete published byte containers from external reference installations. A source or report archive is not an executed native qualification.
