# Original cast cases on the current host

This package runs the frozen original cast/autograd observations against a real
HIA executable and its matching or canonical Python client. It provides an
independent current-host diagnostic for the complete 3,043 cases, the original
318 low-rank FP16/BF16 cases, and the original 196 high-rank FP16/BF16 cases.
An explicit case-ID subset is also available for diagnosing a native change.

## Verified original 318 on image 70db

Native image `70db1506b9eebbe4f8feda42f283b9acb22f634db4fdd92f775987ab650101b6`
(16,711,680 bytes) passes the exact original low-rank FP16/BF16 population through
both clients on this host. The two complete observation maps are byte-identical.

| Client | Original cases | Strict differing fields | Frames in each complete native pass | Original batches |
| --- | ---: | ---: | ---: | --- |
| Matching | 318/318 | 0 | 448,664 | 128 + 128 + 62 |
| Canonical | 318/318 | 0 | 299,345 | 128 + 128 + 62 |

Both populations have clean release/audit, complete request/response replay and
clean native termination with empty stderr. The matching client's first two
attempts encountered a full filesystem during replay and final output. They
remain recorded failures. Two separate fresh native observed-replay recoveries
reproduce every observation, release count and complete wire/event byte from
their retained clean native runs. The matching aggregate explicitly records this
recovery; neither incomplete replay is counted as a pass.

The three aggregate/cross-client reports are under `validation/ALPHA_COMPLEX_70DB_*`.
Complete archives are `evidence/70db-half318-matching` and
`evidence/70db-half318-canonical`, with 52 and 60 top-level members respectively.
The matching archive also contains the complete original failed-attempt archives.
Every member was read back and checked. `MATCHING_ENOSPC_ATTEMPTS.json` records
the observed write failures without reconstructing their missing final reports.

These runs explicitly use a 7,200-second current-host execution budget. They do
not recreate the historical 1,200-second supervisor, the full physical Owner
gate, full source admission or a full PyTorch qualification. Their result is
bound to this native image and these exact client/observer files.

The numerical observations, public graph observations, warning and exception
text, tensor bytes, metadata, and strict comparison remain the original ones.
`original/COMMON.py` is byte-identical to its archived source. The six helper
functions are extracted as unchanged source text from the archived reference
controller. That controller's Torch-producing top-level code is never executed.
The complete original `diff` function is extracted unchanged from the independently
pinned comparer. There is no numerical tolerance, error normalization, reference
regeneration, or field projection.

## Inputs and scope

The large plan and reference remain in
`../unified_public_interfaces_original3043_records_r47_v1`. Each archive member
is checked against an independent content identity in `records.py`, then its
compressed identity, decompression bounds, and complete original identity are
checked. The 93 MB reference is not duplicated in this package. `INPUTS.json`
binds the small copied observer files to their original record members.

The native executable must have the exact SHA-256 supplied on the command line.
The fourteen client source files, Python executable, runner files and optional
source index are recorded. When a source index is supplied, all fourteen client
identities must match its selected client role. The caller must separately bind
the native digest to its cold-build evidence; this driver does not replace that
source admission process.

Every batch retains the original maximum of 128 cases and an initial sentinel
tensor. All wrappers are tracked, released in reverse order after each case,
and released again at the end of the batch. The native ownership audit must pass.
Every native request is replayed to a second real process, and complete request
and response frame files must match byte for byte. Both processes must exit zero
with clean EOF, no cleanup errors, empty stderr and no trailing stdout.

Checkpoints record native frame positions. They do not read the historical
physical Owner records. The historical systemd supervisor is not recreated.
Reports explicitly mark `full_physical_Owner_gate`, `full_SOURCE_admission`,
and `full_PyTorch_qualification` false. These current-host results therefore
cannot replace the historical full Owner gate or establish a full PyTorch rewrite.

The run uses Python isolation, a 4 GiB address-space limit, a default 1,200-second
native execution wall limit, 30-second native request timeouts and 10-second replay
request timeouts. An audit hook permits only the selected direct native process;
Torch/NumPy imports, extra processes and network connections are rejected.
`--wall-seconds` explicitly selects a different current-host wall budget, which
is recorded in `START.json` and `REPORT.json`. For expensive complete replay runs,
use `--wall-seconds 7200`. This does not inherit the historical 1,200-second
operator qualification. A deadline bypasses the original product-error catcher.

## Run a complete original population

Run from the repository root. Output must be a fresh directory separate from the
record package and client input. Use the SHA-256 and client directory from the
specific cold build under test:

```sh
python3 -I -S -B tools/current_runtime/original_cast_local_native_r49_v1/run.py \
  --records-package tools/current_runtime/unified_public_interfaces_original3043_records_r47_v1 \
  --native /absolute/cold/heptatorch \
  --native-sha256 FULL_NATIVE_SHA256 \
  --client-root /absolute/candidate/client14 \
  --client-role matching \
  --source-index /absolute/STATIC_SOURCE_INDEX.json \
  --population half318 \
  --wall-seconds 7200 \
  --output /absolute/fresh/half318-matching
```

Use `canonical-client14` with `--client-role canonical` for the canonical client.
Use `--population highrank196` for all original high-rank FP16/BF16 cases or
`--population all3043` for the complete original population. A local client
diagnostic without an admitted source index can omit `--source-index`; its exact
fourteen files are still recorded, and the missing source binding is explicit.

`--case-ids 396,594` selects the two original FP16/BF16 diagnostic cases from
`half318`. Case IDs must be distinct members of the chosen population. They run
in original order. A subset always sets `complete_selected_population` false.

