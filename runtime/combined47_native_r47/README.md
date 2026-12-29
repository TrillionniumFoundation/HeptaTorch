# Combined47 native HIA source

This package makes the current combined47 candidate reproducible from a complete 110-file source assembly: 82 source files, the 14-file canonical client, and the separate 14-file matching client. It contains the 38 high-rank complex changes and nine exact-forwarding changes, plus the float8 seed-error diagnostic correction in each client's own complete `_tensor.py`.

The original package at `runtime/complex32_native_r47` and its `r47-complex32-*` targets retain their historical `9cc20272...` image and results. This package is bound to the current source index and the `3b17c3b2...` image listed below.

## Restore or build

Use Python 3.12 or newer, with assertions enabled. Native compilation requires Linux x86-64. Choose a fresh output directory for each command.

```sh
make r47-combined47-source HT_R47_COMBINED47_PYTHON=python3.12 HT_R47_COMBINED47_OUTPUT=/tmp/heptatorch-combined47-source
make r47-combined47-native HT_R47_COMBINED47_PYTHON=python3.12 HT_R47_COMBINED47_OUTPUT=/tmp/heptatorch-combined47-native
```

The executable is `native/heptatorch` below the chosen native-build output. The restored clients are `candidate/canonical-client14/heptatorch` and `candidate/client14/heptatorch`; the complete source tree is `candidate/source82`.

The existing entry point can also be used directly:

```sh
python3.12 -I -S -B tools/current_runtime/r50.py --package runtime/combined47_native_r47 --output /tmp/heptatorch-combined47-native-direct
```

Add `--source-only` to restore without compiling. To use an already restored exact toolchain, supply both `--compiler /absolute/path/stack-module-compiler` and `--linker /absolute/path/stack-linker-session`. Otherwise the unchanged driver restores the repository's pinned compiler and linker.

## Preserved build contract

The driver `tools/current_runtime/r50.py`, the complete source82 cold builder, and the exact toolchain-restoration code are unchanged. The native build retains all 64 units, 64 compiler children plus one linker child, and all 14 original limits. The original image limit remains 16,777,216 bytes. The recorded current image is 16,769,024 bytes, leaving 8,192 bytes of headroom.

The complete HIA runtime has 4,461 functions, 44,269 blocks and 211,637 instructions. The archive contains 32920153 bytes across exactly 110 original files. Every relative member has a byte length and SHA256 in `SOURCE_INDEX.json`. The loader checks the complete archive and every member, and the build verifies the expected current native image.

## Actual current evidence and qualification

The current candidate passed its complete 110-file structure check and a fresh original 65-child cold build. Its two clients independently passed all 196 fixed high-rank complex64/complex128 cases, with 98 cases from each source dtype, preserving the original 1200-second/4-GiB native budget and the seven original reference batches.

The full 196-case observations are byte-identical between clients. Each client's own complete wire capture/replay and Owner records were checked independently: canonical has 171,477 capture frames, matching has 180,337, and each has 1,974 Owner reads, 1,372 autograd checkpoints and 196 case-release records. The complete old-to-new strict comparison changes only the first-backward error message, type and qualified type for original cases 2926–2929; all other observation fields, including later valid backward steps and gradients, remain unchanged.

Those results establish the stated 196-case population only. Complete SOURCE admission and the full original 3,043-case population remain unqualified in this package. No historical `9cc20272...` SOURCE, machine, 257-case or other execution qualification is transferred to this candidate. The current 257-case runs are separate evidence and are not asserted by this package snapshot. A local source restore or native build also does not grant numerical or full PyTorch compatibility qualification.

Packaging executes no compiler, linker, native runtime or Torch model. `PACKAGE_REVIEW.json` records the original loader's actual source-only readback, complete 110-file equality, original build identity and this scope. `ORIGIN_SOURCE_INDEX.json` preserves the exact original index bytes, including their evidence paths; the portable build uses only the relative `SOURCE_INDEX.json`.

## Identities

| Material | SHA256 |
| --- | --- |
| Current original source index | 2a124c73802a32ce90922926358795ef58468190df19a9a2119375935408453b |
| Current native image | 3b17c3b2b83a19f4f30a42ac2ccae03da5ad9d5b7ba26eeddbf074553592ee72 |
| Current fresh build record | 316b6446ed20ba09db7e40246433d39df1c2760fdcf3e05bfc0c9a49e2e0fb07 |
| Aggregate HIA runtime | 43f021a8e770ce7741d5e7a473975915ef4b2e539cc3a31d4a46b4244fa3083a |
| Portable source archive | c4e7360c00a507ee53e6e6b562d6a0577f872c8bc176c91b1c2feb27b1d96f2c |
| Portable relative source index | ee4e6ec5c8f9f25045d30e43ad3f3a6b79bdf70c9768867240b4130c7a00a717 |
| Unchanged original cold builder | 7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46 |
| Unchanged package entry point | d036426e0a55eb3425cf0152e6f1df1964e758eff6c1075cc5219dff50b6769c |

The source archive is 2566800 bytes. Its deterministic tar metadata uses sorted member names, regular files, fixed permissions and zero timestamps. Original file contents are preserved without transformations.
