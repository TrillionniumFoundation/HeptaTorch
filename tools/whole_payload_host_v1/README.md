# Complete original binary payload transport

This helper receives authenticated complete job-log exports for the original case12 and short32 recovery routes. It preserves the original numerical failures. It does not execute Python, HIA, native images, Torch, or archived source.

## Interfaces

`receive.js` defines the pure factory `createWholePayloadReceiver(identity, codec, parseJSON)`. The complete dependency factory sources and their identities are in `dependencies.json`. Each dependency source can be evaluated with `new Function(source)()` in the hosted JavaScript runtime used for this review. The identity factory returns `identity`; the codec returns `decodeBase64`, `inflateZlib` and `ascii`; the lossless JSON factory returns a function with the exact `{value, stats}` result.

`receivePreparation` requires complete official run, successful job and artifact metadata; the immutable run/attempt/head binding; the entire original job log; and the fixed original source run/head/ZIP binding. It decodes the entire manifest and validates every part and file interval. It does not claim any original binary payload bytes have been received.

`receivePart` additionally requires the whole manifest and one exact index. It returns that entire binary interval as lowercase hex together with its full transport proof. Empty original files remain represented in the manifest. Typed arrays are temporary; stored binary data is hex.

`assemble` requires all declared parts from the same immutable receiving run and manifest. It validates every complete part again, joins the exact bundle, checks its full SHA256, and checks every complete original file interval and SHA256. It refuses to interpret an incomplete bundle.

## Exact original producer formats

| Original route | Base64 characters per chunk | Extra original chunk fields |
|---|---:|---|
| case12 | 65,536 | None |
| short32 | 16,384 | Per-chunk text SHA256 and the producer's true complete-zlib-roundtrip predicate |

Both profiles require exact chunk field populations, contiguous offsets, exact chunk sizes, complete base64 and DEFLATE extents, Adler32 and full compressed/raw SHA256. Neither producer format is silently rewritten as the other.

The run may ultimately fail while an individual preparation or part job succeeds. The receiver records the official overall conclusion and separately requires the selected job to have completed successfully. A successful interval does not change the overall run conclusion.

## Actual verification retained here

`verify_actual.js` defines `verifyActualPayloadReceiver(coreSource, dependencies, fixture)`. The exact physical inputs for the executed verification are indexed by `reports/typed3104_payload_parts_v1/actual50096396565/host-verification-inputs.json`. Construct the preparation and part arguments from those complete files, selecting the indexed job and artifact IDs.

The executed source reconstructs the complete 53,372-byte manifest and the complete 1,048,576-byte original part 1 from actual run 50096396565. Preparation job 154456135031 and part job 154466974683 succeeded; the whole run failed. All 16 declared corruption and missing-data controls reject for their intended reason. The retained hex file encodes exactly the original part bytes, without a newline.

Only one of the six original parts is available in this verification. The complete 5,916,036-byte original payload has not been reconstructed here, and no historical Owner field has been interpreted. This verification does not claim actual short32 delivery or any native/PyTorch qualification.
