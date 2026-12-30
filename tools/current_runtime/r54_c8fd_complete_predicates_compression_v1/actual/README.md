# Complete original ScalarType contract artifacts

Actual compression job `1a2c5a09b14-49c7-1e013` completed with exit 0. Both fixed original files were read completely three times with unchanged nine-field file identity. Compression, complete decompression, EOF, Adler32 and whole-byte equality passed on the H host.

Root then read all 19 version-pinned binary pages, checked both complete compressed SHA256 values, and independently decompressed all 17,240,932 original bytes locally. The 17,236,288-byte predicate document has SHA256 `298b06017baa109522095763c2aac289ac8453a71580071cea19e7e5e3fe40ca`; the original 4,644-byte final report has SHA256 `8bbdc05768554b475c31588394a6150abf639f9278f1019527e9d198d3d6665f`. The complete predicate document was not reparsed or reserialized.

`PREDICATES_TRANSPORT.json` and `REPORT_TRANSPORT.json` retain every original byte through a single zlib stream and canonical base64. Run `python -I -B VERIFY_COMPLETE_ZLIB.py` beside these files to validate and recover both originals. The script retains the original integer and floating-point number text.

This is complete byte preservation of the already completed two-contract gate. It adds no native execution or broader PyTorch qualification.
