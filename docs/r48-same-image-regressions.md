# Reproducible same-image native regressions

The portable entries restore the published original plans, workers and Torch
observations, then execute the supplied current native image. They do not execute
a fresh Torch reference. The cumulative population contains 19 groups and 3,918
cases; the six dtype groups contain 5,176 observations across two clients.

## Complete source, client and cold-build binding

Every invocation verifies the actual 82-file source assembly, both 14-file
clients, the cold-build report, all 64 compiler processes and the linker, and the
executable bytes. The native_build_binding_r48.py check also matches every unit's
actual bytes to the index, manifest and compiler's recorded source digest. It
checks complete core-body and runtime counts. Editing a unit and regenerating its
assembly index cannot reuse an old cold build.

The checks run again after the selected population. Every result identifies its
image and complete assembly. Results for one image do not qualify a successor.

## Cumulative population

Supply an existing complete assembly and its own freshly compiled native image:

~~~sh
python3 -I -S -B tools/current_runtime/regression_r48.py \
  --assembly build/assembly-cast-int64-r48 \
  --native build/cast-ad-r48/cold-final/heptatorch \
  --output build/regression3918-final-r48-recovered \
  --max-workers 1
~~~

The coordinator uses the original workers and numerical comparators restored by
regression_r47.py. The recovered R47 command delegates coordination to R48. One
to four whole groups may run concurrently, with two as the default. Every original
recorded worker timeout remains in force. The first run after reset uses low
concurrency. The --groups option selects complete groups and explicitly lists
all omissions. An existing output directory is never reused.

| Group | Cases | Group | Cases |
| --- | ---: | --- | ---: |
| adam96 | 96 | conv300 | 300 |
| elu410 | 410 | frac168 | 168 |
| hard252 | 252 | hardsigmoid160 | 160 |
| hardsigmoid32 | 32 | hardswish160 | 160 |
| hardswish32 | 32 | messages42 | 42 |
| mish152 | 152 | normalization494 | 494 |
| prelu272 | 272 | root324 | 324 |
| saved32 | 32 | shrink392 | 392 |
| softplus200 | 200 | softsign200 | 200 |
| tanhshrink200 | 200 | Total | 3,918 |

The earlier Mish archive contains controls and references for 18 groups. The
complete missing messages42 raw Torch report is recovered from the published
complex32/float8 archive: 401,720 bytes, SHA256
6693a4ac841961f17fb6b0417ffcb49e9f3cac05393897d926af086ee567ca5f.
Its original comparison block is executed unchanged, including numerical
tolerances, metadata, errors, cleanup audits and public-handle revocation.
All 42 cases receive fresh native wire replays. The original messages worker
keeps its 240-second timeout; each replay keeps its 120-second timeout.

Adaptations relocate the Owner helper path or replace the messages worker's
expected image identity. Original and adapted files and the byte-exact inverse
are retained. Original plans, reference bytes, case order and numerical
comparison functions remain unchanged.

## Complete dtype populations on both clients

~~~sh
python3 -I -S -B tools/current_runtime/dtype_regression_r47.py \
  --assembly build/assembly-cast-int64-r48 \
  --native build/cast-ad-r48/cold-final/heptatorch \
  --output build/dtype-six-final-r48-recovered \
  --max-workers 1
~~~

| Population | Cases per client | Clients | Observations |
| --- | ---: | --- | ---: |
| Original fill inputs across 17 dtypes | 680 | Canonical and matching | 1,360 |
| Half-precision boundary inputs | 444 | Canonical and matching | 888 |
| Signed integer boundary inputs | 1,464 | Canonical and matching | 2,928 |
| Total | 2,588 | Both | 5,176 |

The --groups and --clients options can restrict a diagnostic run. Every selected
original worker keeps its 600-second limit, complete reference comparison,
Owner observations, release checks and fresh wire replay. All original top-level
test functions are checked byte-for-byte against their archived definitions.
Native workers reject Torch and NumPy imports.

The fill worker checks raw storage, dtype, shape, stride, offset, versions,
in-place return identity and warnings. Boundary workers check complete before
and after values and metadata, scalar encodings, errors and warnings. The
portable adaptation replaces historical absolute build paths with complete
current source/client/image binding. Boundary plans retain their exact original
byte identities while permitting the local path to change.

## Evidence and memory use

Top-level REPORT.json files identify the complete run. Each group retains its
controls, stdout/stderr, process receipts and full actual report. Cumulative
groups also retain their numerical comparison reports. Exit zero requires every
selected group to pass and all input bindings to remain unchanged.

Transport directories are packed into actual-cases.tar.gz using streaming gzip.
Every member is read back and its full size and digest checked before duplicate
raw directories are removed. Complete membership and unchanged source bytes are
checked again. TRACE_ARCHIVE.json records every member. Individual cumulative
case results remain available separately; --keep-raw-traces retains their raw
streams too.

The recovered coordinators release decoded restoration bundles before native
execution. The dtype coordinator releases parsed large actual reports before
trace compression. These reduce memory use without changing numerical functions,
cases or time limits.

~~~sh
python3 -I -S -B tests/test_current96_regression.py
python3 -I -S -B tests/test_current96_dtype_regression.py
python3 -I -S -B tests/test_current96_native_build_binding.py
~~~

## Executor reset and incomplete prior attempts

The environment reset before the final image's complete qualification. The old
/mnt/data and session workspace were no longer mounted. Resuming the final
cumulative process reported an executor-key change. Unavailable actual reports
are not reconstructed.

The observed pre-reset state is recorded in
[r48-executor-reset.json](r48-executor-reset.json). The final cumulative run was
incomplete. Both final dtype attempts ended with controller SIGKILL/exit 137;
cgroup memory event files were unavailable and the cause was not confirmed.
The duplicate baseline cumulative run was intentionally interrupted after nine
complete groups and 1,492 passing cases to free resources.

A complete baseline six-group PASS was observed before reset, but its local raw
reports were unavailable afterward. This observation cannot replace a new final
qualification. Published baseline evidence in r47-unified2604-regressions.json
has its own provenance. Only complete, retained reports from the new invocation
can establish the new same-image result. These populations alone do not establish
that every PyTorch subsystem has been rewritten.
