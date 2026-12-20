# Complete fresh clone-release evidence

The candidate source is `36e91ef9c68841ced1b990c5408b280c41ecede770f32f0314c5f42daf7081f5`; its fresh native
image is `b8c3ff762d47bb62ea0c4240f0bb5de10b9e1bae6aff9acbbf2fd3b1ad5b6933`. All records here were produced after
the executor reset in a new persistent workspace directory. The old raw
unpublished release attempts were lost; [RESET_RECOVERY.md](RESET_RECOVERY.md)
states exactly which partial observations remain and which records do not.

| Fresh run | Passed / total | Native image |
| --- | --- | --- |
| basis-release34-v1 | 9 / 34 | `69b2bb5bab65c6b917da22b7e9f61ba7bf9d07be3ef9fd297d5e6aea73cce39b` |
| candidate-release34-v1 | 34 / 34 | `b8c3ff762d47bb62ea0c4240f0bb5de10b9e1bae6aff9acbbf2fd3b1ad5b6933` |
| basis-focused20-v1 | 19 / 20 | `69b2bb5bab65c6b917da22b7e9f61ba7bf9d07be3ef9fd297d5e6aea73cce39b` |
| candidate-focused20-v1 | 20 / 20 | `b8c3ff762d47bb62ea0c4240f0bb5de10b9e1bae6aff9acbbf2fd3b1ad5b6933` |
| candidate-flatten46-v1 | 46 / 46 | `b8c3ff762d47bb62ea0c4240f0bb5de10b9e1bae6aff9acbbf2fd3b1ad5b6933` |
| candidate-shape68-v1 | 68 / 68 | `b8c3ff762d47bb62ea0c4240f0bb5de10b9e1bae6aff9acbbf2fd3b1ad5b6933` |

All 222 cases have complete recorded request/response bytes, independently
verified frame hashes, lengths and response records: **4,480
frames**. The 196 passing cases end with native exit 0 and clean EOF. The 26
expected basis failures end after native status 9, with client SIGTERM and
`clean_eof=false`; their complete frames, traceback, stderr and termination
records are retained. They are not converted into native-success receipts.
There were no automatic request retries. Every new candidate case passes.

The build/resource reports bind all 37 fresh build inputs, all 31 units,
all 32 cold process terminals, all objects and their external relocations,
the complete link request, the ELF, the stack calculation and the unchanged
14 limits. The inverse of the two replacement bodies is the exact published
d666 source. Only unit 04 changes; 30 object digests remain exact.

Two post-reset setup controllers initially failed before native compilation:
the first assumed a nonexistent manifest `limits` field, and the next used
the wrong reader callback signature. Both unchanged scripts and complete
failure receipts remain in the archive. The independent corrected verification
then passed. The portable materializer was run and all 33 outputs matched
the persistent source; its temporary output was only a duplicate, and the
complete receipt and correspondence are retained persistently.

## Restore every original

`originals-manifest.json` indexes each regular file, exact byte length,
SHA-256 and mode. The numbered base64 parts encode one complete XZ-compressed
USTAR stream. The restore tool verifies all part, compressed, tar and member
bytes before reporting a complete result. It uses streaming decompression.

```sh
python -I -S -B reports/f64_clone_view_public_release_v1/restore.py \
  --output NEW_RESTORE_DIRECTORY --report NEW_RESTORE_REPORT.json
```

To verify every archived byte without a duplicate expanded tree:

```sh
python -I -S -B reports/f64_clone_view_public_release_v1/restore.py \
  --verify-only --report NEW_VERIFY_REPORT.json
```

`--compare-root EXISTING_ORIGINAL_DIRECTORY` also compares every member
with its actual source file and checks each original's physical identity
before and after. The completed streaming comparison is published with the
archive. Packaging-controller and archive-verification receipts are loose
report files to avoid recursively archiving a running controller.

The archive includes the complete persistent candidate and basis source,
build inputs, toolchain, basis image/receipt, cold objects/streams/link/ELF,
all six fresh suites, raw transport traces, executed Python source snapshots,
new setup failures, reconstruction scripts, resource/frame verifiers,
protocol evidence and static review. Publication-tool receipts and the final
remote-byte readback are retained alongside the local delivery and name the
unreferenced commit after it exists.

No default profile or qualification flag is changed. The new source does
not inherit owner, source33 or original35 proofs. These tests do not execute
Torch or claim strict numerical interoperability or full PyTorch completion.
