# Fixed actual consumer HOSTED binding

This package binds the unchanged HOSTED reader to the real consumer run 51906495055, job 160481662778, attempt 1, head 1e19637e4eed8a9fa6dff5798b1527ae2f431678. The canonical workflow is .github/workflows/hia-nll252-reference-artifact-return.yml. The complete registration preserves the original observed queued run/jobs/job objects. That state is historical; the reader separately requires completed actual capture metadata before consuming the terminal.

## Scope and call surfaces

The reader remains 2729744c7359988907309eee3ae7d330665421db. The new input changes exactly seven fields of the whole a175 template: binding_status, registered_target, consumer_target, capture_spec, consumer_bound_input, consumer_workflow, persistence_prefix. All source pins, policy, limits, libraries, raw-number handling, packet rules and qualification boundaries remain unchanged.

The SOURCE-only caller is create_bound_io.js. Its API is:
`Function(callerRaw + ";return createBoundNLLReferenceArtifactIO;")()(host)`.
The explicit host supplies H, tools, load, store and notify. H supplies the original identity and UTF8 helpers. The only tools called by this module are mcp__codex_apps__github_fetch_blob and mcp__codex_apps__github_create_blob. Root must verify the complete caller pin before constructing it.

The caller whole-reads the fixed 71a54 no-cache module, constructs its bare readerIO and captureIO, and exposes captureStore. Root supplies captureIO and captureStore.load/store to the unchanged dd7 capture factory for the separately reserved original capture. This package does not invoke that factory, fetch any original log or fetch an archive.

The actual read-and-save entry is read_actual_capture.js. Its API is:
`Function(entryRaw)()(host, capturePin)`.
The entry constructs the fixed caller itself; an arbitrary externally supplied IO object is not accepted. Its only original-evidence operation is one unchanged272 readAndSave call, after full source admission. It returns that original result object without reencoding or replacing its fields.

## Exact original-source admission

Before the sole readAndSave, the entry verifies the complete new input, sixteen-field registry, observation, canonical workflow and activation release. It then verifies original bound input 2c1, original registration19a, the complete original run/jobs responses and the complete d502 derivation.

The artifact metadata source is the entire 791-byte original artifact-list response plus its 759-byte object at exact UTF16 and byte span [30,789). The complete projection proof must match both pins, selection and span. The entry checks the original slice byte for byte. It does not invent an individual artifact endpoint response; that endpoint was not observed. The later consumer's four fresh API reads are distinct from these three original registered sources.

The printed RETENTION caff7 is read as its original 1,336-byte pretty JSON payload with final LF. Its raw string is never serialized as a replacement body. It is a preserved log payload; this author has not obtained the physical RETENTION or ZIP. The entry accepts the two original COMPLETE/INCOMPLETE carrier status domains and adds no all-success requirement for storage. An unchanged actual failure remains a failure.

## Journal order and cache limits

The caller passes only the exact capture and output prefixes to reviewed IO71a54. Bare readerIO.put creates the immutable blob and returns its computed pin. Unchanged272 then awaits onSeal before its full GET readback. For the original capture, the reviewed forCapture wrapper performs CREATE, pin callback, then complete GET.

The two target-specific journal keys are:
- NLLReferenceArtifact:51906495055:160481662778:capture-pin-journal
- NLLReferenceArtifact:51906495055:160481662778:reader-pin-journal

Each callback validates and projects only pin metadata. The load, array append/store and immediate notify are synchronous with no await between them. This supports dd7's at most four concurrent physical-part completions without a read/modify/write await race. The host store and notify must themselves be synchronous; a thenable return is rejected before readback. No raw body, wrapper, terminal, base64 payload, or original parsed result is placed in these journals.

The capture store is the reviewed metadata-only wrapper. It suppresses both R309:JobCaptureResponse and R309:JobTerminalRaw raw values while preserving original budget and metadata keys. The actual caller must use that wrapper, not root's raw store directly, with dd7.

Synchronous metadata journaling and notification do not themselves claim a Git ref publication or an across-process durable commit. Root owns the persistent reservation/CLOSED state, recovery journal and ref publication. A lost return must never lead to another original capture or another read-and-save attempt.

## Once and release prerequisites

Root must first verify the final immutable package and peers, then recheck actual completed run/job metadata and reserve the sole original capture and sole entry. Entry-local attempted is set before any IO. The reader journal must still be empty; once any reader pin has been emitted it cannot be restarted. These guards supplement root's persistent once ledger; they do not replace it.

The sole accepted capture path is:
continuation/nll252_reference_artifact_return_v1/actual-return-run51906495055-job160481662778/capture/1e19637e4eed8a9fa6dff5798b1527ae2f431678/160481662778/capture.json

Root can construct the caller for capture and later let the entry construct it again for reading. This is two IO-context constructions, not two captures or two readers. Both contexts use the same synchronous pin-journal keys and zero-body-cache policy. The entry does not call captureIO or reset either journal.

## Preservation and outcomes

The unchanged reader supports complete whole-file or complete physical-part captures. It preserves available terminal/wrapper/raw files, failure diagnostics and partial transport without promoting descriptors to bodies. A complete packet set with a task INCOMPLETE outcome is distinct from incomplete packet transport. Logical file cap600 is separate from the derived physical cap1048. The original 2MiB packet, 64MiB returned-member and 128MiB returned-total bounds remain fixed. Original negative zero, unsafe integer lexemes and binary bytes are retained under the already-reviewed272 contract.

Original reference budgets45 minutes,300 seconds worker,210 seconds retention and60 seconds upload are unchanged. ZIP/wheel/snapshot/source descriptors are not HOSTED physical originals. Neither source admission nor storage completion grants native or numerical qualification.

## Author validation

The author performed direct complete-source/metadata checks, the full seven-field forward/inverse reconstruction, and syntax compilation of the two new JavaScript texts without invoking either. No caller factory, capture factory, readback factory, reader, saver, entry, decoder, fixture, Python program, original log acquisition, archive acquisition or ref write was executed. Complete source text, metadata and relationships are preserved in complete-binding-derivation.json. Independent peer and root release are separate gates.

All paths in the publication plan are immutable candidates. Root alone performs a fresh path lease and publishes them. The observed metadata file is root-owned and must be present at its exact pin; this package does not rewrite it.
