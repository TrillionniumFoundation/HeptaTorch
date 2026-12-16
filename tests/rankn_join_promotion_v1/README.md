# Actual Torch/native mixed-dtype joins

`cases.py` defines 658 fixed inputs, frozen by `inputs-lock.json`. It reuses the
original physical input recipes from `tests/rankn_join/cases.py`. Actual Torch
2.15.0+cpu with AVX2 and one thread supplies every expected output; no HIA model
or Python promotion implementation supplies expected tensor values.

Collect the reference using the pinned CPU installation:

```sh
python -I -S -B tests/rankn_join_promotion_v1/collect_reference.py \
  --python /absolute/path/to/pinned-torch-python \
  --output /absolute/path/to/new-reference
```

The collector binds three official wheel members before and after execution,
retains process maps, and records source identities and full stdout/stderr.
This is not a complete audit of every installed package member.

Execute a freshly built standalone or combined native image:

```sh
python -I -S -B tests/rankn_join_promotion_v1/run.py \
  --binary /absolute/path/to/native/heptatorch \
  --build-report /absolute/path/to/native/build.json \
  --source-sha256 COMPLETE_AGGREGATE_SHA256 \
  --reference /absolute/path/to/reference \
  --output /absolute/path/to/new-native-qualification
```

The build binding checks the complete aggregate, every native compilation unit
and object, original compiler/linker process records and the exact linked
executable. The complete join kernels and preserved same-type entry body must
match the checked source package.

The matrix reuses the original join metadata, byte, ownership and release
predicates unchanged. Each native process handles at most 32 cases, avoiding
accumulated finite arena consumption. Full protocol streams and complete Owner
observations remain under each session directory. A failed case is retained
with its expected actual Torch observation and the native failure state.

A successful run reports 591 successful Torch cases and 67 domain refusals,
plus 37 protocol/rollback controls, six output-lifetime cases, and six actual
allocation failures with six recovery cases. The controls explicitly retain
the native rank-64 output cap. They do not turn that cap into a claim of parity
with Torch's larger supported ranks.
