# Focused independent source review: Tensor.abs on main3908

The reviewed component Ready is c54c17dde5d2d7630d88530fe0e5e4a92d94be5a, based on the complete Neg parent publication 536caffa5d1ca10e1e19f432e3444b4488d64042. This delivery changes no production file and grants no runtime qualification.

## Findings

No confirmed production blocker was found in the focused component scope. The exact five API edits recover the entire previous API. All 67 Tensor/Runtime method definitions, including both grad accessor definitions, remain identical; the unchanged NativeError constructor brings the all-class count to 68. The new definitions are Tensor.abs, Tensor.__abs__, and Runtime._abs.

The actual request is public3 operation26. The frozen F32 branch reaches opt_in_abs_f32 and records graph kind54 only for tracked output. The original HIA enforces contiguous storage and zero storage offset, with status7 refusal. The existing source, image, Owner, helper identities, request journal, gradient cache and cleanup methods remain unchanged.

The exact forward word operation clears the binary32 sign bit, so both input zero signs yield positive zero. For finite upstream gradients, the kind54 backward word operation keeps the upstream sign at zero input and xors the input sign for nonzero input. The original incoming_gadd first-marked path copies the contribution word directly; later accumulation uses the original addf. This review does not claim an actual observed signed-zero result.

Kind54 retains its input node and the original Saved Storage/Version records. The old release code remains in effect. Runtime._abs uses the existing lock, queued-release drain, Tensor ownership validation, result adoption, metadata validation and failure cleanup. It does not assign matmul/selected-grad provenance. The old retain_grad and matmul checks still refuse unsupported provenance.

## Complete fixture scope

The complete old40 case objects, including all number/string lexemes and signed zeros, remain exact. The old18 host boundaries and six native refusal actions are retained. The original eight baseline fixture is unchanged.

The eight new cases contain100 actions and57 captures. They cover scalar method/operator sharing, twelve-element signed-zero/upstream signs, a released neg intermediate, rank3 repeated retained-graph accumulation, rank4 untracked results, empty backward, multiplication with two leaf gradients, and abs after an already admitted retained matmul. Independent formulas reproduce all211 expected binary32 words. New gradient actions consist of11 tensors and7 None results. The only new retain_grad target is the original tracked matmul result. No abs result becomes a matmul operand or retain target.

The two untracked abs outputs read with grad=None add no tracked-unretained warning expectation. The later integration must keep the exact warning-fixed observer/reader policy, full original numerical/Owner/lifetime assertions and clean-stderr custody.

## Validation and limits

The focused reviewer completed588 SOURCE checks. A fresh remote replay read31 whole immutable blobs totaling3,722,315 bytes and completed91 replay checks. The full72,239-byte review result reproduced byte for byte. Twelve directly fetched complete original HIA modules bind57 complete selected function bodies at their original offsets. The component's selected source contains92 function bodies and explicitly leaves203 callees outside a complete dependency-closure claim.

No existing833/823 component suite was rerun. No Python, HIA, native, Torch, job log, artifact or archived payload was executed or read. Consumer, contract and workflow integration is outside this component peer. Actual native/Torch, lifecycle and zero-point agreement remain pending.

The peer's first local method scanner misclassified nested _decode.pairs and merged the grad getter/setter names. The entire failed reader source, failure, one exact scanner correction and full before/after are retained in reader-correction.json. Production was unchanged. The final scanner distinguishes class scope and repeated accessor definitions.

## Replay

Evaluate complete replay.js as a function expression and invoke replayAbsoluteValueFocusedPeer(packet, readBlobRawString). Use complete replay-input.json. The callback returns the whole UTF-8 Git blob for the requested SHA. Every source is checked against bytes, SHA256 and Git identity; the complete peer result must match the frozen expected text. This is only a JavaScript source and finite fixture review.

Root remains the only ref publisher.
