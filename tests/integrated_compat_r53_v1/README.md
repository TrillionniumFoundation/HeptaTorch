# Finite R53 integration qualification

Run one fixed population against one explicitly pinned HIA executable and both
complete clients. This does not qualify all of PyTorch, full SOURCE admission,
full3043, or the complete optimizer contract.

## Population

| Unchanged population | client14 | canonical-client14 |
| --- | ---: | ---: |
| F32 multi-axis sum | 76 | 76 |
| Frozen requires_grad attribute v2 | 160 | 160 |
| Adam/AdamW gradient lifecycle | 40 | 40 |
| Adam/AdamW zero_grad truthiness | 26 | 26 |
| SGD lifecycle | 26 | 26 |
| Page boundaries, live owners and exact replay | 12 | 12 |
| Total | 340 | 340 |

`FROZEN_INPUTS.json` fixes all six existing runner identities and all original
14 limits. `FIXED_PLANS.json` contains every ordered case. Both clients and all
680 cases are mandatory. There is no case-selection or expected-failure option.
Each suite imports its client in a fresh isolated interpreter with assertions.

The six optimizer processes invoke the unchanged Adam, truthiness and SGD CLIs
with explicit `--expected-sha256`; the old canonical aggregate CLI requires the
R51 ELF and is not used. The frozen page CLI also only accepts its two old images.
`page_cursor.py` explicitly imports its byte-pinned `capture_case`, `frames`,
`CASES` and `BOUNDARIES`. It never edits frozen files or changes module globals.
It retains full capture/replay, captured nonzero statuses, complete frame bytes,
all boundaries, three retained backward steps, later-page live owners and cleanup.

## Reusable invocation

Pass a complete restored candidate and the **original composition index** with
schema `heptatorch.integrated-compat.source110.r53.v1`. The package names it
`COMPOSITION_INDEX.json`; its bytes are unchanged. The archive loader's smaller
`SOURCE_INDEX.json` has a different schema and is not a substitute.

```sh
python3 -I -S -B tests/integrated_compat_r53_v1/run.py \
  --candidate /fresh/candidate \
  --composition-index runtime/integrated_compat_r53/COMPOSITION_INDEX.json \
  --source-index-sha256 d8abaf4192fabfabc9da50497ca83111da6ab50c42678039264acc643f303e8b \
  --binary /fresh/native/heptatorch \
  --expected-sha256 f2b4a1a55586f9ea7cc0a5714e7457cf871da9f6f3139ba05f71b5d7034c6ad7 \
  --build-report /fresh/native/build.json \
  --output /fresh/qualification
```

These example pins identify the first integrated candidate. A future image needs
its own explicit declared pins. No temporary path or R51 image is hardcoded.
Output must be fresh. `--preflight-only` validates custody without starting a suite
or native process; its success is `PASS_PREFLIGHT_ONLY`, never qualification.

## Checks and retained evidence

Preflight checks all 110 source/client files and the exact file set, runtime,
manifest and 64 units, original compiler/linker pins, all 64 object outputs, all
65 build processes, the linked ELF, zero object reuse and all original limits.
It reads the existing build custody; it does not perform a new machine-graph audit.

The controller checks frozen plan bytes, full individual case records, complete
client identities, native process exit and EOF, frame envelopes and statuses,
entire stream pins, empty stderr/trailing output and no automatic request retry.
Page cases also compare every captured byte to an independent native replay.
Full success has 680 case records and 704 native process records, because every
page case has capture and replay sessions. Sources, clients, native and all used
controllers are rechecked before each next suite and after the population.

All 12 outer processes retain raw stdout/stderr, both pipe EOF observations, exit
code and command. Watchdogs are 600 seconds per ordinary suite and 1,800 per page
suite. Original native session timeouts and build limits are unchanged. Timeouts
kill the isolated process group and remain failures. Interrupted individual case
reports retain their actual counts, without promotion to qualified suite passes.
Missing terminal evidence remains missing.

`REPORT.json` holds the finite result, `PLAN.json` the fixed population,
`CUSTODY.json` all bindings, and `ARTIFACTS.json` every retained payload identity.
Original composition/build files, per-case reports, native terminal records and
complete request/response binary streams are preserved. Only a complete successful
population earns `PASS_FINITE_INTEGRATED_QUALIFICATION`.

