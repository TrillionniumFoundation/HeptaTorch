# Source799 evidence correction results

## Corrected conclusion

The previous **796-input** source-closure statement was incomplete. The original successful Expm1 seal reported **799 inputs**. Complete comparison of the previous inventory, the later fixed source-readback map, and every old archive member identified exactly three missing source files. They are now included as complete bytes in a standalone replacement evidence archive; no original record has been overwritten.

- Previous inventory: **796** paths.
- Actual fixed readback map: **799** paths.
- Common paths: **796**, all equal in full size and SHA256.
- Added paths: **3**, listed in three-missing-complete-source-members.json.
- Removed or changed common paths: **0**.
- Previous original archive: **897** files / **36,368,273** bytes, all independently read and verified.
- Restorable originals in this correction: **900** files / **39,042,603** bytes.
- Additional correction records: **14**; total restored records **914**.
- Complete observed source map: **799**, each mapped to a complete archive member with exact size, SHA256, and physical mode.
- Candidate HIA SHA256: c3885f106d3e7e422d48cd87587b8cc3ce7a32bbeede629135727d06ec78a3bf.
- Source-contract SHA256: 42ca3e7adbaa5119cd96f9f2a6a1293a5cf36d8e50f28cadfa6128ae71163fbe.

## Actual evidence

The read-only comparator was job 1a26337fd49-10ced-6a58, with authoritative exit **0**, **1,987 bytes stdout**, **0 bytes stderr**, and complete durable EOF. Its full report is comparison-report.json; the original H terminal and output objects are retained without editing.

The comparator read all 897 old archive members, checked their complete bytes, sizes, and modes, and found the three additions absent both by exact path and by any matching content hash. The full per-input comparison and full old-member verification are preserved within the correction archive.

The original seal stdout is original-seal-stdout.txt, SHA256 9a25a93d54edcb099cb0a55547ab3c4d52cdc335bf39076f1989f42923672c03. It reported 799; the original sealer did not write a per-file watched map. The full 799-path map in this packet is the explicitly identified later observation, SHA256 5d33f67997b98817a305afedae3095f53ca142fb854264b2e5042d68b6a38c12. All 796 earlier paths and the three added files were physically re-read and matched.

## Preservation and limits

The old inventory, archive index, member catalog, archive bytes, original seal result, and HIA source remain unchanged. The correction retains the complete old 897 original files and adds the three complete missing sources. The archive is self-contained; its restoration does not rely on the old publication. Metadata and scripts explain the time and scope of each observation rather than retroactively changing the old record.

The package builder reads and restores source evidence only. It does not run the compiler, Torch, or native executable and confers no numerical qualification. No active cold directory or mutable native output is included. The source-count correction does not establish or revoke any separate numerical result.
