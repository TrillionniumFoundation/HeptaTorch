# Native strided external gradients and inherited limits

The HIA successor accepts the physically strided Half and BFloat16 incoming gradients covered by its complete input geometry validator. It routes the single-zero-axis VJP using actual reduced strides and nonreduced-axis coalescing. Three parent functions change; seven complete functions are added, including three preserved parent bodies. The exact 2815 parent is recovered byte for byte by the source inverse. Internal gradient ownership and output binding checks are unchanged.

The new cold build has source SHA256 `606aae8a045e2e081916cbdbbed7e78c42bf9beb4578a66d4bdffbd648a723d3` and native SHA256 `36db8fdc8f08e2f9377061a62cc24863ff89cc076653f3884365bbf22817aed4`. All 54 objects and 55 actual compiler/linker processes completed without reuse. Each native gate binds the whole original cold reader and all 14 inputs before and after execution.

| Actual population on this exact executable | Result | Frames | Complete Owner observations |
|---|---:|---:|---:|
| New finite strided seeds, 72 cases / 216 backward calls | PASS | 3,096 | 11,448 |
| Original large-view boundary40 / 120 backward calls | PASS | 1,280 | 4,360 |
| Exact 262,144 and 262,145 element limits, both dtypes | PASS | 26 | 62 |
| Saved Owner original4 + original17 rejection controls + new10 history controls | PASS | 58 | 144 |

The overlimit cases use legal per-axis dimensions `[1,4033,65]`: view creation succeeds, clone returns status7, and the complete Owner state is unchanged. The admitted endpoint checks every copied byte and all eight final tables. Saved Owner checks include actual nonempty Saved rows, 53 transitions, 105 original predicates, and 3,495,120 rollback bytes.

The separate special48 population remains a failing gate. The first NaN payload case exposes horizontal reduction operand priority. The sum_nan2822_v1 successor corrects that path and completes 21 cases before a distinct outer-vector tail mismatch. Both complete failed captures are retained. No NaN normalization or comparison tolerance was introduced.

The recovered source and rebuilt ELF match the earlier cloud observation exactly. Lost pre-reset raw captures are not substituted for new evidence: this directory records the fresh actual gates, with separate Library receipts for complete originals. The fixed Torch references check three complete loaded official members; they do not satisfy the independent complete private-environment/96 gate. The default runtime and full PyTorch acceptance remain separate open work.
