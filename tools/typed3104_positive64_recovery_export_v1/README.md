# Complete saved positive64 recovery export

This route reads the exact completed recovery artifact from recovery run **49990844909**, job **154093862157**, commit **5be92f1167a65f54e434521d22722fda000ce9e5**. Its only input artifact is **17089510164**, **451,344,048 bytes**, SHA-256 **74ed995377b75608e421b9038cc1252e7fb4eb77b04ae98061e35d2db63415f5**.

The original numerical run **49957146730**, job **153983070518**, remains **FAILURE**. Its last published progress was 2,944 of 3,104 cases and 184 of 194 sessions. The successful recovery established byte custody; it did not qualify that numerical run. The concrete child failure is not assumed here. The supported job-log tool returned “Transport closed” in this agent's single independent attempt. The cause of that transport failure is unknown.

## Complete archive and source boundaries

The exporter downloads the exact successful-recovery ZIP using the original read-only GitHub API transport. The bearer token is used only for the API request. The signed HTTPS storage request contains no API token and does not follow a second redirect. Full run, jobs, artifact-list, and artifact responses are retained with their exact byte identities.

Every byte of the ZIP is authenticated against the fixed length and SHA-256. All three ZIP members are read through CRC and EOF: the complete native-evidence.tar, manifest.json, and SHA256SUMS. Every TAR entry is checked in original order, including regular-file bytes and hashes, modes, owners, nanosecond timestamps, symbolic link text, prior hardlink targets, headers, padding, and complete trailing bytes. No archived file is imported or executed, and no links are followed.

The entire original recovery ZIP is retained in the export artifact. This includes all original selected source and failure bytes, complete Owner/CAS payloads, decoded Owner files, and the prior complete diagnostic-record stream. No Owner payload is printed to the console. The earlier 7,790,407,680-byte failed-run TAR is represented by its complete retained manifest, checksum list, original native-member readback and successful recovery proof. This exporter does not claim to download or re-read that earlier TAR again.

Fifteen complete transport helpers are copied byte-for-byte from the fixed successful recovery reader. A one-edit whole-source ledger includes the full old and new files and supports complete forward, positional, and global inverse checks. The prior recovery's own source ledger is also replayed on its complete retained sources as text.

## Four complete log channels

The workflow has four independent read-only matrix jobs: overview, process, previous, and latest. Each authenticates the same fixed ZIP and every TAR member. Separating console output keeps the complete diagnostic files accessible without repeating the large encoded Owner records.

- **overview** emits the complete recovery-result.json, full prior archive proof, original manifest-presence proof, original ZIP/native-member custody and original official metadata. It also emits the new whole archive and original-custody readback reports.
- **process** emits all complete files in the original native supervisor directory, including runner.json, runner.stdout, and runner.stderr, plus every present original declared report. An absent terminal report is never synthesized.
- **previous** and **latest** emit the full retained metadata for the two actual saved session directories: frame metadata, witness metadata, physical request/response streams, actual-process receipts when present, transport receipts, maps, limits and original text output.

Text files retain every UTF-8 byte in indexed chunks, including explicit records for empty stdout/stderr. JSONL and binary frame streams are emitted as one complete zlib stream in indexed base64 chunks, with complete uncompressed and compressed identities. This encoding is transport; it does not replace, normalize, or select fields from the underlying records. Every selected file is retained whole in the export artifact.

The original native source writes actual-process.json after completing all cases in a session. The exporter records complete-manifest presence for that file, both physical streams, frame and witness metadata, transport receipt, and before/after maps and limits. An absent receipt does not imply a native exit code, poststate, or failure cause.

Only the overview job publishes the full export archive, containing the unchanged original ZIP, complete selected reports and source snapshots, fresh official metadata, source contract and code. It performs a second complete sequential readback of every newly packaged TAR member before upload. The other jobs provide independently authenticated, separate complete console channels.

## Invocation

Run only through the new read-only workflow or its exact pinned source:

```text
python3 -I -S -B tools/typed3104_positive64_recovery_export_v1/export.py --output FRESH/evidence --zip FRESH/recovery.zip --channel overview
python3 -I -S -B tools/typed3104_positive64_recovery_export_v1/export.py --verify-archive COMPLETE_BUNDLE --readback-output FRESH_RECEIPT
```

The source contract pins the successful recovery, its artifact, all current exporter sources, the complete original recovery source/contract/workflow, the immutable archive writer, and the unfiltered official metadata captured during authoring. The workflow's literal source gate binds the contract itself without a hash cycle.

No native code, Torch reference, archived source, or original recovery program is executed. This route neither changes the original failure nor transfers numerical qualification, changes expected values, or promotes public acceptance.
