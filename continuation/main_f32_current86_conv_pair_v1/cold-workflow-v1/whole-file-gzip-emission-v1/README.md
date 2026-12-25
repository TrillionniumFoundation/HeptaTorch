# Fixed 4396 cold-workflow whole-file gzip emission component

This inactive source component replaces only the complete-payload framing in the fixed Conv 4396 cold workflow emitter. The current workflow still names the original emitter. No workflow, population, role, timeout, or qualification has been activated by this component.

## Complete-source result

The complete-source reader verifies 828 checks across 10 complete physical inputs (363,017 bytes). It reconstructs the entire candidate from the original and reverses all three changes: one standard-library import, the complete previously reviewed gzip helper plus its explicit failure helper, and one framing call. The other six original top-level functions are byte-for-byte unchanged; the full scheduling, INDEX_ONLY, MISSING, physical-file read, output-write and budget code is preserved.

The gzip helper comes from the existing installed-profile whole-file gzip source. Its only specialization removes the module parameter and binds the original module LIMIT and packet function. The donor's different priority scheduler is not copied. The original 181 ordered priorities, all 508 role/path records, and the 23 required complete report names remain in the unchanged workflow input.

## Encoding and bounds

The original read remains capped at 2 MiB of buffered original bytes. Every file is still read completely and receives its original Git blob identity, byte length, SHA-256, and physical facts. Files exceeding that buffering limit remain INDEX_ONLY; compression cannot bypass that limit.

For a buffered complete file, the helper rechecks the three original identities and builds the same original raw packet stream. It also produces gzip level 9 with mtime zero, verifies a complete decompression round trip, and records a separate encoded three-identity tuple. It selects gzip only if the encoded bytes remain within the same limit and the entire encoded COMPLETE/PART packet stream is strictly smaller. Original and compressed packets retain the 24,576-byte part size. The common console budget remains 2 MiB, including every selected packet and every retained index or missing-file record.

The unchanged workflow requires all 23 designated roles to have mode complete on successful execution. A failed fit remains a failed gate. This source result does not predict the eventual sizes of both full layout reports or claim they fit. If a complete build report grows beyond the original-file limit, it remains unavailable as a full console body under this component.

## Reader contract

The already published complete console decoder, independent full gzip decoder, and exact-number JSON parser are pinned in derivation.json. The console reader checks complete compressed parts, encoded identity, CRC/ISIZE through the gzip reader, and all original identities after restoration. Its original raw branch remains available. INDEX_ONLY and MISSING JSON must additionally be parsed from their original raw text with the strict integer parser when retaining physical nanosecond timestamps; the ordinary JSON.parse metadata arrays are not an exact representation of unsafe integer lexemes.

## Integration still required

A successor workflow must explicitly bind the new emitter descriptor and retain the unchanged 508-role input and 23-role success gate. The observing-builder materialization is a separate component. Existing Conv source_state and all predecessor readers remain immutable. No old unrelated emitter main, controls, or comparison function was executed. CPython compilation, gzip execution on future actual reports, actual runtime fit, the observing cold build, linking, native/numerical qualification, and formal acceptance remain pending.

Run the hosted complete-source replay with Function(entryRaw)()(IO,H). The entry reads the complete review, all pinned source inputs, and the sealed finding, then compares the complete regenerated finding byte for byte. It neither fetches workflow logs nor updates Git refs.
