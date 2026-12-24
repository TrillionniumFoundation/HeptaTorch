# Actual Saved24 output-alias repair workflow

This package executes the already published two-function HIA repair against the fixed current source70. It does not modify that repair, the original Saved24 worker, its comparator, its complete Torch reference report, or any existing production workflow.

## Execution

The new workflow `.github/workflows/hia-saved24-output-alias-native.yml` has one x86-64 Ubuntu 24.04 job. It checks out 28 exact current paths at the triggering commit and 68 exact source-carrier paths at `fbacd3681ba12533e41ee1aba2cfc664490a526b`.

The controller requires actual CPython 3.12 with `-I -S -B`, exact detached checkout HEADs, the ten public GitHub/runner fields, and a fresh evidence scope outside both checkouts. The unchanged outer supervisor receives only those ten public fields and BASE3. The original inner supervisor still supplies its original BASE3 environment to compiler, linker, worker and comparator processes.

It executes these stages in order:

1. The original whole recovery program restores the fixed versioned Git carrier, verifies all original records, and materializes the exact source70, original client14 and two toolchain files. Its original restore deadline remains 600 seconds and the recovery parent remains 900 seconds.
2. The published `apply_repair.py` replaces the two complete HIA functions, verifies the entire aggregate and owner unit in both directions, retains the other 4,209 functions and original 14 build limits, and writes a SOURCE-only application report. Its new outer allowance is 600 seconds.
3. The published `qualify_saved24.py` performs two independent 52-object-plus-link cold builds, compares all 56 complete products between them, and executes the byte-identical original 24-case worker and comparator. Original 330-second builder, 120-second tool, 600-second worker and 60-second comparator limits remain intact. The new native controller is bounded by the original outer module's 2,040-second contract.
4. After the native controller stops, this wrapper reuses the original `source_state`, `verify_cold`, `controls` and `all_output_files` readers. It separately rechecks exact cold/worker/comparator argv, all receipt and stream identities, EOF and PID/starttime cleanup, whole source custody, complete cold products, original case order, exact comparison policy, all Owner descriptor-only checks and original fresh wire replay. Nonzero original comparisons stay failures.

The Saved24 native image is newly built from this repair. The old `4f35983...` image is not used as the new image expectation. All 51 unaffected original object expectations and 22,154 relocation expectations remain enforced by the published regression controller.

## Evidence and outcome

The outer workflow has an 80-minute job allowance and 65-minute execution step. Both full shell streams and the actual exit code remain in the scope. All 43 selected report/stream roles pass through the unchanged `d45fe0...` emitter and its two actual file controls. There is one shared 2 MiB console allowance; the entire framed output is saved and read back before it is emitted once. Larger files receive complete identities and remain in the one whole-scope artifact. INDEX output never grants whole-body-read qualification.

The always-run artifact step retains original source restoration, both cold build trees, every original native case/Owner/transport/replay file, controller reports and all failure streams. It uses the existing fixed upload action with hidden files included and compression level zero.

Only an actual successful execution can produce `PASS_ACTUAL_SAVED24_REPAIR`. The hosted review checks complete source interfaces and immutable Git path closure; it does not execute CPython, HIA, Torch or Saved24. A successful Saved24 run does not assert a complete PyTorch rewrite.

## Hosted replay

Read the complete files in `audit/replay-input.json` with their three identities and invoke:

```javascript
Function("return " + reviewerRaw)()(
  H, replayInputPin, replayInputRaw, completeBodiesByPath, parsedPathClosure
)
```

The sealed hosted result has 363 predicates over 30 complete inputs totaling 1,058,033 bytes. The Git closure contains 28 current paths (23 existing exact bodies and five new operational targets) plus the 68 exact retained carrier paths. Root remains the only ref writer.

## Runtime invocation

From the current checkout, after creating the exact fresh scope:

```bash
python3.12 -I -S -B continuation/f64_normalization_saved24_output_alias_v1/source-workflow-v1/run_saved24.py \
  --repository "$GITHUB_WORKSPACE/.saved24-current" \
  --input "$GITHUB_WORKSPACE/.saved24-current/continuation/f64_normalization_saved24_output_alias_v1/source-workflow-v1/workflow-input.json" \
  --input-sha256 da158488ce7118eb292a858ba547ded4b8ba138eb350805ec531c95044a464ad \
  --retained-root "$GITHUB_WORKSPACE/.saved24-retained" \
  --scope "$SAVED24_SCOPE"
```

The workflow supplies the actual paths and preserves the complete stdout, stderr and exit status around this invocation.