## Historical results

The original combined47 grad=None failures and disconnected-executor checkpoint
are always copied unchanged into `prior-evidence/`. Repeated `--prior-report PATH`
arguments preserve other original reports. Their outcomes are never rewritten or
counted as current passes.

Optional `--page-baseline-client14 DIRECTORY REPORT_SHA256` and
`--page-baseline-canonical-client14 DIRECTORY REPORT_SHA256` reread the complete
original combined47 captures and replays. `BASELINE_COMPARISONS.json` records actual
request, response and observation equality or differences with both client pins.
Different clients are explicitly identified, with no same-client causal claim.
These historical comparisons are separate from the required current 680 cases.
To require both complete historical byte comparisons as an additional gate, select
`--require-baseline-byte-equality` before execution.

## Recorded first candidate: 672/680, qualification FAIL

The explicitly pinned `f2b4a1a5…` image completed the entire fixed population.
Both clients passed their 76 sum, 160 requires-grad, 40 Adam, 26 truthiness and
26 SGD cases. Each client passed 8/12 page cases. All 110 source/client files,
the native executable, the frozen runners and the four qualification controllers
were unchanged after execution. The original report remains `FAIL`.

| Result across both clients | Passed | Planned |
| --- | ---: | ---: |
| F32 multi-axis sum | 152 | 152 |
| Frozen requires-grad v2 | 320 | 320 |
| Six optimizer suites | 184 | 184 |
| Page capture and replay | 16 | 24 |
| Total | 672 | 680 |

The two rank-1 complex cast directions fail with native status 7 while
`Node.next_functions` acquires the parent lease. The two rank-5 complex cast
directions fail with the original Python `TypeError`: `only floating-point
tensors can require gradients`. These four failures occur in each client. Their
expected outcomes and input populations were not changed.

There are **696 actual native terminal records**: 656 ordinary cases, 32 transports
for the 16 successful page capture/replay pairs, and eight aborted page captures.
The 688 clean sessions ended with exit 0. The eight aborted captures ended with
exit -15, `clean_eof: false`, the original `session aborted; request not retried`
error, and `binary_after: null`. Their 78 completed partial frame pairs remain in
the record. The eight corresponding replays were never started. The original
aggregate's `native_process_records: 688` is its successful trace-list length;
it must not be used as the count of all actual native processes. All recorded
transports contain **70,615 completed frame pairs**, including those 78 partial
capture frames. All 12 outer processes reached both stdout and stderr EOF.

`evidence/RESULTS.json` summarizes these counts without changing the native result.
`evidence/OBSERVED_READBACK.json` independently rereads every native terminal and
complete frame stream, including aborted captures. Its readback-only PASS means
that the recorded bytes were verified; the qualification remains FAIL.

The optional original comparator encountered absent candidate replay files and
recorded `FAIL_BASELINE_EVIDENCE`. That original diagnostic is retained. The
independent readback verifies all 12 original baseline captures and replays for
each client. Across the five compared payloads per case, each client has 48
present-but-different payloads, 12 absent candidate payloads, and no equal payloads.
The current and original client sources differ. No same-client causal inference
or byte-equivalence claim follows from these comparisons.

`evidence/qualification-v1/QUALIFICATION_RECORDS.tar.xz` preserves all 4,962 files
from the completed qualification directory (47,824,641 uncompressed payload
bytes). `ARCHIVE_INDEX.json` pins every member, and `REPORT.original.json` is an
unchanged copy of the aggregate report. The archiver decoded and verified every
payload and then rechecked every original file. Only tar headers were normalized.
No historical failure or interrupted execution was promoted to a pass.

```sh
mkdir /fresh/qualification-records
tar -xJf tests/integrated_compat_r53_v1/evidence/qualification-v1/QUALIFICATION_RECORDS.tar.xz \
  -C /fresh/qualification-records
```

The archive's SHA-256 is
`4ceffc25b8dbd679af6ef5430098f5156b5fcc79e59e9190d54d22805c4bbb7f`.
The full population must be rerun against any successor image with its own source
and executable pins; these first-candidate failures stay as historical evidence.
