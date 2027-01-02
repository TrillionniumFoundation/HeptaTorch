# Complete original execution custody

The 70 immutable carriers reconstruct two separate exact archives: original 4a70 failed view12 (104 originals) and D29 failed view12 plus exact first-133-frame capture and original/candidate source-VM results (145 originals). Total archived originals: 249 files, 11,594,204 bytes.

Every carrier was created in Git and fetched in full. Independent joins reproduce both whole ZIP hashes. RESTORE_COMPLETE_ORIGINALS.py then actually restored every member to a fresh physical identity, checked ZIP member population and CRC, raw INDEX content, each original file SHA256/Git identity, and final input/output readback. Actual restoration job 1a2d636937d-2493-17db exited 0 with both EOFs; CPU 0.120194 seconds, wall 0.241451 seconds, original transport limits 30/45 seconds and 256 MiB.

The original 4a70 and D29 native executions remain FAIL, and the original module-scoped VM v3 remains a successful reproduction of status 9. The candidate source-VM result is one lawful isolated command with status 0. Captured native before/after Owner equality was observed and never required. No native, Torch, or VM execution was repeated for capture/restoration.

The separate reference12-v2 files preserve all twelve original fixed53672 case results, its request/stdout/stderr, full report and terminal. They are additional to the 249 archive files. The old17235 failure and source core are preserved in prior dc48 delivery008312bf85bcd9b37b4e7db9859bb8f8158d79a8.

To restore, install all carrier paths from TRANSPORT.json under one directory alongside that exact TRANSPORT.json, then run RESTORE_COMPLETE_ORIGINALS.py --input DIRECTORY --output NEW_DIRECTORY. It never reuses original physical identities or changes original results. INDEX raw bytes retain all original physical metadata; the derived ledger carries only pins.