The output retains `START.json`, the exact selected plan rows, unchanged function
custody, all observations and differences, a flushed per-case observation journal,
checkpoints, complete native/replay
wire files, transport records and `REPORT.json`. The final report records every
artifact identity and execution count. A mismatch or infrastructure failure exits
nonzero and preserves the available report. An exact comparison of every selected
case exits zero. A single run has complete-population credit only without
`--case-ids`; a verified aggregate can also establish complete coverage as below.

## Aggregate independently replayed original batches

For parallel execution, split the original selected case IDs at the same
128-case boundaries as a single run. For `half318` these are 128, 128 and 62 cases.
Each part uses `--case-ids` and a fresh output. Run matching and canonical clients
separately, with the same image, source index, driver and resource budget.

```sh
python3 -I -S -B tools/current_runtime/original_cast_local_native_r49_v1/aggregate.py \
  --records-package tools/current_runtime/unified_public_interfaces_original3043_records_r47_v1 \
  --population half318 \
  --run /absolute/half318-matching-part0 \
  --run /absolute/half318-matching-part1 \
  --run /absolute/half318-matching-part2 \
  --output /absolute/fresh/HALF318_MATCHING_AGGREGATE.json
```

The aggregate rereads every artifact, recomputes every original strict comparison,
rejects duplicate or missing case IDs, verifies the original batch boundaries,
and requires matching image/client/source/resource bindings. Every batch must
have complete release, native audit, exact whole-wire replay and clean child
termination. Neither interrupted runs nor an unfinished replay can join an
aggregate. The complete population remains a current-host gate with the stated
physical Owner and historical supervision exclusions.

## Recover a complete native transcript after a later write failure

`replay_observed.py` requires a retained clean native terminal, complete verified
request/response/event files and a complete flushed case journal. It checks the
same original plan, observers, client files, executable and source-index binding.
Every old attempt file, including partial replay files, is preserved in a
separately indexed archive with full member readback. The old final report is
never created or replaced.

One fresh real native process reruns the unchanged original observers through the
unchanged client. Every observation and released-handle count must equal the
retained journal. The strict reference comparison is recomputed. Sentinel release,
native audit and clean termination are required. Complete request, response and
frame-event streams must equal the earlier complete native run byte for byte.
This fresh native execution supplies the independent replay and reproduces the
observations; no recorded-response simulator is used.

```sh
python3 -I -S -B tools/current_runtime/original_cast_local_native_r49_v1/replay_observed.py \
  --records-package tools/current_runtime/unified_public_interfaces_original3043_records_r47_v1 \
  --recorded-run /absolute/retained-original-attempt \
  --wall-seconds 7200 \
  --output /absolute/fresh/observed-recovery
```

The new report explicitly distinguishes its one new native child, retained native
terminal and separate recovery limits. The previous interrupted attempt remains
unqualified. `aggregate.py` independently rereads every retained archive member,
checks both native terminals and whole-wire identities, and recomputes all strict
observations. Exact population and 128-case boundaries remain mandatory. The
aggregate status explicitly adds `WITH_RECORDED_REPLAY_RECOVERY` when applicable.

`validation/REPLAY_VALIDATION.json` records five passed controls: a real two-case
observed replay, altered response bytes, incomplete journal, missing driver
identity and incomplete recovered population. Complete control evidence is in
`evidence/replay-recovery-controls`. These controls add no original-318 credit.

## Preserve complete execution evidence

```sh
python3 -I -S -B tools/current_runtime/original_cast_local_native_r49_v1/archive.py \
  --run /absolute/half318-matching-part0 \
  --run /absolute/half318-matching-part1 \
  --run /absolute/half318-matching-part2 \
  --output /absolute/fresh/matching-evidence
```

The archive includes all files of each selected run, with an external file
identity index and complete decompressed-member readback. Archiving changes no
execution result. Interrupted attempts and controlled deadline failures remain
explicitly marked as such in their archived records.

## Recompute the archived census

```sh
python3 -I -S -B tools/current_runtime/original_cast_local_native_r49_v1/census.py \
  --records-package tools/current_runtime/unified_public_interfaces_original3043_records_r47_v1 \
  --output /absolute/fresh/HISTORICAL_CENSUS.json
```

`validation/HISTORICAL_CENSUS.json` was recomputed with the original strict
comparer from all 3,043 archived matching-client observations. It reproduces
179 matching cases, 2,864 differing cases and 5,290 differing fields on historical
native image `822e0ca384990635b30bf2ee9ec1407cfaee7501c4ee24744f94c27eea2c9c35`.
Its failure groups and inclusive case-ID ranges describe that historical image.
They do not describe the status of the new native builds.

The high-rank population is exactly `source in (float16, bfloat16)`,
`requires_grad == true`, and `rank > 4`: 98 cases per dtype, 196 total. The low-rank
population uses `rank <= 4`: 159 per dtype, 318 total. Both populations and their
original IDs are recorded in the census.

## Validate observer custody and comparison controls

```sh
python3 -I -S -B tools/current_runtime/original_cast_local_native_r49_v1/validate.py \
  --records-package tools/current_runtime/unified_public_interfaces_original3043_records_r47_v1 \
  --observer-package tools/current_runtime/highrank_backward_seed_errors_r47_v1 \
  --output /absolute/fresh/OBSERVER_VALIDATION.json
```

The controls compare both copied originals against their independently decoded
archive members, reject changed observer bytes and invalid case selections, and
verify that raw-byte changes, one-ULP numerical changes, type changes, missing
fields, shortened lists and changed warning messages remain detectable. They
also reject duplicate JSON keys and nonfinite JSON values. No native process or
Torch reference runs during these controls.
