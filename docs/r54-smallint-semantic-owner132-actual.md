# Smallint semantic construction and complete Owner132 execution

This change records actual semantic construction and execution of the original complete Owner model for the smallint endpoint. It keeps the original model, its VM, all three original fixtures, and the original comparison population unchanged. The source endpoint here is the smallint base (`ecd27…`), not the later copy-plus-phase64 runtime (`1cf8f396…`). Qualification is not transferred between those endpoints.

## Actual semantic construction

Job `1a2c6c4b0d4-49c7-21a57` succeeded with a durable terminal status and complete stdout/stderr. It constructed a semantic runtime with 4,470 functions, 44,456 blocks, and 211,686 instructions. Its Owner union contains 132 function rows and 14 helpers. All 240 input identities and both whole-input read passes (480 reads) are preserved, together with all sixteen original negative-control records.

The full construction report is 173,701 bytes, SHA256 `a7367b30c1e5c32b57067b59c6e88dbe821e71148acaead54315eb92a3de723f`. The complete negative payload is preserved as an exact compressed-byte envelope. The independent custody check verifies the complete zlib stream, no trailing or concatenated data, Adler32, decoded length and SHA256, strict UTF-8, and unique JSON keys. It reads the genuine actual records; it does not rerun or invent the construction mutations.

The construction took 24.045180204 seconds wall time and 23.853295388 seconds CPU, with 517,980 KiB maximum RSS. It stayed within the original 60-second CPU / 90-second wall / 2 GiB construction limits.

## Actual complete Owner execution

Job `1a2c6f31ccd-49c7-222a5` succeeded with exit code 0, no timeout, durable terminal publication, and complete 319-byte stdout / empty stderr. The actual status is `PASS_ORIGINAL_COMPLETE_OWNER_SMALLINT_UNION_DIAGNOSTIC_ONLY`.

The actual report is 19,427 bytes, SHA256 `3c97fe4056830d35937701b9cb27d07d20aa5d17d0596cfdd0e9807758abc81a`. The complete original model executed 328 helpers. There are exactly four source-metadata differences: the two new classification inverse rows and the union specification byte length and hash. All other functional, call, step, memory, and lifetime fields are identical to the original complete result.

The run took 46.446090134 seconds wall time and 45.976821687 seconds CPU, with 574,764 KiB maximum RSS. The original inner 115-second CPU / 120-second alarm / 2 GiB limits are retained. The outer launch uses an explicitly new 125-second / 2 GiB bound; the historical outer launch was not recovered and is not claimed as such.

The complete 29,204-byte controller is related to the original 14,716-byte diagnostic by eleven reversible whole-source edits. Root independently replayed every forward and reverse edit. The original 30,908-byte Owner model, 16,098-byte VM, three fixtures, model invocation, recursive comparison, and final input checks remain unchanged. The create-only bootstrap files and original H process responses are included.

## Repository contents and remaining integration

- `tools/current_runtime/r54_smallint_semantic_actual_v1/`: 28 complete construction custody files and their delivery ledger.
- `tools/current_runtime/r54_smallint_owner132_validation_v1/`: all 27 prepared diagnostic files, the actual report, create-only bootstrap evidence, and original directory/Owner process responses.

These results close the construction and complete Owner diagnostic at this exact endpoint. They do not grant full SOURCE admission, cold/native qualification, the new copy-plus-phase64 endpoint, or full PyTorch replacement. The complete returned Owner payload and its exact 132-to-130 relation are being archived separately; the follow-up integration must execute against the new source rather than reuse this result.
