# Rank-N I64 comparison validation

This gate uses actual separately captured PyTorch `2.15.0+cpu` observations,
a complete native HIA 1421 build and original framed binary streams. Its scope
is CPU I64 input, Bool output, rank 0–64, no gradients and inherited bounds.

The restored matrix contains 2,566 input pairs, every action in fixed order,
signed extrema and wrap patterns, shared/same inputs, zero/gapped/permuted
strides, high ranks, incompatible shapes, channels-last and huge empty shapes.
Eight controls mutate actual recorded frames and must fail independent replay.
`resources.py` adds real six-action allocation refusal and successful recovery
under a measured 24 MiB process address-space limit.

Use paths to fresh output directories. The reference interpreter must be the
fixed official CPU Torch installation described by the repository oracle lock:

```sh
python3.12 -B tests/rankn_i64_compare/collect_reference.py \
  --python /absolute/path/to/pinned-python --output /absolute/path/to/reference
python3.12 -B tests/rankn_i64_compare/qualify.py \
  --binary /absolute/path/to/native/heptatorch \
  --build-report /absolute/path/to/native/build.json \
  --reference /absolute/path/to/reference --output /absolute/path/to/matrix
python3.12 -B tests/rankn_i64_compare/replay.py \
  --native /absolute/path/to/matrix --reference /absolute/path/to/reference \
  --output /absolute/path/to/matrix-replay.json
python3.12 -B tests/rankn_i64_compare/controls.py \
  --native /absolute/path/to/matrix --reference /absolute/path/to/reference \
  --output /absolute/path/to/replay-controls.json
python3.12 -B tests/rankn_i64_compare/resources.py \
  --binary /absolute/path/to/native/heptatorch \
  --build-report /absolute/path/to/native/build.json \
  --reference /absolute/path/to/reference --output /absolute/path/to/resources
python3.12 -B tests/rankn_i64_compare/replay_resources.py \
  --native /absolute/path/to/resources --reference /absolute/path/to/reference \
  --output /absolute/path/to/resource-replay.json
```

The build binder verifies the complete HIA source, all 27 generated objects,
exact fixed compiler and linker, their original process receipts, complete link
request and actual ELF. The independent matrix reader decodes every original
request and response, derives signed comparison values using Cartesian
coordinates, checks default physical layout against the actual reference and
reads every archived Owner. Resource replay reads observed allocation refusals,
actual process limits/mappings, whole Owner rollback and subsequent exact
successful outputs; it does not model an operating-system allocator.

The [recovery packet](../../evidence/rankn-i64-compare-recovered-20261212/README.md)
contains complete matrix/reference/build originals, new resource originals,
initial unsuccessful probe designs and fresh independent readback reports.
Recovery verification and new execution are explicitly distinguished in those
reports. Full PyTorch schema/system completion remains false.
