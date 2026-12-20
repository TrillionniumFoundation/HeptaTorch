# Native Tensor.square SOURCE component

This component adds Tensor.square() and Runtime._square() to the exact frozen Div candidate. Reference, consumer, contract and workflow integration remain pending. Div publication is null until the publisher supplies its actual commit.

## Native implementation

The complete existing route is public request 3, operation 16, F32 rank 0 through 4, through the original unary selectors to opt_in_square_f32. It creates graph kind 51. Forward computes the original mulf(x, x). Backward reaches opt_in_square_f32_backward and opt_in_square_f32_gradient_word through the original apply-node selectors and computes mulf(upstream, mulf(0x40000000, saved_input)) in that order.

The selected source is bound to 38 complete original modules, the full 64-unit plan, the original ABI and complete Owner source. The cut contains 234 complete functions and 289 direct call edges. Unexpanded callees are listed explicitly; this package does not claim a new complete transitive closure. HIA source, image, ABI and limits are unchanged.

The method uses the original lock, input validation, native request, adoption and failure cleanup pattern. It grants no matmul-operand or retained-gradient provenance. Canonical gradient getter, Saved input/version validation, accumulation, clear, release, close and finalizer code remain unchanged.

## Coverage

All 77 original direct methods across NativeError, Tensor and Runtime remain. The two new methods produce 79. The local _decode.pairs(items) function is checked independently and is not a class method.

All 64 Div cases, eight baseline cases, 32 host refusals and eight native refusal cases remain. Eight new cases cover scalar gradients, signed-zero inputs and upstream gradients, rank-two mixed upstream gradients, rank-three untracked results, rank-four finite rounding/subnormal/extreme values, empty tensors, clear/rebind with a held prior gradient, and backward after collection of a public intermediate. Three host refusals reject a closed receiver, an extra argument and an out keyword.

Totals are 72 cases, 945 actions, 512 captures, 176 grad actions, 75 same_grad actions, 82 backward actions, 35 host refusals and eight native refusals. Captures comprise 510 action captures and two original lifetime captures. Numeric negative-zero tokens are 90 prior plus 12 new: 102. Added expected words use explicit little-endian binary32; actual bits are never normalized.

Finite fixture consistency is SOURCE evidence only. Native, Torch, lifecycle and nonfinite equivalence are not qualified. No Python arithmetic or gradient fallback is added.

## Replay

Load sources/replay.js as a function expression and inputs/replay.json. Call replayMain3908SquareComponent(packet, readBlobRawString, onEvent). The reader returns each complete original UTF8 string. The synchronous event callback returns undefined and should persist every complete_raw before comparison.

The completed fresh replay read 67 unique complete inputs, 16,207,603 bytes. It retained 233 loader checks and reproduced all outputs: 57 composition, 4,141 source and 974 preservation/finite-fixture checks. Its complete result is 139,578 bytes, SHA256 e94b2de73654b15695fad7a70384f297386d053fdda2f06e3fb07eb33d1163ae.

Read/check slots and dictionary key order are reserved before asynchronous reads. The completion control uses already read full source strings, reverses all 16 resolution batches and reproduces the same complete result without sorting or dropping checks. Its 93 checks are stored separately.

Composition and source-cut results each have two ordered UTF8 pieces, at most 800,000 bytes. Manifests bind contiguous offsets, complete pieces and whole SHA256/Git identities. Whole aggregate Git identities are computed; no aggregate blob creation is claimed.

## Preserved failure and boundary

The first reviewer expected the nested helper parameter pairs; the unchanged parameter is items. Its full program, error and traceback remain. The one-expression correction has complete before/after and inverses. Candidate API, profile and fixture never changed. The failed function did not return its partial check array; no lost partial output is invented.

No Python/native/Torch process, actual log, archive, data payload or receiver START was executed or read. No refs were written. Candidates are stored only beneath this report namespace until complete integration is reviewed.
