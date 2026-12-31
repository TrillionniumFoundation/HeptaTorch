# Complete single-member gzip and zlib decoder for cloud byte recovery

STRICT_SINGLE_GZIP_AND_ZLIB.js contains a factory expression. Evaluate it once and call gunzip(compressedUint8Array, exactDecodedBytes) for one gzip member, or the unchanged inflate(compressedUint8Array, exactDecodedBytes) for one zlib stream. The return value is the complete decoded Uint8Array. bytes, utf8, b64 and to64 retain the original strict byte/text/base64 conversions. crc32 returns an unsigned IEEE CRC32.

The complete original zlib function is retained. Its source file has one final LF, which the exact inverse restores after extracting the embedded original function text. The separate internal raw-DEFLATE copy changes only framing, initial bit position and the outer checksum. Gzip uses its own required CRC32 and ISIZE and optional FHCRC. The DEFLATE block/Huffman/distance/output logic is unchanged, and the raw decoder is not exported.

Gzip rejects reserved header flags, unsupported compression methods, truncated optional fields, invalid FHCRC, incorrect CRC32 or ISIZE, truncated bodies, extra compressed bytes, concatenated members and wrong exact decoded sizes. The caller must supply the full independently pinned compressed and decoded identities as well. The allocation cap remains the original 536,870,912 bytes. This cap is an implementation bound, not evidence of Python CPU/wall/address-space gates.

Actual functions-V8 controls passed seven positive cases and seventeen refusals. Positive cases include empty and hello fixed Huffman streams, stored blocks, all256 byte values, Unicode UTF8, all optional gzip headers, and the entire 10,613,024-byte original r54 decoded input. The latter retains the original actual DEFLATE payload, rewraps it into a synthetic gzip fixture, and checks its full inverse. It is explicitly not a historical gzip archive.

Version1's byte24 mutation changed the optional comment terminator; its label was imprecise. Version2 corrects that label and adds a separate mutation of byte25, the actual FHCRC low byte. Both complete test sources and both actual reports are preserved. The codec itself is unchanged between these test versions.

COMPLETE_GZIP_ZLIB_CODE_INVERSE.json retains both full codec sources, both full raw-DEFLATE functions, all three exact framing edits and the actual complete forward/inverse verification. The resource scope is functions V8 only. No Python/native/SOURCE execution or H workload was performed.

The accompanying SHA256 helper accepts Uint8Array and returns {bytes,sha256}. Original gzip or zlib compressed hash and exact decoded hash must still match the caller's independently fixed artifact pins.
