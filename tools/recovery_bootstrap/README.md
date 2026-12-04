# Independent recovery bootstrap

This runner preserves the existing HIA workflow's eight bootstrap steps and
the repository's locked Torch CPU reference. It is a new orchestration entry,
not a claim that a previous interrupted run or its evidence moved to this host.

At initial publication this runner has **not been executed or qualified**.
The previous local execution service became unavailable. On the fallback host
the repository clone and a bounded read-only preflight completed, while two
new durable starts returned unknown launch outcomes. Those original job IDs
and original keys must be reconciled by the coordinator before starting any
overlapping source-preparation operation. This script does not resolve,
relabel, cancel, or retry those external jobs.

## Execution

Run in an explicitly authorized task directory. Use a durable job or systemd
scope with CPUQuota=200% and MemoryMax=4294967296. These limits are imposed by
the launcher, not silently asserted by this Python script. Each phase and its
children inherit that scope. Keep one compute phase active at a time.

The repository parameter must point to the prepared checkout with the exact
frozen workflow and component inputs. The output parameter is a dedicated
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
and the exact historical legacy-compiler witness. The compiler phase reads the
frozen workflow by its Git blob identity, retains each original literal shell
block, substitutes only task source locations, and runs all eight blocks.
Existing package manifests, source checks, reproduction checks, and final
compiler/linker hashes are required unchanged.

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

The prior source preparation durable job `1a23f1bea89-e37d-7631` remains `OUTCOME_UNKNOWN`: status could not locate the remote job directory and cancellation did not confirm termination. It is not marked failed or completed here. The independently authorized `compiler-independent` phase prepares its exact Git inputs inside its own receipt directory, leaves the original source job output paths untouched, then executes the eight unchanged workflow run blocks with only task path substitutions. Real Git HEAD identities, source digests, self reproduction, and final tool hashes remain mandatory. The independent compiler phase does not close or reinterpret the prior job's unknown outcome.
