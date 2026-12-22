# R8: view audit and native activation repair

This revision connects the R8 HIA source to the native activation, public Tensor frontend, execution declarations and their workflows. The complete PyTorch rewrite remains **HOLD**. The 4,005-function source count describes this CPU runtime candidate; it is not a count of fully qualified upstream operators.

## Runtime changes

The view audit now completes its node and Saved-state inspection before resetting the scratch state that the inspection reads. The authored change is in unit 53. The R7 Parameter repair in unit 54 and the other 63 units are retained.

The fresh and workspace activation implementations now bind the actual R8 SOURCE byte length and digest. The previous standalone run reached its real configuration binder and rejected the old R5 identity still embedded there, before compilation began. This revision updates both binders and exercises their real input paths in new positive and negative controls.

The public Tensor source specification, source admission, optimizer admission, core identity successor, original execution contract, typed binding, reductions, scalar, Saved, view, Sub12, Sub18 and MSE binary declarations all point to the same successor. The combined native workflow, standalone native workflow and public SOURCE workflow use those exact artifacts.

## Verification before publication

All 205 files in the publication plan were read in full and checked against their actual Git blob identities and current branch predecessors. There are 188 mutations and 17 unchanged files. The complete workflow return was reconstructed from its three physical parts and matched all 1,412,495 bytes.

The SOURCE-derived checks include 417 component assertions in nine groups, actual-binder peer review, complete public and declaration replays, and 2,750 workflow successor checks. Original numerical populations, expected comparisons, timeout settings and failure semantics are retained. These checks establish the exact successor construction; actual R8 CPython, compiler and native runs are still required.

The combined workflow retains its 64 steps, the public SOURCE workflow its 10 steps, and the eager 24-path checkout. Its SOURCE archive covers 422 paths, with all 387 prior paths retained; requested archive roots total 432.

## Actual CI evidence retained

- [R7 standalone run](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50993774404) failed at the real activation configuration binder. Its complete original log is retained under `continuation/view_audit_scratch_v1/actual-r7-standalone-5db88c2/`.
- [Independent scalar run](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50994079693) succeeded on commit `e678a116986783be09f81fadb8bd09ea65003665`. Two cold builds each executed 55 low-level native cases, with 82 exact reference comparisons in total. Its complete original log and replayable analysis are under `continuation/view_audit_scratch_v1/actual-r7-scalar-e678a11/`. This result belongs to the independent scalar runtime and does not qualify the R8 view runtime.
- The earlier combined run on `4add513c35e1c81c8e33bf430c328d158df23b91` has failures in the public, Saved, view and binary diagnostics. Those results belong to the earlier source and are not an execution of this revision.

## Reproduction and remaining work

The retained SOURCE snapshot is commit `5ed9b67544dba89ad9e84d7308ac5750a7c52e80`, tree `822d9a93e47af9c6a9ac30bc09fcdff3ceb891b3`. It is retained as an additional parent of this publication. The exact before/after files are recorded in `continuation/view_audit_scratch_v1/root-publication-v1/complete-publication-plan.json`.

Run the SOURCE, standalone native and combined workflows at the publication commit, inspect every required step, and retain the actual terminal outcomes. The next independent code increment rebases the permute implementation onto this source while preserving the Parameter and audit fixes.

The frozen full-acceptance ledger still requires all 2,590 native declarations, 688 derivative declarations and 17 complete subsystem contracts. This revision does not change that ledger or claim those contracts are closed.
