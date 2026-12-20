# Generator131: source-derived eight-byte read summaries

This separately identified v2 implementation addresses the three interpretation
holds recorded by the complete v1 analysis. It adds exact summaries for two
pinned, entry-free header readers. All original v1 sources, six hold records and
the original Generator131 executions remain unchanged.

## Completed implementation and controls

The two admitted functions are `retain800v1_00/getr` (758 bytes /
`7e4863c2e35534f8ab804488135ced2541b1798e3332ef3e10568cbf000b350a`) and
`retain800v1_00/so_uget` (827 bytes /
`41ea0dd28fa72487c072b7d43035518a434917acd03543ab613723c4903904cf`).
The complete body, signature and closed callgraph are checked for each. The
private `tensor_rng_frozen03/getr` is explicitly excluded from this admission.

Their pinned source loops initialize both accumulator and index to zero, run
exactly for index 0 through 7, and OR one byte shifted by `8 * index` into the
accumulator. Every shift is between 0 and 56 and cannot overflow an unsigned
64-bit result. `getr` loads at `offset + index`; `so_uget` loads at
`139264 + offset + index`. Both address additions retain wrapping modulo
`2**64`. Unknown data remains unknown, and known out-of-bounds reads remain
unadmitted. The summaries perform no allocation or mutation and cannot call
Core entry. This derivation is specific to the two complete admitted bodies;
arbitrary functions with the same short name do not qualify.

The complete control report contains 4,120 actual comparisons against the
retained v1 SSA interpreter: every byte value at each of eight positions for
both functions, additional offsets and patterns, unknown inputs, short reads,
and wrapping addresses. All results agree. The old interpreter performed
518,406 SSA nodes; the new summaries performed 4,120 summary invocations.
Appending one byte to either admitted function body is rejected. The original
15 entry-boundary cases and two source-mutation controls were also executed
against v2 and passed. These control cases are distinct from the original
4,113-input population analysis.

`source/model_derivation.py` applies eight exact reversible edits to the
15,824-byte v1 model. `source/driver_derivation.py` applies six exact reversible
edits to the 6,213-byte v1 driver. Both original files are included in `basis/`.
The new driver explicitly reads and checks the complete old 5,454,463-byte
analysis before and after its work, preserving the v1 counts of 4,107 exclusions,
three allocation/entry holds, and three interpretation holds. The original
population reader is separately preserved and its six-edit reader inverse
remains checked.

## Interpretation bounds and unresolved scope

The numeric budget remains 4,096 and the depth bound remains 128. **The new
budget unit explicitly includes one operation for each whole-source-admitted
read summary.** It is therefore not the historical expanded SSA-step metric,
and v1 budget qualification is not transferred. Every v2 result identifies this
unit and records the summary invocation counts. Neither the limit nor the
recorded old hold result is silently changed.

Allocation success, output capacity, unknown branches and unadmitted operations
retain the v1 conservative treatment. A possible entry path still yields a
hold, and the strict classifier still rejects unresolved inputs. This package
does not replace general runtime capability with a finite interpreter or claim
that the six original holds are closed.

## Original-input launch observation

The new pure analysis was requested on `ai395` as durable job
`1a2919f5a5f-774e-b04d`, request digest
`1b0984df0f68f2fe107f764c1915175921f6965859c520e171df30e61570e9b8`.
The original start returned `launch_unknown`. The first original-ID status and
stream reads failed with an SSH deadline and connection closure, respectively.
A later status read reported that the original remote job directory was
missing. All these observations are preserved under `launch/`. No completed
4,113-input v2 result is claimed here. The original 131 native cases and Torch
reference are not requested again by this new readback.

One exact-idempotency-key reconciliation returned `reused: true`,
`retried_launch: false`, and `status_unavailable`; it did not replay the launch.
The original v1 analysis still matches its complete byte identity on `ai395`,
while the new v2 output namespace was observed missing. These separate source
and namespace observations are retained without upgrading the unknown job.

The launcher, exact request, eight executing source files and exact source index
are complete. The actual full control reports are retained as independently
checksummed XZ/Base64 payloads: 1,433,910 bytes for read summaries and 320,100
bytes for entry controls. Compression does not replace the complete originals
with a summary.

## Independent verification

Run `python3 -B verify.py` from this directory to verify every publication file,
all three whole inverses, the launch source's syntax, and every byte of both
control reports. To additionally admit the complete 31 original HIA units,
restore the sibling `generator131-source-entry-exclusion-v1` package and pass
its fresh output directory as `--source-workdir`.

To rerun the controls against those restored working inputs, copy
`basis/entry_exclusion_v1.py` into that working directory as
`classification/entry_exclusion.py`, then run these commands with fresh output
directories:

```sh
python3 -B source/test_read_primitives.py WORKDIR WORKDIR/read-controls-v2
python3 -B source/test_entry_exclusion.py WORKDIR WORKDIR/entry-controls-v2
```

No original native application or Torch execution is needed for these checks.
`classification_pending` remains true; general classification, whole35, and the
full PyTorch rewrite remain open.
