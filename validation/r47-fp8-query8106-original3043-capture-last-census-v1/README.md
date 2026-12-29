# Incomplete capture: last persisted Owner checkpoints

This is a bounded, read-only follow-up to the original 26509ccc canonical full3043 timeout. It reads the already frozen partial diagnostic proof, filename metadata within the exact three unfinished Owner directories, and only their final four census files each. No wire is reread, no model or native program executes, and no original file is changed.

The actual process exited 0 under 15 CPU seconds / 512 MiB / 30 seconds. Its report records 1,983,391,712 ns wall and 272,214,264 ns CPU before final report persistence. All raw request, code, PTY and report bytes are preserved; the 38,563-byte zlib proof restores 383,292 exact bytes and includes all twelve full census texts plus the complete filename lists.

Task 3 last persisted case-507-backward-1-after at frame 89,008; the cancellation was query96/mode7/action2 at frame 89,017. Case 507 is float16→complex128, rank 2, dense. Task 4 last persisted case-637-before-to at frame 89,804, then cancellation at 89,855; that case is bfloat16→float16, rank 3, strided. Task 5 last persisted case-748-before-to at frame 77,773, then cancellation at 77,809; that case is bfloat16→float8_e4m3fnuz, rank 4, strided.

These are checkpoint bounds, not claims that subsequent operations, Owner comparisons, numerical cases or full3043 completed. The three directories contain 1,237, 1,253 and 1,083 consecutively named census files. Their final complete census records show next_node 2,889 / 2,916 / 2,524 with only 8 / 3 / 3 live descriptors and 64 owner slots. This supports inspecting scan cost over historical descriptor extent; it does not by itself prove which native helper accounts for the elapsed time.

The earlier filename-only search is also retained: V1 was rejected for a zero bytes limit; V2 hit its five-second search limit after 49 entries and had incomplete coverage. It was not used to identify a final checkpoint. The actual bounded follow-up used complete directory filename metadata instead.

Original full3043 remains incomplete and matching has not been launched.
