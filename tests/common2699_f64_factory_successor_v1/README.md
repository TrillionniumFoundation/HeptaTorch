# Explicit F64 factory successor on common2699

This package prepares a four-case contract for two exact historical F64 factory
requests that ask for `requires_grad=True`. The historical assertions still
expect native status `5`; their complete original source fragments and their
176-byte requests are preserved. They are executed separately by `--mode legacy`
and are never changed to expect status `0`.

This source publication makes **no numerical qualification claim**. The complete
source check and four real CLI help processes passed. Actual reference, native,
and replay execution results are reported separately; the source-check receipts
do not attest those later phases. Each execution result must identify its actual
reference, complete native streams, and complete replay independently.

## Actual execution checkpoint

The pinned Torch collector completed all four cases and all 20 events. All
three backward gradient versions were `[1, 2, 1]` in each case. The two original
factory assertions were then executed unchanged on common2699: the runtime
returned status `0`, and both original status-`5` assertions failed. Their
separate complete physical replay passed while preserving those failures.

The successor native population stopped in its first case after 32 frames and
87 complete Owner reads. Its first private gradient had native Version `0`
where actual Torch reported Version `1`; every other snapshot field, including
all 16 gradient bytes and layout metadata, matched. The partial raw population
and its original traceback remain intact. This is a real failing gate, not a
four-case numerical pass. The complete native model and original expectations
were not relaxed. `evidence/execution-status-v1.json` binds the actual reference,
original failures and replay, incomplete native process, and complete decoded
Owner diagnosis. A native repair and a fresh full four-case run remain pending.

## Fixed scope

The two original inputs are F64 `[1.0, -0.0]` and `[+0.0, -0.0]`. Each is tested
with two lifetimes: keeping public gradients after releasing the source leaf,
and dropping a public gradient while its private binding survives before
publishing it again. All four cases use rank one, shape `[2]`, stride `[1]`,
offset zero, and independently owned 16-byte Storage.

The actual Torch collector performs three backward calls per case, two leaf
`retain_grad()` no-ops, clearing an existing gradient binding, and all stated
releases. It records 20 ordered events, 12 backward calls, and eight retain
no-ops. Gradient bytes and versions come from actual Torch observations. The
gate does not calculate substitute expected gradients in Python.

The native model checks every one of the 84 descriptor words and all eight live
Owner tables. It checks dtype, shape, strides, offset, complete physical and
logical bytes, Storage and Version identity, private gradient bindings,
incarnations, public capability generations, exact table populations, and
complete final release. The source contract additionally binds 20 complete HIA
function bodies from the fixed 2,699-function aggregate.

Private gradients retain real Tensor table rows. A public getter replaces the
private capability generation; it does not justify omitting the private Tensor
row from the Owner census. The model follows the complete fixed constructor,
collector, retention, and publication bodies. Python wrapper weak references
are recorded separately from native public capability lifetimes.

The four native cases require 26 successful-prefix rollback controls and 26
stale-capability refusals. The separate two-request legacy run preserves the
original status-5 assertion failures and exits with a failing status when the
new runtime accepts those requests. Its pure replay proves that the retained
failure and all physical observations reproduce; it does not relabel those
original assertions as passing.

This scope does not qualify arbitrary ranks, nonleaf F64 autograd graphs,
allocation failures, the complete historical F64 groups, or the complete 35
original groups.

## Fixed image and complete admission

| Item | SHA-256 |
| --- | --- |
| common2699 aggregate | `0521a8013d721af4965831331d06ad29433d5fd67c9c75b06fadd6a827745503` |
| common2699 native ELF | `021c12e443ff88a63fcd1e683ededc72d94353053539ffc48dc280d4d33a92a5` |

`binding.py` delegates the unchanged complete common2699, common2678, and
common2671 admissions. Every native and replay invocation reads that full
admission before and after the population. It also captures and rechecks every
explicit producer and every physical reference file. The portable native
`native/build.json` is passed as `--build-report`; neither an invented report
nor a source hash alone admits the image.

The actual reference supervisor and the complete original reference-reader
function are reversibly derived from pinned predecessors. The original
AVX2-before-import, single-thread, exclusive oracle-lock, loaded-library
before/after hashes, process streams, two EOF checks, producer custody, and full
gzip EOF predicates remain. This reference profile measures its original three
loaded-library members and does not claim full current-host installation
inventory qualification.

## Entry points

Run the source-only check with an actual fixed aggregate:

```bash
python3 -I -S -B tests/common2699_f64_factory_successor_v1/check.py \
  --runtime-source /absolute/common2699-build/aggregate.hepta \
  --output /absolute/fresh-source-check
```

Collect all four actual Torch cases with the fixed installed oracle:

```bash
python3 -I -S -B tests/common2699_f64_factory_successor_v1/collect_reference.py \
  --python /absolute/fixed-oracle/bin/python \
  --output /absolute/fresh-reference --timeout 600
```

`run.py` accepts `native`, `replay`, `legacy`, and `legacy-replay`. All modes
require explicit `--binary`, `--build-report`, `--parent-source`,
`--donor-parent-source`, `--base-build-report`, `--common-build-report`,
`--reference`, `--output`, and `--temporary-root`. Replay modes additionally
require the full original `--evidence` directory. The output and temporary root
must be on the same declared filesystem. Use a resource supervisor with actual
disk and memory reserves; this package does not claim that any historical
`/tmp` startup profile passed merely because the output path is relocated.

`--parent-source` is the fixed common2678 aggregate, `--donor-parent-source` is
the fixed common2553 logical-not-v2 aggregate, `--base-build-report` is the
original common2678 `native/build.json`, and `--common-build-report` is the
original common2671 `native/build.json`. The unchanged admission finds and checks
each corresponding outer report itself.

## Source-only evidence

`evidence/source-check-v1.json` is the full successful source-check report:
the two exact old requests, whole collector and reader inverses, all 20 actual
HIA body identities, and nine deliberately corrupted Owner states rejected by
the full reader. The synthetic states are only reader controls and supply no
operator or gradient expectations. `evidence/cli-processes-v1.json` preserves
the five actual source-check/help process receipts, including full stream
identities and both EOF observations.

The interrupted seven-file draft and the first failed source-check attempt are
retained in the separate recovery evidence. The first source-check failure was
an ambiguous inverse string anchor (`20` was a prefix of `2058`); the repaired
anchor includes the original comma. No original gate or HIA body was changed.
