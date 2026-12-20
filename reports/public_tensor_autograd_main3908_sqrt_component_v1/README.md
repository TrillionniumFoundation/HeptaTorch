# Native F32 Tensor.sqrt component — SOURCE only

This component adds Tensor.sqrt() and Runtime._sqrt() to the exact published Square parent 60f9b939a655307a00fe84bac2ac17e4fd583602. The four original production paths were read in full at that commit. The API, profile and shared fixture are complete reviewable candidates stored under candidate/. They have not been installed into the frontend consumer/contract/workflow layer by this packet.

The public call uses the original request (3, 11), returning the native F32 node kind 11. The Runtime method preserves the existing unary lock, pending-release drain, same-Runtime validation, adoption, complete public13 metadata check, and metadata-failure cleanup. All 79 old direct class methods are unchanged. The resulting 81 direct methods are NativeError 1, Tensor 36 and Runtime 44; the nested module-local _decode.pairs is separate.

## Original native behavior

The fixed full-body selection contains 279 original functions in 42 whole original modules. It preserves all 234 bodies from the Square selection and adds 45 source bodies. No HIA function is changed. This is a selected full-body proof, with all unexpanded callees explicitly listed, and does not claim a full transitive closure of all 3908 functions.

Forward follows the existing unary route into sqrtf, isqrt64 and packf. Both zero words are returned unchanged. Negative nonzero inputs, negative infinity and all NaN words take the original 0x7fc00000 branch; positive infinity is returned unchanged. These are source findings, without a claim about actual runtime or Torch NaN payload equivalence.

Backward preserves the exact original order divf(upstream, mulf(1073741824, rounded_output_word)). The output is saved at descriptor +296. Original parent-node retention, Saved Storage/Version ownership, mark_graph preflight, released-graph error 10, version error 6, invalid-Saved error 9, first incoming gradient write and later accumulation remain intact. The new result does not gain matmul-operand or retain-gradient eligibility.

## Complete fixture delta

Eight new cases add 91 actions, 46 captures and 15 gradient reads. They cover scalar and ranks 1–4, signed-zero forward, exact mixed seeds, a shared retained branch, subnormal and extreme finite inputs, an empty tensor, clear/rebind with an externally held gradient, and a forgotten intermediate public wrapper before backward. The new expected bytes are explicit little-endian binary32 hex.

The whole fixture is now 80 cases, 1036 actions, 558 captures and 191 gradient reads. All old 72 cases, the independent baseline eight, all eight native refusals, and all 35 old host refusals remain unchanged. Three precise host-language sqrt refusals are appended. All 102 old numeric -0.0 tokens and the 12 new tokens are retained; quoted text is excluded from that token census.

Zero-input backward and nonfinite actual observations are not covered by the new finite cases. Owner/lifetime execution, native/Torch equivalence and overall frontend qualification remain false.

## Reproduction

Load replay.js and replay-input.json by their Ready pins. The function signature is:

    replayMain3908SqrtComponent(inputRaw, inputPin, readRaw, U, G, options)

readRaw(pin) returns the entire frozen UTF-8 blob. U is the pinned identity helper; G(raw, U) is the pinned Git-blob identity helper. Their complete source locators are in the input. The optional reverse_batch_completion flag reverses batch launch order; verification and output slots always use fixed input ordinals.

The replay reads 79 complete SOURCE objects, 17,156,516 bytes, and recreates all complete source outputs. It compares the complete composition, source cut, additions, mathematical controls and component review. No archived code, Python, HIA/native application, Torch, payload, job log or ref operation is available.

Author results are 57 composition checks, 5030 source-selection checks, 150 bounded NON_NATIVE word controls, 1274 component checks and 358 fresh-loader checks. The remote fresh replay produced exactly the stored 293,289-byte replay-result.json. The word model is solely a bounded source-mathematics check and is never imported by the public API.

The complete composition and source-cut outputs use ordered parts of at most 800,000 bytes. Their manifests contain the full identities and offsets; the logical whole aggregates were not created and should not be fetched. All forward edits, whole beforeimages and inverse edits are retained.

A first replay script had an illegal strict directive with a default parameter. history/ preserves that entire unexecuted script, the exact parser error and the complete two-edit repair. No product candidate changed for that repair.

The final Ready explicitly leaves independent peer review and consumer integration pending. Root retains publication authority.
