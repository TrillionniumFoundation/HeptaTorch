# Complete first original33 result archive

This lossless archive preserves the actual first a38 execution: 33 stages, 30 source checks passed, three source checks failed, and the original process exited 1. No runtime qualification is granted.

Decode each of the 14 independently padded base64 parts, concatenate their decoded bytes in index order, and verify the complete gzip identity in index.json. Decompress it once to recover the 1,413,971-byte package. Its 29 original compressed report files expand to the complete 58 raw/gzip output entries; four original terminal files are retained. Every file carries its complete byte count and SHA256, joined to the original execution-report.json.

The remote archiver completed with authoritative exit 0 and complete durable streams. Independent local whole-byte readback also exited 0 after checking all 58 output identities and the unchanged original failing terminal. The full original aggregate report and process evidence remain under ../first-execution/. This archive does not rerun any proof, native case, or reference.
