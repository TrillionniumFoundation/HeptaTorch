# NLL original-control source capture readback

This is a new read-only source-transport reader. It does not run the extractor,
old qualifier, worker, comparator, SOURCE, Python, HIA, native image or Torch.
It does not access Actions, logs, archives or artifact APIs. Root supplies one
complete immutable capture of a new actual job.

## Current state

The reader and fixed-role template are prepared. Actual reader calls: **0**.
The template has `target: null` and is deliberately rejected by the read API.
No executable actual-entry binding has been created.

Root reported activation `e03a4288b4fdd7276c83c86701d320fe6b1fab89`,
run `51853250360`, attempt 1, completed/failure with zero jobs. That report is
recorded as unbound provenance, not a job/capture identity. No job id was invented.
The template now identifies the explicit one-field workflow successor
`0ba0609863773de62f279e6b30009f07be2e1741`. Its new actual activation/run/job
must be supplied separately. The output-root field changes from runner.temp
to github.workspace; all three full Python scripts remain unchanged.

## Authorities and original bytes

- Extractor: `7d8be693095585784894cda865c7fc4c21c0e504`.
- Extractor input: `b8deba55ba24f9116b17a9ef786a6c7baf81e40a`.
- Runtime roster: `d6cd00fbaa3410fec891f333615f83a61fc698aa`, exactly 62 source inputs.
- Whole decoder: `530240b2e16903718fa0d9f3b27ac82278c58690`.
- Gzip decoder: `004596938dc3331a1357e644cb56e78acadb3e8a`.
- Exact JSON codec: `d71afe3c33ec76534d196951a98409513fd7d636`.

The existing pure libraries are unchanged. No old CLOSED entry is called.
Controls remain complete original byte strings or binary-base64. PLAN.json and
CONTROL_SEMANTIC_LOCK.json are not parsed or JSON-written by this reader.

## Fixed return roles

Seven selected source files:

1. selected/SOURCE_METADATA.json
2. selected/QUALIFICATION_INDEX.json
3. selected/controls/PLAN.json
4. selected/controls/worker.py
5. selected/controls/comparator.py
6. selected/controls/CONTROL_SEMANTIC_LOCK.json
7. selected/EXTRACTION.json

Four diagnostic files are ADMISSION.json, SUPERVISION.json, extractor.stdout and
extractor.stderr under diagnostics/. The final role is TRANSPORT.json. All use
the existing OWNED_LEAF COMPLETE/PART framing with prefix nll-control-source/.

The original whole-file bound remains **2 MiB**, including the gzip encoded
identity. This source-only workflow has its own **8 MiB** total packet bound.
It does not change any cold-workflow limit. The reader authenticates complete
terminal parts before normalizing timestamp prefixes and then checks packet
order, part lengths, part hashes, gzip metadata, encoded identities and original
whole identities. The original encoded payload identity is checked without
re-encoding packet JSON.

All recorded modes include the extractor's full legal set: 0600, 0644, 0700,
0755. The full original metadata and qualification index determine the four
original source member paths. The reader does not invent those paths.

## Complete and incomplete outcomes

PASS_COMPLETE_SOURCE_ONLY_CONTROL_READBACK requires all seven original source
bodies, all four diagnostics and TRANSPORT. It checks the actual saved
supervision, exact 62 input descriptors and recorded physical facts, all
56 shard receipts, all three complete compressed/decompressed-stream receipts,
the complete metadata tables, original control identities and source-only flags.

A full terminal with no packet, absent TRANSPORT, or a partial final packet
returns INCOMPLETE_SOURCE_ONLY_CONTROL_READBACK with explicit per-role
availability. An oversize failure manifest alone is incomplete. Its declared
identities do not become reconstructed source bodies. Unsupported/malformed
packets are rejected, and INDEX_ONLY/MISSING cannot substitute for a source body.

If console return is incomplete, additional recovery requires a separately fixed
authority for this new source-only artifact. This reader has no artifact
download or fallback operation. It cannot retry a closed job or replay the old
252-case qualification.

## Physical and integer scope

The reader checks saved whole-file identities, recorded filesystem facts, modes
and before/after custody recorded by the source workflow. It does not inspect
the runner's live filesystem. Unsafe JSON integer lexemes remain exact; saved
physical integers are compared using BigInt. All source and control raw bytes
remain authoritative.

The decoder verifies the captured output bytes. It does not re-read or
decompress the original 56 Git shards, or verify skipped historical evidence
member bodies. The 62 input claims are matched against the fixed source roster
and original whole extraction receipt. No numeric or native qualification follows.

## API after a real job is fixed

The new factory has the API:

```js
const create = Function(readerRaw + ";return createNLLControlSourceReadback;")();
const reader = create(H);
const result = await reader.read(IO, fixedInputPin, rootCapturePin);
```

IO only needs `read(pin)`. H supplies the existing identity/digest/utf8
operations. Input and program must be externally fixed with all three identities.
A future new entry will embed those actual fixed pins; no placeholder entry is
published here. The target must specify repository, ref, real run/job/attempt,
head, workflow path, job name and root's registered capture prefix. It cannot use
a run id as a missing job id.

The returned raw_bodies retain every available complete byte body. A verified
identity does not imply that a corresponding Git blob has already been created.
Only root controls subsequent immutable publication and actual invocation.

## Static preparation and invocation registry

Author performed 64 source/metadata assertions and
syntax compilation without calling the factory or read method. There was no
fixture, XZ extraction, actual capture read, Python execution or old entry replay.
This is author review, not independent validation. Limited independent source
review remains pending.

Actual root invocation is separately pending. A completed actual call must be
recorded by root and must not be repeated as a CLOSED entry. This package changes
no refs or workflow activation.

## Representation bounds

Reader terminal storage is bounded to 32 MiB and 128 physical parts, each at most
400000 bytes. Packet payloads retain the fixed 2 MiB/8 MiB limits. Terminal and
framing lists are released after decoding; parsed JSON caches are cleared before
returning. These are explicit representation limits, not measured process RSS.
Actual return fit, runtime and full source result remain unmeasured.
