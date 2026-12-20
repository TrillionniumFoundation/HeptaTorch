# fixed1071 — complete original window 2

The unique authorized hosted execution was g2:136. It completed PASS_COMPLETE_ORIGINAL_WINDOW_AND_FINISHED_FILE_BYTES_ONLY. No original ZIP/TAR, native image, or Torch process was rerun.

All 197 original arbitrary-byte parts 508–704 were decoded once from the already frozen complete original Actions log. Each canonical base64 blob and its complete part index were written and read back in full. The unchanged receiver then finished exactly 180 original files 508–687 from their saved parts, checking each complete file SHA and EOF without a whole-file aggregate buffer.

The original-part bytes total 27,597,167; finished whole-file bytes total 26,922,167. The remaining 675,000 bytes are part 704 of original file 688. That file is 4,868,694 bytes and requires parts 704–711. Its whole-file receipt does not exist in this window. W3 must supply the durable part-704 index f6505928d0f82aedc36d902785a7424a7fe3120a and obtain its remaining original parts; no W3 START was created here.

The actual original delivery contains 347 chunks and 199 complete streams (197 data plus index and delivery proof), referring to 181 original files plus two metadata files. Encoded characters including both metadata streams are 3,189,664, below the unchanged 4 MiB bound. Complete raw bytes including metadata are 27,884,878; whole-file-reference bytes including metadata are 32,078,572, both below the original 64 MiB limits. The receiver retained all 936 actual checks.

The full payload IO journal contains 859 ordered entries: 577 publication operations and 282 reads. Of the publication operations, 496 completed direct publication and full readback; 81 reused an identical earlier blob only after whole readback. No failure or unknown create outcome occurred. Closing IO, terminal, and outer-result publications occur after the payload-IO snapshot and are preserved separately.

The metadata ledger reuses the complete earlier W1 ledger through 27 explicit source edits and exact coordinate inverses, accounting separately for multi-part files and deferred file 688. Its 3,495 checks inspect only already saved metadata and receipts, with zero raw-part reads, decompression, or repeated whole-file hashing. Two source-only ledger-editor failures (unanchored occurrence count and inverse-fragment ambiguity) and their exact correction are retained; neither executed a receiver or changed actual data.

The 164 case-priority files in this window contain 13,804,103 original bytes. This package supplies bytes and their custody only. It does not perform application numerical semantics, qualify all 1,071 originals, reclassify the old global/16 MiB failures, or claim any new native qualification.

All original metadata is kept as its complete raw text. The original index includes unsafe physical integer literals; the finite ledger uses the existing lossless JSON reader. The complete original arbitrary-byte payloads remain canonical base64, never assumed to be UTF8.

Root alone publishes refs. Window 3 requires separate authorization. A runtime replacement never permits replay of this completed actual entry.
