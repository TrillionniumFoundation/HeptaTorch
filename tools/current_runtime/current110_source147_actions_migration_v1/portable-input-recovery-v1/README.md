# SOURCE147 complete fixed-input recovery

This workflow independently reconstructs the fixed byte inputs needed by the prepared v14 SOURCE path. It downloads exact immutable Git blobs, verifies full SHA256 and Git object identities, reconstructs the unchanged original 13-part archive, and runs its complete 88-to-90-member derivation and preflight. It then replays all 648 previously observed origin chains and the complete positioned source inverses.

The 112 local origin files are preserved in a complete, invertible 18-part capsule. The capsule contains 34,031,679 original bytes. The recorded source population contains 568 origins: 452 Git sources, four deterministic original-v14 members, and those 112 capsule members. Historical paths are lineage labels. Every new physical source is read under its actual nine-field identity, and the reconstructed bytes must equal the original fixed pins.

Each reconstruction child retains the existing byte-recovery bounds of 90 CPU seconds, a 120-second alarm, and 1 GiB of address space. The original SOURCE bounds remain 180 seconds internally, 420 seconds externally, and 2 GiB. This workflow performs byte recovery and preflight; it does not execute SOURCE, native code, or semantic models and does not retry the pending H release.

The final gate requires all 2,564 fixed paths and 1,215 unique fixed bodies. It deliberately fails while any original body is missing. The complete census and every missing path, full Git API response, source body, child stdout, stderr, and terminal record are uploaded on both success and failure. `full_SOURCE_admission` and `original32_admission` remain null.

Before this Actions workflow was executed, the recorded original recovery had 648 unique bodies. A separate actual 375-step full inverse recovered four complete source files, three of which add previously missing fixed bodies. Their union is 651 unique bodies / 140,668,290 bytes, leaving 564 unique bodies / 288,697,588 bytes. Those are observed recovery results, not results from an Actions run.

The workflow uses a fresh run-and-attempt output root and read-only GitHub permissions. Its two bootstrap files are pinned literally in the workflow, so no large repository checkout or mutable branch content is used to obtain recovery controls.
