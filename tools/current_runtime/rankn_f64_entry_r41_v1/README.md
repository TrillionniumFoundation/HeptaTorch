# Reproducible rank-N F64 qualification

## Build and use the paired runtime

The cumulative entry restores the pinned HIA compiler and linker automatically,
restores and applies the complete native source package, applies both frontend
deltas, and cold-compiles every one of the 42 units. Run from the repository:

```sh
make native-f64-rankn-reproduce
```

The output defaults to `build/rankn-f64-r41/` and must not already exist. Select
a different absent directory with `HT_F64_RANKN_OUTPUT=/absolute/new-directory`.
The same entry is available directly:

```sh
python3 -I -S -B tools/current_runtime/rankn_f64_entry_r41_v1/run.py \
  --repository /absolute/HeptaTorch \
  --output /absolute/new-runtime \
  --timeout 1800
```

Both compiler and linker may be supplied explicitly as a pair. Their executable
identities still have to match the pinned tools. On hosts without Linux task
children files, set `HT_F64_RANKN_SUPERVISOR_CHILDREN=proc-stat`, or append
`--supervisor-children proc-stat` to the direct command.

The entry runs the original 32-case comparison and eight multiview controls,
16 independent F64 cases, six frozen-reference reduction cases, six external
seed controls, 16 self-multiply controls, and the complete original 2,130-case
numerical and 14-case protocol regressions on the newly built image. The
source/client/image identities, complete comparisons, object lifetime, native
process completion and saved-wire replays are checked together. Every phase
retains its request, terminal result, process-supervision receipt and streams.

After successful qualification, use the generated launcher:

```sh
python3 build/rankn-f64-r41/python.py build/rankn-f64-r41/example.py
python3 build/rankn-f64-r41/python.py your_program.py
python3 build/rankn-f64-r41/python.py -c 'import heptatorch; print(heptatorch.float64)'
```

Programs can import `open_session` from `heptatorch_runtime` to use the native
image paired with the complete thirteen-module client. The launcher switches
to isolated Python, verifies the runtime profile, image and modules, and then
executes the program. Its relative runtime paths allow the complete output
directory to be moved together. `report.json` records the complete entry result.

## Completed cumulative execution

The [actual Make invocation](evidence/entry-v18-make.json) completed with exit
status 0 in 372.74 seconds. Its [complete entry report](evidence/entry-v18-report.json)
records all sixteen phases passing, 42 fresh module compilations, one link,
and the image `47da824a07a5a22713c8370d521a9a284ec57f300f48c933985a0f67f8873960`.
Every population listed above passed on that image. The native client example
also passed, followed by four real launcher sessions and two startup refusals.
All accepted input bytes and their nine recorded physical fields remained
unchanged through completion.

The six launcher controls cover `-c`, script execution, an audited native
process launch, ordinary Python automatically entering isolated mode, and
one-byte changes to independent copies of the native image and a client
module. Both modified copies are refused before user code and before any
native process starts. The original image and thirteen modules stay intact.

The [complete execution evidence](evidence/complete-v18.tar.xz) contains the
raw population observations, native/replay protocol traffic, process receipts,
source and frontend transformation reports, launcher controls and original
phase streams. `MEMBERS.json` indexes every retained file. Rebuildable source,
tool, object and image copies have a separate exclusion index with complete
lengths, hashes and reasons; the Make command reproduces those products.

This execution used the explicit `proc-stat` supervisor and its ten real
controls. The GitHub workflow uses the original native supervisor on
`ubuntu-24.04`; remote execution is a separate recorded result. CI triggers
for changes throughout the checked dependency closure and uploads a tar
archive so downloaded executable products retain their modes.

## Recover the fixed native tools

The compiler and linker can be recovered directly from the existing committed
archive; a separate Hepta installation is not required. The recovery verifies
the complete compressed stream, tar contents and all four original members,
then writes only the two executable tools to a new directory.

