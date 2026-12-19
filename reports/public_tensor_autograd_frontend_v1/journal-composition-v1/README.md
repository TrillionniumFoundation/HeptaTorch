# Autograd and journal V2 source composition

This candidate updates the existing public_tensor_autograd_frontend_v1 namespace. It composes the complete published autograd Runtime from 678e71afb9641dcda514ef0b2adf306ca6833583 with the complete journal V2 Runtime from 9b6224e9fe448fe688b19701ba008fab74f8db56.

## What is preserved

The complete original Session implementation and HIA Owner source/ABI remain unchanged. All eight baseline cases and sixteen autograd cases, observations, numerical/reference comparisons, process/resource limits, and execution commands remain unchanged. The workflow still has 57 steps; only step 14's complete source pin dictionary changes. Twenty-one of the original 31 production files are byte-identical. Ten existing files change and the exact published journal module is added, giving 32 production files.

The composed Runtime retains the original autograd Tensor class and numerical/protocol methods. Its journal methods retain the complete V2 initialization, request, close, cleanup-note, short-write, and failure behavior. The Runtime is 37,951 UTF-8 bytes with SHA256 75f826d30f9d7279cdb99c5b5fd9215d9ae3d0f4a5644c700d43eba67252e64c.

Both pure readers use the complete published journal replay function. Each rereads the original append-only journal, admission, constant-size state, and final seal; verifies complete event reconstruction and byte/hash chain; and compares the complete final request-event array before applying the original native predicates. The four added journal custody files supplement the original seven facts.

## Complete derivation and recovery

core-composition.json contains both complete Runtime edit orders and inverses, the original two derivation ledgers, complete profile edits, and exact final sources. The orders journal-then-autograd and autograd-then-journal produce identical whole Runtime bytes. Complete inverse application restores both parents.

assembly-input.json and assemble.js reconstruct all 32 files and complete per-file identities. complete-result.index.json references four contiguous whole UTF-8 parts of the 3,360,490-byte result (SHA256 543fd874134ee0950c86582b37725558371605849e02d1be674a21e60f880379). This result includes every production file and each explicit edit/inverse.

complete-replay.js exposes:
```javascript
const replay = new Function("return (" + completeReplaySource + ");")();
const result = await replay(JSON.parse(completeReplayInputs), readBlob);
```
readBlob must return the complete original UTF-8 blob for the supplied Git SHA. No executable product code is invoked by this replay. Compare JSON.stringify(result, null, 2) + "\n" to author-complete-replay.json.

The actual hosted replay read 42 unique whole blobs, checked 43 input identities, reproduced the 494 core and 535 assembly checks, matched the entire 3,360,490-byte derived result, and independently matched all 32 production files. published-parent-binding.json records seven complete file reads at the two exact publication commits.

## Preserved review failures

The first source reviewer incorrectly expected two cleanup-note labels. Its complete input, original program, and actual failure are preserved. Only those two reviewer assertions were corrected; no product code was changed to satisfy them. A separate read-only workflow inspection attempted JSON parsing of an original multiline Python dictionary. Its failure and narrowed inspection are also preserved. These are source-review failures, not native execution results.

## Qualification boundary

This package is SOURCE_ONLY. No Python, HIA, native binary, or Torch was executed for this composition. No prior image PASS is transferred. The original full CI must execute these exact 32 files and retain all original reports before any new runtime qualification. No refs were modified and no workflow was dispatched by this author.
