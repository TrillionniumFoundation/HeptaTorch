# Complete Owner134 source-union archive

The existing Owner134 execution `1a2c735b320-49c7-22ebf` retained a complete source-union stream. This commit closes transport and reconstruction of that original stream; it does not rerun the owner model or transfer its result to the merged client endpoint.

## Exact archived bytes

- All 59 original fixed-version binary-read response texts are retained without reserialization or an appended newline.
- Compressed stream: 3,820,814 bytes, SHA-256 `b1a5dfa84dc4de029950f8d8b0a718b899d04db4ac14608b042f6a75731099f6`.
- Complete decoded JSON: 49,728,384 bytes, SHA-256 `da7c8053fdd7a91d3b6ad4d15969943d54781b8d62c241f703fcdc1167b4baf3`.
- Original version: `66306:94112561:3820814:1798638555072315301:1798638555072315301`. The complete file-info results before and after reading agree, including metadata.

## Verification

Run `python3 -I -S -B tools/current_runtime/r54_owner134_complete_union_archive_v1/VERIFY_UNION_ARCHIVE.py`. The checker verifies every original page text against the manifest, continuous offsets, each chunk hash, exact version, final EOF, complete compressed hash, one complete zlib stream with no trailing data, decoded hash, strict UTF-8, and unique JSON keys. The retained actual local run exited 0 in 1.622066626 seconds, with maximum RSS 168,772 KiB, inside CPU 30 seconds, alarm 45 seconds and address-space 768 MiB bounds. Its full original terminal output is included.

The complete decoded document has top-level keys `files` and `schema`. It remains reconstructible from the original page records, without duplicating a 49.7 MB decoded file in the repository.

The returned Owner134 result and its full predecessor relation were already committed at `a19ac33806a4741e452fe1e7b86f36d7ea585da8`. This additional archive preserves their complete source union. Unified-client Owner134, complete SOURCE admission, native numerical tests and whole PyTorch acceptance have their own execution gates.
