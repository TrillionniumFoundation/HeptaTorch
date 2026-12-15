# Independent original76 CI

The branch-specific hia2019-original76.yml workflow reconstructs the complete
pinned toolchain and all source ancestors, cold-builds both full common2019
images, and compares all 117 artifacts. The first twelve build steps are
unchanged from the original base workflow.

The following stages verify the whole original76 source/reference inverse,
execute every original case with the unchanged four frozen comparison readers,
and read all retained frames, input copies and Owner bytes. The final reader
re-admits both complete cold images, compares every artifact identity, checks
actual supervised native/readback streams, and independently reads the full
retained original76 result a second time. All recorded input bytes are rechecked.

This gate uses the eight fixed historical reference/probe files. It does not
install or run a fresh Torch reference. The complete original live comparison
semantics are preserved. The additional offline pass establishes retained raw
byte custody and wire structure, without claiming complete independent offline
Owner semantic replay.

The workflow archives complete build roots and actual execution data, reads
every archive member, and requires a finalized artifact ID and SHA256. Failure
status and partial evidence remain visible. Source validation records 19 steps,
15 syntax-checked Bash bodies, the complete declared workflow inverse and a
successful final-reader CLI entry. These source checks are not a native CI pass.
