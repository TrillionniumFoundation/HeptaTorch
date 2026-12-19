# Portable 3811 optimizer reproduction

This entry reconstructs the frozen 3811-function HIA runtime from committed archives, checks its complete source, builds two independent native images, and runs the original frozen optimizer consumers. Run it from a checkout containing the three dependency directories listed in `candidate.json`.

## Run

Linux x86-64 and Python 3.11 or newer are required. Choose an output directory that does not exist:

```sh
python3 -I -S -B tools/current_runtime/optimizer_scalar66_powcompat3811_v1/reproduce.py \
  --output /tmp/heptatorch3811-fresh \
  --beta27
```

The wrapper locates the checkout from its own file. No previous `/run` workbench, personal checkout location, compiler on `PATH`, installed Torch, or external reference environment is required. All compiled programs come from the archived, pinned HIA compiler and linker. The frozen reference JSON files come from complete committed evidence; this command does not resample Torch.

The same operation has one independent Make target:

```sh
make -f tools/current_runtime/optimizer_scalar66_powcompat3811_v1/Makefile.inc \
  native3811-reproduce HT3811_OUTPUT=/tmp/heptatorch3811-make HT3811_BETA27=1
```

The Make fragment can also be included by a repository Makefile. It does not edit that file. `HT3811_PYTHON` selects the Python executable.

## Explicit input paths

`--compiler`, `--linker`, `--oracle48`, and `--oracle8` can point to existing copies. Every supplied file must match the corresponding complete byte count and SHA-256 in `candidate.json`; a different compiler or newly sampled reference is rejected. `--oracle-beta27` supplies the frozen beta27 JSON and enables that optional matrix. Without overrides, the wrapper restores all required inputs itself.

The Make equivalents are `HT3811_COMPILER`, `HT3811_LINKER`, `HT3811_ORACLE48`, `HT3811_ORACLE8`, and `HT3811_ORACLE_BETA27`. Set `HT3811_BETA27=1` to enable beta27 without an explicit reference path.

## What is checked

| Stage | Required result |
| --- | --- |
| Base restoration | Original content-addressed archive; all 95 files and modes verified |
| Source recovery | Complete source archive, 3811 functions, grammar, SSA, call arity, complete parent and changed-function inverse |
| Paired build | Original 31 units; 66 complete products identical in bytes and modes to both builds and the frozen 3811 receipt |
| Public48 | 48 cases; 384 cycles; 9312 snapshots; 111744 fields; 37536 frames; zero differences |
| HTOPT065 wide8 | 8 cases; 64 cycles; 1552 snapshots; 18624 fields; 6252 frames; zero differences |
| Boundary88 | 88 cases; 3064 snapshots; 8976 frames; all original transaction assertions replayed |
| Optional beta27 | 16 cases; 128 cycles; 3104 snapshots; 37248 fields; 12504 frames; zero differences |

All original plans, public wire formats, readers, expected values, zero-tolerance comparisons, and negative controls are unchanged. Pure comparison must record zero process attempts and zero Torch import attempts. Boundary88 remains a transaction-contract check; it does not confer an independent Torch numerical qualification for extreme counters.

The image limit remains 16 MiB. All original compiler/linker limits are checked as a complete dictionary, including 1 MiB source and object limits and 64 maximum linker objects. The original process supervisor and each original build phase retain the 1200-second deadline. The wrapper adds only explicit compiler/linker arguments to the original build script and verifies a complete inverse of that change.

## Outputs and scope

A successful run writes `report.json`, all original phase controls and stdout/stderr, recovered inputs, generated source, both complete builds, native observations, and complete pure reports below the selected output directory. An interrupted or failed run is retained in its original directory; use a new output directory for a corrected rerun. A success requires the final report plus every recorded phase, rather than the presence of a native image alone.

`VALIDATION.md` lists the checks for reviewing the resulting evidence. `candidate.json` contains the immutable candidate pins independently of the orchestration code. Any future candidate needs its own complete source/build/regression qualification.

This entry qualifies only the matrices above. It does not transfer qualification to the original 14/35-case formal matrices or establish a complete PyTorch rewrite. Those broader completion gates remain HOLD.
