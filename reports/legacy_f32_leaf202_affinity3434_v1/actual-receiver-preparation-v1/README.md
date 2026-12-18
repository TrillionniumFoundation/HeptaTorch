# Native3434 affinity actual receipt reader

Target: existing run 50366347646, workflow 459626003, immutable head 7dc9d95d44b0cbf24b24db2b1d40d42a2e878459. This code starts, retries, cancels and polls no workflow.

## Invocation

Load complete-reader-package.json. Instantiate `new Function('return (' + packet.complete_replay_loader + ');')()`, then await that function with `(packet, fetchBlobRawString)`. The returned `ready.receive(input)` accepts complete strings `runRaw`, `jobsRaw`, `artifactsRaw`, `logRaw` and `logCapture`.

`logCapture` records the actual retrieval: `{run:50366347646, head:'7dc9d95d44b0cbf24b24db2b1d40d42a2e878459', job:actualJobId, endpoint:officialJobLogsEndpoint, identity:wholeLogIdentity, complete_download:true}`. Do not mark an error or partial response complete. No job or artifact ID is invented. Preserve original metadata and logs beside every output.

## Exact scope

The loader verifies thirteen complete immutable dependencies and replays 135 source checks. Original source/native reviewers are retained through whole-source forward, global inverse and coordinate inverse ledgers. The strict shared JSON, UTF8, SHA, zlib and transport modules are unchanged. All four generic binary-population helper bodies and the twelve-field constants are extracted byte-for-byte from the published strict receiver.

Original exporter caps remain 1 MiB per raw member, 4 MiB encoded per complete export and 16,384 characters per chunk. Source success contains 21 complete streams; native success contains 61. Every binary-shaped row, exact field set, chunk, order, terminal, compressed/raw hash, base64/zlib EOF, Adler32 and UTF8 roundtrip is checked. Missing, oversized or malformed evidence remains incomplete. Complete failed-run reports can be received without a native PASS.

Three reviews bind original3434 composition/24 inputs/371 dependencies/35+11 typed gates/65 refusal/62 units/four Python children; actual frozen-affinity admission and its two additional processes; and both cold builds with 215 base + 29 repository + 11 local + contract inputs, all 124 objects, 126 children, original argv/environment/EOF/budgets/stack rules, 128 complete compared files and distinct output identities.

The reader does not receive the artifact ZIP or raw ELF/object bytes. Any later success qualifies complete original build receipts bound to original producers and validators, without claiming independent raw-ELF inspection. Source prediction 32,057 is not an observed relocation count. It executes no Python, HIA, native compiler/linker, application or Torch. Public qualification stays HOLD.

## Status

All 135 preparation checks passed. The unchanged source semantic reviewer separately passed actual source run50354130353 with 1,044 checks; this was published at a0e10ade61c910bc782bf556479f132689920d72 and is not transferred to the native run. Native terminal data remain pending.

The preserved WIP assumed contiguous official post-step numbers. Actual source metadata recorded 1..6,12,13. The final reader requires exact expected names/order/conclusions and positive unique increasing recorded ordinals. No native evidence was processed with the old assumption.
