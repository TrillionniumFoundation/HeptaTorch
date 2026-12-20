# Status of the retained-gradient representation candidate

The immutable source-package-v1 subdirectory preserves an earlier hypothesis and its complete source deltas. That hypothesis is superseded. It is not the selected integrated runtime source.

The original 22-case lifecycle run on image ef5aa2d7a4f66e3b43148abed8f5d870d79185491109af5a9fea87536611c910 passed 6 cases. The subsequent representation-adapter candidate, image 35b770bf6d093a734382a8a73b30604bdc05d177174fead850b43acdbf572749, also passed only 6 of the same 22 cases. The two added scangrad_v1 helpers and changes to scanad3845_binding and gradient_get_public did not resolve those failures and were removed from the selected successor.

Actual native-state diagnosis instead identified two scan descriptor conditions: completed generic traversal leaves a legal epoch in field 168, and a live derived view retains its root through field 600. The previous basic predicate required both fields to remain zero. The epoch successor reached 15 of the unchanged 22 cases; the remaining view-count and input-mutation cases led to separate minimal source changes.

The exact recovered epoch and view-count function bodies and reversible edits are in ../f32_scan_generic_vjp_v1/recovered-lifecycle-source-v1. Its recovery-report.json explicitly lists historical raw states and large model reports lost during the executor reset. Preserved SDK observations are not substitutes for those missing originals. The recovered source package grants no native execution qualification; new integrated native runs remain necessary.

The input-mutation successor preserves the existing successful typed predicate path and sends its failed inline F32 case through the already existing complete scan-chain validator before the unchanged Saved/incoming/version metadata checks. It does not clear or bypass those checks.
