# Portable joint3836 build

This entry reconstructs the complete combined HIA runtime from the committed compiler, source and archive inputs. It composes the floating-step-word implementation with genuine F64 leaf-view metadata, differentiation and audit support, then builds two independent native images.

## Run

On Linux x86-64 with Python 3.11 or newer, choose a new output directory:

```sh
make native3836-build HT3836_OUTPUT=/tmp/heptatorch3836-fresh
```

The same entry works independently of the repository's other Make targets:

```sh
make -f tools/current_runtime/combined_scalar67_ad3836_v1/portable/Makefile.inc \
  native3836-build HT3836_OUTPUT=/tmp/heptatorch3836-fresh
```

Set `HT3836_PYTHON` to the Python executable when required. The Python CLI is:

```sh
python3 -I -S -B tools/current_runtime/combined_scalar67_ad3836_v1/portable/build.py \
  --output /tmp/heptatorch3836-fresh
```

The entry locates the checkout from its own file. `--repository` can select another checkout with the exact pinned input files.

## Complete execution

1. Restore all 1,225 cold originals, totaling 319,770,636 bytes, with their original modes. Materialize the complete 36-file source package in the new directory.
2. Reconstruct the complete 3,836-function source, reproduce both complete 3822 and 3825 projections, and run the original grammar, SSA, call graph and source rejection controls.
3. Run the unchanged reachability projection and capacity-aware partition.
4. Run the original paired-build supervisor and compare all 66 complete products from each independent build.

All 14 compiler/linker/stack limits remain unchanged. Each original build phase keeps its 1,200-second deadline, the original paired supervisor keeps 3,600 seconds, and the image limit remains 16 MiB. The partition retains 31 units and the 32,768 global patch limit. The outer entry allows time for its separate restoration and source phases without shortening those internal limits.

The executable is written to `/tmp/heptatorch3836-fresh/native/build/native-first/heptatorch`. The final `report.json` records the exact source and image hashes, all phase terminals and the explicit executable path. All intermediate source, both builds, compiler/linker streams and failure reports remain below that output directory.

Historical `/run` paths only identify records in the committed archive. No previous workbench, compiler on `PATH`, installed Torch, or connected reference environment is required. All copied inputs are independently reread for bytes and modes. A failed run is retained; rerun in a new output directory.

## Qualification

Build success means that the exact complete source produced two identical native images under the original limits. Numerical matrices and the original whole-runtime 35-group/F64-view gates have their own recorded executions. This build entry does not transfer those qualifications or mark the full PyTorch rewrite complete.

`prepare.py` remains available for source-only input recovery. Its fresh Git execution has passed all 1,225 originals and 36 source files; the complete build entry is tracked separately.
