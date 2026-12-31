# Fixed eight-byte HIA storage reader

`candidate/so_uget.hepta` expands the complete original eight-byte storage
reader in the same read order. The 813-byte original body becomes a 3,148-byte
body. The aggregate and `scan3920v1_00` provider contain the same replacement;
all other 4,469 aggregate definitions, ABI/effects and call targets remain
unchanged. The three complete source endpoints and both directions of the
replacement are preserved in `complete-source/`.

## Actual source and native results

The original source interpreter executed 20,020 cases: 9,918 through `getw`
and 10,102 through `so_uget`. It preserved all values, ordered memory reads,
10,440 first-trap outcomes and the complete calling trace. All four actual
mutants were rejected. `COMPLETE_MODEL_PROOF.envelope.json` contains every
case and complete original addressing-closure body; the report alone is not
the full model result.

The diagnostic build combines this reader with the previously published v10
Owner journal. It compiled the changed provider, reused 63 pinned original
objects, checked every object and complete stack path, and linked a new
16,773,120-byte image:
`468042756c234a541476062fc3240a458b546f17b412099fd20e9cf200b3d7d2`.
This is a two-process diagnostic build. Its fresh65, SOURCE and complete3043
qualifications remain unbound.

Two actual bounded executions used the identical 11,812-frame original
selection, 140 complete Owner observations and 24 original boundary controls.
Each execution produced 12,220 frames; every request, response and frame-event
byte matched. Full terminal, stderr, post-response stdout, boundary snapshots,
native images and actual build inputs/outputs are retained losslessly.

| Measurement | Original v10 | v10 with fixed-eight `so_uget` |
| --- | ---: | ---: |
| Whole bounded run, seconds | 44.121551696 | 29.475099734 |
| Observed child CPU, seconds | 24.458742 | 15.606455 |
| Original frames selected | 11,812 | 11,812 |
| All actual frames | 12,220 | 12,220 |
| Complete Owner observations | 140 | 140 |

The original 60-second CPU limit, 90-second wall alarm and 4 GiB address-space
limit were retained. These are one sequential pair of diagnostic observations;
all scheduler outliers are retained. They do not estimate the time for the
complete 3,043-case suite. The selected prefix ends at `next_node=425`, meaning
424 descriptors, rather than the full archived batch watermark of 3,887.

## Complete byte retention

`complete-actual/` contains all three actual build/original/candidate gzip
archives in pinned base64 parts. Their embedded manifests retain 31 original
logical files and every byte, including native binaries and raw wire streams.
`complete-source/` retains the full 33,498,998-byte three-file inverse.
`COMPLETE_FROZEN_BYTES_CHECK.json` records complete local reconstruction of
all source/model data and all four archives, including the independent v12
diagnostic delivered alongside this package. `VERIFY_COMPLETE_DELIVERY.py`
records how that readback was performed using the original local locations.

The current canonical endpoint and all original3043 numerical algorithms,
populations, refusals and budgets remain unchanged. A separate complete110 /
fresh65 / machine64 / both-original3043 workflow is the next admission step.
