# Complete short32 failure payload host receiver

This isolated host profile receives the exact output of `tools/explicit2492_short32_failure_recovery_v1/`. It preserves the original failed short32 experiment. It runs no archived Python, linker, application, native model or Torch.

## Fixed scope

The original experiment is run 50172778620, job 154724932156, head b933045b02e93bc09a26dbc08f3cf6e552777d4a. Its authenticated ZIP/TAR identities, all 55 archived source pins and the required whole files remain in the unchanged Python contract. The new profile is `short32FailureV1`; none of the old host profiles is modified.

The preparation plan is one flat, complete file stream. Parts contain at most 1 MiB, the original limit is 256 parts / 256 MiB, and each binary export retains the original 16 KiB base64 chunks and 2 MiB encoded-member bound. The original 17 plan fields, exact 23 part-chunk fields, 7 production file identities, 7-input source gate, full source proof and all five critical original process streams are checked.

The parser changes only the parsing view of an exact timestamp-prefixed carrier BOM, using the unchanged already reviewed parser. All official raw log identities and all payload bytes retain the original text, BOMs, newlines and binary data.

## Loading

Evaluate the complete pinned `load.js` and call:

```js
const api = await load(readText, {verifyControls: false});
```

`readText(path)` must return the entire source text at the fixed immutable revision or blob mapping. The loader verifies every complete source and rereads it after construction. It replays the complete transport forward transformation and both inverses and compares all 13 preserved complete helper bodies.

For a finite source-control replay, additionally provide `readOriginalText(path, ref)` and set `verifyControls: true`. That callback reads the complete original 55 source files at the fixed failed experiment head. The recorded 7 positive / 85 rejection controls use synthetic official metadata and a synthetic 97-file, 6-part payload containing those exact source files. They are source controls, not receipt of the actual failed artifact.

## Receiving the actual preparation

The known receiving run is 50185816846, attempt 1, head 8a6b324071d96f02d7ca21ee087625027090975c, preparation job 154770154369. It was queued at the parent handoff. This package has received no actual preparation or part payload. The exact nine preparation and nine part step names are retained in `actual-input-template.json`; the actual matrix job names are deliberately unspecified.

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

A successful preparation job is required even when the aggregate run API is queued, in progress or completed with a different job failure. The exact run, attempt, head, workflow, source pins, step sequence, primary/retry upload branch and artifact identity remain mandatory. A preparation result verifies the complete manifest and five exported critical streams; it does not claim receipt of the whole payload.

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

## Qualification boundary

All original failed-run and failed-job conclusions remain failures. Reading complete stderr/stdout may establish a specific diagnostic; neither a successful receive nor the finite synthetic controls establish compiler, native, Torch, application or full PyTorch qualification. The current public status is HOLD.
