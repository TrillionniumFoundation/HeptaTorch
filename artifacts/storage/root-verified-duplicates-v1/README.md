# Verified release of local duplicate files

The [publication map](PUBLICATION.json) binds every removed duplicate to a complete canonical Git payload and a repository path. Root read all 41 complete Git objects and rechecked each local file's complete identity before deletion. The actual operation removed 27 compressed local publication-receipt copies and 14 transport copies, releasing 15,716,490 file bytes.

For compressed receipt copies, the preserved payload is the exact decoded receipt JSON. The removed gzip container's exact original compressed bytes are not claimed recoverable. Transport JSON files remain byte-for-byte recoverable. Thirteen payloads already have exact main-tree paths; the other 28 are explicitly anchored here without uploading different payloads.

The earlier native-image attempt encountered three hardlinks to one inode and released no data blocks. All three original paths were restored to that same inode, with link count three and complete original image bytes. Their ctime changed during that operation; the restoration report records the new observation instead of reusing an earlier physical version.

The complete [preflight](OLD_NATIVE_PREFLIGHT.json), [hardlink restoration](OLD_NATIVE_HARDLINK_RESTORATION.json), [before-release ledger](BEFORE_RELEASE_LEDGER.json) and [actual release report](ACTUAL_RELEASE.json) preserve original observations. Current HIA sources, native images, the canonical110 aggregate and complete active capsules remain retained.
