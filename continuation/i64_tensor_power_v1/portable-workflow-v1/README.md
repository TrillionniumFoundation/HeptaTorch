# Manual portable power controller

This package provides a parameterized executable controller for the fixed integrated HIA profile and the complete portable exact31a power collector. It does not activate an Actions workflow, acquire an artifact, fabricate a successful origin, or change a ref.

## Frozen execution boundary

The current profile is `operator-inputs-gc-f64-leaf-heaviside-power-v1`, with 4,230 functions, 53 units, 44 unchanged original objects and 22,463 external calls. The frozen collector still performs exactly 37 cases and 111 method/function/operator calls. Its metadata, version, Owner tables, complete transport, failure observations and stopped readers are unchanged. The source build, portable installation and collector each keep their existing complete input and report readers.

The package preserves all 163 current runtime files (76 Python files; 26740983 bytes), including all 159 files of the frozen collector. It separately retains the original 68-file checkout contract (17,070,606 bytes, one Python file), at commit `fbacd3681ba12533e41ee1aba2cfc664490a526b`. Future preflight compiles the current 76 Python files and that retained Python file without importing candidate code. No CPython, HIA, Torch or Actions execution was performed while sealing this package.

## Real inputs, never an example success

An operator must supply an admitted original canonical CPU artifact, its actual ZIP and exact extracted tree, an externally fixed complete origin SHA256, and a real independent checkout of the original producer commit. The origin and 24 original producer programs remain subject to the unchanged portable consumer's complete admission and Git-object proof.

The producer checkout must be outside the current workspace, the artifact tree, and every output tree. The retained checkout is also independent. The current checkout must be the actual `GITHUB_WORKSPACE`. This controller is admitted only in the real current job `portable-pytorch-source-oracle`, with the real ten GitHub context fields; it never fills those fields with the historical producer's values.

The absence of a successful source artifact at sealing time is an availability boundary, not a fabricated failure or success. No origin, producer run ID, artifact ID, download result or successful receipt is supplied by this package.

## Implemented execution

1. The external `execute` entry uses the unchanged original d434 supervisor around the controller.
2. The controller starts two independent Python monitor processes. Each has its own PID/start-time tracked process tree and original supervisor. There is no thread pool and no shared signal timer or redirected Python stdout.
3. The HIA branch runs the original complete profile build under its 4,200-second limit, including both fresh cold builds and the original complete profile read.
4. The portable branch serially runs the original consumer for 4,200 seconds and then the mandatory independent complete read for 2,400 seconds.
5. After both branches have completely stopped and passed, the controller writes the exact ten-field oracle binding. Its four-field installation READBACK pin comes from the actual read process and complete file identity.
6. The original collector runs for 7,800 seconds, followed by its original 4,200-second full read. A cleanly stopped numeric failure is still read and retained; it never qualifies the overall run. A stop defect prevents later work.
7. The fixed bounded emitter is available as a separate `emit` mode. All other driver stdout/stderr must be retained as files, without `cat` bypassing the single 2 MiB console allowance.

The initial installation READBACK and collector READBACK live in the independent controller output tree. They do not modify the oracle installation, HIA profile, original artifact, original producer checkout or current repository. The full original trees remain available for upload; console indexing does not replace them.

## Manual commands

All variables below designate real, externally verified inputs. These are command templates, not sample successful receipts. Use the sealed input's SHA256, not a dynamically trusted replacement.

```sh
python3.12 -I -S -B "$TASK_REPOSITORY/continuation/i64_tensor_power_v1/portable-workflow-v1/preflight.py" \
  --repository "$TASK_REPOSITORY" \
  --input "$TASK_REPOSITORY/continuation/i64_tensor_power_v1/portable-workflow-v1/workflow-input.json" \
  --input-sha256 "9dddbda7681a697d10b4d08517412d85d95abf8e13e100590b3dcf7ebfc599f1" \
  --producer-checkout "$ACTUAL_PRODUCER_CHECKOUT" \
  --retained-root "$ACTUAL_RETAINED_CHECKOUT" \
  --artifact-root "$ACTUAL_EXTRACTED_ARTIFACT" \
  --artifact-archive "$ACTUAL_ARTIFACT_ZIP" \
  --origin "$ACTUAL_ORIGIN" --origin-sha256 "$ACTUAL_ORIGIN_SHA256" \
  --output "$RUNNER_TEMP/heptatorch-i64-power-portable-preflight-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"
```

