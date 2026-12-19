# Build a current HIA runtime

The public native entry exposes explicit `main3908` and `main3777` profiles. It builds the selected complete HIA core, RNG and Owner support through the original seven build phases, followed by input custody. The compiler, both streamed linkers and both runtime images are rebuilt.

| Explicit profile | HIA functions | Units per image | Runtime compiler/linker children | Compared cold products |
| --- | ---: | ---: | ---: | ---: |
| `main3908` | 3,908 | 64 | 130 | 132 |
| `main3777` | 3,777 | 63 | 128 | 130 |

Both profiles separately record eight fresh linker-build children. Runtime functions are compiled from HIA; CPython supervises the original build programs and reads their complete reports.

The 3908 image recorded in [actual run 50545500536](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50545500536) has 14,401,536 bytes and SHA-256 `29e86f95955720263a44ddb444487bf2b62c7447282fd3e038afd5860ec8f166`. Each cold build contains 32,732 actual external ELF relocations under the unchanged strict predicate `external_calls < 32768`. The launcher delegates both complete original relocation and machine-stack readbacks after comparing all cold products.

The 3777 profile retains its original catalog entry and [actual run 50461919395](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50461919395). Its image is 13,737,984 bytes with SHA-256 `8492f4f85a287332f01fa81be95cf321a75894a6e1b0df86413668edde80e0cd`.

## Required source checkouts

| Input | Repository | Exact reference |
| --- | --- | --- |
| Producer | TrillionniumFoundation/HeptaTorch | This continuation checkout, including complete current sources and received linker evidence |
| Baseline | TrillionniumFoundation/HeptaTorch | `6c31c2b753f923276a2e9138709f6cb3974bcfda` |
| Compiler source | TrillionniumFoundation/Hepta | `f33d8da316de8fdf27b504371f1a5310997ff548` |

Use complete checkouts and executable CPython 3.12 on Linux x86-64. All 215 original baseline inputs retain their checks. The launcher checks 20 fixed controller inputs for 3908 and 15 for 3777. Incorrect sources and existing output directories are refused.

## Inspect the plan

```sh
python3.12 -I -S -B tools/runtime_cli/current.py --list

python3.12 -I -S -B tools/runtime_cli/current.py \
  --profile main3908 \
  --baseline-root /work/heptatorch-baseline \
  --upstream-root /work/hepta-compiler \
  --output /work/builds/current3908-new \
  --dry-run
```

The plan shows all eight original commands, working directory, reports and executable paths. Planning reads the fixed catalog and creates no output. Relative paths resolve against the caller's directory. `--python` retains its spelling, including a virtual environment symlink. `--repo-root` selects the producer checkout. Use `--profile main3777` for the retained earlier profile.

## Build and read back

Run the same command without `--dry-run`. The original phases perform complete source admission, historical streamed-linker binding, toolchain construction, two fresh linker builds, linker readback and two runtime builds. The original 120/600/1800-second tool/stage budgets and all source, object, image and stack limits remain in force.

A failed phase skips subsequent normal phases. Custody still runs when the original controller created an output directory, and cannot replace the first failing exit status. Original streams, failures and partial products remain available. Interruptions return 130; signal termination returns the conventional 128-plus-signal status.

The launcher rereads all eight phase reports, both native build reports, the whole composed source and every compared cold product. Equal bytes must come from distinct files and match both fixed executable identities. For 3908, it loads the fully pinned original `relocations.readback` implementation and complete 64-unit source plan. Both full relocation reports, every object/source identity, all 43,583 source-call sites and all 24 forwarding-frame records remain bound to the original machine-stack results. Missing, changed or rejected audit inputs fail the public result.

| Path under the selected output | Contents |
| --- | --- |
| `admission/complete-source/composed.hepta` | Complete selected HIA core |
| `cold/a/native/heptatorch`, `cold/b/native/heptatorch` | Independent native images |
| `run.json` | Original controller registry |
| `cold/result.json` | Original whole native comparison |
| `cold/a/native/relocation-audit.json`, `cold/b/native/relocation-audit.json` | Complete 3908 ELF and stack audits |
| `processes/` | Original phase records and streams |
| `public-cli.json` | Launcher phases, full readback and output paths |

The result qualifies this exact build path. Application behavior, performance and full public PyTorch acceptance use their separate original gates. The catalog has no default; canonical800 and the historical profiles in `build.py` retain their existing selection.

## Launcher validation

```sh
python3.12 -I -S -B tests/runtime_cli/test_current.py
```

The 21 tests cover actual list/plan commands, paths, source inputs, the 130-child preflight, phase failures, custody, interruption, whole product comparison and both original-reader delegation/refusals. Small synthetic records exercise the reader interface and are never executed as images.

`hia-public-current-native-cli.yml` preserves complete CPython test stdout, stderr, source identities and process status. `hia-public-current3908-native.yml` separately invokes the ordinary 3908 entry through all original phases, retains the full original archive plus launcher streams and requires actual product and relocation readback success.
