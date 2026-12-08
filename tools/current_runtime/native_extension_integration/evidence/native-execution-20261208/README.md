# Complete native909 execution evidence

The exact909-function/17-object native image passed all29 declared finite CPU matrices in the actual `native909-all29` execution. This directory publishes the complete original archive in eight ordered parts:48,061,720 compressed bytes,8,691 raw files and746,962,126 raw bytes, plus provenance and manifests. All8,709 archive members were independently read back. Two cold builds and every matrix are bound to source `84a61713f7fe03af421f021f53941ec0e910e89b370acc1e4a73cdb50725462e` and ELF `7e95fd6f422f85383fba7f9d903aa1c73e49e74fff991ab1873f50027180e1f8`.

## Verify after cloning

From this directory:

```sh
sha256sum -c SHA256SUMS
cat complete.tar.xz.part000 complete.tar.xz.part001 complete.tar.xz.part002 complete.tar.xz.part003 complete.tar.xz.part004 complete.tar.xz.part005 complete.tar.xz.part006 complete.tar.xz.part007 > /tmp/native909-complete.tar.xz
python3 -I -B verify_archive.py /tmp/native909-complete.tar.xz --expected-sha256 a9dc1ae60dc5cea561a43ca30a63d5de8fbb0e3719df1657d31269a082585057
```

The standalone reader uses Python's standard library. It extracts no file and executes neither Torch nor native code. It checks every original manifest entry's bytes, SHA-256 and mode; the single complete XZ stream and zero TAR tail; all29 exact matrix names and actual report hashes; the same source/ELF throughout; and both cold builds'17 compiled objects. `verification.json` records its actual complete successful readback. `pack-verification.json` and `receipt.json` retain the original packaging-stage records byte-for-byte. The original receipt's `uploaded_to_github:false` describes that earlier stage; the archive parts and immutable blob identities in `archive.json` record this later publication.

The complete raw streams, expected bytes, actual process outputs, input snapshots and compiler/linker/oracle provenance are inside the archive. Four inherited matrices have no numeric `cases` field, which remains absent; no aggregate case total is invented. This execution qualifies only its exact909 image. The later919 and927 images require their own complete runs. No full PyTorch declaration, derivative contract or system gate is closed by this finite evidence.
