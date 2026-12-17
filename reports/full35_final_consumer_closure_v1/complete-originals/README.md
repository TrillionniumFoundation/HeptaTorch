# Complete original control records

The ZIP preserves 315 entries: 266 regular files, 48 directories, and one intentionally rejected symlink fixture. It contains 12,807,444 bytes of regular-file payload, including every producer input, all original reports, successful controls, failed control attempts, input envelopes, and authoritative launch/terminal/stream receipts. Every member type, mode, size, SHA256, ZIP CRC, XZ CRC64, and EOF was reread. The whole 631,248-byte ZIP was independently received in ten version-bound chunks and matched SHA256 5d41cec7962580b50f704cd3f68316c5f3d381449b1e36b4f4ade2aecc70b832.

Complete reports are also provided as lossless gzip files: expectations 4 positive / 34 rejected; initial final-reader boundaries 6 / 32; strengthened final-reader boundaries 7 / 40; and the actual 29-file consumer closure with whole-source preparation controls 7 / 40. The archive preserves the two control-script failures before their corrections. No numerical, Owner, original33, or full original206 candidate execution is inferred from these controls.

The final 34,383-byte reader differs from the fully exercised 33,957-byte boundary subject only by four fixed archive dependency entries. The whole-file inverse is recorded separately; the final reader and all added dependencies were actually loaded and bound in the final 29-file closure control.

The intentionally rejected symlink is preserved as a link record, never followed or extracted during custody verification. The raw archive producer's aggregate source_only_projection flag is retained unchanged; complete-readback.json explicitly corrects it because source-preparation predecessor projections are present. Every original numerical-qualification field remains false. The individual complete reports retain their exact scope statements.

The new joint CI execution must independently pass source33, mandatory F64, original35, every original process/wire population, and V5 before any numerical qualification is granted.
