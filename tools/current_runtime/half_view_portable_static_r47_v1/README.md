# Portable half-view source-static entry

This entry accepts an exact reconstructed **half18** assembly and executes the
published source assembler with an explicit physical input map. It does not
depend on the original host directories. The original 41,179-byte source index,
original request and original source capsule remain byte-for-byte preserved.

## Execute

First reconstruct the published `lowrank_half_integer_backward_r47_v1` parent,
then run the existing `lowrank_half_float8_cast_r47_v1/apply.py`. Its output
contains `assembly/source82`, `assembly/client14` and
`assembly/canonical-client14`.

```sh
python3 -I -S -B tools/current_runtime/half_view_portable_static_r47_v1/RUN_PORTABLE_VIEW32.py \
  --repository /absolute/path/to/checkout \
  --base-assembly /absolute/path/to/half18-output/assembly \
  --output /absolute/path/to/fresh-view32-static
```

The base directory has the same three-group layout used by the current recovery
interface. The bytes are deliberately different from the recovered CDE822e base.
Passing CDE822e directly is rejected by the complete 82+28 identity checks.
This entry does not overwrite CDE, Cast's retained-parent repair, current clients,
or the default development profile.

For GitHub Actions, invoke
`bash tools/current_runtime/half_view_portable_static_r47_v1/github_actions_step.sh`.
The separate `tools/ci/half_view_source_static_r47_v1/RUN_CI.py` orchestrator
reconstructs the frozen 380a, half15, half17 and half18 stages before this entry.
Their original per-stage budgets are respectively **300 seconds / 2 GiB**,
**120 seconds / 1 GiB**, **300 seconds / 2 GiB** and **300 seconds / 2 GiB**.
The final view32 stage retains **180 seconds / 2 GiB**.

Each stage uses Cast's byte-identical `run_bounded` supervisor and
`STAGE_ENTRY.py`: passwordless `sudo systemd-run` starts a system service,
and the process checks its actual cgroup-v2 `memory.max`, systemd wall deadline,
UID, GID, working directory, priority and CPU quota before executing the command.
The request, observed cgroup, complete stdout/stderr and terminal receipt are
saved for each stage. A missing service manager, failed limit check or nonzero
stage remains an explicit failure; there is no unbounded fallback. The standalone
entry can also be invoked by another supervisor enforcing its same 180-second /
2-GiB limits. No historical job is restarted or represented as this new CI run.

## Explicit bindings and complete inverses

Before the assembler runs, the wrapper checks every source and client file and
the complete directory membership. Each original absolute path is a logical key
in `ABSOLUTE_INPUT_REBINDING.json`, bound to a concrete local regular file with
the exact original byte count and SHA256. Unmapped old paths are rejected.
Generated outputs are accepted only within the new, separate output directory
and remain checked by their exact identities.

Only two textual changes adapt the original assembler: its physical read path
uses the explicit resolver, and its request read uses the saved new request.
The wrapper stores both complete controller texts and their exact reverse edits.
The request changes only the output path and the explicitly corrected draft
capsule input; the original stdin bytes and old capsule are retained separately.
The original source index is not rewritten to pretend that the new locations
were the historical locations.

The safe capsule replaces the old half-only low-scatter root predicate with the
published F64/half union: parent-root, or self-root for dtype 4 through 6.
The independently published 7,239-byte F64 function and both complete composition
orders are checked. The new predicate body is 7,450 bytes; all other function
bytes are unchanged. The original half-only draft remains in the published
source package and is never selected by this wrapper. Python recomputes all
189 representatives of the 15 equality classes and both guard-removal negative
controls before the source assembly.

The unchanged assembler then constructs all 82 source files and both 14-file
clients, writes the whole source/function/import/export inverse, and runs the
original 62 core plus two SUPPORT checks and all fourteen limits. The source-view
semantic edits precede pure predicate sharing and same-block constant reuse.

## Execution boundary

The wrapper and original assembler are pending actual Python/HIA execution at
publication. The included JavaScript construction check validates exact control
text inversion, 110 logical map rows and four rejection controls; it does not
claim a physical filesystem replay or HIA admission.

A future exit zero from this CLI will mean only source-static admission under
the original gates. Compiler, linker, native318, Owner/wire replay and full SOURCE
qualification remain separate. No prior native result is transferred.
The existing shared-type-v4 host result and its unavailable full original proof
remain historical evidence; this wrapper does not claim to recover that job.

On failure, the new `PORTABLE_FAILURE.json` preserves the exception and partial
source-static output. On success, `PORTABLE_REPORT.json` binds the complete new
input map, read log, original/effective controls, corrected capsule and actual
assembler handoff. Neither outcome changes any original host record or Git ref.
