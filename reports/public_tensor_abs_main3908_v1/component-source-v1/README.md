# Current3908 Tensor absolute-value component

This packet implements Tensor.abs(), Python abs(tensor), and Runtime._abs in the finalized Neg parent from commit 536caffa5d1ca10e1e19f432e3444b4488d64042. It is a component SOURCE packet. Its three distinct afterimages are not a standalone replacement for the active frontend: observation, pure readback, the warning-fixed reference, source lineage, contracts and workflow must be merged explicitly first.

## Implementation

The new Runtime method makes one native public3/operation26 request. Its lock, open check, release-queue drain, same-Owner live-handle validation, result adoption, metadata capture, and cleanup on a metadata exception exactly follow the existing neg method. All67 pre-existing complete methods remain byte-for-byte unchanged. No Python numerical or gradient implementation, cache change, matmul-operand admission, or new retain_grad target is introduced.

The actual F32 route is half_sign_previous_unary -> opt_in_abs_f32 -> opt_in_word_abs_f32. HIA retains its contiguous-storage and offset-zero check, refusing unsupported geometry with status7. The tracked result uses graph kind54, which reaches opt_in_abs_f32_backward through the original partial-apply chain. This is distinct from request operation26 and from neg's back_unary path. record_body saves the original input and retains the parent; the original Saved Storage/Version and node release operations remain intact.

For finite values, forward abs clears the input sign. At an input zero, the existing HIA gradient-word function returns a zero bearing the upstream gradient's sign. The fixtures use the mathematical zero subgradient and preserve the complete binary32 result bytes. They never normalize actual values or weaken signed-zero comparisons. Agreement with the private Torch reference and native execution remains HOLD. NaN/Inf source branches are preserved but are not numerically qualified by this finite fixture set.

## Fixed cases and SOURCE checks

All40 parent cases,18 parent host boundaries,6 native refusal actions, and the separate8 baseline cases are preserved. Eight new cases add100 actions and57 captures: method/operator agreement, both input zero signs with positive/negative/signed-zero upstream seeds, an explicitly released saved intermediate, repeated shared-branch accumulation, rank4 untracked values, empty backward, multiplication, and an existing retained matmul result with held-gradient clear/release. The resulting fixture has48 cases,608 actions,334 captures per side and20 host boundaries.

The finite dyadic fixture model passed823 checks,150 exact arithmetic operations and211 binary32 word comparisons. The component source reviewer passed833 checks. A fresh replay read40 distinct whole Git blobs totaling8,640,800 bytes and reproduced both complete reports and all afterimages byte-for-byte. These are hosted JavaScript SOURCE checks; Python, HIA, native and Torch were not executed.

The source selection contains92 complete original functions from21 complete original module identities,213,222 body bytes,42 forward-route edges,26 backward-route edges and the record chain. Its203 unexpanded callee names are listed explicitly. This is a selected interface and lifecycle source review, not a claim of full dependency closure or a new native-image qualification.

## Replay

Read fixed-inputs.json and replay.js completely. Instantiate the latter with new Function('return (' + raw + ');')() and call replayAbsoluteValueComponent(packet, readBlobRawString). The callback takes a complete40-character Git blob SHA and returns its whole original UTF-8 string. The loader checks Git SHA, byte count and SHA256 for every input, reconstructs both generators and all inverses, reads each selected original HIA module once, and returns the complete source/math reports. Compare the entire pretty JSON result plus newline with fresh-replay.json. It never reads a job log, archive or aggregate13MB HIA source, and performs no mutation or execution outside hosted JS.

The fixed input files and original plan occupy about4.24MB before parsing. Original HIA modules are read one at a time; their raw texts are not accumulated in the replay result. Peak host memory was not measured. All output files and existing beforeimages are immutable Git blobs. Root alone publishes refs and authorizes any later CI.
