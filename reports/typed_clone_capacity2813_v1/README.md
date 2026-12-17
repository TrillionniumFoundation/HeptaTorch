# Native typed clone capacity (exact2815)

The selected Half/BFloat16 direct-view clone path still imposed a 4,096-element domain in two structural checks, while its existing allocator, descriptor storage and logical-address loops support the bounded 262,144-element typed view domain. The original 40-case run stopped before backward at a valid 7,967-element clone with error 7.

This change raises only the count constants in `typedview2765_view_valid` and `typedclone2711_core_structure` from 4,096 to 262,144. Both complete previous function bodies remain named aliases. Every other parent function and nonfunction byte, all shape/storage/generation/reference predicates and the original checked-address functions remain unchanged. The composer checks the full exact2813 parent, the complete inverse, all function SSA/block arities and the acyclic call graph.

The allocator and gradient paths continue to allocate the complete `2 * count` byte storage for these two dtypes and validate the actual storage length. Indexing uses the original checked logical offsets and u64 counters. The original 1 GiB storage and 65,536-slot limits remain in force; unrelated 4,096 limits are unchanged.

## Actual result

The new 54-object cold build ran all 55 native compiler/linker processes without reused objects. Source SHA-256 is `fb55694be2e90d7b7bd214fd97d24c80b2909fe9fb7591d6b8bac62aba4a2871`; ELF SHA-256 is `156dee26bbabfbe12ce62d22fa058d9e07427ebc23f26498c609d4dc1f8e09dd`.

The complete original 40-case native body passed unchanged: 120 backwards, 1,280 protocol frames, 4,360 complete Owner observations and 4,183,703,040 logical Owner bytes. Both dtypes completed the maximum 135,201-element population, including all three backwards, held gradients, clear and final release. The full original artifact reader, all 14 cold inputs, all three outer process receipts and the entire parent source inverse passed before and after. The actual numeric child exited 0 with both streams at EOF and empty stderr.

The reference is the complete previously fresh fixed-Torch 40-case output, 76,021,686 bytes, SHA-256 `88020b70777a6f2c4a9948ad1077491eeac655b5217f47be6ede1c2d3c26430c`. The original producer and every fixture derivation are included under `tests/typed_view_zero2810_boundaries_v1`. The new gate does not substitute for the complete private-reference-environment 96-case gate.

## Preserved originals

`complete-library-readback-v1.json` identifies two retained originals: the complete cold build (including all actual inputs and the initial precompiler wrapper-label failure), and the entire successful 40-case capture. All 1,213 distinct complete Owner capsules were independently read through gzip EOF and matched to their full SHA-256. Both original ZIPs were completely read through CRC/EOF, and all returned Library attributes were checked after upload.

The exact 262,144 acceptance and 262,145 rejection probes are tracked separately from this 40-case result. Later strided-seed and special-value changes also require their own actual combined-runtime gates. The full PyTorch rewrite remains in progress.
