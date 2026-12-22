# R9: public HIA permute and its execution path

This increment connects `Tensor.permute(*dims)` to the native HIA permute operation and its reverse-mode differentiation path. It integrates the current 4005-function source snapshot, the native build declarations, the installed public runtime, and the executable tests in one revision.

## User-visible behavior

The public entry accepts positional axes or one explicit list/tuple. The implemented profile covers rank 0 through 4 and the F32/F64 dtype codes 0 and 4. Negative dimensions are normalized by the native operation. A permutation preserves tensor storage, offset, version, and dtype while reordering the shape and stride metadata. The retained-gradient marker follows the resulting view so that F32 and F64 permute results enter the appropriate backward path.

The source changes touch the three HIA units 41, 54, and 55 and the public runtime. The runtime change consists of the public method, its native request/admission implementation, and the retained-gradient state needed by the resulting view.

## Fixed execution population

The independent population has 27 cases: 22 accepted cases and five rejected dimension sequences. It exercises scalar and rank-one inputs; rank-two through rank-four permutations; negative axes; empty shapes; existing noncontiguous and offset views; overlapping storage; chained permutations; clone and detach/copy paths; retained gradients; and repeated backward calls. F64 storage observations include signed zero, infinities, a NaN payload, and a subnormal.

Each population is scheduled against two freshly built native images and the pinned PyTorch reference. The coordinator requires 54 native/reference case comparisons. The worker records complete requests, responses, storage/shape/stride/offset/version observations, live resource counts, and complete failure tracebacks. Its fixed execution counts include 30 permute calls, four strided-view calls, one clone, 19 backward calls, and 24 gradient-retention calls.

## Integration and verification

The HIA source snapshot is commit `1ebef4628e0cc59b9d06803c79077cc79edc4188`. Its 13,330,061-byte aggregate has SHA-256 `d378a6a060a0589d8a3e1e11eef764611951dc55d9a7cc9dcf0e6de9ea2102a1`. The public and native contracts point to that exact source and to the actual implementation files.

The source checkers retain the complete earlier implementation and the exact edits needed to produce the current files. The functional runtime reconstruction and the subsequent source-identity updates are checked in both directions. The public declaration's 70 dependency entries and 26 production entries were independently resolved against the planned integration tree.

The existing 64-step combined native workflow and ten-step source workflow retain their earlier checks. The combined workflow adds the fixed permute execution, a complete PAX evidence archive, and its upload. The permute execution can still run after an earlier numerical gate fails, provided that the required public installation succeeded. The archive and upload also run after a permute failure.

The dedicated [Python source run](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/51010648422) at commit `97da4a80d5e6f5fab9f9fdc71fe357fd4a935f2a` completed successfully: all six source files compiled, and the 33 AST, fixed-plan, and interface checks passed. Native and PyTorch results for the integrated R9 image must be read from that image's subsequent actual CI execution.

## Evidence and remaining work

The complete source, native-consumer, public-runtime, workflow, and execution-declaration evidence is retained under `continuation/f64_permute_v1/`. Large complete returns are stored as ordered physical parts with explicit byte ranges and a whole-content digest.

The full rewrite remains governed by [the acceptance ledger](../compatibility/full-acceptance.json): 2,590 frozen native declarations, 688 derivative declarations, and 17 subsystem contracts. This increment supplies one concrete view/autograd path. The remaining frontend, dtype/layout, optimizer, serialization, accelerator, distributed, compiler/export, data, and packaging work continues under that ledger.
