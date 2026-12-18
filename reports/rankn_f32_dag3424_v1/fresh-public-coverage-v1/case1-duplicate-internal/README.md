# Complete duplicate-internal F32 DAG public execution

The unchanged exact3424 HIA source executed `m=a@b; y=m@c; third=y@y` successfully. This fixture uses the same internal y as both matrix operands, requiring both derivative contributions to reach the same node. Full input and exact reference were frozen before execution.

Root independently reconstructed all58 complete Owner states and matched110 public commands,111 entry attempts,23 complete tensor captures and16 public rejections. Both backward cycles agree bit-for-bit with the separately verified exact finite reference; the second cycle follows explicit leaf-binding clear while old public gradient objects remain held and unchanged. Saved values survive the retained cycle and are released by the freeing cycle. Freed backward and all stale public-handle requests roll back the entire Owner;14 public references are released and the original empty-Owner check passes.

Use the unchanged common/root-review.js with coverageIndex1 and the complete input/report here. Its original full tensor, query, byte, lifetime and refusal checks remain intact; the full binding derivation is in common/root-review-derivation.json. Actual execution is the complete HIA source model; native application and Torch qualification remain separate.
