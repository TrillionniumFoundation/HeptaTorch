# Inactive rank-N Half/BFloat16 differentiable views

This source candidate extends the exact 1524-function parent with 18 HIA functions and 10 explicit call-site changes. The other 1514 parent functions are unchanged. The whole candidate contains 1542 internal functions; this is not a count of completed PyTorch operators.

## Behavior implemented in this candidate

Wire 165 creates rank-5 through rank-64 Half/BFloat16 views of strict gradient-requiring leaf tensors. Each differentiable view records the existing op44 graph edge, retains the original ViewInfo base hold, and shares Storage and Version with its base. Query and read validate live identity and refresh the saved view version. Release uses the existing graph collector. Action 5 produces an ordinary detached alias, which uses the existing non-AD route for later operations.

Existing wire 164 leaf behavior, scalar conversion, fill loops, dtype3 restrictions, graph audit, and gradient audit retain their original bodies. The changed admission and private-base call sites explicitly route the new descriptor domain.

## Verified so far

The complete 5,062,247-byte candidate and its 4,991,576-byte parent are included. All 17 recorded derivations were replayed and reversed, all 46 component files have actual Git objects with complete readback, and the root independently checked the 28 added or changed bodies for block-local definitions, types, call signatures, control-flow edges, and declared effects. That check passed and reproduced the preserved 14,725-byte report exactly. The original parser and partition report is preserved separately.

## Open execution gates

This candidate remains inactive. Its own remote SOURCE run, cold machine-code build, native lifetime checks, failed-command rollback checks through the original Owner transaction, and numerical qualification are not closed by these source checks. Interpreter observations are not used as native qualification in this publication. Typed numerical backward, nested or non-leaf differentiable views, and view creation under no_grad remain unsupported. Default activation and the upstream operator, derivative, and system completion counters remain unchanged.

## Files

`source-draft-v2/aggregate.hepta` is the complete candidate. `parent1524.hepta` is its exact parent. The complete before/after bodies, derivation, scope record, composition script, original failed composition script, parser checker, and narrow SSA checker are preserved for review. The frozen scope and original reports describe their state when created. To reproduce composition, copy the composition script and parent into a fresh directory before running it; its output files intentionally require absent destinations. The SSA checker accepts the source directory and a fresh output-report path.
