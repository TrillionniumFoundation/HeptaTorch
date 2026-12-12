# Rank-N I64 unary native qualification

This suite qualifies opcode 157 on the exact 1,440-function source and native
image documented in the [component](../../tools/current_runtime/rankn_i64_unary_v1/README.md).

The 1,295 inputs retain the original 1,263-case physical I64 input matrix:
all ranks 0–64, dense/gapped/permuted/broadcast/overlapping/singleton layouts,
nonzero offsets, integer extrema, empty tensors and scalar/vector edges.
Another 32 huge-empty inputs test output-stride arithmetic. The input generator
contains no unary expected-value implementation.

## Executed gates

| Gate | Observed result |
| --- | --- |
| Actual pinned Torch | 1,295 inputs; 5,180 calls; 5,148 successes and 32 expected layout refusals |
| Native matrix and controls | 43 children, 4,006 frames; exact output dtype/layout/logical and physical bytes |
| Independent stored-frame replay | 5,157 successful operations, 7,745 logical reads, 102 rejected transactions, 80 archived physical matrix cases |
| State comparisons | 71,300,448 rollback bytes and 2,796,096 readonly bytes compared completely |
| Actual allocation recovery | Four legal 128 MiB outputs fail under the observed 48 MiB address-space limit; four small results then succeed in the same process |
| Semantic reader controls | 11 mutations of actual command/response records rejected; original record accepted |
| Independent cold builds | Complete source, all 28 object hashes and final ELF identical |

Extra successful operations comprise four calls through an alias after base
release, one same-frame create/operate/release and four resource recoveries.
These controls do not enlarge the main reference population. Outputs own
independent Storage/Version; all public and geometry ownership is reclaimed.

The actual reference ran CPython 3.12, Torch 2.15.0+cpu build
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, AVX2 and one thread. Before/after
hashes of the loaded torch initializer, Python extension and libtorch_cpu.so
match the pinned official wheel inventory. This is three-member identity
scope; complete installation, pip/PEP610 and original35 provenance remain
separate requirements. Original process streams, exit/EOF receipts, maps and
compressed observations are retained.

## Execute and independently replay

Use fresh output directories and a binary/build report from the same cold build:

```sh
python3.12 -I -S -B tests/rankn_i64_unary/collect_reference.py \
  --python /absolute/pinned-torch-python --output /absolute/new-reference
python3.12 -I -S -B tests/rankn_i64_unary/run.py \
  --binary /absolute/native/heptatorch --build-report /absolute/native/build.json \
  --reference /absolute/new-reference --output /absolute/new-native-run
python3.12 -I -S -B tests/rankn_i64_unary/replay.py \
  --native /absolute/new-native-run --reference /absolute/new-reference \
  --output /absolute/new-replay.json
python3.12 -I -S -B tests/rankn_i64_unary/reader_controls.py \
  --native /absolute/new-native-run --reference /absolute/new-reference \
  --output /absolute/new-reader-controls.json
```

`--case-filter` is diagnostic and returns PASS_DIAGNOSTIC_SUBSET, which cannot
pass the full replay gate. The reader starts neither HIA nor Torch: it validates
their original records and checks actual Torch values with separate integer
arithmetic. [qualification.json](qualification.json) contains compact results
and raw-record identities.

These results cover bounded CPU I64 operations on this exact image. Other
dtypes, gradients, accelerators, out/in-place schemas, original35/F64-view
regression and full PyTorch system acceptance remain separate work.
