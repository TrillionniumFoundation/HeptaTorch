# Original94 complete TAR metadata independent review

This is a report-only continuation of the independent 50,926-check source/process/custody review. It consumes the complete original 22,489,930-byte TAR proof from all 25 original parts in the accepted 117-file receipt. Neither the original archive reader nor any application is run.

The reviewer ran once on the complete original proof and passed 362,365 checks. Every one of the 7,817 complete raw header byte sequences was independently reconstructed from its original manifest row and compared byte for byte: 3,550 plain regular headers and 4,267 PAX path headers. All actual names are ASCII, and the longest evidence-prefixed name has 125 characters. The finite ASCII support domain is explicitly checked; it is not silently generalized to other archives.

The complete original CPython 3.12.3 tarfile.py is included as the writer-format source. This is a source reference and does not assert that an unknown runner used that exact micro version. The fixed original receiver's actual complete source already regenerates each header with TarInfo(PAX_FORMAT). The independent JavaScript reconstruction preserves the checksum's NUL-space ending, ordinary/PAX non-device fields as all NUL, zero uid/gid/mtime and names, octal numeric limits, exact PAX self-inclusive record length, and all padding.

All original physical fields, including unsafe integer timestamp lexemes, are preserved and compared to the complete original manifest. Every member path, mode, full payload identity, original order and header/payload/alignment interval is checked. The complete selected-original path array has 100 entries and remains an array.

The calculated recorded extent is:

- headers: 8,371,712 bytes;
- payloads: 875,585,714 bytes;
- member alignment: 1,990,990 bytes;
- payload end: 885,948,416 bytes;
- final two zero records and full record padding: 6,144 bytes;
- complete TAR extent: 885,954,560 bytes.

The result records all 7,817 rows with complete header SHA256, full payload identity, exact offsets and modes. It is serialized as compact JSON plus one LF; the complete result is 2,128,846 bytes.

## Evidence boundary

No raw ZIP, gzip, TAR payload or Owner stream was downloaded here. Header bytes are present in the complete original proof and are independently reconstructed and compared. Payload SHA256, zero alignment/EOF observations and the materialized-TAR SHA256 remain the original receiver's recorded full-byte observations, bound to the accepted complete proof and source; they are not presented as a fresh read of 875 MB of payloads. No Python, native, Torch or HIA code is executed.

The historical3439 qualification and Root's two independent complete native94 numerical reviews remain separate from current3777. Global qualification is not changed here.

## Replay

The exact immutable inputs are in input-manifest.json. To independently rerun:

    const replay = new Function("return (" + loaderRaw + ");")();
    const value = await replay(packet, readBlobRawString);

Use replay-inputs.json as packet. The callback returns complete immutable Git blob text. The loader reassembles all original parts, verifies every whole identity, invokes reviewOriginal94CompleteTARMetadata(input, identityUtility, losslessJSONParser), and requires the entire compact output to match review-result.json.

The author executed the full data reviewer once and released the 22 MB proof and all part caches afterward. A second full parse through this loader was left for independent replay instead of repeating the same large data audit locally.
