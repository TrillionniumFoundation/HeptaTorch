# Complete3391 HIA source partition

The exact shared-F32 public147 repair has 3391 core functions and 11,117,245 source bytes. The original contiguous partitioner emits 65 objects, which exceeds the unchanged original 64-object limit. The new dependency-constrained first-fit grouping uses the same 65-function, 3600-instruction and 1000-block thresholds. It emits 60 core units plus the original RNG and Owner units, for 62 units total.

Every core function body is unchanged by grouping. Complete hosted validation covers all 3391 bodies exactly once, all 3918 imported declarations and their parameter/result/effect signatures, unique global providers, and the complete module dependency graph. There are 3419 total native function definitions including the original separate support functions, and 3402 global exports. The largest unit has 232 signatures and 280752 source bytes; the original limits remain 256 signatures and 1048576 source bytes.

## Reproduction and qualification

The complete hosted plan, generator and one-block Python derivation are included. The original Python partitioner and original build_portable.py are stored byte for byte. The forward and both whole inverse transformations must reproduce the entire original partitioner. Original support sources and original block, call, DAG and SSA checkers are read from their existing repository paths with complete fixed identities.

The workflow runs the published shared147 HIA composer, checks every byte against all four published3391 parts, executes the unchanged original source checks on every function, and runs the original partitioner. Its exact 65-unit refusal must occur at the original64-object gate and every emitted original unit is retained. The new partition must then pass the unchanged source validator and match every complete planned unit and the entire manifest. Finally the unchanged builder's separate check-only entrypoint repeats the original source gates. Every whole input is reread at the end.

Each of the four Python subprocesses keeps its complete stdout, stderr, invocation and completion record. A 600-second per-process limit remains explicit. Complete result and source proof files are exported through the existing strict zlib chunk format and also retained in the full artifact, including failures.

The hosted source partition has passed. Actual Python execution is pending this workflow. The workflow does not execute the compiler, linker, native runtime or Torch and cannot qualify native or numerical behavior. The existing native3215 workflow and all original historical partitioners remain unchanged. Overall qualification is HOLD.
