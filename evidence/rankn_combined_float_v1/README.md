# Combined1877 full float evidence

These five immutable binary parts concatenate to the complete xz archive.
No native or reference file was omitted to divide the transport.

```sh
cat combined1877-float-regression-evidence.tar.xz.part01 \
    combined1877-float-regression-evidence.tar.xz.part02 \
    combined1877-float-regression-evidence.tar.xz.part03 \
    combined1877-float-regression-evidence.tar.xz.part04 \
    combined1877-float-regression-evidence.tar.xz.part05 \
    > combined1877-float-regression-evidence.tar.xz
sha256sum combined1877-float-regression-evidence.tar.xz
tar -tJf combined1877-float-regression-evidence.tar.xz
```

The reconstructed archive must be exactly **36,191,352 bytes** with SHA-256
`c00ab83b9cc228ec3a329e7631406f7c22cee79a7915c6986714b9fb35fc61ef`.

The archive contains 38,673 original files (122,001,581 original bytes) and
`MANIFEST.json`. Each original byte sequence and mode was independently read
back. The separately compressed manifest has the same manifest bytes as the
archive member; decompress it with `xz -dc` for a standalone inventory.
`PARTS.json` records the complete ordered offsets, byte counts, SHA-256 and Git
blob digests, plus the full archive and manifest identities.

This evidence includes the four actual reference populations, complete private
before/after inventories, all native case frames and Owner CAS material, the
full controls, exact process streams, complete replay/comparison receipts, and
the original F64 historical-path failure. The separately identified portable
F64 reference preserves original semantic bodies and records its explicit
entry metadata adaptation.

The actual combined1877 build is independently retained in
`unified1839-combined1877-evidence.tar.xz`, SHA-256
`b5d4e28f5def08197c0a919ee15db7eec6d233325b0dc32ba4e2a01c893e9896`.
This package establishes the bounded float regression scope; it does not claim
that every combined operation or the whole PyTorch rewrite is qualified.
