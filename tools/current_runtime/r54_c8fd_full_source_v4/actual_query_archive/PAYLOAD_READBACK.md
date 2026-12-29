# SOURCE v4: all seven Query compressed payloads

All seven compressed files referenced by the actual Query result have now been read in full and preserved as 11 exact transport envelopes. The files total 3,001,823 compressed bytes. The original file-info and 49 bounded binary-read MCP receipts are retained inside those envelopes, including every original base64 text block.

Every read used the file's fixed version token. The verification reconstructs each original compressed byte sequence in order, checks each chunk hash and part hash, requires a unique EOF at the exact file end, and checks the full compressed length/SHA256 against the actual RESULT rows. Every envelope was created as an immutable Git blob and fully read back; VERIFY_COMPRESSED_PAYLOADS.js was then executed over those complete fetched envelope texts. All seven full compressed hashes passed.

This completes the compressed transport pending in the earlier 34-file Query/resource ledger 191a51387b4a4b991bd62b1ebc8eb26baaf20898. Its original records and original README are preserved as the state of that earlier delivery; this supplement records the completed transport.

## Exact reconstruction

Read each artifact's parts in ascending part_index. For each part, normalize its raw_complete_read_calls[].response by reading the original MCP content text JSON, then base64-decode data_base64. Check the returned path, file version, offset, next_offset, size, chunk_sha256 and EOF before concatenating. The complete part and artifact hashes are listed in the final ledger. The verifier accepts the full fetched envelope text keyed by Git SHA, the seven artifact entries, the byte helper, strict base64 decoder and MCP response normalizer.

## Scope

No host process, HIA model, compiler or native binary was started for this transport. No original file, result, resource limit or Git ref was modified. The Query execution itself remains the genuine successful child of the failed complete SOURCE v4 attempt under its original 180-second/2-GiB service. It does not grant complete SOURCE, cold-build or native qualification.

The seven original records declare 55,346,629 decoded bytes. This transport deliberately does not decode or parse those payload bodies and does not claim independent decoded-hash verification. The original compressed and declared decoded identities remain separate. A future bounded archive verifier can consume these exact envelopes without repeating the models.
