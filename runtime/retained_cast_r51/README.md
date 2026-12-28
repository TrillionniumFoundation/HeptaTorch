# Portable retained-cast R51 native source

This package contains all 82 HIA source/tool files and both complete 14-file
Python protocol clients. It includes the verified capacity reduction,
retained complex gradients, low-rank real-cast kernels, public opcode 60018
publication fix, complex-source dispatch, high-rank half flag handling, and
the strict low-rank cast live-Owner correction.

The source archive is bound to a real, fresh 64-compiler/one-linker build:

| Artifact | Identity |
| --- | --- |
| Source archive | 2,537,128 bytes; SHA-256 `9b19b91af4b4745c7fa5537d1cfebd5b4f15afc62d0ff6bc61bece3648cbf46a` |
| Native executable | 16,723,968 bytes; SHA-256 `05ecd9764ade57fccade230ff378d6a9b9430b09993a2300c5b5bd57a33b7310` |
| Image headroom | 53,248 bytes below the original 16-MiB limit |
| Complete source | 4,455 functions, 44,254 blocks, 210,746 instructions; 64 units |

`SOURCE_INDEX.json` pins every archived file. The shared portable entry verifies
all members, rejects unsafe or duplicate archive entries, restores exact tools
when none are supplied, cold-builds all original units, and requires the final
native image to match the package hash. All fourteen original build limits
remain unchanged. The package was independently restored into a fresh directory
and cold-built again; that execution reproduced the exact native hash above.

## Build

Use Python 3.12 or newer with assertions enabled. The native target requires
Linux x86-64. From the repository root:

```sh
make r51-native HT_R51_OUTPUT=/absolute/path/to/fresh-r51-build
```

To restore just the complete source and clients:

```sh
make r51-source HT_R51_OUTPUT=/absolute/path/to/fresh-r51-source
```

Each output path must be fresh. The source-only command supplies no native
runtime qualification. The existing R50 target continues to build its separately
pinned image.

After a native build, the actual executable is `native/heptatorch` and the two
clients are `candidate/client14` and `candidate/canonical-client14` beneath the
output directory. For an existing exact toolchain, use the same portable entry
directly with its `--compiler` and `--linker` options:

```sh
python3 -I -S -B tools/current_runtime/r50.py \
  --package runtime/retained_cast_r51 \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session \
  --output /absolute/path/to/fresh-r51-build
```

## Same-image behavior

On this exact image, each original client passed the 104-case live-Owner probe,
including 888 live audits, 512 gradient-byte checks, 256 forward-byte checks and
104 final cleanup audits. Original cases 2803 and 2804 independently matched
their original observations and completed their full wire replay. Complete
source, build, before/after and original-case evidence is in
[`cast_live_owner_r51_v1`](../../tools/current_runtime/cast_live_owner_r51_v1/README.md).

The separate original160 retained-gradient population currently has 68 exact
matches per client on this image; 80 gradient-clear cases and 12 seed-alias or
version cases remain for the next composition. Full high-rank gradients and
the full PyTorch contract registry remain separate acceptance work. The image
does not inherit passing populations measured on other native hashes.

The R51 workflow performs a fresh remote cold build and both 104-case live
probes when this package or its execution paths change. Workflow creation is
not a claim that a remote run has completed; actual run records are retained
separately.
