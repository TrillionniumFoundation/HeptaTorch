# Build the current3777 HIA runtime

The current native entry builds the complete 3,777-function HIA core and its RNG/Owner support through the original seven build phases, followed by input custody. The compiler, both streamed linkers and both complete runtime images are rebuilt. Each runtime has 63 independently compiled units.

Runtime functions are compiled from HIA. CPython supervises the original build programs and reads their complete reports. The registered baseline has an actual double-cold build receipt from run 50461919395 and both images have SHA-256 `8492f4f85a287332f01fa81be95cf321a75894a6e1b0df86413668edde80e0cd`. Current3777 application qualification remains in its separate Original94/Bool25/Saved6 matrix.

## Required source checkouts

| Input | Repository | Exact reference |
| --- | --- | --- |
| Producer | TrillionniumFoundation/HeptaTorch | This continuation checkout, including the current runtime sources and received linker evidence |
| Baseline | TrillionniumFoundation/HeptaTorch | `6c31c2b753f923276a2e9138709f6cb3974bcfda` |
| Compiler source | TrillionniumFoundation/Hepta | `f33d8da316de8fdf27b504371f1a5310997ff548` |

Use complete checkouts and an executable CPython 3.12 interpreter on Linux x86-64. The producer reads the original complete source pins; all 215 baseline files and current source inputs retain their original checks. The launcher checks its 15 fixed controller inputs before starting. Incorrect source files and existing output directories are refused.

## Inspect the plan

```sh
python3.12 -I -S -B tools/runtime_cli/current.py --list

python3.12 -I -S -B tools/runtime_cli/current.py \
  --profile main3777 \
  --baseline-root /work/heptatorch-baseline \
  --upstream-root /work/hepta-compiler \
  --output /work/builds/current3777-new \
  --dry-run
```

The plan includes the exact eight commands, working directory, report and executable paths. Planning reads the launcher's fixed profile catalog; it creates no output and does not inspect build inputs or start child processes. Relative paths resolve against the caller's directory. An explicit `--python` path retains its spelling, including a virtual environment symlink. `--repo-root` selects the producer checkout.

## Build

Run the same command without `--dry-run`. The original phases perform complete source admission, historical streamed-linker binding, toolchain construction, two fresh linker builds, full linker readback and two complete runtime builds. The 128 runtime compiler/linker children and eight fresh linker-build children retain the original 120/600/1800-second tool/stage budgets and all image, object and stack limits.

If a phase fails, subsequent normal phases are skipped. Custody still runs when the original controller created an output directory. Its result cannot replace the first failing exit status. The original process streams, failure records and partially created products remain available. Interruptions return 130; termination by a signal retains the conventional 128-plus-signal status.

After a successful original run, the launcher rereads all eight complete phase reports, both native build reports, the complete source and all 130 cold products. It requires equal bytes in distinct files and both fixed executable identities. The new output contains:

| Path under the selected output | Contents |
| --- | --- |
| `admission/complete-source/composed.hepta` | Complete 3,777-function core source |
| `cold/a/native/heptatorch`, `cold/b/native/heptatorch` | Two independently built native images |
| `run.json` | Original controller registry |
| `cold/result.json` | Original complete native comparison |
| `processes/` | Original per-phase process records and streams |
| `public-cli.json` | Launcher phase statuses, readback result and output paths |

The result identifies an exact native build. Full public PyTorch acceptance remains governed by the repository's native, derivative and system ledgers. The historical launcher in `build.py` retains its earlier explicit profiles; current3777 is selected here by name.

## Launcher validation

```sh
python3.12 -I -S -B tests/runtime_cli/test_current.py
```

These tests cover actual list/plan commands, path handling, fixed source checks, phase failure propagation, custody, interruption and complete product readback. Small synthetic byte files exercise readback refusals and are never executed as native images. The separate `hia-public-current-native-cli.yml` workflow records complete test stdout, stderr, process status and source identities. A successful launcher test does not represent a new native build.
