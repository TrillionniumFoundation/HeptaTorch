# Root single-member Tensor188 driver

This is a SOURCE-reviewed driver for one manually selected member in 2..187. It uses the published two-phase wrapper unchanged. The first input binds the actual member-1 checkpoint committed at ebcc35ac21d3659d73fae1b5d2d36515e492eca3 and its original post-publication proof published at 90cad3702d9a719155137e87017ef20da2ccec6c.

No member-2 read, ZIP/member decode, actual START, actual tool call, or ref mutation was performed by this source package. The old g16:244 invocation remains UNKNOWN. The driver contains no member-ordinal loop, retry, or automatic recovery. An outer scheduler is outside this review; no conclusion about an unimplemented scheduler is implied.

## Preparation and Root invocation

Read source-input.json and the complete fixed source manifest. Evaluate prepare.js and retain its function and returned prepared object in the same execution cell. A functions.store round-trip does not retain executable function properties; the preserved source-control setup failure documents this boundary.

For SOURCE review, keep driver_publication null. For an actual Root-authorized invocation, Root replaces only that input field with the commit which publishes these exact files. The static profile remains unchanged. Root must also bind the current expected head and tree and retain the returned driver object.

```js
const prepared = await prepareTensor188SingleMemberDriver(
  { ...fixedSourceInput, driver_publication: actualDriverPublication },
  readWholePinnedSource
);
const fn = prepared.open(
  explicitMemberInput, completeParentRaw, originalIndependentRootGORaw,
  rootEnvironment,
  {
    authorization: "ROOT_REVIEWED_TENSOR188_SINGLE_MEMBER_DRIVER_V1",
    driver_publication: actualDriverPublication
  }
);
let primary = { returned: false, thrown: false };
let completeLocal;
try {
  const value = await fn.run({ head: expectedHead, tree: expectedTree });
  primary = { returned: true, thrown: false, complete_original_return: value };
} catch (value) {
  primary = { returned: false, thrown: true, complete_original_throw: value };
}
// Preserve primary before any capture normalization or later storage.
try {
  completeLocal = fn.getLastInvocationCapture();
} catch (secondary) {
  // Keep primary intact and retain this separate secondary value.
}
```

This code is an invocation contract, not an instruction to run it during SOURCE review. Root is the only actual caller and ref writer. Keep fn and the primary values alive until the complete capture has been stored. The local capture includes live retained interfaces and capture instances; do not pass that whole interface object directly to a plain JSON serializer. Its original values and portable capture attempts are deliberately separate.

Use one prepared driver lifetime for each manual member when retaining final evidence. Drop its live session only after Root has stored the returned tail capture or the complete failure capture. The source cache may be reused. No repeated cumulative state-history arrays are added: state values are retained by original object reference and encoded as a shared graph.

## Ordered barriers

1. Entire Read START is published with verified readback and committed.
2. Original A runs exactly once. Its original return/throw and phase capture are retained before later IO.
3. A capture text, intent and newly scoped complete captured-container pieces are read back and committed.
4. Entire Publication START is published, read back and committed.
5. Original B runs exactly once. Its captured-container callback uses one complete io.read inside the original phase capture. External evidence IO elsewhere still uses captureEvidenceIO around the entire verified io.read or io.publish operation.
6. B capture, checkpoint, index and actual B-created member containers are committed.
7. The member-directory, commit and post-ref observations are selected from the complete original bounded-publisher events. That proof and the complete driver journal through the checkpoint are committed.
8. The original confirmCommittedCheckpoint consumer validates the exact parent. The original member is released, and Root receives the complete tail capture after the last commit.

The returned final tail capture is explicitly not claimed as already durable. It includes all IO through the last proof readback. Root must preserve it before dropping the retained driver. There is no self-referential claim that an evidence write contains its own future response.

## Immutable source boundaries

The original wrapper, Phase, batch receiver, ZIP reader, codec, original plan, member limits, canonical Base64 and all old guards remain byte-for-byte fixed. The publisher is bd99b1b38c8b248e9603256def81f1db52a5b2e9 and durable IO is 4e7c306761895df10954a0fd722e0bfe0b4bb1b6. Root descriptor-only Error capture is e701f520a583df6e67576fbc654cf6b31b95c6da. The original per-phase 4096-event limit remains unchanged. The new whole-driver journal separately bounds tools at 65536 events and state observations at 262144; each Root capture retains its original 256 MiB unique-string limit.

Successful large strings may be represented by exact already-read immutable text pins. The full typed packet is positively reconstructed and compared before that representation is saved. No raw successful body is omitted without its exact immutable identity. Failure returns and throws remain complete. The eight ZIP texts used for A capture factorization come only from that same A's complete observed GET returns; no payload read is added for factorization.

Any failure or UNKNOWN stops this driver. An unknown CREATE follows the unchanged IO's single read-only probe policy, then stops. No retry or old guard clearing occurs. A complete custom accessor refusal keeps the original value locally and does not invoke its getter.

## SOURCE verification

The final fresh replay read 74 whole immutable source/metadata objects, 5,751,586 bytes. It reproduced the entire 480,077-byte source-construction result and 26,477-byte deterministic NON_NATIVE projection. There are 12 pure-construction assertions, 12 end-to-end NON_NATIVE cases with 202 assertions, and eight complete forward/reverse source edits.

The NON_NATIVE runs use the actual fixed wrapper Runner, Phase, IO and bounded publisher with explicit synthetic bindings, synthetic A/B operations and fake Git tools. They validate orchestration and capture boundaries, not ZIP/member semantics or numerical qualification. Full author and fresh case outputs are saved in bounded pieces. Three fresh Error-bearing outputs have different stack text; the deterministic assertions are exactly equal and both complete versions remain available.

The initial fixture error, serialized-function source-control error, and initial B callback rejection are retained. The B correction is limited to its existing captured-container read while B is active; all other evidence IO remains outside phase execution.

No native, Torch or full public Tensor qualification is granted.
