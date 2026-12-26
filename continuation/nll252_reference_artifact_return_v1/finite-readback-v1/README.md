# NLL reference artifact twelve-fixture readback

## Status and scope

This is a source-only, immutable readback package for the registered finite CI run 51898436809, job 160455982035, attempt 1, head f7c8336d0e2f4e91d7c3ef919195b091a0e283be. The registration is owned by root. Its queued metadata is an immutable observation and is not evidence that the test job completed.

The reader, saver, their factories, actual entry, capture helper, Python programs, and twelve fixture methods have not been invoked by this author. No original log or artifact has been fetched. No ref has been written. Independent source peer review is pending.

The production artifact consumer remains UNBOUND. This package does not change the reference workflow's 45-minute cap, worker's 300-second cap, retention's 210-second cap or upload's 60-second cap. A finite fixture PASS cannot confer reference, production SOURCE, native, or numerical qualification.

## Exact frozen sources

reader
continuation/nll252_reference_artifact_return_v1/finite-readback-v1/read_finite_capture.js
  a307e1d50ddbed00fc8f6ee280ff8e50798f8d59 / 24252 B / 285bd3175ee096c60bcf26b61c9ff9c961d5c07e5c75ef1d8e10fc87cb5e8b01

saver
continuation/nll252_reference_artifact_return_v1/finite-readback-v1/save_result.js
  ace7e07d46cf7b8041497462ff21512016f472e0 / 8559 B / 972f66259ab307307a7a442d56cdbdabccc125a11cfad11d539282bf5b8133d9

template
continuation/nll252_reference_artifact_return_v1/finite-readback-v1/input-template.json
  380ee694594d4b1a2710a32d96a3d059937423ae / 6248 B / 1b8649ba224eb6672be8e973548ffa4f4be842f33dcbeff16ba4ab4a74eade3e

input
continuation/nll252_reference_artifact_return_v1/finite-actual-run51898436809-job160455982035/input-pending-capture.json
  7e29fe615559473e2452cd9f05c99fb7965f173e / 7989 B / 216519af6ae95c8797218814803231701ff0c75a63239a3dd91b55b444e3a8d9

entry
continuation/nll252_reference_artifact_return_v1/finite-actual-run51898436809-job160455982035/read_actual_capture.js
  33b173fb96293d7c5148fb45dd071da8daa76b5b / 4817 B / 4fbe2c08616ede2321997dabcbdc86af41b22dde5c756ed366519e10050d229f

The complete derivation is at continuation/nll252_reference_artifact_return_v1/finite-actual-run51898436809-job160455982035/complete-binding-derivation.json. It contains the complete old and new sources, all authority texts, eight reader region transformations, four saver transformations, seventeen template fields, six actual-binding fields, seven entry transformations, and exact forward/inverse relations. The old Diagnostic15 entry is a read-only source predecessor and remains closed.

## Actual caller API

The entry source has this API; the following text documents it and is not an invocation:

```javascript
Function(entryRaw)()(IO, H, capturePin, onSeal)
```

IO must provide immutable read(pin) and put(path, raw). H must provide identity(raw) for full Git blob SHA, UTF8 byte length and SHA256. onSeal must be an awaited function that durably records each physical pin before the saver continues.

The actual capture pin must have exactly this path:

```
continuation/nll252_reference_artifact_return_v1/finite-actual-run51898436809-job160455982035/capture/f7c8336d0e2f4e91d7c3ef919195b091a0e283be/160455982035/capture.json
```

The entry rejects another path before reading its fixed authorities. It whole-reads the bound input, registration, reader and saver; verifies exact input/registration/target/spec identities; then invokes the new reader once and its saver once. The root caller must first persist its unique reservation. A lost return or failure does not authorize another call. No internal retry, metadata fetch, log GET or artifact GET is present.

The entry is bound to this output prefix:

```
continuation/nll252_reference_artifact_return_v1/finite-actual-run51898436809-job160455982035/root-finite-readback-v1/
```

The unbound template retains null target, registration, capture_spec and persistence_prefix. It cannot be used as the actual bound input. The bound input retains capture=null and actual_execution_claimed=false; the genuine future capture is passed separately by root.

## Finite evidence contract

The fixed workflow is .github/workflows/hia-nll252-reference-artifact-return-finite-tests.yml. Its exact step is:

```
Verify complete pins and run twelve isolated storage fixtures
```

It verifies four complete inputs, 168160 B in total, comprising three Python files plus the consumer's unbound JSON template. Its twelve methods are __main__.TinyFixtures methods, in this exact order:

1. test_01_unbound_rejected_before_token_clock_network_output
2. test_02_fixed_source_and_unchanged_packet_functions
3. test_03_metadata_origin_and_mandatory_digest
4. test_04_one_archive_GET_and_no_storage_Authorization
5. test_05_outer_ZIP_three_whole_members_and_CRC
6. test_06_ZIP_duplicate_path_symlink_and_method_rejected
7. test_07_complete_PAX_tar_empty_and_large_stream
8. test_08_tar_order_duplicate_link_path_and_unknown_rejected
9. test_09_gzip_CRC_truncation_trailing_and_decoded_bounds
10. test_10_original_INDEX_projection_raw_vs_descriptor_domains
11. test_11_exact_UTF8_base64_empty_and_integer_lexemes
12. test_12_atomic_total_console_bound_and_partial_write_retention

