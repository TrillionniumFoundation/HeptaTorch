# Complete original188 lifecycle execution archive

All three binary parts in this directory are committed Git blobs. Together they reconstruct the exact 16,589,088-byte XZ archive, SHA256 `7f86e3150d35a1b30f09f5bba3c8619a7abbcb5060f3cb13d05569a048b3322f`.

The complete archive contains 6,557 files, 183,213,157 bytes before TAR framing. Its standalone reader checked one complete XZ stream, all 6,558 TAR members including the manifest, every member's exact size, mode and SHA256, all member padding and the zero TAR tail. It also verified every compressed physical owner payload and the bound original source, build and report identities. The recorded verification includes 3,746 owner files representing 2,615,747,808 uncompressed owner bytes across the archived runs.

This archive includes the completed original eight witnesses, native lifecycle and physical readback, strict reference, comparison, predecessor bounds and preserved failed observations. The numerical scope remains 188 lifecycle cases on source `3508db8b269ea0dd57d2d8a8cbe7d638ecbeff4278e0e96fff1a487ebe0aeaa9` and ELF `cf9797892ae472206a468f27f09c120ebb549dbd3bf070c03f9f9c1417633a5c`. It includes selected provenance and complete custody receipts; the externally pinned official wheel and installed Torch tree are not embedded. The original predicate replay remains a separately recorded execution. Archive verification grants no new numerical qualification and does not transfer a pass to the later 972 image.

## Restore and verify

From a checkout containing these committed files, choose two output filenames that do not already exist:

```sh
python3 tools/current_runtime/empty_saved_view_lifetime/evidence/complete-archive-20261209/restore_archive.py --output /tmp/empty-saved-view-complete.tar.xz
python3 tools/current_runtime/empty_saved_view_lifetime/validation/verify_bundle.py --archive /tmp/empty-saved-view-complete.tar.xz --expected-sha256 7f86e3150d35a1b30f09f5bba3c8619a7abbcb5060f3cb13d05569a048b3322f --output /tmp/empty-saved-view-archive-verification.json
```

The first command checks the fixed manifest, all three ordered parts, each part's SHA256 and Git blob SHA1, and the full archive hash. The second runs the existing standard-library archive verifier. Neither command invokes native execution, Torch or a compiler.

The source and earlier compact reports were published in commit `94f5fc50b6a2d9bf677c0d8a9da018998c6c2ed5`. This publication supplies the complete raw archive that was explicitly pending at that commit. All project-wide declaration, derivative and system-contract closure counters remain zero; the full goal remains HOLD.
