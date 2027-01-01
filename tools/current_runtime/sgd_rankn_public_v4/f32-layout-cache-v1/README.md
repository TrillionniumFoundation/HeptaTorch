# Private v4 Float32 rank-N sorting cache: complete source and case11 evidence

This isolated source candidate fixes the observed Float32 rank64 strided decay/maximize frame bottleneck without changing the original shared layout functions or any execution limit.

## Exact source relationship

The parent is the complete 4,506-function a9d1d18f runtime. Six new private v4 sorting functions are added and exactly two existing v4 callers are redirected. All other 4,504 parent function bodies, all six original shared Float32 sort functions, and the complete eleven-function metadata closure remain byte-identical. The new runtime has 4,512 functions, 44,635 blocks and 211,027 assignment instructions; its full SHA256 is 2537c6e86d926061fdab3fa99d53d68c02876071da38cd4476beee4076be44ad.

The complete 113-file package changes runtime, unit24, manifest and PROFILE only. The original builder actually passed all 64 unit checks in 1.476291989 wall seconds / 1.47577856 CPU seconds under the original 10 CPU / 15 wall / 256 MiB source limits. All fourteen compiler/linker limits are unchanged. No compiler, linker or native application was executed for this candidate.

The source checker verifies complete forward/inverse function relations, typed SSA, every block edge and immutable cache parameter, all original comparison/exchange/zero-stride/size-one branches, and the read-only metadata closure. All fourteen predeclared actual HIA mutants were rejected. The first checker rejected an omitted readbuf vocabulary entry; the complete failure and exact repair remain included.

## Complete case11 observation

The original unchanged VM and complete sixteen-frame observer ran on ai395 under 90 CPU seconds, 120 worker-wall seconds, 150 outer seconds, 2 GiB AS, nice19 and 20,000,000 VM steps per instance. The outer H process independently requested MemoryMax=2 GiB. Its actual worker CPU was 15.920977977 seconds, wall 15.922935795 seconds; the original launcher completed in 15.969704690 seconds with exit0, both EOFs, reaped child, gone process group and zero retries.

The formerly failing ninth frame now completes at 5,974,628 VM steps. The complete seven later refusal frames also execute with their original expected errors. All old version3 input/output/Owner/scratch buffers remain byte-identical. Complete case11 custody includes 172 worker outputs plus five report/launcher roles: all 177 members, all declared gzip inverses, physical input identities and original process streams are retained.

The old a9d case11 20,000,001-step refusal and CPU-budget failure remain separately published by ledger 2764167a4bee5228b5054b02a7e75d94cb8c1f1a. New host timings are observations of this fresh physical execution; elapsed times are not an isolated cross-host performance comparison.

## Complete transport

complete-source-capsule contains a 5,904,947-byte outer ZIP, SHA256 20adb378104700a17a80d3310a82f5a8213548f919a72f5b119f365d0f08267a, including the complete 113-file inner ZIP, all 28 fixed requests and complete runtime/unit/manifest/profile/observer inverses. Its 91 fixed-version pages are fully preserved with independent per-page SHA256/Git hashes and a final same-version whole-file observation.

complete-case11-capsule contains the complete 767,255-byte / 1915eba4781bed1794a372eae03f4af1ce0f1771490b8b94aca9adb3dfedaa87 ZIP in twelve fixed-version pages. The source and case capsules retain original tool response bytes and complete indexes. Reconstruct the pages in INDEX order and require whole ZIP identity before extracting every member with its recorded CRC and complete hash.

## Remaining actual matrix and scope

The full 28-case v9 queue has now completed with 26 exit0 and two explicit step refusals. case22 and case23, Float64 rank64 transposed and strided, reach the original shared Float64 sort path at the ninth decay/maximize frame and stop at exactly 20,000,001 VM steps. Their first eight frames completed; the following seven refusal frames were not reached. Their full terminal/log receipts are included, and complete per-case output archives are a separate ongoing delivery. Neither failure is retried or relabeled.

Caching metadata ahead of comparisons requires the original public admission, accessible immutable descriptor/geometry bytes and separation from sorting scratch and relevant allocator writes. The source relation and finite case11 observation do not prove these requirements for arbitrary Owners. The executable alias/write-region proof, full remaining-capsule audit and fixed independent Torch comparison remain separate obligations. No whole Owner, SOURCE, Core, aggregate runtime or new declaration qualification is granted. Global default qualifications remain zero; explicit R53/current110 select the same two declarations nonadditively. The 2,590 / 688 / 17 denominators remain unchanged.
