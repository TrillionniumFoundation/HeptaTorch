# Complete short32 failure payload host receiver

This isolated host profile receives the exact output of `tools/explicit2492_short32_failure_recovery_v1/`. It preserves the original failed short32 experiment. It runs no archived Python, linker, application, native model or Torch.

## Fixed scope

The original experiment is run 50172778620, job 154724932156, head b933045b02e93bc09a26dbc08f3cf6e552777d4a. Its authenticated ZIP/TAR identities, all 55 archived source pins and the required whole files remain in the unchanged Python contract. The new profile is `short32FailureV1`; none of the old host profiles is modified.

The preparation plan is one flat, complete file stream. Parts contain at most 1 MiB, the original limit is 256 parts / 256 MiB, and each binary export retains the original 16 KiB base64 chunks and 2 MiB encoded-member bound. The original 17 plan fields, exact 23 part-chunk fields, 7 production file identities, 7-input source gate, full source proof, the original complete 21-field archive receipt, and all five critical original process streams are checked. The preparation has seven required binary streams: that receipt, five critical process streams and the whole payload plan. Unknown binary records remain errors.

The parser changes only the parsing view of an exact timestamp-prefixed carrier BOM, using the unchanged already reviewed parser. All official raw log identities and all payload bytes retain the original text, BOMs, newlines and binary data.

## Loading

Evaluate the complete pinned `load.js` and call:

```js
const api = await load(readText, {verifyControls: false});
```

`readText(path)` must return the entire source text at the fixed immutable revision or blob mapping. The loader verifies every complete source and rereads it after construction. It replays the complete transport forward transformation and both inverses and compares all 13 preserved complete helper bodies.

For a finite source-control replay, additionally provide `readOriginalText(path, ref)` and set `verifyControls: true`. That callback reads the complete original 55 source files at the fixed failed experiment head. The current production control report contains 3 positive controls and 53 refusals using the complete actual preparation input and explicitly synthetic corrupted versions of it. The independently reproduced same-length receipt-key reorder is rejected even after its plan identity is rebound. These controls receive no complete payload parts. The original 8 positive / 106 rejection controls over a synthetic 97-file, 6-part stream are preserved in `host-generic-layer-controls-before-strict-receipt.json` with their exact earlier transport and control sources. They are historical generic-layer evidence; they were not rerun against the current strict production profile. Part receiving, whole-stream assembly, cross-part and empty-file extraction, and provider-collision fixture paths were not rerun in this correction. Their complete production helper bodies remain unchanged.

## Receiving the actual preparation

The known receiving run is 50185816846, attempt 1, head 8a6b324071d96f02d7ca21ee087625027090975c, preparation job 154770154369. The actual preparation job completed successfully. The repaired host has now admitted its entire 63,093-byte official log, the whole 1,947-byte original archive receipt, the complete 40,999-byte payload plan and all five exported critical files. No complete part or whole payload has been received by this source package. The exact nine preparation and nine part step names are retained in `actual-input-template.json`; the actual matrix job names are deliberately unspecified.

Pass complete original official inputs, parsed with `api.parseJSON(raw).value`:

```js
const preparation = {
  profile: "short32FailureV1",
  contractRaw: api.contractRaw,
  binding: {run: 50185816846, attempt: 1,
    head: "8a6b324071d96f02d7ca21ee087625027090975c", job: 154770154369},
  run: api.parseJSON(completeRunRaw).value,
  job: api.parseJSON(completePreparationJobRaw).value,
  artifact: api.parseJSON(completePreparationArtifactRaw).value,
  log: completePreparationLogRaw
};
const received = api.transport.receivePreparation(preparation);
```

A successful preparation job is required even when the aggregate run API is queued, in progress or completed with a different job failure. The exact run, attempt, head, workflow, source pins, step sequence, primary/retry upload branch and artifact identity remain mandatory. A preparation result verifies the complete manifest, the full 21-field original archive receipt and five exported critical streams; it does not claim receipt of the whole payload. The receipt's five fixed stdout fields agree with the unchanged Python contract, and its original manifest/checksum identities agree with the complete payload plan. Its complete file count, 35,338, is bound to the separately pinned full original receipt. The decoded receipt must also match that independently fixed complete identity: exactly 1,947 bytes with SHA256 `821699ffd9f7bf505b492a77ad0e6eec340ec2380bc1ab4122a1d0a33d4a93d4`. Rebinding a different receipt into a different plan is rejected. The production profile has no receipt override or synthetic-fixture mode. The whole original archive manifest bytes and TAR are still not received by this call. Producer order is checked from both source gates through the receipt, five critical streams, plan, preparation summary and finalized upload.

## Complete parts and files

For each part, `getPart(index)` must return the original complete `receivePart` input: profile, contractRaw, run, exact job, artifact, log, index, manifestRaw and binding. Bind `job` and `jobName` to the actual observed official job. The outer verified preparation is attached again by the receiver. Cached `{hex, proof}` objects are rejected.

```js
const args = {
  profile: "short32FailureV1",
  contractRaw: api.contractRaw,
  binding: preparation.binding,
  preparation,
  manifestRaw: received.manifest.raw,
  getPart
};
const one = await api.transport.readCompleteFile({...args, path: exactManifestPath});
const rawBytes = api.transport.fromHex(one.hex);
const exactText = api.utf8.decode(rawBytes); // Only when the entire file is UTF-8.
const exactJSON = api.parseJSON(exactText); // Only for a complete JSON file.
```

These optional decoders preserve unsafe integer and decimal lexemes, reject duplicate JSON keys and reject malformed UTF-8. Do not decode a binary request, ELF or arbitrary stdout as text. The whole-file result expressly remains a partial-payload receipt.

For every selected file and the global EOF:

```js
const complete = await api.transport.assembleStream({
  ...args,
  extractPaths: received.manifest.value.files.map(file => file.path),
  onFile: async wholeFile => {
    await saveEveryOriginalByte(wholeFile.proof.path, wholeFile.hex, wholeFile.proof);
  }
});
```

The callback receives a complete, hashed file. Its receipt still says `whole_payload_received: false`; only the final successful assembly result claims all parts, all files and the complete global stream hash. A thrown callback aborts that final success. Retention and full remote readback of files saved by a caller remain the caller's responsibility.

An empty file still requires the entire verified original preparation. A cross-part file requires every complete covering part. No file name is omitted merely because a nested basename is `readback.json` or `payload-plan.json`; only the exact artifact-root self-index names are excluded by the original plan contract.

## Source correction and original evidence

The first host source omitted a binary receipt that the unchanged Python producer emits before validating the original archive. The actual successful preparation therefore triggered the host's undeclared-binary-record refusal. This revision declares and validates that required record while retaining strict population checks. The earlier peer statement that the preparation binary population was complete is withdrawn in `peer-host-preparation-population-withdrawal.json`; the original review remains preserved.

The new admission returns `archive_receipt` with the entire original JSON text, value and proof. It retains the actual original failure, including `KeyError: 'GITHUB_REPOSITORY'` in the supervised relink process. Diagnosing that separate runtime cause does not turn this transport correction into a successful relink.

## Qualification boundary

All original failed-run and failed-job conclusions remain failures. Reading complete stderr/stdout may establish a specific diagnostic; neither a successful receive nor the finite synthetic controls establish compiler, native, Torch, application or full PyTorch qualification. The current public status is HOLD.
