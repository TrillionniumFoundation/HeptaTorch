# Real344 graph-owner overlay and original preflight

This bundle preserves the exact two-client overlay, original 344-case controller,
and the completed source/preflight records for source `7f855762…`, native
`82b33d85…`, and explicit client overlay `edd1c6aa…`.

## Completed gates

| Gate | Actual elapsed seconds | Result |
| --- | ---: | --- |
| Materialize both graph-request-sync clients | 95.839512 | Exit 0, original 180 s / 2 GiB |
| Differential client lifecycle model | 8.027719 | Exit 0, 40 comparisons and 4 negative controls |
| Freeze the source/cold/client endpoint | 48.919815 | Exit 0 |
| Execute the complete original worker prefix | 254.643202 | Exit 0, 2,301 inputs, all 344 case IDs |
| Prepare canonical operator request | 28.512606 | Exit 0 |
| Prepare matching operator request | 16.433548 | Exit 0 |

The worker prefix is the literal first 17,735 bytes of the original 28,014-byte
worker. Its execution stops before the numerical, Owner, and wire replay tail.
The preflight rechecks all 65 cold records, the original fourteen resource
limits, the complete stack paths, and the explicit source/client relationship.
Its complete 1,410,886-byte report is split losslessly into two UTF-8 files
under `prefix/complete-prefix-preflight-v1/report-parts/`; the offsets and full
SHA-256 are in `prefix/RECORDS_INDEX.json`.

## Preserved inputs and records

`controls/` holds the exact binding, endpoint, worker, operators, source index,
and whole-file forward/inverse records. `actual/` contains all sixteen raw
source-stage request/launch/cgroup/stream/receipt records and ten complete
materialization/model/overlay outputs, including both whole client files before
and after the change. `prefix/` holds all thirty-eight original freeze,
preflight, and prepare files.

The original fourteen worker definitions and the complete numerical/Owner/replay
tail are unchanged. Batch size 128, native timeout 30 seconds, replay timeout
10 seconds, and the outer 1,200-second / 4-GiB native gate remain unchanged.
The two source-stage memory/time limits were observed in their running cgroups.
The freeze/prefix/prepare receipts report their actual supervisor results; they
do not claim those stages used the source-stage cgroup.

All seventy-nine original file bodies were fetched from Git in full and checked
against both their content hashes and Git blob IDs. Nanosecond integers, pointers,
raw observations, and original JSON formatting remain in the original bytes.
`ROOT_REVIEW.json` records the separate root verification.

These are immutable host-bound execution records, not a portable rerun entry.
Their original absolute paths identify inputs on the authorized ai395 workspace.
The subsequent full native gate has its own outcome and records; no 344-case
native pass is established by this source/preflight bundle.
