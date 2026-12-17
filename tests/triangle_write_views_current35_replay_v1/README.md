# Complete recorded Current35 Owner and wire replay on exact 2350

This separate reader consumes the frozen actual Current35 execution. It starts
neither the HIA executable nor PyTorch, and leaves the original producer, native
records, numerical predicates and reports unchanged.

## What was actually checked

The final local reader passed all 35 original cases and 6,344 frames. It fully
consumed all 6,322 unique canonical snapshots, their gzip footers, and all 12,688
before/after endpoints. The unchanged original structural and transition
predicates passed again, including exact reference counts, Saved and ViewInfo
roots, gradient incarnations, constructor costs, rollback, and reset closure.
Adjacent frames have exactly equal preceding-after and following-before
snapshots, including pointer and whole-Owner digest. Every retained snapshot is
referenced, and the original case, directory, frame and endpoint populations
must match completely.

The reader extracts six whole original Python definitions with no AST edits:
`Program`, `OwnedProgram`, `ObjectProgram`, `ObjectSession`, `parse_response`
and `frames`. The original serializers reproduce every byte of all 3,318,120
request bytes. They copy payload bytes from the recorded requests and rerun
the original logical handle bookkeeping, native result references, alignment
and ID relocation. The original response parser and identity methods consume
all 11,535,368 response bytes, reproduce 4,406 actual typed bindings and 2,724
raw metadata observations, and reproduce each case's complete ordered wire
hash. A local row holder replaces only the transport superclass of
`ObjectSession`; no native process is attached or started.

All 12 refusal frames reproduce the original rollback predicates. Every final
stats response equals the recorded Owner state and the original report.
The unchanged original strict report checker also runs. Its original absolute
report-path predicate is retained: a private copy must first match the complete
bytes at the exact original path anchored by the retained admission config.
The independent journal and wire reading always uses the selected records
directory, including during private corruption controls.

The exact provided-parent 2350 build is rebound before and after the read,
using the complete original checker and whole source inverses. Every actual
record file and every bound source is fully hashed again at the end. An audit
hook rejects process launching and Torch imports inside the reader.

## Evidence boundary

These journals saved complete decoded 84-word structures, typed tables, roots,
allocation metadata and whole-Owner digests. They did **not** save every heap
payload byte. The 13,587,646,288 accumulated endpoint Owner lengths therefore
describe recorded native state sizes; they are not independently reconstructed
raw heap bytes. The reader explicitly makes no such claim. Its complete gzip
JSONL input is 161,067,474 bytes, with 160,498,494 canonical snapshot bytes.

The original actual PyTorch numerical result is source- and report-bound but is
not executed again. The original 283 absolute optimizer-state Version
differences and original graph-retention OPEN observation remain unchanged.
This qualifies the recorded original F32 Current35 workload. It does not qualify
all historical regression groups, a new numerical population, default PyTorch
graph-retention behavior, or the full PyTorch rewrite.

## Commands

Use the frozen repository and actual directory that produced the original
`admission-config.json`. The original source and build paths recorded by that
config must remain available. Outputs must be fresh, separate directories.

```bash
python3 -I -S -B tests/triangle_write_views_current35_replay_v1/read.py \
  --repository FROZEN_CURRENT35_REPOSITORY \
  --records ORIGINAL_ACTUAL35_DIRECTORY \
  --output FRESH_REPLAY_DIRECTORY

python3 -I -S -B tests/triangle_write_views_current35_replay_v1/negative.py \
  --repository FROZEN_CURRENT35_REPOSITORY \
  --records ORIGINAL_ACTUAL35_DIRECTORY \
  --replay-report FRESH_REPLAY_DIRECTORY/report.json \
  --output FRESH_CONTROL_DIRECTORY
```

The two integrity controls retain complete independent copies of all 232
original record files. One changes a live node's reference count at byte offset
208, regenerates the whole snapshot canonical digest, and rebinds every journal
endpoint using that digest. The unchanged original `node-reference-count`
predicate rejects it. The other removes one complete final stats event while
preserving the entire wire stream and all snapshots; the complete frame
population join rejects it. The original files and all other private files are
fully checked before and after. Both intended refusals were actually observed.

The earlier positive reader attempt and final positive reader attempt are
retained separately. The final version adds support for byte-identical private
record copies while preserving the original strict checker's absolute path
assertion. Both positive attempts passed; no original native execution was
repeated and no original assertion was relaxed.
