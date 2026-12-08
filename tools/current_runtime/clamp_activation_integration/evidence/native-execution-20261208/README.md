# Complete native919 execution evidence

The exact 919-function, 17-object HIA image passed all 30 declared finite CPU matrices in the original native919-all30-v1 execution. The archive contains 11,173 original raw files (805,423,650 bytes), 298 execution-input snapshots, compiler/linker and oracle provenance, and the complete manifests. Its 11,493 members are preserved in nine ordered parts totalling 51,666,784 compressed bytes.

Two cold builds and every matrix are bound to source 04fbb49dc6502aa1ff217c8e91d48fdefb293b7b5330e1975045f1ca1058a9bb and ELF d7ef73c6150ede03d70831d449b1cc63a38f87bd7ce437166d891c8ec376fd9b. The original full run, its inherited reports, raw process streams and actual execution-input pins remain unchanged inside the archive.

## Verify after cloning

Run these commands from this directory after all nine parts are present:

```sh
sha256sum -c SHA256SUMS
cat complete.tar.xz.part000 complete.tar.xz.part001 complete.tar.xz.part002 complete.tar.xz.part003 complete.tar.xz.part004 complete.tar.xz.part005 complete.tar.xz.part006 complete.tar.xz.part007 complete.tar.xz.part008 > /tmp/native919-complete.tar.xz
python3 -I -B verify_archive.py /tmp/native919-complete.tar.xz --expected-sha256 3fbe066e9d1c001f2c8d3b6c1dd10ad95b2042238e45d3b9a2d77022c392cb86
```

The standalone reader uses only Python's standard library. It extracts no files and executes neither Torch nor native code. It requires the trusted whole-archive SHA, verifies every manifest member's size, mode and SHA-256, checks the complete single XZ stream and zero TAR tail, and retains the original 919/30 exact-suite, same-source/ELF, dual-17-object and execution-input-snapshot gates. Missing or duplicate inventory members, nonregular members, changed snapshots and incomplete qualified runs fail validation.

verification.json is the actual stdout of this standalone CLI, run against the unchanged complete archive. public-reader-process.json records the exact argv, successful exit, EOFs, script identity and stdout/stderr hashes; its complete process streams are retained beside it. pack-verification.json and receipt.json are byte-for-byte originals from the first packaging stage. The original receipt's uploaded_to_github:false describes that earlier stage. archive.json predeclares the verified part identities; actual upload completion is established separately by each returned GitHub blob receipt and the coordinator's final Git commit.

The original independent archive audit script and report are retained when present under their native919-complete-independent-archive-review names. original-copy-receipts.json binds these copies to the task's original files. These audit records are preserved as provenance; the portable download reader is verify_archive.py.

This evidence qualifies the exact 919 image and its 30 declared matrices. It does not transfer qualification to the later 927 image or close the full PyTorch rewrite. Four inherited matrices have no numeric cases field; their absence is preserved and no aggregate case count is invented.
