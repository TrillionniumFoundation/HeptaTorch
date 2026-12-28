# High-rank half identity backward, stage 4

This opt-in source transform adds public, explicitly seeded backward for
rank-greater-than-four float16 and bfloat16 leaves. It builds on the frozen
four-function constructor and nondifferentiable-cast stage documented in
`README.md`. The default runtime selection is unchanged.

The tested stage-4 image matches **36 of the original 196 high-rank half
cases**, compared with 28 on the preceding stage. The eight newly matching
cases are the dense and empty identity-no-copy cases for both dtypes and
ranks 5 and 6. All preceding 28 matches remain matches. The other 160 cases
remain recorded failures; this is not full high-rank cast qualification or a
complete PyTorch rewrite.

## Native implementation

`apply_identity.py` checks the exact preimage of seven functions, changes both
the aggregate source and each owning unit, and preserves every other function
body and the complete ABI. It uses existing HIA validation, allocation,
accumulation, gradient publication, and release operations. There is no
Python numerical fallback and no change to either client tree.

| Function | Change |
| --- | --- |
| `rankn_descriptor_valid` | Validate a gradient-bound half leaf through the existing complete `ua2077_u1542_rankn_adview_base_valid` path after the fresh-leaf validator rejects it. |
| `gradient_get_public` | Publish an existing bound native gradient for a validated high-rank half leaf; preserve the preceding empty-gradient behavior. |
| `typedclone2711_backward` | Admit a strictly validated leaf as well as the existing copy node, retaining the existing seed checks and accumulation implementation. |
| `normalization_cast_maybe_direct_r46_v1` | Dispatch explicitly seeded backward for a validated high-rank half leaf to the native implementation. |
| `halfclone2806_global_dtype_audit` | Admit a gradient-bound high-rank half leaf only after the complete existing descriptor validator succeeds, preserving all other audit checks and the preceding cast delegate. |
| `gradient_shape_matches` | Compare high-rank half gradient geometry through the existing external-geometry-aware function instead of comparing inline geometry fields. |
| `state_header` | Inline the one default-dtype state read to make room for the gradient-publication import under the existing 256-declaration unit limit. The transform verifies that the two state-word readers have identical bodies. |

The image contains 4,455 functions, 44,245 blocks, and 210,683 instructions in
64 units. All original 14 limits remain unchanged, including the unit
declaration and SSA-name limits. The unchanged original builder completed
64 compiler invocations and one link from a fresh output directory, without
object reuse, under the existing 600-second and 4-GiB wrapper limits.

The exact stage-4 identities are:

- Aggregate source SHA-256:
  `43356d6fdee3b2c972d5b4def223dead79d1e498a3e694b5e5723517d22fd69e`.
- Native executable SHA-256:
  `d04bf6b4e05fe753a1b619b7b471edbf2bda039672ae863e599e0930a275580e`.
- Executable size: 16,719,872 bytes.
- Cold build: 59.450416 seconds; maximum child RSS 171,152 KiB.

## Live-state validation

`tests/highrank_half_r50/live_identity_probe.py` runs eight cases:
float16/bfloat16, rank 5/6, and dense/empty tensors. It checks the public
constructor, identity `.to(copy=False)`, three explicit backward calls,
gradient metadata and bytes, accumulation versions 1/2/3, gradient release,
and complete cleanup. It calls the native audit while the objects and
gradient bindings are still alive after construction and every backward,
gradient read, and gradient release. It does not switch the session family
to make the audit pass.

The preceding stage passed 0/8, rejecting the first backward in all cases.
Stage 4 passed 8/8, including every live-state audit. Versions 1 through 3 of
this experiment failed live audit and are not represented as successful
runtime qualification.

## Original frozen 196-case comparison

The original plan, Torch 2.15.0+cpu reference observations, observation
helpers, native API, and strict comparer were unchanged. Thirteen shards of
at most 16 cases ran sequentially using the frozen runner. All 196 selected
IDs completed, with native cleanup audits after each case and batch.

| Original group | Matches | Cases | Remaining failure stage |
| --- | ---: | ---: | --- |
| All floating pairs, three layouts | 0 | 132 | 44 source-view creations; 88 casts |
| Identity without copy | 8 | 12 | 4 source-view creations |
| Integer target stops gradient | 24 | 24 | None |
| Memory-format copy | 0 | 8 | 4 source-view creations; 4 casts |
| Version change before backward | 0 | 8 | 8 casts |
| Failed seed followed by valid seed | 0 | 8 | 8 casts |
| No-grad forward | 4 | 4 | None |
| **Total** | **36** | **196** | **52 source-view creations; 108 casts** |

