# Parameterized F32 Hardtanh: complete native execution evidence

This directory preserves the full original execution records for selector 65540
and graph 61. The implemented candidate contains 927 HIA functions and 17 native
objects. It was compiled twice from the same admitted source; both cold builds
produced the same ELF.

- Source SHA-256: e8ec376f7804e9dee3cc52645394cc5f57b101ab2f11c7847559454526255a8b
- Native ELF SHA-256: 7299ce7531770de2691de7aa40212994daa02af86f1c9d02cb51af0bed70602d
- Archive SHA-256: e9c6545453924a19804983ab4dffbdf82e5b407773fd38d8fe999a33256f3868
- File manifest SHA-256: e92fbe82416f2982272bf831e9fbcc7b46677d6439afeb55d6b1e082a165c619

## Recorded execution

The standard native matrix passed 3,160 cases, including 1,784 successful
backward cases, 288 forward refusals, and 44 backward refusals. The 564 view
backward cases explicitly retain and compare view gradients. The matrix also
contains 74 runtime controls and 83 source controls. Source controls are source
admission tests and do not constitute native execution.

Two separately recorded audits passed: the unchanged earlier 176-case matrix
with 96 retained-gradient cases, and 64 additional parameter witnesses with
48 saved-version error-priority cases and 16 retained-lifetime cases. The latter
recorded 48 backward errors and 32 successful backward calls. These independent
matrices supplement the standard matrix rather than replace it.

The archive also preserves the 720-case Torch-only design probe and the initial
360-case native smoke run. These preliminary observations are explicitly
separate from the complete native qualification.

The oracle is the locked CPU wheel 2.15.0+cpu, git
d0f2af8b66b20da4baa50644c0cd3f887a2eae2e. The upstream source reference
31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457 is a separate source snapshot, not the
oracle wheel's git identity. Both identities and the observed environment are
recorded in the original reports.

## Complete contents and preservation

The single XZ archive is 2,857,440 bytes. It contains 9,539 regular files and
117 directories, representing 183,619,392 bytes of original file contents.
The decoded tar stream is 194,160,640 bytes. The external manifest.json is
required for offline verification and is published alongside the archive;
it is not a member of the archive.

All eight original raw output directories are included in full. These contain
the design probe, initial cold build, smoke run, full two-build CI run, and both
independent audit output and metadata directories. Source snapshots, compiler
and linker inputs, native objects, ELF files, expected frames, full cases,
original report bytes, and sanitized terminal summaries are preserved. The
historical DESIGN.md remains its original CI-input bytes; the later completed
README is separately identified inside the archive.

The public terminal summaries omit the transport field launch_nonce and mark
that omission explicitly. No numerical result was changed for publication.

## Offline readback

The final reader completed successfully as job 1a257780a55-e37d-1e317, exit 0.
verification.json records the result; readback-job.json records the public
terminal status. The reader hashed every archived member, decoded the entire
XZ stream through EOF and checksum, checked all 68 archived native-unit source
and object links, checked 8,727 standard expected-frame links and 96 independent
frame links, verified frozen input snapshots, and compared every file and
directory in the eight original raw output directories.

Run from this directory with Python's standard library:

    python3 -B verify_archive.py --directory .

Optionally supply --original-root to compare the preserved raw directory
inventories against the original execution tree. Without that optional
argument, the reader is self-contained and verifies the archive against its
published manifest, reports, and source snapshots.

Archive readback does not run Torch or execute the native candidate. It proves
byte preservation and internal consistency of the recorded executions; it does
not create new numerical qualification credit.

## Preserved offline-reader failure

The first offline reader failed because its generic 16 MiB selected-JSON
capture cap was smaller than the original 21,349,106-byte cases.json. The
readback-history directory preserves that exact reader, archive index, receipt,
stderr, and failed terminal status. The final reader raises the cap to 32 MiB
only for that cases.json. All numerical checks remain unchanged. The native
archive, manifest, and all original execution records are byte-identical
between these two readback attempts.

This evidence directory covers the component and the explicitly listed
independent audits. The original full integration suites are published in
their own evidence directories; they are not credited to this archive.
Neither this component nor its evidence claims completion of the full
PyTorch rewrite.
