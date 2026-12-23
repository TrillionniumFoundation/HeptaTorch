# Reproducible rank-N F64 qualification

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