```sh
python3 -I -S -B /absolute/HeptaTorch/tools/current_runtime/rankn_f64_entry_r41_v1/restore_tools.py \
  --repository /absolute/HeptaTorch \
  --output /absolute/new-toolchain
```

The existing parent directory must be writable. `toolchain.json` records the
archive and recovered executable identities. This restores the pinned tool
bytes; it does not rebuild the tools or execute a tensor program.

## Run the original qualification

`qualify.py` runs the original 32-case Torch-reference comparison and the
original eight no-grad multiview lifetime controls against one explicit native
image and its complete thirteen-module client. Both original drivers are used
byte for byte. The 32-case plan, observer and reference records are fixed.

Run with unoptimized isolated Python and absolute paths:

```sh
python3 -I -S -B /absolute/HeptaTorch/tools/current_runtime/rankn_f64_entry_r41_v1/qualify.py \
  --repository /absolute/HeptaTorch \
  --client /absolute/client/heptatorch \
  --native /absolute/cold-build \
  --capacity-evidence /absolute/restored-capacity-evidence \
  --reference-evidence /absolute/restored-rankn-reference \
  --output /absolute/new-qualification
```

The native directory must contain `build.json`, `heptatorch`, `manifest.json`
and `runtime.hepta`. Their actual identities must agree with the completed
cold-build record. The evidence directories supply `new32/source.py`,
`new32/request-input.json`, `new8/source.py`, `new8/request.json` and
`reference32-case-results.jsonl`. The corresponding restoration packages are
the existing F64 capacity and original rank-N public-AD packages.

The entry creates a complete client index and profile, then rebinds only the
original drivers' input/output locations and the selected client's and build's
file identities. Each driver receives its configuration on stdin. The eight
multiview controls run even when the 32-case comparison returns differences.
The output retains both full driver sources, requests, process results,
stdout/stderr, case observations, differences, lifetimes and native/replay wire
traffic. `qualification.json` records the combined result and input identities.

Exit status is `0` only when all 32 comparisons, all 32 lifecycle checks, both
complete wire replays and all eight multiview controls pass. Complete recorded
differences return `2`; an incomplete or failed execution returns `1`.

The fresh capacity baseline execution passes 20/32 comparisons, 32/32 lifecycle
checks and 8/8 multiview controls, with both wire replays equal. The original
drivers and all their inputs remain unchanged. The combined entry returns `2`,
preserving the twelve F64 differences for evaluation against the new native
implementation.

## Run the existing 2,130-case regression

`legacy.py` binds the original numerical observers, expected records and
fourteen protocol checks to a completed 42-unit cold build and its full client:

```sh
python3 -I -S -B /absolute/HeptaTorch/tools/current_runtime/rankn_f64_entry_r41_v1/legacy.py \
  --repository /absolute/HeptaTorch \
  --client /absolute/client/heptatorch \
  --native /absolute/cold-build \
  --output /absolute/new-legacy-qualification
```

Environments without `/proc/self/task/<pid>/children` can explicitly append
`--supervisor-children proc-stat`. This selects a two-site reversible change to
the fixed process supervisor. It enumerates direct children by `/proc/<pid>/stat`
while preserving PID/start-time/pidfd identity, subreaper adoption, timeout,
descendant cleanup and reaping through `ECHILD`. Ten real process controls run
before the numerical population. The output includes both supervisor sources,
their complete inverse, control requests, receipts and streams.

The [fresh capacity-baseline result](legacy-baseline-results.json) passes all
2,130 original numerical cases and 14 protocol checks: 358,756 fields, 2,134
native sessions, 194,354 frames, 206,267 commands and 2,114 complete saved-frame
replays. All 23 phases finish successfully in 275.06 seconds, and all ten
supervisor controls pass. Numerical expectations, floating-point comparison
rules, NaN handling and signed-zero checks retain their original definitions.
These results qualify the existing capacity image; the new F64 implementation
must pass the same populations on its own cold-built image.