The eight newly matching IDs are 2226, 2228, 2229, 2231, 2244, 2246, 2247,
and 2249. The 160 remaining cases each have one top-level strict structural
difference because native source creation or casting rejects before the
reference's later observations can be produced. An earlier rejection does
not establish that the unexecuted downstream operations are correct.

`review_shards.py` independently verified all 120 watched input files in
every shard, their identical pins across shards, the current bytes before
and after review, each evidence-file hash, the complete ordered population,
and the original strict diff recomputed for every case. It reproduced the
recorded 36 matches and 160 mismatches exactly. Its
`PASS_EVIDENCE_REVIEW` means the evidence is internally verified; the suite
status remains `FAIL_DIFFERENCES`.

## Preceding-stage low-rank regression

The preceding four-function image, SHA-256 `5140025edd7d5b3e5b76c6272fca7f14ed0d8d4bddf3351580c2a85a16b1115b`,
matched all original 318 low-rank half cases across 20 shards. Six initial
workers exited with SIGKILL; those failure records are retained, and only
their incomplete shards were rerun with one worker. All selected successful
or retried shard reports have identical full watched-input dictionaries.
Independent review rehashed all 120 actual files and recomputed all 318
strict comparisons, confirming 318 matches and zero differences.

This result belongs to the preceding image. It is not presented as a
stage-4 regression pass. A separate original 128-case-session attempt
matched its first 128 cases and passed that batch's cleanup, but the process
later exited 137. That incomplete run is retained and is not full 318-case
or original Owner/wire qualification. The completed shard runs likewise do
not reproduce the original 128-case session grouping or Owner replay.

## Evidence and reproduction

The evidence directory is `tests/highrank_half_r50/evidence/`:

- `identity_live_baseline_0of8.json` and
  `identity_live_candidate4_8of8.json` contain the live probe results.
- `identity_source4.json`, `identity_cold_build4.json`, and
  `identity_local_execution4.json` record source, limits, build, and wrapper.
- `identity4_highrank196.xz.b64` contains all 68 JSON files from the full
  196-case execution; its companion index pins every decoded member.
- `identity4_highrank196_result.json`,
  `identity4_highrank196_analysis.json`, and
  `identity4_highrank196_independent_review.json` report the exact population
  outcome, stage delta, and independent recheck.
- `half318_nondiff1_sharded_recovery.xz.b64` preserves the preceding-stage
  initial failures and completed retries; its index and independent review
  identify the 318-case result and its limits.
- `external_leaf_composition_static.json` records a static composition check
  with external commit `db88e8af566b454f340ce651c21325b59cbac2c8`'s
  opcode-90 half-leaf transition patch. Its `leaf_requires_grad` preimage
  matches this image and the combined source passes the unchanged source
  checks. That record explicitly does not claim a combined native build or
  execution.

Apply the transform to a complete preceding-stage assembly, then run the
existing cold builder and live probe:

```sh
python3 -I -S -B tools/current_runtime/highrank_half_r50/apply_identity.py \
  --base-assembly /path/to/four-function-assembly \
  --output /path/to/fresh-identity-assembly

python3 -I -S -B tests/highrank_half_r50/cold_build.py \
  --assembly /path/to/fresh-identity-assembly \
  --compiler /path/to/exact/stack-module-compiler \
  --linker /path/to/exact/stack-linker-session \
  --output /path/to/fresh-native

python3 -I -S -B tests/highrank_half_r50/live_identity_probe.py \
  --client /path/to/fresh-identity-assembly/client14 \
  --native /path/to/fresh-native/heptatorch \
  --output /path/to/fresh-live-report-directory

python3 -I -S -B tests/frozen_cast_r50_parallel.py \
  --basis build/highrank-basis \
  --assembly /path/to/fresh-identity-assembly \
  --build /path/to/fresh-native --population highrank196 --client matching \
  --shard-size 16 --workers 1 --timeout 1200 \
  --output /path/to/fresh-196-report-directory

python3 -I -S -B tests/highrank_half_r50/review_shards.py \
  --execution /path/to/fresh-196-report-directory \
  --basis build/highrank-basis --output /path/to/fresh-review.json
```

The next implementation gaps are tracked half source views, differentiable
copy/cast graphs and their backward semantics, public gradient clearing,
and other untested cases such as implicit seeds. The identity increment is
kept frozen while those changes are developed separately.
