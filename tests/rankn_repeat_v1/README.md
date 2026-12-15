# Native repeat/tile recovery population

These tests were reconstructed after the temporary workspace was lost. The old
1,416-case recipe bytes could not be recovered in full. This directory freezes
a new `repeat226-recovery-r1` population of 2,004 cases with SHA-256
`636b8cb60b329dd41850c813d8a2aeed379c7699bf5a10308a05a1a4679a434f`.
No old population hash or previous execution receipt qualifies these files.

Coverage includes repeat and tile, all six dtypes F32/Bool/I64/F64/F16/BF16,
ranks 0/1/2/3/4/8/64, scalars, empty sources, noncontiguous storage, offsets,
holes, overlapping and zero strides, leading dimensions, empty factor vectors,
zero/negative factors, and signaling-NaN/raw floating words. The 204 retained
transpose views have their public root released before copying. There are 24
I64_MIN factors paired with zero dimensions. Bool bytes in this corpus are
canonical; arbitrary Bool byte preservation is outside its declared coverage.

## Reference collection

```sh
/path/to/pinned-venv/bin/python -I -B tests/rankn_repeat_v1/reference.py \
  --output /new/actual-repeat-reference
```

Actual mode requires CPU Torch `2.15.0+cpu`, build commit
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, AVX2 and one compute thread. It
observes complete raw physical/logical bytes, geometry, storage independence,
source immutability and Versions. Returned copies must survive source mutation
and release. The layout workflow separately verifies the entire official wheel
and every immutable installed member before and after the comparison.

The explicit `--model-only` option generates coordinate-enumerated development
expectations without importing Torch. Its status is `MODEL_EXPECTATIONS_ONLY`
and `torch_executed` is false. The model predicts 1,488 successes and 516 errors
for the new frozen population. Actual Torch observations must be collected
separately; these expectations do not establish a Torch differential result.

## Native comparison and controls

```sh
python3 -I -S -B tests/rankn_repeat_v1/native.py \
  --binary /build/native/heptatorch --build-report /build/native/build.json \
  --reference /new/actual-repeat-reference --output /new/native-repeat
python3 -I -S -B tests/rankn_repeat_v1/controls.py \
  --binary /build/native/heptatorch --build-report /build/native/build.json \
  --output /new/native-repeat-controls
```

The driver binds the entire runtime source, selected ELF, cold-build receipt
and every external native build input, requires fresh objects, and verifies
the complete frozen reference population and its producer source bytes. It
accepts standalone repeat or additive expand+repeat images and binds the actual
selected image hash. Model-only references yield
`PASS_NATIVE_REPEAT_ANALYTIC_CASES`; only actual references can yield
`PASS_NATIVE_REPEAT_FINITE_DIFFERENTIAL`.

The unchanged original Owner reader and transport inspect real Tensor,
Storage, Version and geometry records. All public query metadata, logical and
physical bytes, source/output Versions, distinct Storage/Version identities,
source mutation, output survival and final reclamation are checked. Complete
Owner bytes must remain unchanged after every refused frame, including late
errors after a successful transaction prefix. Original packets, process streams,
complete Owner snapshots and exit/EOF receipts are retained.

Controls require 210 malformed/domain/handle/late-error refusal transactions,
12 exact dimension-cap successes, 12 above-cap refusals and 26 explicit AD
refusals. The AD cases include two legacy F32 requests plus four floating dtypes
at ranks 1/5/64 for both operations. Six actual native children have a measured
20 MiB address-space limit; each fails a real large output allocation and then
successfully copies 4,096 elements in the same child.

Protocol malformation returns status 7, invalid dimensions 2, invalid handles 1
and real allocation failure 3. AD inputs explicitly return 7. General autograd,
complete predecessor regression, accelerator support, all PyTorch contracts and
full rewrite completion remain separate, unqualified work.
