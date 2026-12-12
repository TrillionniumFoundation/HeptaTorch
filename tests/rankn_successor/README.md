# Inherited runtime gates on the index_select1434 successor

These adapters rerun original runtime tests against the complete 1434-function
image. They require the exact new cold-build binder, prove all 1420 semantic
parent bodies unchanged and preserve the complete composer inverse to1421.

`inherited_compare.py` changes only two explicit admission/count expressions
in the original comparison controller, or one binder expression in the resource
controller. It reconstructs the complete original controller bytes before
execution, snapshots the executed controller and records every substitution.
All original input populations, numerical/layout comparisons, Owner predicates,
allocation limits and recovery requirements execute unchanged. Its original
independent readers run separately.

`inherited_legacy.py` delegates the original controller's `bind_build` attribute
without transforming its source. The fixed 1317 baseline keeps its original
admission. All three original contexts and the original independent frame/Owner
reader execute; the adapter records the exact delegated source and build
identities before and after execution.

## Run

Use a completed `index_select1434` build and fresh output directories:

```sh
python3.12 -I -S -B tests/rankn_successor/inherited_compare.py \
  --mode matrix --binary /absolute/native/heptatorch \
  --build-report /absolute/native/build.json \
  --reference /absolute/comparison-reference --output /absolute/new-comparison
python3.12 -I -S -B tests/rankn_i64_compare/replay.py \
  --native /absolute/new-comparison --reference /absolute/comparison-reference \
  --output /absolute/new-comparison-replay.json

python3.12 -I -S -B tests/rankn_successor/inherited_compare.py \
  --mode resources --binary /absolute/native/heptatorch \
  --build-report /absolute/native/build.json \
  --reference /absolute/comparison-reference --output /absolute/new-resource
python3.12 -I -S -B tests/rankn_i64_compare/replay_resources.py \
  --native /absolute/new-resource --reference /absolute/comparison-reference \
  --output /absolute/new-resource-replay.json

python3.12 -I -S -B tests/rankn_successor/inherited_legacy.py \
  --binary /absolute/native/heptatorch --build-report /absolute/native/build.json \
  --baseline /absolute/fixed1317/heptatorch --output /absolute/new-legacy
```

Actual completed results and exact image identities are recorded in
[the successor evidence](../../evidence/rankn-index-select-native-20261212/README.md).
The 423-frame legacy gate is a finite coexistence test. It does not replace the
original 35-group acceptance or grant full PyTorch compatibility.
