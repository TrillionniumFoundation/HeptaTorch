# Exact legacy/current physical boundary correction — source preparation only

The original semantic execution g30:4 and its total FAIL remain immutable. Root published all 131 complete derived reports at cba5d8715bf864826eb8240221ee9a096050f542. All 112 individual case reports passed the original public12/wire/lifecycle review with zero differences; the one remaining failure was IMAGE_CONTEXT_COMPLETE. Canonical actual Ready is 19f8b7863b6a81adbf23c8f36c6e1006756d92ad. The prior rounded Ready is historical evidence only and is not used as a source of physical values.

## Exact source cause and change

The fixed baseline scoped_main_typed_triangle_cold_v1/cold.py state/read/check_native chain returns exactly six stat fields: st_dev, st_ino, st_mode, st_size, st_mtime_ns and st_ctime_ns. Current3870 cold.py explicitly installs old.check_native and stores that census unchanged. Application build_admission.py re-runs the same original checker, compares the full legacy census, and separately reads current image physical metadata through application common.py. That reader records seven fields, including st_nlink, and requires the image to have one link. The current native common.py also records seven fields for its own Inputs; those records must not be confused with the legacy check_native product census.

Only image-review is revised. Four complete source edits insert an exact-schema comparison helper, replace the executable and object comparisons, and retain every resulting six/seven-field pair in the new context output. The legacy row must have exactly its six original keys. The independently recorded current row must have all seven keys. Every shared value is compared exactly, including nanosecond integers. No old st_nlink value is invented. The current image single-link predicate and its full seven-field archive equality remain byte-for-byte unchanged. The legacy object path does not acquire an invented single-link requirement. The shared context module, all producer sources, cases, comparators and limits are unchanged.

The source result preserves full old/new code, all four edits, global and coordinate inverses, the complete original FAIL, six complete producer modules and both contracts. It records 87 source checks, 271 helper checks and 18 required-field refusals. These are source/isolated captured-data checks, not a new actual context qualification.

## Prepared context-only execution

The proposed new entry restores only these already received files through the unchanged stored reader:
- applications/wide48-8/report.json: 272057 bytes.
- applications/wide48-8/outer-context.json: 516 bytes.
- applications/wide48-8/image-admission/report.json: 16731102 bytes.

The total is 17003675 bytes. The image document is projected in original ranges; it is not assembled into a whole-document DOM. The original 675000-byte encoded part cache and 900000-byte uncompressed range limits remain. No original case body, ZIP/TAR, application, native image or Torch process is rerun.

Preparation reconstructs the old fixed reader and its existing metadata only, using the unchanged original prepare/source inputs. The corrected image reviewer is then bound independently by its complete new identity. The old source preparation result is not relabeled as proof of this new reviewer.

A future explicit Root authorization must be ROOT_REVIEWED_WIDE840_IMAGE_CONTEXT_ONLY_V2. Before calling the context entry, the host must capture a complete START, persist it and read it back. The entry independently re-reads that complete START and verifies its exact three-file roster and all pins before the first original context read. Its session guard allows one call only and records attempted and completed reads separately. Complete return objects and their exact raw serialization are captured before any output storage or output-size refusal. The entry performs no remote output writes. Afterwards the host persists the captured result in complete UTF-8 pieces of at most 675000 bytes. Unknown writes may only be resolved by reading the expected Git SHA; never rerun the context entry to repair persistence.

START must use schema heptatorch.main3870.original840.corrected-image-context-START.v2, namespace reports/main3870_original840_semantic_v1/image-context-v2, authorization as above, original_file_reads_before_START=0, whole840_decoder_calls_authorized=0, one_context_only_call_authorized=true, corrected_image_reader, prior_semantic_FAIL, complete_context_files and original_run exactly from the fixed input/prepared source. Add the actual execution cell/authorization record when Root grants GO. No actual START has been created in this source preparation.

## Replay and scope

replayWide840ImageBoundarySource(ready, readBlobRawString) re-reads the complete source package, regenerates the exact full source correction result and candidate, and compiles the new preparer/entry without invoking them. The future entry API is reviewWide840CorrectedImageContext(args, authorization), where args contains the prepared E, imageSource/imagePin, priorResultRaw/priorResultPin, complete durable STARTPin, immutable readBlobRaw, synchronous capture, loadState and saveState. prepareWide840ImageContextV2(inputRaw,inputPin,readBlobRaw) supplies E and the fixed source arguments but does not read any original context body or create START.

Any later PASS is an independent corrected image-context result bound to the preserved 112 case reports. It does not rewrite the earlier total FAIL, qualify private Owner arena bytes or independently received ELF bytes, expand public12 to all14 fields, replace the old Adam16 failures, or execute the 426 source fixtures. All such boundaries remain explicit. Current status: no context-only actual call, no new decoder GO, no native/Torch execution, no ref mutation.
