# ScalarType current contract binding: original actual archive

This archive preserves four original files from the binding-only run associated with job `1a2c57b8136-49c7-1d9fe`. The original status is `PASS_BOUND_CURRENT_PHASE_NOT_EXECUTED`. It does not assert native execution, admission of either complete contract, a registry change, or transferred R53 qualification. The full-contract qualification field remains null.

## Complete original material

The original REPORT is 481,148 bytes; CURRENT_PHASE_BINDING_PROOF is 292,300 bytes; FULL_CONTRACT_LAUNCH_READY_INVERSE is 1,507,495 bytes; COMPLETE_PHASE_RESULT is 4,036,449 bytes. All 6,317,392 bytes were read with fixed H versions in 99 binary pages. The archive retains all 107 logical MCP receipts (104 distinct exact blobs), including complete original response text and before/after metadata. Original timestamp and integer text is preserved in the archived files; the original files were not rewritten.

The first three files have direct whole Git blobs. COMPLETE_PHASE_RESULT has eight exact base64 envelopes, with each envelope fully read back from Git. Their decoded bytes, contiguous offsets, whole length and SHA256 were independently compared with all original H pages. A whole single-blob readback attempt returned `missing Git raw`; that failure is preserved and no verified single-blob claim is made. Use the eight-envelope transport instead.

## Independent bounded custody verification

VERIFY_CUSTODY.v2.js and HELPERS.json were frozen before the successful verification. The verifier reconstructs each original file from its preserved MCP pages, checks every chunk and EOF, compares stable endpoint metadata, verifies whole SHA256 and Git SHA1, and validates all JSON and UTF-8 bytes without creating the 4 MB result object tree. It does not reserialize the original result or its numeric lexemes.

The verifier also checks the original 979 report input rows, all 969 proof input rows, the six prepared output rows, the exact source/native identities, and the unmodified binding-only qualification fields. It checks the full launch forward and reverse substitution for the sole `stdin` field. The prepared launch retains the 1,800-second child / 2,100-second outer / 2 GiB limits. These are distinct from this actual binding phase's 30 CPU / 60 alarm / 65 outer / 512 MiB limits.

The first custody-verifier attempt selected argv index 3, which is the literal `-c` flag, when checking the prepared Python source. The corrected verifier selects index 4. Its complete single-edit inverse and actual first failure are retained. No original launch, binder, report or test predicate was altered.

READ_COMPLETE_EXACT.js is the exact 2,562-byte function that was executed. READ_COMPLETE_WITH_ONE_LF.js is its previously published 2,563-byte file wrapper. Only that one fixed terminal LF is permitted by the verification; no general trim is used. The complete reader checkpoint edit is independently replayed in both directions.

The parent thread owns the original remote process START/STATUS/STREAMS. They are not regenerated here. This archive performs no H process launch, native run, model run, or main-branch mutation.
