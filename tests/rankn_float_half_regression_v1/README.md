# Old floating regressions on float_half_complete1646

This directory retains actual successor-image execution and independent physical
replay of the seven frozen F32/F64 populations. The native source is
`ea0df12e3cbebaaa08dd2ab016f2ee8d99cac01664e6538a466547f47ef3e4bc`;
the ELF is
`a0ee517eae37f1c896462472d37ddb1b4e4a7f9c9133ef3b364c48f4c72c94f9`.
The complete cold-build reader checks the registered 1646-function, 31-object
image before native execution and again during replay.

## Actual retained results

| Original family | Recipes | Calls | Output words |
| --- | ---: | ---: | ---: |
| F32 add/sub/mul | 496 | 1,488 | 8,742 |
| F64 add/sub/mul | 512 | 1,536 | 11,814 |
| F32 division | 572 | 572 | 7,538 |
| F64 division | 588 | 588 | 8,562 |
| F32/F64 unary | 564 | 1,692 | 16,308 |
| F32/F64 comparisons | 916 | 5,496 | 43,368 |
| F32/F64 classification | 564 | 3,384 | 32,616 |
| Total | 4,212 | 14,756 | 128,948 |

All eleven Torch output fields retain their original equality predicates.
The seven populations account for 266 native children, 31,870 frames and
31,604 complete Owner observations. The three control populations add
15 children, 1,099 frames and 1,350 Owner observations: 420 original refusal
transactions, two mixed cross-dtype rollbacks, 160 retained-view calls,
32 real allocation failures and their recovery checks. The existing mixed
population retains 14 calls and 84 result words.

All six historical huge-empty constructor boundaries succeed explicitly on
this image, followed by the original 18 unary calls. They remain separate
from the seven numerical population totals; no old refusal case is silently
removed. The detailed control report retains whether recovery repeats the
same request.

The finite legacy controller also executes all three original contexts:
the exact 1317 baseline, this candidate alone, and this candidate with live
rank-N objects. Its 423 frames, 1,494 checks, 18 numerical observations per
context and 85 independent whole-Owner rollback observations pass. This
finite result leaves the complete original35 gate separate.

## Exact registry bridge

The five arithmetic/unary families and comparisons run the unchanged programs
in `tests/rankn_float_complete_v1` with
`--profile float_half_complete1646`. For classification, the original complete
adapter fixed its registry identity to the older 1593 registry. The four
program files here come from `tests/rankn_float_complete_classify_v1`.
Only one registry SHA literal in `adapters.py` and one in `pins.json` change;
`classification.py` and `controls.py` are byte-identical. The
[complete inverse record](derivation.json) records every source digest.
Original classification cases, execution, numerical/layout, refusal, resource,
lifetime and raw/Owner replay functions retain all their pinned bytes.

Use the same original command forms with the new profile. Classification
uses this directory's `classification.py` and `controls.py`, including their
`--replay` modes. Legacy uses
`tests/rankn_float_integration_v1/legacy.py --profile float_half_complete1646`.
All Python controllers run with `-I -S -B`; assertions remain enabled.

## Retained provenance and attempts

The [qualification](reports/qualification.json) identifies each original
reference file, native execution, independent replay and producer source.
Reference observations are the existing fixed records; Torch was not
re-executed for these regressions.

The first F32 native execution succeeded on the current 1646 image. Its first
join failed because the previous wheel location no longer existed. The
unchanged strict readers accept the byte-identical official wheel from the
independently verified half environment and recheck the entire wheel and
pinned members. Original reference commands, locks and file records remain
unchanged. That same-image F32 execution was fully replayed and compared
successfully. The failed join is retained in the migration record.

A subsequent remote launch returned an unknown outcome. Its exact request
identity was fenced before a new, separate output directory was used.
Historical execution remains unknown and receives no qualification credit.
The successful main driver and legacy driver both have authoritative exit 0,
complete durable logs and no truncation.

Small reports here are byte-identical copies of their actual outputs. Raw
transport streams, case records and complete Owner CAS remain at the durable
remote locations listed in the qualification. These finite CPU results do
not assert autograd, the complete original35 gate, canonical whole-image
promotion, or completion of the PyTorch rewrite.
