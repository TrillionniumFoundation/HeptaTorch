# Complete original compressed SOURCE proof custody

Both exact compressed files were read completely from the configured ai395 host, with at most two concurrent H reads and a 65,536-byte maximum chunk. Before and after file_info observations retain their complete original content.text. Each chunk was bound to its file's immutable version. All H content.text strings, including the one connection error, are preserved without serializing rounded structuredContent.

The archive contains 33 original MCP pages covering 64 H call attempts: 63 successful calls and one retained connection error. The failed read was recovered with identical host, path, offset, limit and expected_version. The source files were not written. There were no H process, upload or commit calls and no main ref changes.

## Verified compressed originals

- original110: 2,525,114 bytes; SHA256 a6c5ef25b8563754d9b47e50fedcec5be8e17ffbfedf4d6eef7f40bee649f05e; all 39 unique chunks.
- compact110: 1,233,175 bytes; SHA256 bedd36a25a7671f2f1801c3d9e3c59973c6f57b4d7fbc9a6de3a1187fa273181; all 19 unique chunks.

The verification controller independently read every original MCP page back from Git, verified its complete blob SHA1, byte length and SHA256, reconstructed both complete compressed byte arrays, and computed the two whole-file SHA256 values above. Duplicate successful reads were compared byte for byte.

## Independent reconstruction

Use COMPLETE58_CHUNK_RECONSTRUCTION_MANIFEST.json. For each chunk, read its complete Git page, verify the page's pins, select the recorded array index, and parse result.content[0].text losslessly. Independently base64-decode data_base64 for each chunk and place the result at its declared offset. Do not concatenate separately padded base64 strings. Verify complete interval coverage, the per-chunk hash, the fixed version, both file_info observations and the whole compressed hash.

READ_COMPLETE_COMPRESSED_PROOFS.js and VERIFY_COMPRESSED_PROOFS_FROM_GIT.js contain the exact executed driver and Git reconstruction verifier. PROOF_READ_SUPPORT.source.json contains their supporting function sources and bootstrap references. The toolkit blob contains the pure byte and Git I/O functions. The final read checkpoint contains the complete frozen request, read state and file locators.

## Scope and original converter authority

authority/CONVERTER_REPORT.original.json is the unchanged original converter report at Git 31ba6cb7e30cb0a29d1e9b7baa175c39f3c5dad9. Its declared decoded identities are 176,246,585 bytes / 9ca1d3ab3df76e3ed5f005c7d2d5d4f43787c526ce8974d0743e214502a0beec and 47,386,763 bytes / eb9e3a788df4af4559fe5ce917c7044b3029bda653d8b8c199f7b841d12391c0. They are attributed to that original report. This archival operation did not inflate either zlib payload, recompute proof semantics, or grant SOURCE or machine qualification. Root handles those semantic gates separately.
