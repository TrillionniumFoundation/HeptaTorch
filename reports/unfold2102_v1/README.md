# Native unfold and parent layout regression

The 2,102-function, 38-unit HIA CPU program adds a real sliding-window view
to the 2,096-function parent. It preserves storage, offset and the shared
Version without copying data. See the implementation and protocol under
`tools/current_runtime/rankn_unfold_v1`.

| Actual same-image gate | Result | Frames | Complete Owner observations |
| --- | --- | ---: | ---: |
| Complete unfold population and controls | 1,800 cases: 1,242 success, 558 argument refusals | 12,357 | 11,035 |
| Inherited expand matrix and controls | 138 cases | 946 | 999 |
| Expand/repeat integration | 36 cases | 325 | 180 |
| Repeat protocol, AD, dimension and actual allocation controls | All pass | 370 | 593 |
| **Total** | **All four gates pass** | **13,998** | **12,807** |

Unfold covers six CPU dtypes, input ranks 0 through 63, scalar and empty
tensors, zero-size windows, negative axis notation, retained views, raw Bool
and NaN representations, alias mutation, release and Owner rollback. Five
separate representation controls are recorded without calling them Torch
errors. The 1,800 frozen recipes contain no representation-domain refusals.

The inherited repeat controls include six real allocation failures and six
successful smaller copies in the same children. These do not claim a
separate unfold allocation-failure experiment.

The full receipts are bound by `local-validation.json` to source SHA256
`ba5b32843df5d62b846b7f34de3d43f311bfa5511561d4ba0dea222b543d50ae`
and ELF SHA256
`2ecb889eba65eaac72a1bbd371130d692aec9835792e7f29691fd183b12ec060`
(8,065,024 bytes). Local expectations are analytic; fresh Torch has not run.
The supplied official-wheel collector and reader require actual observations
before a differential result can be claimed.

The earlier 2,004-case repeat and 44-child typed-chain passes remain bound to
the 2,096 image; they are not new executions here. Unfold gradients, full
automatic differentiation and whole-PyTorch contracts remain separate work.
The default runtime and complete-contract closure counters are unchanged.
