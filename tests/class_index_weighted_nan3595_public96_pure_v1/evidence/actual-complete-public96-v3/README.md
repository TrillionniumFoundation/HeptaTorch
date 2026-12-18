# Actual complete public weighted CE/NLL96 qualification

The corrected source 8f5728 / native 927d5f / paired c053ce completed all 96 original cases, 192 backward cycles, 1,602 public tensor snapshots, 19,224 exact fields and all 5,298 request/response frames. Both original and replayed comparisons are complete and byte identical, with empty difference/failure lists. No numerical tolerance, NaN normalization, signed-zero normalization, new reference or child-process-memory access was used.

Actual native job is 627d; final pure job is 632e. The entire final report and its deterministic gzip were read back, independently decoded with full CRC32/ISIZE/EOF checks, and rehashed. The official same exact request reconciliation returned reused=true, retried_launch=false and the original succeeded job. It did not launch a second workload.

The earlier mathematically successful 62c5 report had two unused stale job annotations. Its actual result remains preserved. This final pure replay corrects those annotations and retains the original cases, source, native, paired build, reference and all comparisons. The intervening unknown 6311 and formal future fence remain in the previous publication; no historical success is inferred for it.

This is a public12-field mathematical qualification only. The earlier fourteen-field/Owner qualification remains open, and no qualification is transferred to the N-D draft or another image. Complete native/reference per-case archive transport is tracked separately from this full final-report readback.
