# Saved6 fixed receipt ZIP hosted reader: source preparation

This isolated reader prepares receipt windows 0 and 1 from run 50466134902, attempt 1, head db4ea7d0f3695ec7448681a309d3b50885901c42. It does not change either receipt producer, its original limits, any application result, or any repository ref.

## Qualification

Status: SOURCE_AND_BOUNDED_FORMAT_PREPARATION_ONLY; actual receipt admission remains HOLD.

The complete source reviewer passed 4,185 checks. Its finite format review passed 81 checks over eight harmless ZIP fixtures, five original-zlib/raw comparisons, and nine refusal controls. The largest fixture ZIP is 273 bytes. A fresh immutable replay read all 16 dependencies and reproduced the entire 819,988-byte source result exactly. These results do not establish the compression methods, flags, ZIP64 form, data descriptors, member census or expanded hashes of either actual receipt.

## Fixed inputs

Window 0: artifact 17301292183, whole ZIP 9,209,235 bytes, SHA256 e334c8daab0c1ca3e920225d0da01c3bf966ae02ec128f4a98bdb3ff1cb01c9c.

Window 1: artifact 17301208625, whole ZIP 7,706,927 bytes, SHA256 027ea34b42f648ac387721b7e0662927a7cafc1fcc702460fd049a71d9f6027b.

The complete original writer and fixed original selection imply 2,072 regular paths per receipt: 21 original metadata paths, 2,048 selected paths, two saved export inventory paths and result.json. Each profile carries every path, all 2,048 original selected identities and three other complete original file identities. This is a source-derived expected population. Neither actual ZIP directory has yet been received.

All selected original files in these two windows fit the unchanged 64 MiB per-member gate. The two larger original application reports belong to window 2 and are outside this preparation. Each original producer retains its original 384 MiB export bound. The relay/host adds an explicit combined 384 MiB expanded intake bound across these two receipts, checked from both complete actual directories; it is not inferred from a source pass.

## Exact codec derivation

The entire original 5,115-byte Base64/zlib/ASCII codec is embedded unchanged. An independent clone of its inflater has five recorded edits: rename the entry, use bounded raw input, remove the zlib header, require whole raw byte EOF and exact expanded length, and remove the Adler trailer check. The complete original dynamic/fixed/stored Huffman and LZ implementation is otherwise unchanged. CRC32 is computed independently at the ZIP layer.

Raw DEFLATE may end inside its last byte; ignored padding bits are not forced to zero. Any extra complete compressed byte is rejected. The new fixture population exercises stored and fixed blocks; a new dynamic-Huffman fixture was not executed. Actual member decoding remains pending.

## ZIP interface and supported domain

createFixedReceiptZipReader(codec, UTF8, identity) returns inspect(zipBytes, profile) and member(zipBytes, admittedStructure, ordinal).

inspect requires the exact whole ZIP byte count and SHA256 before parsing. It checks the complete EOCD, optional ZIP64 v1 records, every central and local header, exact raw name bytes, safe unique paths, unique offsets, method/flag/version domains, exact extras, complete descriptor sizes and CRC, all local byte intervals, central extent and complete EOF. Intervals must cover from byte zero to the central directory without gaps or overlap. The immutable admitted structure is associated with the same byte-array object.

member rechecks the complete compressed interval identity, executes bounded stored/raw-DEFLATE decoding and verifies exact expanded length and CRC32, then returns the complete expanded bytes and SHA256. It does not extract paths or evaluate archived code.

The initial supported domain is single-disk methods 0 and 8, version-needed 10/20/45, safe ASCII names when no UTF-8 flag is present, strict UTF-8 otherwise, and ZIP64 EOCD size 44 with no extensible sector. Default profiles reject unknown extra fields; inert metadata extras require an explicit profile allowlist. No directory entries are expected. Any actual format outside this domain must be retained as a real refusal and reviewed before an explicit narrowly scoped revision. This is not a universal ZIP implementation.

## Replay

Read replay-inputs.json and replay.js as complete immutable UTF-8 blobs. Construct the loader with new Function("return (" + replaySource + ");")(), then call replaySaved6ReceiptZIPPreparation(packet, readBlobRawString). The callback returns the complete immutable blob text. All inputs and the entire result are checked, with deterministic read order and exact output equality.

The decoder, complete derivation, source profiles and review can be inspected independently. No Python, filesystem, HIA, native application, Torch, archive code, CI rerun or ref mutation was performed by this preparation.

## Primary format sources

ZIP APPNOTE 6.3.11 PRELIMINARY: https://pkware.cachefly.net/webdocs/casestudies/APPNOTE.TXT (local/central headers, data descriptors, ZIP64 and EOCD).

DEFLATE: https://www.rfc-editor.org/rfc/rfc1951.txt.

These references describe the format; actual receipt layout will be established from whole fixed ZIP bytes supplied by the separate bounded relay.