The unique complete result document has schema heptatorch.nll252.fixed-reference-artifact-return.finite.v1 and exactly sixteen fields:

```
schema, status, tests_run, expected_tests, methods, failures, errors, skipped,
expected_failures, unexpected_successes, source_pins, real_network_calls,
real_archive_downloads, real_reference_or_native_execution, old_entry_calls,
production_input_remains_unbound
```

Its successful status is PASS_TWELVE_PRIVATE_STORAGE_FIXTURES. Both test counts must be twelve, all ordered methods must match, all five unsuccessful-result counters must be exact zero, and the three dependency source_pins must match the consumer, its unbound template and the packet-source donor. The real network, archive-download and old-entry counters must be exact zero; real_reference_or_native_execution must be false; production_input_remains_unbound must be true.

The reader also requires all twelve visible unittest ok diagnostics, one Ran 12 tests summary, one OK, complete script-group boundaries, and completed/success actual run, job and exact step metadata. Script echo groups are excluded before collecting result documents or diagnostics.

There is no actual_CPython312 field in this result and the reader does not require one. The CPython3.12 guard is part of the fixed source/environment contract. There is no independent preflight JSON packet, per-file physical preflight receipt, S.execute receipt, independent PID/EOF/cleanup evidence, or separate physical stdout/stderr file. The observed terminal is the complete merged Actions terminal.

## Capture and numeric preservation

The unchanged dd7 capture-source contract supports both whole-file and complete-UTF8-parts storage. Whole capture, original capture intent, original tool response, complete terminal and fixed metadata identities are checked. The reader has a 64 MiB terminal bound, 128 MiB response-wrapper bound, and 2 MiB result-document bound. These are readback bounds, not changes to the original production or reference budgets.

The original strict JSON codec is retained. Matching result documents with unsafe integer tokens cannot silently become a successful finite result. Original metadata integer lexemes remain available, and complete original UTF8 bodies are not reserialized. JSON log slices are explicitly slices, not newly claimed original files.

The saver inherits the complete Diagnostic15 persistence logic. Derived BigInt values use an explicit exact decimal marker. Negative zero uses a marker together with precise root-relative occurrence paths. Reconstruction restores negative zero only at those recorded paths; ordinary original objects with the same marker shape remain objects elsewhere. Original JSON and terminal bytes remain unchanged regardless of derived metadata encoding.

## Persistence and publication

For every physical part or manifest, the saver performs immutable IO.put, awaits onSeal, then whole-reads the newly sealed pin and compares its exact raw bytes and three identities. The callback event schema is heptatorch.nll252.reference-artifact.finite-save.sealed-pin.v1. If the callback or whole readback fails, execution stops; the caller retains every already delivered pin.

Bodies use codepoint-safe pieces of at most 400000 UTF8 bytes. Empty bodies have explicit physical storage. Complete derived metadata and the output index also use real parts/manifests rather than imaginary whole blobs. The saver returns exact physical storage descriptors for SAVE-RECEIPT.json, OUTPUT-INDEX.json and complete-result-metadata.json. These names may be represented by parts plus a manifest; the returned descriptors are the authority for publication.

The complete raw-body map must correspond exactly to the reader's verified availability map. No unavailable body is synthesized or promoted. Returned failure/incomplete results retain the complete available original terminal and metadata; integrity failures that throw before a result exists remain exceptions for the caller's durable closure record.

The possible finding statuses are:

- PASS_COMPLETE_NLL_REFERENCE_ARTIFACT_FINITE_ONLY
- COMPLETE_CAPTURED_NLL_REFERENCE_ARTIFACT_FINITE_CI_NON_SUCCESS
- INCOMPLETE_NLL_REFERENCE_ARTIFACT_FINITE_READBACK

The saver receipt records the reader's actual status. Merely persisting a result does not convert an incomplete or unsuccessful result into a PASS.

## Direct source checks

The author recorded 187 direct static relations and three syntax-only JavaScript compilations. No compiled function was invoked. Seven complete source regions preserve their original text or their explicitly listed one-literal substitution. Full forward and inverse derivations cover every changed source and metadata field.

The source-review record preserves one construction-only correction: an initial unsealed inverse assertion used an ambiguous global schema replacement. The final derivation uses complete intermediate identities and exact offsets. No reader, saver, fixture, or actual call occurred during that correction.

The publication payload contains only the ten new reader-package files listed by READY. Existing source dependencies and the root-owned registration are separate placement domains. The registration's presence in a mutable branch must be checked by root before publication or use; its immutable blob existence is not a branch-placement claim.
