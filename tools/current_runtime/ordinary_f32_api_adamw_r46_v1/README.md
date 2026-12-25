# Ordinary CPU F32 AdamW and the qualified scalar-sum increment

This capsule is bound to the complete 144-file parent namespace
`ordinary_f32_api_conv_frac_adam_r46_v1` at commit
`35c164a75f5e97e9920a5a6d2776e875879300bc`.
It restores the complete 82 HIA/build source files and 14 Python client files for
native SHA-256 `ee6cebe7d85ef07fb9815dd44752a33933fd22f7309290d1f27b1ef0b8fca0af`
(16,773,120 bytes). All 14 resource limits remain fixed, including the 16 MiB image
limit and 64 linked objects. The rebuilt image has 4,096 bytes of headroom.

## Changes and source proof

The Python change is the complete 934-byte public AdamW class/export append to
`heptatorch/optim.py`. It delegates arithmetic to the existing native Adam
engine with decoupled weight decay, preserves the actual AdamW default
`weight_decay=0.01`, and forces decoupling after state loading.
The other 13 client files remain byte-identical to the parent.

One complete `reduce` body adds the ordinary F32, operation-7, rank-at-most-4,
dense scalar-sum path for count < 8. The threshold is bound to the fixed PyTorch
SumKernel registration and its actual AVX2 fallback; CPU AVX512 capability alone
does not select a width-16 sum kernel. The existing complete MSE lane helper is
called in its scalar-sum mode, preserving the four-lane, tail and final +0 order.
The original fallback paths and all five complete callers are retained.

Six complete ordinary F32 forward loops share one same-owner helper. The included
transformation replays the complete 54 effect/order obligations; it does not treat
a source line count as a capacity proof. Together these changes preserve all
4,374 original function ABIs and owners, add one helper, retain all 64 units and
produce 24,021 external relocations. All other 4,367 original bodies and 62 other
unit files are byte-identical. Complete source82/client14 inverses reconstruct
the common, scalar-sum and shared-forward parent trees.

## Recorded qualification

The original AdamW group contains exactly 124 cases. It fixes parameter groups,
lazy state, grad=None, AMSGrad, maximize, closures, loading and partial-state
errors for ordinary CPU F32 rank 0–4 tensors. The original worker, comparer,
Owner observer and wire-replay code are included byte-for-byte.

| Recorded stage | Passed | Owner sessions | Fresh wire replays |
| --- | ---: | ---: | ---: |
| Original parent baseline | 0 / 124 | 124 | 124 |
| Initial AdamW client candidate | 122 / 124 | 124 | 124 |
| Qualified ee6cebe7 candidate | 124 / 124 | 124 | 124 |

The two earlier failures were closure-return scalar-sum words. Their complete
observations and comparisons remain in the bundle. No tolerance or expected
word was changed. Every native request and response frame, Owner record and
fresh replay is retained; the raw request/response streams are byte-identical
to the originals.

The same ee6cebe7 image also completed the separate original 3,918-case population:
3,918 passed, 3,848 ordinary Owner sessions, 3,890 fresh replays and 28
configuration-only cases. The bounded messages42 group accounts for 168 Owner
audit events separately. Its complete handoff, result summaries, control inverses
and all 38 original job authorities are included, together with the two current
AdamW job authorities. The full 3,918 raw case trees are not duplicated in this
AdamW capsule. These populations are reported separately and do not establish
unique new coverage or completion of the full PyTorch contract.

## Restore and verify

Run from this namespace with Python assertions enabled. The fixed parent scope
must be present beside it, or supplied explicitly.

```sh
python3 -I -B -S verify.py
python3 -I -B -S rebuild.py --output /ABS/adamw-source --parent-namespace /ABS/ordinary_f32_api_conv_frac_adam_r46_v1 --build-native
python3 -I -B -S restore_records.py --output /ABS/adamw-records
python3 -I -B -S verify_records.py --records /ABS/adamw-records --output /ABS/adamw-record-review
```

`rebuild.py` checks complete parent membership, restores or validates the
fixed parent source, replays its nine tree inverses, verifies all three current
82/14 inverses and the typed CFG/effect proofs, and optionally compiles and links
all 65 products. It requires exact byte equality with every original object and
native image. An already restored, fully pinned parent can be supplied with
`--parent-restored /ABS/parent-source`; all parent source/inverse checks still run.

`verify_records.py` executes only the unchanged original Python comparer on
the three stored native datasets and the frozen reference. It requires 0, 122
and 124 passes respectively, verifies all 124 per-case results, all eight Owner
tables and every request/response replay byte, and proves that only comparer
input path/hash identities were rebound. This is record recomparison, not a new
native or PyTorch run.

For an explicit new execution of the same frozen native-only 124-case group:

```sh
python3 -I -B -S run_qualification.py --source-output /ABS/adamw-source --records /ABS/adamw-records --output /ABS/adamw-new124
```

This command validates the complete current source/client/product pins, rebinds
only the Owner-helper location in the complete PLAN, runs the original worker,
and uses the original comparer and frozen PyTorch reference. It does not create
a new oracle or alter the case population.

## Public projection and history

The evidence payload is a content-addressed tar.xz archive split into bounded
base64 shards. Each public file records both its original and projected content
hash. Personal machine paths, private addresses and host/job identifiers use
stable placeholders, including nested JSON and declared hexadecimal/base64
streams. Whole original preimages and exact projection inverses are preserved
privately; the public projection does not claim to reconstruct those private
bytes. The PLAN differs only in its Owner-helper path; all cases, numeric words,
semantic results, policy fields, Owner results and wire bytes are unchanged.
The worker, comparer, Owner helpers and original capture controller are unchanged.

The package retains the failed baseline, the initial 122/124 candidate, rejected
link/source attempts, and the corresponding captured authority/log records.
The source and evidence namespaces are immutable after publication. No default
runtime promotion, stopped high-rank/F64 route, new behavior run during packaging,
or full-PyTorch completion is implied.
