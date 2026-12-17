# F64 clone-chain source convergence

This directory preserves the exact whole-source identities and selected full-function comparisons observed between frozen 3061 and current 3125. It does not claim native or lifetime qualification on a new image.

`discovery.json` records the actual read-only results, strict alias candidates, the remaining work, and the Primary disconnect. `compare.py` is a new, unexecuted replay source that fixes both complete source identities and can emit all transitive function pins and complete declaration/callee inverses. It writes a new report only and does not mutate either source.

Thirteen missing old function names have a declaration-only whole-body match in 3125; two more have a complete declaration plus already-verified callee spelling inverse. A matching control-flow skeleton by itself is explicitly insufficient. The current Saved seed loop is preserved, including `f64seedstride_seed`; old clone constructor/VJP selection must not replace current matmul, SGD, typed outer release, or non-clone graph paths.

The subsequent implementation is to use the latest fixed 3131 parent after full provenance verification. The existing 2814 full-105 run continues under its original candidate and predicates. No new numeric producer was launched by this audit.
