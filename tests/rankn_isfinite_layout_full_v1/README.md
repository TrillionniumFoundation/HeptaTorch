# Complete admitted `isfinite` repair population

This second gate expands the original 12-case regression to every existing
floating noAD input in the captured actual unary reference. All 262 inputs and
786 committed `isnan`, `isinf` and `isfinite` calls pass on the exact repaired
2,547-function image. All ten original F32 graph inputs retain their original
classification refusal on both the old and repaired images. Complete raw replay
also passes.

The earlier 13-file repair/paired-diagnostic package remains unchanged. This
directory is a separate complete-population gate and adds no native code.

## Numerical and lifetime population

`reference.py` reads the complete exact 648-input / 2,592-row actual capture and
requires its complete report and gzip hashes. It checks all unique fixture/action
pairs, original ordering, all unchanged input/graph witnesses and gzip EOF.
Selection is entirely by the existing four floating dtypes and `requires_grad`
state. The complete selected population is 65 F32, 65 F64, 66 F16 and 66 BF16
inputs, including every 16-bit input pattern in the two half formats.

`run.py` executes all three existing classification entries for each input.
Every successful result is compared with its literal actual Torch shape,
strides, offset, dtype, width, element count, full physical Storage bytes and
logical bytes. The original public-query reader and the complete original
84-word noAD Tensor decoder are used directly.

For every input, the gate also checks:

- Exact live Tensor, Storage, Version and private-geometry populations.
- Independent Storage and Version identities for the input and all results.
- Every previous input/result witness remains byte-identical while later
  results are constructed.
- A transaction that creates an `isfinite` result and then uses an invalid
  action rolls back every committed Owner byte, pointer and extent.
- All three results remain valid after releasing the input, with readonly
  full-Owner checks and exact public metadata/bytes.
- A stale-input call refuses with status 1 and complete rollback.
- Releasing the results leaves only the original permitted descriptor pages.

The complete run has 786 committed numerical calls, 435,456 compared elements,
262 late-output transaction rollbacks, 262 stale-input rollbacks and 262 readonly
Owner checks. It used nine clean native sessions, 2,367 protocol frames and
3,406 Owner observations. The outer process took 25.69 seconds and retained
26,951,680 allocated bytes, below the 100 MiB budget. Its minimum `/tmp` free
space was 906,543,104 bytes; all process streams reached EOF with empty stderr.

## Existing gradient-domain refusals

`gradient_refusals_v2.py` reconstructs all ten actual F32 graph inputs from the
same reference: rank-0/4 leaves, rank-4 legacy view/clone graphs, and rank-5/64
leaf/view/clone graphs. It uses the existing native factory and requires-grad
entry, legacy `111`/`18` for the low-rank graphs, and `60016`/`60020` for the
existing high-rank graphs. No graph is simulated by the host.

The four high/low-rank leaf cases and four high-rank view/clone cases use the
original complete mixed graph/noAD observer. The two rank-4 view/clone cases use
the complete original legacy physical decoder, exact public metadata and byte
checks, exact live-row census, native graph/resource audit and complete source
witnesses including all 84 descriptor words. This explicitly retains the
decoder domain boundary; it does not claim that the high-rank decoder supports
low-rank view history.

All three classification actions refuse every graph input with the existing
status 7 on both images. All 60 refusals preserve the complete Owner bytes and
all graph/source/Storage/Version witnesses, and all graphs are reclaimed.

The first graph harness attempt is retained as FAIL: its historical physical
reader expected the older `HTVAD002` / `HTOVAD02` tags and stopped at the rank-4
view after six baseline refusal checks. `legacy_observer.py` binds only those
two header literals to the exact admitted images' `HTSINT02` / `HTOSIN02` tags.
Its complete inverse restores the entire original reader. Every physical,
graph and refusal predicate remains unchanged. `gradient_refusals.py` is the
retained failed producer; `gradient_refusals_v2.py` is the complete successful
rerun. The exact source diff is in `evidence/gradient-harness-diff-v1.json`.

## Complete physical replay

`replay.py` reuses the entire original independent wire/Owner replay reader
without changes. A small transport adapter supplies recorded bytes to the same
complete numerical and graph event functions that executed the native images.
Every original request is independently encoded again; every response, frame
attestation, Owner object and compressed block is read and checked. No native
child or Torch operator is executed by replay.

The numerical and gradient replays consumed all 11 sessions, 2,585 frames,
3,782 Owner observations and 2,643,708,768 cumulative Owner bytes. Both completed
with `PASS_COMPLETE_LITERAL_PHYSICAL_REPLAY`. This checks the full retained
evidence; it is not a second independent numerical oracle.

## Exact identities and commands

| Identity | SHA-256 |
| --- | --- |
| Repaired 2,547-function source | `021d62103c57c404f81f7de375fde2fb7507529412f1e1bae8fd4f3dcb8cb6cb` |
| Actual repaired native image | `6cc7329d9da51866db95ff77b3b65b5490a71e71ac50907a8ea6230f5b767ee5` |
| Complete original 2,544-function parent | `7d753bcc23893c884c6a1ffc38a533808037e7b8ec74ba2e854dcb502087f97e` |
| Actual reference report | `ffd67f4b3bf3f855c7c3c4659361e0e9299b3c1b671c4843d3bf48aba8b74ae3` |
| Complete actual observation gzip | `97887c6c2daa6d78aa46d39c1f8613fc90eac3727ae50e3067be501380a4cb8b` |

```sh
python -I -S -B tests/rankn_isfinite_layout_full_v1/run.py \
  --binary "$BUILD2547/native/heptatorch" \
  --build-report "$BUILD2547/native/build.json" \
  --parent-source "$PARENT2544_SOURCE" \
  --reference "$ACTUAL_REFERENCE" --output "$FRESH_NUMERICAL_OUTPUT"

python -I -S -B tests/rankn_isfinite_layout_full_v1/gradient_refusals_v2.py \
  --baseline-build "$BUILD2544" --repaired-build "$BUILD2547" \
  --parent-source "$PARENT2544_SOURCE" \
  --reference "$ACTUAL_REFERENCE" --output "$FRESH_GRADIENT_OUTPUT"

python -I -S -B tests/rankn_isfinite_layout_full_v1/replay.py \
  --execution "$FRESH_NUMERICAL_OUTPUT" \
  --gradient-execution "$FRESH_GRADIENT_OUTPUT" \
  --baseline-build "$BUILD2544" --repaired-build "$BUILD2547" \
  --parent-source "$PARENT2544_SOURCE" \
  --reference "$ACTUAL_REFERENCE" --output "$FRESH_REPLAY_REPORT"
```

Actual outputs are `/tmp/HeptaTorch-isfinite2547-full-native-v1`,
`/tmp/HeptaTorch-isfinite2547-gradient-refusals-v2`, and
`/tmp/HeptaTorch-isfinite2547-full-readback-v1`. The complete actual reference
and native build were already preserved in the recovery/native checkpoint.
Full-run persistence metadata is recorded separately after successful Library
save; no private Library identifiers are published in Git.

This closes the identified layout defect for the entire admitted population in
this actual capture. It does not add gradient support to the old classification
entries, qualify an unexecuted successor image, exhaust every possible geometry,
or establish a complete PyTorch rewrite.
