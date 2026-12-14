# Restore the 179 files missing in census188a4

This is the complete reviewed source for one bounded restoration of the shared reference installation. The authoritative current census found 12,388 matching files and exactly 179 missing files containing 667,696,580 bytes, with all 770 required directories present. The historical restoration is code ancestry; the current missing set is taken from the independently closed 188a4 evidence.

The controller verifies all 13,337 original archive members and all 751,277,549 bytes of immutable file payloads. It stages only the 179 current missing files and publishes each with `renameat2(RENAME_NOREPLACE)`. All existing file identities remain fixed. Only the 21 direct insertion directories may change size and timestamps when their file entries are added; their inodes, modes, owners and link counts remain fixed. No target directories are created or replaced.

The original failed reference's 90 files, all 24 source inputs, original lock and archive link counts of four and two are rechecked before and after publication. Each intended move and successful move is recorded. If execution fails partway through, the original failure and partial effects are retained without an automatic rollback or blind retry.

The complete source has 19 top-level functions. ROOT verified both full derivations, the unchanged 12 current-census helpers and 14 historical helpers, all 18 package files, and the complete 9,264-byte static checker. The exact request preserves the original 600-second, CPU100, 1GiB budget and Session120. Static success does not establish a completed restoration; its own original H and complete physical outputs must be collected separately.

See [the original current census](../../../evidence/installed-mirror-census188a4-v2/README.md), [ROOT source review](../../../evidence/installed-missing179-restoration-source-v1/root-complete-static-review.json), and [the exact request decision](../../../evidence/installed-missing179-restoration-source-v1/root-exact-H-decision.json).