```sh
python3.12 -I -S -B "$TASK_REPOSITORY/continuation/i64_tensor_power_v1/portable-workflow-v1/controller.py" \
  --mode execute --repository "$TASK_REPOSITORY" \
  --input "$TASK_REPOSITORY/continuation/i64_tensor_power_v1/portable-workflow-v1/workflow-input.json" \
  --input-sha256 "9dddbda7681a697d10b4d08517412d85d95abf8e13e100590b3dcf7ebfc599f1" \
  --producer-checkout "$ACTUAL_PRODUCER_CHECKOUT" \
  --retained-root "$ACTUAL_RETAINED_CHECKOUT" \
  --artifact-root "$ACTUAL_EXTRACTED_ARTIFACT" \
  --artifact-archive "$ACTUAL_ARTIFACT_ZIP" \
  --origin "$ACTUAL_ORIGIN" --origin-sha256 "$ACTUAL_ORIGIN_SHA256" \
  --output "$RUNNER_TEMP/heptatorch-i64-power-portable-actual-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"
```

The shell running these commands must already have the actual current job environment, and its working directory must be the real current repository. The internal monitor/branch modes are implementation entries bound to a complete launch file; they are not alternate admission APIs.

## Exact budget

| Stage | Maximum minutes | Relationship |
|---|---:|---|
| Current checkout | 10 | Before current entry |
| Artifact acquisition, producer checkout, retained checkout | 20 | Three independent processes: 1,200 / 600 / 600 seconds |
| Complete preflight | 5 | 76 current and one retained Python compile; actual three Git HEAD reads |
| Supervised controller | 316 | 18,900-second original supervision plus 30-second grace fits 18,960 seconds |
| Bounded emission | 1 | One shared 2 MiB allowance |
| Complete upload | 5 | All original output directories and preflight/entry records |
| **Explicit total** | **357** | **360-minute job leaves three minutes** |

The executable controller uses new 4,320- and 6,720-second preparation envelopes. Its successful critical path is at most `max(4320,6720) + 30 + 7800 + 30 + 4200 + 30 = 18810` seconds, leaving 90 seconds under its 18,900-second deadline. The original HIA 4,200, portable 4,200 + 2,400, collector 7,800 and read 4,200 limits are not changed. The core workload is 18,600 seconds (310 minutes), rather than the impossible 22,800-second serial schedule. The earlier generic 314-minute illustration is not the configuration implemented here.

The original HIA 2,040/900/600/330/120 nested limits, complete consumer provenance checks and original 600-second reference/native limits remain nested inside those phases. They must not be counted again as sequential job stages or removed from their actual supervisors.

## Acquisition and resource boundary

The acquisition and two checkout launchers are owned by a separate package and are not implemented or activated here. The 357-minute schedule requires that these three bounded acquisitions really run concurrently as separate processes. Serializing them does not fit this configuration. A future workflow must bind their exact final programs and success records, rather than merely documenting concurrency.

The original artifact size, transfer time, installed wheel size and peak combined memory/disk usage have not been observed. The controller records actual CPU affinity, memory information, load and available disk before and after work; those observations do not prove sufficient capacity. An admitted runner and successful bounded acquisition/upload are prerequisites. Timeout, resource exhaustion, incomplete streams, missing outputs or any original check failure preserve failure and never confer qualification.

A multi-job handoff cannot treat old physical receipts as current. It would require a separate relocation reader for the HIA profile and the current installation; this package instead keeps both preparations and all complete reads in the same real consumer job.

## Qualification

Only a fully successful original collector run and its complete stopped read can make the wrapper's finite numeric qualification true. The current package itself grants no numeric qualification, no original CPU build qualification, no new opcode or memory-test coverage, and no full PyTorch equivalence.
