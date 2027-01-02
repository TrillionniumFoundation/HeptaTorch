# Independent rel8 compiler successor — source stage v1

This package changes canonical intra-block/edge JMP and the conditional false-edge skip from fixed rel32 to a proved-in-scope rel8 choice. It is an independent compiler candidate; the D7 runtime, existing compact compiler, prior CI identities, and fourteen original limits remain frozen.

The candidate has 134 authoring/HIA functions. All 128 original signatures remain exact. Seven existing functions change (compile, parse_block, edge, instruction, function_start, relocation, fix_all), six helpers are appended, and 121 original authoring and HIA bodies remain byte-identical. The complete 1,570,691-byte generated source relation contains both complete HIA programs, every changed/new body, names, signatures, and the untouched original partition statements.

Layout starts with all eligible branches short and only expands unsafe choices. Each round evaluates one stable prefix-savings snapshot. A binary search maps targets from the original long-layout coordinate system. Final output is emitted once with the chosen widths; original function/external relocation machinery is retained, with explicit one-byte block relocation kind 7. Direct calls stay rel32. Manual CLI/Owner/error-guard branch emitters are not shortened. Original long-layout output-capacity admission remains.

Scratch occupies [1,507,360, 2,048,032) in the original 2,097,152-byte workspace. The original block-name table ends at 1,502,736. The site bound is the original 14,336 relocation cap plus 2,560 conditional blocks; no cap is increased.

The actual frozen-authoring finite interpreter passed 124 cases and rejected 10 real code mutations in 680 ms. It checks signed ±128 boundaries, forward/backward targets, a cooperative cycle, multi-round expansion, stale/mutable prefix errors, exact opcodes, direct-call mappings, and complete external relocation records against exhaustive width choices. This is a finite source-level component, not a full-machine theorem. The v2 checker failed because its JE mutation pattern was not unique; its exact original source, failure, v3 correction, and all proofs remain included.

The independent source stage ran exactly once (session 30535) and exited 0 with both streams at EOF. Actual total child CPU was 19.782355 s, wall 28.60285889399529 s, max RSS 84,076 KiB under the original 60 CPU / 90 wall / 2 GiB AS and nice 19. The unchanged HIA generator produced 514,222 bytes, 134 functions, 1,702 blocks, and 8,753 operations. The unchanged original partition/parser admitted frontend 111 declarations / 1,159 blocks / 5,918 operations and backend 67 declarations / 543 blocks / 2,835 operations. Every unit limit remains unchanged. This local source-stage result does not grant aggregate-cgroup or native qualification.

All 47 fixed input bodies are included by immutable Git identity under fixed-inputs; all original 64-bit-nanosecond report JSON remains the original UTF-8 bytes. The source stage itself binds physical input identities before and after. A materialization readback records the exact extra LF introduced by apply_patch and removed before execution to restore the frozen bytes.

Next obligations are a distinct bootstrap/native identity, convergence of the generated compiler, and complete runtime instruction/CFG/relocation correspondence. No new compiler image or runtime size saving has yet been measured. Do not inherit any previous compiler or D7 execution qualification.

Primary ISA reference: Intel 64 and IA-32 Architectures Software Developer's Manual, Volume 2, JMP and Jcc instruction descriptions (https://cdrdv2-public.intel.com/782156/325383-sdm-vol-2abcd.pdf). Signed relative branches target next-IP plus displacement; rel8 is restricted to -128 through 127.
