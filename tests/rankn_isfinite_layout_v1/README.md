# Paired native `isfinite` layout regression

The checked-in native gate executes the same four floating inputs against the
exact old 2,544-function image and the repaired 2,547-function image. It retains
the four old `isfinite` stride failures and requires all 12 repaired
`isnan`/`isinf`/`isfinite` calls to match literal actual Torch snapshots.

`original/native-diagnostic-v4.py` is the complete actually executed diagnostic
producer, SHA-256
`56d2af9e8b205246040709254c92197da7a85fc9bd1428cbd2498c9984dca24d`.
`run.py` changes only explicit source/build/reference/output paths and adds the
original producer to the captured source census. A complete inverse restores
every original byte. All numerical, complete-Owner, Storage/Version, public
query, cleanup, full native build and source-inverse predicates are preserved.
The public adapter itself was actually run and passed the paired regression.

## Execute

```sh
python -I -S -B tests/rankn_isfinite_layout_v1/run.py \
  --reference "$ACTUAL_UNARY_REFERENCE" \
  --baseline-build "$COMPLETE2544_BUILD" \
  --repaired-build "$COMPLETE2547_BUILD" \
  --parent-source "$EXACT2544_AGGREGATE" \
  --output "$FRESH_PAIRED_OUTPUT"
```

The reference directory must contain the complete 648-fixture report and all
2,592 primary observation rows, plus the 311 actual Bool equality observations
embedded in those rows. The gate verifies the whole compressed file identity,
all unique fixture/action pairs and gzip EOF before selecting its fixed four
regression inputs. The old build must retain its complete `native/` tree and
its `mixed_compare/aggregate.hepta` parent. The repaired build must retain its
complete native tree and `source-admission.json`.

The source and ELF pins are intentionally exact. A later cumulative image needs
an explicit complete-source binding adapter and a real rerun; its qualification
is not inherited from this result.

## Original actual reference producer

`original/unary-reference-v1.py` is the exact restored and actually rerun
648-fixture producer, SHA-256
`4115aab3c8fbeb4f1145cec87dda1cf8579daa29f2dc133bb1d4fd7a0fdefd37`.
It imports the pinned official Torch installation, retains all four unary
observations per input and all source/graph witnesses, and pins the loaded
official wheel members before and after execution.

`reference.py` provides only explicit repository/output/upstream path bindings,
with complete source inverse. The original producer was actually executed;
the portable reference adapter has source-inverse and import checks but has not
been used to claim another actual reference capture.

```sh
"$EXACT_TORCH_VENV/bin/python" -I -B tests/rankn_isfinite_layout_v1/reference.py \
  --upstream "$RECORDED_OFFICIAL_SOURCE_DIRECTORY" \
  --output "$FRESH_ACTUAL_REFERENCE"
```

The upstream directory is the complete captured source/provenance set for the
fixed Torch commit `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`.
The actual reference uses Torch `2.15.0+cpu`, AVX2 and one intra-op/inter-op thread.
Its original resource guards and strict-oracle lock are unchanged.

## Recorded results and boundaries

The public adapter's paired execution is at
`/tmp/HeptaTorch-isfinite2547-recovery-v2/public-paired-native-v1`.
Each image ran 12 classification calls, 20 complete protocol frames and 18
whole-Owner observations. The old image retains
`FAIL_EXISTING_CLASSIFICATION_LAYOUT_PARITY`; the repaired image has
`PASS_SELECTED_CLASSIFICATION_DIAGNOSTIC`. The paired result is
`PASS_REPAIR_DIAGNOSTIC_WITH_RETAINED_BASELINE_FAILURE`.

Fresh exploration also assessed every one of the 648 original inputs and
captured 320 floating intermediate expressions with 1,600 actual calls. An
additional 337 actual non-Bool equality calls completed the separate six-dtype
`logical_not` versus scalar-equality comparison. All value bytes agree, but 18
full snapshots differ in strides. That combined exploratory report remains
`FAIL_ACTUAL_LAYOUT_OR_EQ_ZERO_PARITY`. A separate readback records zero
`isfinite` intermediate-layout mismatches; the scalar-equality hypothesis is
not silently reclassified as PASS.

Two initial fresh diagnostic harness attempts failed before any classification
call: the first read Owner before runtime initialization; the second used the
historical population reader before its first permanent descriptor page existed.
Both complete attempts and exact source diffs are retained. The final producer
initializes the runtime and creates/releases one scalar before the initial
empty-population check. No expected value, Owner predicate, HIA source or ELF
was modified to make these attempts pass.

The earlier turn's ephemeral unary/intermediate/native raw directories were
unavailable after the environment reset and had not been archived. Their loss
is explicitly recorded. The reference here is a fresh actual recollection,
with new hashes and raw observations. The source-only repair was independently
recomposed to its same complete source hash.

This qualification covers the exact 12-case regression and the separately
stated bounded actual geometry evidence. It does not claim a complete rerun of
the old classification population, its allocation/refusal controls, the ten
existing-refused AD inputs, all possible rank-64 geometries, or the full PyTorch
rewrite. Old test and production files remain unchanged.
