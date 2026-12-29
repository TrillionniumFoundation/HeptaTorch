# Complete finite R53 integration entry

This entry executes five unchanged populations on one complete 110-file source,
both complete clients and one freshly built native image. Every original runner,
case plan and expectation is retained and pinned in `FROZEN_INPUTS.json`.

| Original population | Cases across both clients |
| --- | ---: |
| Integrated sum, gradient state, optimizers and page cursor | 680 |
| Typed Weak/StrongHold | 76 |
| Parameter ownership and cast/backward | 66 |
| Cast gradient clearing | 12 |
| Shared-gradient lifetime | 8 |
| Total | 842 |

The five original denominators remain separate in every result. The complete
population requires 866 actual native transports, including all 24 page-cursor
replays. Any failed case, native trace, process, missing case or changed input
keeps the aggregate result failing. The entry continues through the remaining
populations after an ordinary test failure and retains the original stdout,
stderr, reports, raw protocol streams and aborted terminal records.

```sh
python3 -I -S -B tests/integrated_qualification_r53_v2/run.py \
  --candidate /absolute/source/candidate \
  --composition-index /absolute/source/SOURCE_INDEX.json \
  --source-index-sha256 EXACT_COMPLETE_SOURCE_INDEX_SHA256 \
  --binary /absolute/cold/native/heptatorch \
  --expected-sha256 EXACT_NATIVE_IMAGE_SHA256 \
  --build-report /absolute/cold/native/build.json \
  --output /absolute/fresh-842-results
```

Before any child starts, the unchanged original build reader checks all 110
sources, every actual compiler object, all 65 original compiler/linker process
records, the exact compiler and linker identities, the selected ELF and all 14
original limits. All those inputs and all frozen test sources are checked again
before each population and after the complete run.

The existing 680 controller retains its twelve 600-second child deadlines.
The outer cleanup deadline is their sum plus one 600-second preparation
allowance. The paired typed/Parameter controllers retain their two original
600-second deadlines, with one outer preparation allowance. Each original
supplemental client run has a 600-second outer cleanup deadline. Every process
uses an empty environment, and timed-out process groups are killed and reaped.

`--preflight-only` checks the complete source/build custody without starting a
native process. Its result is explicitly `PASS_PREFLIGHT_ONLY` and never
qualifies any numerical population. The first actual preflight uses the
published typed-owner source `aed0d8bc…` and fresh image `0ab903cf…`; all 110
files and all 65 cold children pass custody. `READER_CONTROLS.json` preserves
seven existing complete result readings, including the original 672/680,
Parameter 58/66 and two 4/6 failures, plus seven wrong-denominator refusals.
These are controller checks, not a new 842-case native execution.

Complete SOURCE semantic admission, the original 3,043-case population and
the full upstream PyTorch contracts retain their independent gates.
