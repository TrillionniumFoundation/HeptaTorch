# Complex32 native HIA source

This complete portable assembly contains 82 source files and two 14-file clients. It includes complex32 allocation, typed reads and writes, packed gradients, high-rank casts, tracked integer conversions, named and channels-last views, mutation/version checks, and the high-rank in-place fill repair. Low-rank tracked complex64/128 integer conversion is also integrated.

## Rebuild

Use Python 3.12+ on Linux x86-64. Each output directory must be fresh. The existing driver restores the repository's pinned toolchain.

    make r47-complex32-source HT_R47_COMPLEX32_OUTPUT=/tmp/heptatorch-c32-source
    make r47-complex32-native HT_R47_COMPLEX32_OUTPUT=/tmp/heptatorch-c32-native

The executable is native/heptatorch below the selected output. The existing tools/current_runtime/r50.py driver also accepts --package runtime/complex32_native_r47, --output, --compiler and --linker.

The exporter reconstructed all 110 files through the original package loader and verified every source byte. The source archive contains 32905832 uncompressed bytes, compressed to 2560376 bytes. The source contains 4461 functions, 44289 blocks and 211694 instructions.

## Complete original Complex32-input population

Both original clients now match all 257 Complex32-input cases from the frozen 3043-case plan, with zero differences. Every original observation, strict comparison, warning mode, Owner capture and native replay was preserved. All five original reference batches completed for each client, with ten native capture/replay children per client. The observed aggregate limit remained 4 GiB and the wall limit remained 1200 seconds.

| Client | Matched | Differences | Elapsed seconds |
| --- | ---: | ---: | ---: |
| Canonical | 257 | 0 | 677.645534 |
| Matching | 257 | 0 | 803.676184 |

An independent recount reread the entire frozen 3043-case plan and reference, repeated every exact comparison for these 257 cases, checked all recorded difference fields and verified all Owner/replay completion records. The complete canonical and matching observation files are byte-identical. Full records and the independently recounted earlier 159/257 and 253/257 endpoints are in ../../validation/r47-complex32-joint-population-39d4e389-v1.

The earlier portable image 83e04701 had 153/257 exact matches. Successive integer, rank-N and mutation repairs produced 159/257, 253/257 and 257/257 on their separately pinned images. Previous failures and their complete reports remain archived.

## Native construction and complete machine checks

The fresh original 65 build completed in 20.464076 seconds with all 64 compiler children and the linker successful. The image is 16,769,024 bytes, leaving 8192 bytes under the original 16 MiB limit. All original 14 limits remain unchanged.

The complete machine reader decoded all 64 objects, reconstructed every linker input byte and checked the final ELF. An independent algorithm recomputed all 8367 graph nodes and matched every archived per-function longest path. The maximum path is 459952 bytes; required stack with the original 4096-byte reserve is 464048 bytes. The full machine records are in ../../validation/r47-complex-cast-joint-machine-39d4e389-v1.

| Material | SHA-256 |
| --- | --- |
| Native image | 9cc20272f62172dd6ab82998dc2fcb7b711bc39b78ae47726a1aecd70c5b60d3 |
| Aggregate HIA source | 9d34eb6dd977dfac43c5d6cd68f2634abc09b4c9a7e62d382b14664d883f1725 |
| Source archive | 93acd09da500cb5bb055b2f8cb5aeb6d2deee4b9e3ec47bfb778d906d421cfc6 |
| Original source index | 1d958c1f5d98b3b77058932f42fe13a04c61c5371972a1bb7a9e2b4e50e08481 |

SOURCE_INDEX.json binds every relative member and expected image. PACKAGE_REVIEW.json binds the portable export to the immutable source/build records. Complete SOURCE admission, the complete 3043 population and the remaining full PyTorch contracts continue as separate gates; the 257-case result covers every original Complex32-input case, with each result bound to this exact image.
