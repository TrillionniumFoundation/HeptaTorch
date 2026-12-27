# Half-view source-static GitHub Actions experiment

This entry creates five new system services from exact published checkout bytes.
It reconstructs 380a, half15, half17 and half18 before running the isolated view32
source assembler. The CDE822e recovery output is not substituted for half18.

| Stage | Original wall limit | Original memory limit |
| --- | ---: | ---: |
| 380a source materialization | 300 seconds | 2 GiB |
| half15 source materialization | 120 seconds | 1 GiB |
| half17 source materialization and recorded evidence | 300 seconds | 2 GiB |
| half18 source materialization and recorded evidence | 300 seconds | 2 GiB |
| view32 source parsing and admission | 180 seconds | 2 GiB |

The four resource records are pinned in INPUTS.json and read from their complete
published documents. The view32 declaration is checked separately. The runner
requires all five stage limits to equal those original records.

ORIGINAL_CGROUP_RUNNER.py and STAGE_ENTRY.py retain Cast's complete original
bytes. Only run_bounded is called from the imported supervisor. A system service
is created through sudo systemd-run. Before each command, STAGE_ENTRY checks
the actual cgroup-v2 memory.max, RuntimeMaxUSec, working directory, UID/GID,
Nice and unlimited CPU quota. It preserves the complete observation. No user
systemd manager, missing cgroup check, or unbounded fallback is accepted.

The workflow invokes:

```sh
/usr/bin/python3 -I -S -B tools/ci/half_view_source_static_r47_v1/RUN_CI.py \
  --repository "$GITHUB_WORKSPACE" \
  --output "$RUNNER_TEMP/half-view-source-static-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"
```

The original materializers themselves verify their complete package membership,
all required source and client bytes, whole forward/inverse changes and all
original source gates. The next stage independently checks the prior assembly
against its frozen parent. The last stage verifies the exact half18 82+28 files,
then invokes the original complete HIA assembler with the explicit path map and
the published F64/half root union.

Every new stage has its own command, request, cgroup observation, stdout, stderr
and terminal receipt. The workflow always uploads the complete output directory,
including failed and partial stage output. No compiler, linker, native executable
or Torch interpreter is launched. Recorded native results remain historical
records. A successful run establishes only this new source-static reconstruction;
cold65, native318 and SOURCE admission remain separate and null.

The 35-minute workflow job budget permits checkout and artifact transfer around
the five separately enforced command deadlines. It does not extend a stage
deadline. Actual qualification is pending until this workflow is published and
its original new execution receipts are collected.
