# Independent recovery bootstrap

This runner reproduces the HIA workflow's eight original bootstrap steps and
the repository's locked Torch CPU reference. The compiler entry was executed
successfully on 2026-12-06: all eight native bootstrap steps completed and all
five final compiler/linker identities matched their existing pins. The actual
process streams, generated scripts, final tool bytes and contract controls are
retained in [the validation record](validation-20261206.json) and its bound
archive. This result qualifies the tool bootstrap; runtime qualification uses
its separate application gates.

## Execution

Run in an explicitly authorized task directory. Use a durable job or systemd
scope with CPUQuota=200% and MemoryMax=4294967296. These limits are imposed by
the launcher, not silently asserted by this Python script. Each phase and its
children inherit that scope. Keep one compute phase active at a time.

The repository parameter must point to the prepared checkout with the exact
bootstrap steps and component inputs. The output parameter is a dedicated
toolchain directory. The Python argument must retain its original absolute
entry path; do not dereference a virtual environment symlink.

    /usr/bin/python3 -I -S -B tools/recovery_bootstrap/run.py \
      --repository /absolute/task/HeptaTorch \
      --output /absolute/task/toolchain \
      --python /usr/bin/python3.12 --phase sources

After a successful sources phase, run the same command with --phase compiler.
The oracle phase is independent of the compiler and can run after the selected
CPython 3.12 executable is available. Its exact micro version is recorded;
the unchanged oracle lock requires CPython 3.12, not a specific micro release.

The sources phase checks out Hepta f33d8da316de8fdf27b504371f1a5310997ff548
and the exact historical legacy-compiler witness. The compiler phase admits
the eight records in [bootstrap-steps.json](bootstrap-steps.json), retains each
original literal shell block, substitutes only task source locations, and runs
all eight blocks.
Existing package manifests, source checks, reproduction checks, and final
compiler/linker hashes are required unchanged.

## Exact bootstrap step contract

The contract preserves the eight step names, relative order, complete step
bytes (including metadata), and dedented shell bytes from workflow blob
`8f8e2f15beb28ae2e94fe0f5094f1de888e65c1e`. Its own SHA-256 is fixed in the
driver. Each selected step must occur exactly once. Changed commands, metadata,
names, missing or duplicated steps, and any reordering fail admission before
the compiler phase starts a subprocess. Empty unindented separator lines are
outside a step; whitespace within its shell text remains covered.

Workflow content outside these eight records may change. The runner records
the actual complete workflow identity and executes only the admitted bootstrap
scripts. This allows application qualification and artifact-export changes
without changing compiler inputs. The narrow literal parser deliberately
requires the existing YAML step spelling rather than interpreting arbitrary
YAML or workflow expressions.

Inspect the contract without building tools:

```sh
python3 -I -S -B tools/recovery_bootstrap/run.py \
  --repository /absolute/task/HeptaTorch --output /new/contract-check \
  --python /absolute/python3.12 --phase bootstrap-contract
```

Run the independent real-CLI controls:

```sh
python3 -I -S -B tools/recovery_bootstrap/test_contract.py \
  --output /new/contract-controls
```

The retained run passed **56 CLI cases**: seven positive admissions, including
changes before, between and after bootstrap steps, and 49 negative controls.
Every negative control entered the real compiler phase and stopped before any
child process. A separate complete `--phase compiler` run on workflow blob
`45761e62a61155838999f8db6d990ea23e4a8038` reproduced all five pinned tools.

The oracle phase creates a private venv, installs the exact official Torch
wheel URL/SHA and the fixed NumPy wheel from the repository requirements,
retains the actual pip report, checks strict warning-free imports, invokes
the original eleven provenance predicates, and retains the raw wheel. It
creates no installed-library snapshot and executes no native tensor cases.
ATen AVX2 reporting does not identify MKL's independent internal dispatch.

## Evidence and interrupted phases

Every phase has a fresh phase-NAME directory with original intents, complete
stdout/stderr, PID/exit/timeout records, artifact hashes and a final report.
A nonzero child exit fails the phase. Timeout handling targets only that
child's newly created process group. Failed, partial, and unknown attempts
are not overwritten or automatically resumed. Inspect and preserve them
before choosing any explicitly authorized subsequent action.

PASS_PHASE_ONLY means only the specified environment or tool bootstrap
succeeded. It never means that canonical775, current800, unified845, F64
sqrt strict parity, or the full PyTorch rewrite passed.

## Completed first oracle attempt and explicit retry

The first ROG oracle attempt completed with exit code 1: CPython 3.12.3 and venv creation succeeded, but pip reported `OSError: [Errno 122] Disk quota exceeded` while downloading the locked Torch wheel. The host's default `/tmp` is a tmpfs mounted with `usrquota`; this failure does not establish a Torch or HIA numerical result. Its original `phase-oracle` report and raw child streams remain unchanged.

The `oracle-retry` phase accepts only that completed failure with its exact driver and stderr identities, verifies the prior raw stdout/stderr bindings, records the existing venv state, and uses a new receipt directory. All driver children now use a private temporary directory inside their own phase. No filesystem quota or system policy is changed. The retry must actually complete installation, the original eleven oracle checks, and locked wheel retention before it can report `PASS_PHASE_ONLY`. This source change by itself does not claim those results.

## Independent compiler phase during source-job recovery

At initial publication the prior execution service was unavailable, and the
fallback source-preparation starts had unknown outcomes. These historical
remote jobs are separate from the completed 2026-12-06 local bootstrap.

The prior source preparation durable job `1a23f1bea89-e37d-7631` remains `OUTCOME_UNKNOWN`: status could not locate the remote job directory and cancellation did not confirm termination. It is not marked failed or completed here. The independently authorized `compiler-independent` phase prepares its exact Git inputs inside its own receipt directory, leaves the original source job output paths untouched, then executes the eight unchanged workflow run blocks with only task path substitutions. Real Git HEAD identities, source digests, self reproduction, and final tool hashes remain mandatory. The independent compiler phase does not close or reinterpret the prior job's unknown outcome.
