# F64 global mean first-order AD source candidate

This package adds bounded rank 0–4, at most 256-element F64 global mean differentiation through command `(4, 8, handle)`. The node uses history kind 8. It leaves the published noAD helper intact and derives three units from the current 4011 source.

The forward result has its own scalar Storage and Version. For nonempty input, backward divides the actual scalar seed by the parent count before broadcasting; empty backward performs no element write or division. Mean stores shape/count history, without a data SavedValue. The original Saved rules for upstream operations remain active. The held-node release whitelist adds kind 8 alongside the existing sum kind so an intermediate mean may remain alive through a downstream history edge after its public wrapper closes.

Six existing functions change by eight literal edits and one helper is added. The cumulative component retains previous retained-gradient and Version changes. Only units 49, 53 and 58 change relative to 4011; the other 61 units retain their complete identities. Counts become 4012 core definitions, 4040 native definitions, 4023 exports, 45404 direct calls and 31835 external calls.

## Reproduce the source construction

Load `derive-composition.js` and `fixed-composition-input.json` in a JavaScript host. Fetch every complete dependency listed by the input into `B`, keyed by its blob SHA. Provide `H.identity(raw)` returning the UTF-8 byte count, Git blob SHA and SHA256. Call `deriveF64MeanADComposition(I, B, H)`. Serialize with `JSON.stringify(result, null, 2) + '\n'`. The result must exactly match the two ordered parts listed in `complete-generation-return.json.parts-manifest.json`.

The saved-input replay ran 15,302 finite source checks. The complete returned data includes each output and complete unit inverses. `complete-function-forward-inverse.json` retains all six original/new function bodies and all eight literal inverses. Independent source reviews cover dispatch, record/release, exact composition and import ABI.

## Qualification boundary

No CPython, HIA compiler, native program or PyTorch executed for this package. No numerical equivalence is claimed. The forward summation still has the original sequential accumulation order, so fixed-PyTorch cancellation cases must remain visible in actual comparisons. Empty forward NaN payloads and all actual values must be retained. No branch ref, published consumer, old noAD test or comparator changes here. This package does not introduce a public `Tensor.mean` method; the separate actual suite uses the existing native command interface.
