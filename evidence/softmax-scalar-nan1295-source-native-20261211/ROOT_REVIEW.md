# Root review: scalar Softmax NaN correction, original 24 native cases

## Implemented HIA change

The 4,279,019-byte aggregate has SHA-256 1d8829c66f5945a55f1bb0067f8406b42a9b29490da28898f144bc84d30db0a0 and 1295 internal HIA functions. Only the complete back_softmax function changes: three calls in the scalar Softmax branch use the existing private exact multiplication/subtraction helpers. The other 1294 complete function bodies, global arithmetic, scalar LogSoftmax branch, and rank-positive dispatch are byte-identical. This preserves NaN sign/payload through scalar Softmin's Softmax-backward and Neg-backward path. The complete old function and whole aae68 parent source are reconstructed by byte inverses, and all three earlier composed parent sources are independently restored. Original parser/SSA/partition constraints remain intact.

Actual source job 1a266ccf915-10ced-a985 exited 0. Independent cold job 1a266ceb6df-10ced-a9a5 exited 0: all 26 new objects and one linker execution, no reused objects and unchanged original budgets, stack, ELF and payload ceilings. The actual ELF is 5615616 bytes, SHA-256 3bf2e9145c7a6aad90fb80644bab15c7671020bb9b7f3ac0a708be49ce4efcd9. This is one complete cold build, not a two-cold qualification.

## Actual bounded native result

Original scalar job 1a266d52491-10ced-a9ef completed with exit 0 and complete durable 448-byte stdout / empty stderr. All 24 original rank-zero Softmin cases were selected in original order from the unchanged complete 1576-case reference. The original gate.execute_main and native_session predicates were used without edits. Result: 24/24 cases, 36 successful backwards, 4 original dimension refusals, 188 complete captures, 86 audits and 206 exact raw words. There are 946 actual native frames (942 gate frames plus 4 public initialization frames), two bounded native processes and 461 complete Owner snapshots. Each process completed through the original capture.finish EOF checks. No reference or Torch process was rerun and no model result substitutes for native output.

The whole original reference custody, including all 1576 main / 110 alias / 40 lifecycle records, was checked before selection. Only the 24 scalar cases were executed by this successful job. That complete distinction is retained in the reports.

## Complete bytes and actual publication

The frozen packet contains 43 leaves: 12 production files and 31 evidence files. Root fully transported all 42 inline leaves and verified lengths, SHA-256, Git blob identities and modes. The archive is 3510124 bytes, SHA-256 2f445a43558a49073d33d4d686c8b785b636dc17e4c1b9edcd9eddcaa6559d95, with actual Git blob 7c836b0344df6f15eea7b20774506ddbfb5a3747 after all 79 encoded/raw chunks and both whole-file hashes were checked. The original actual API receipt is included.

The archive includes 759 complete original files (87966168 bytes), 652 complete CAS objects, all 26 compiler objects and ELF, all 946 native frames and 461 full Owner originals, complete fixed scalar reference rows, original controllers and actual source/cold/native authorities. All original bytes and physical modes were restored and compared before publication. It contains the source, cold-v1 and scalar-native-v1 frozen domains; later main-native-v2 is deliberately outside this archive. The parent aggregate and its source/compiler evidence were already published in c8836c8d3eb6f01a0ea37eaf9c165d0b36b32ef6; no recursively complete historical proof archive is claimed. The v1 packaging JSONL-decoder failure is preserved alongside the complete v2 correction and inverse; it did not change HIA, reference or native results.

## Known full-main failure disclosed separately

The subsequent attempt to execute every original main case, job 1a266d9b05a-10ced-aa2e, exited 1 with complete durable 396-byte stdout and 1517-byte stderr. Cases 0 through 98 passed, then case 99 (vector-7, special input, C seed layout) failed at the first leaf-gradient comparison. Root includes its complete failure report and original terminal/output authority as separate leaves, along with the full read-only comparison. All metadata matched; the seven F32 words differed in NaN signs/payloads. Its complete per-frame main run is not claimed as part of this scalar archive. No full-main, alias/lifecycle, pure replay or vector success is claimed for this source. A separate vector descendant is being developed and requires its own native validation.

The successful scalar scope must not be widened to the full Softmin operator or full PyTorch. Project counters remain 0/2590 native declarations, 0/688 derivatives and 0/17 system contracts; default800 remains unchanged. Root requires ordinary Git full-object readback after this ref update.
