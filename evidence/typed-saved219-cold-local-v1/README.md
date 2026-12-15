# Typed Saved219: original own cold build and full ROOT reread

The candidate's own original cold build succeeded. The formal parser reported 2,090 functions, 22,845 blocks and 90,104 instructions. It freshly compiled 38 objects and performed one link, producing 120 declared artifacts. The linked ELF is 8,056,832 bytes, SHA-256 f1d2815b369be754b59efae4d7a05159268b07ec668d9c60cd7dcd96e36aa962.

[master.json](master.json) and [actual-capsule.json](actual-capsule.json) retain the complete original execution SDK, sources and metadata. The original outer process exited 0 naturally in 15.360759338 seconds with 944 stdout bytes, zero stderr bytes, both EOFs and no forced cleanup. Original 8 MiB stack, sixteen-parameter and other resource limits are unchanged.

## Complete original archive

The 4,325,380-byte original xz archive has SHA-256 30416f45677167453ac63b5f6c0434d0be68e88a03b773aabc9d676f2957136e. Nine independent base64 carrier files under transport/ preserve every byte. Decode each carrier independently and concatenate the decoded pieces in master offset order. The original binary Git identity is a computed identity, not a separately created binary blob.

[complete-manifest.json](complete-manifest.json) describes all 182 members and 64,518,292 bytes. ROOT fetched every complete carrier, reconstructed all bytes, reopened every archive member, and compared all 122 native directory files byte-for-byte against the original local files. The whole original 120-artifact reader then ran again and returned exactly the original binding, including every compiler/linker stream and the complete ordered link request.

- [root-transport-review.json](root-transport-review.json): all nine carriers, contiguous decoded extents and full archive identity.
- [root-cold-review.json](root-cold-review.json): every member identity, complete source inverses, unchanged helpers and original 120-artifact result.
- [root-cold-reader.py](root-cold-reader.py): exact independently executed ROOT reader.
- execution-source/ retains the five exact original execution files, including the full 30-edit build inverse and the reader inverse.
- [Original execution SDK](../typed-saved219-source-v1/root-execution-sdk.json) retains ROOT's actual exit-0 reader process.

This proves the original finite cold build and reread. ROOT did not run a new compiler, native numerical child or Torch during the reread. The separate [36 native cases](../typed-saved219-native36-local-v1/README.md) use this exact ELF. No formal CI promotion, full SavedVariable qualification or default-profile promotion is implied.
