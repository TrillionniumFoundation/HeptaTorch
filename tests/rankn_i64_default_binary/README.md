# Native rank-N I64 binary operations with default Torch layouts

This qualification executes the **1383-function HIA-built runtime** through
opcode `150`, version `1`, actions `1=add`, `2=sub`, `3=mul`. Inputs are I64,
rank `0..64`, with right-aligned broadcasting and modulo-`2^64` arithmetic.
Fresh results follow the observed default Torch output layout within the
qualified finite domain. Opcode `149` retains its separately published
canonical C-layout contract.

## Actual native and independent replay results

| Observation | Recorded result |
| --- | ---: |
| Paired fixtures from an actual fixed Torch process | 2,559 |
| Matrix input/action pairs | 7,677 |
| Successful values, default strides and physical bytes matched | 7,485 |
| Expected incompatible-broadcast rejections | 192 |
| Default Torch strides differing from an explicit C clone | 4,956 |
| Native frames / cleanly exited processes | 8,109 / 82 |
| Successful native operations including lifecycle/chains/recovery | 7,527 |
| Complete Owner rollback transactions / logical bytes compared | 368 / 257,240,832 |
| Read-only transactions / logical bytes compared | 25 / 17,475,600 |
| Matrix cases with archived complete physical Owner observations | 172 |
| Complete physical lifecycle cases | 12 |

All 2,401 inputs from the preceding `149` qualification are retained as an
unchanged source file. The 158 additional inputs cover channels-last and mixed
layouts, size-one ambiguities, conflicting dense permutations, overlapping
and zero strides, shared aliases, empty output reorderings, and huge singleton
strides. The main matrix covers every rank and three integer families including
negative values, both I64 extrema and wraparound. The actual Torch reference
records its original result before a separate explicit C clone. Native `150`
is checked against the original, including physical storage bytes; no layout
conversion is substituted for its expected result.

Every live input's public row, descriptor, data Storage row and contents,
Version row and extended geometry owners and contents are compared before and
after operations. Results have independent Tensor, Storage and Version owners,
fresh geometry when required, zero offset and zero version. The twelve
lifecycles release inputs before reading outputs, alias an output and release
its original handle, then read the alias and reclaim all public tensors and
geometry holds. Three positive local-reference chains exercise input creation,
`150` and output query/read in the same packet. Eight late failures verify
complete rollback after allocation, mutation or release prefixes.

Refusals cover malformed headers, reserved words, invalid/stale/wrong-kind
handles on either side, lookup and dtype precedence, the five other public
dtypes, legacy gradient-bearing inputs and incompatible zero-size broadcasts.
The resource process verifies its actual **56 MiB soft/hard RLIMIT_AS** after
its first native response. Two tiny zero-stride inputs would require a legal
128 MiB output; all three actions return status `3` with complete rollback,
and three subsequent small operations succeed and release their ownership.

## Explicit huge-empty compatibility gaps

The separately executed original-only Torch producer does **not** clone or
convert layouts. It records six rank-5, zero-storage inputs paired with scalar
I64 `3`. These records are compared with the implementation's independently
executed native geometry controls. They are not added to the main matrix's
7,485 successful comparisons.

In the table, `M=262144`. Each row describes all three binary actions.

| Case | Input shape; input strides | Original fixed Torch outcome | Recorded native outcome |
| --- | --- | --- | --- |
| A | `[0,M,M,32768,256]`; `[5,1,2,3,4]` | Success, strides `[2^59,1,2^18,2^36,2^51]` | Same empty result |
| B | `[0,M,M,65536,256]`; `[5,1,2,3,4]` | Success, strides `[262144,1,262144,68719476736,4503599627370496]` | Status `2`, complete rollback |
| C | `[0,M,M,131072,256]`; `[5,1,2,3,4]` | Success, strides `[0,1,262144,68719476736,9007199254740992]` | Status `2`, complete rollback |
| D | `[0,M,M,M,M]`; `[1,2,3,4,5]` | Success, strides `[1,0,0,0,0]` | Same empty result |
| E | `[0,M,M,M,M]`; `[0,0,0,0,0]` | Operation raises `Stride calculation overflowed` | Status `2`, complete rollback |
| F | `[M,M,M,M,0]`; `[0,0,0,0,0]` | Input construction raises `numel: integer multiplication overflow`; no operation executes | Zero-aware protocol accepts input and returns empty strides `[2^54,2^36,2^18,1,1]` |

The generic native planner requires every needed nonnegative signed-64-bit
**byte stride** to fit. Cases B and C expose its narrower accepted domain.
Case F exposes an input-construction domain difference. These remain explicit
compatibility gaps; this evidence does not claim universal default-layout
equivalence. The reproducible [comparison receipt](evidence/huge-empty-comparison.json)
counts six matching empty operations, three paired rejections, six narrower
native-domain operations, and one Torch input-construction failure. The
comparison script validates original process/source receipts and compares
recorded reports; it does not claim another native execution or an independent
replay of the separate geometry-control transport.

## Exact source and execution identities

| Artifact | Identity |
| --- | --- |
| Complete HIA source SHA-256 | `d1ed82a31f372755f1fbf29ef7418f12670140d8e5dbd917cdcbd32b6d577edf` |
| Executed ELF SHA-256 | `1b6bc205e0db9a4c8c596d58c699c0b533d96856b3ed1f77d1104f0c0ade1ef3` |
| Main Torch observations SHA-256 | `dc71636d1abba83a786e85741848dba15f0a7c941710e37bbe067b0998b2387d` |
| Huge-empty original observations SHA-256 | `e0c0dd3308384e244ba799e69bfe247ce59e767ea965ec45428d15e5482b395a` |
| Official CPU Torch | `2.15.0+cpu`, git `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e` |
| Actual reference process | Linux x86-64 CPython 3.12.16, isolated `-I -B`, AVX2, one thread |

[build_binding.py](build_binding.py) strictly admits this complete source and
ELF, 27 newly compiled objects and 28 completed compiler/linker processes.
It retains source membership, object bytes, tool hashes, process return codes,
link inputs and EOF checks. Its SHA-256 is
`b1f56243f40ab86ca79ed0a2ae898037ec4577152e4b65bcaf998f2bd16de935`.
The native driver imports no Torch implementation and executes no HIA model.
The frame transport, physical Owner observer and earlier fixed support sources
are pinned and included in the archive.

[inherited_tensor.py](inherited_tensor.py) explicitly attaches this admission
to the unchanged earlier 1,656-case Tensor controller. The separate
[inherited_legacy.py](inherited_legacy.py) adapter selects it for the new image
while retaining the original guard for the 1317 baseline. Both record adapter
and inherited controller identities. Fresh regression receipts are separate:
[Tensor matrix](../../evidence/rankn-i64-default-native-20261212/tensor-regression.json),
[legacy coexistence](../../evidence/rankn-i64-default-native-20261212/legacy-regression.json),
[legacy replay](../../evidence/rankn-i64-default-native-20261212/legacy-replay.json).
The main binary matrix does not reuse old images' test results.

See [the implementation](../../tools/current_runtime/rankn_i64_default_binary_v1/README.md)
and its [protocol](../../tools/current_runtime/rankn_i64_default_binary_v1/PROTOCOL.md)
for the exact validation order, finite domains, parent unknown-opcode control
and native geometry-control archive.

## Reproduce actual runs or replay originals

```sh
python tests/rankn_i64_default_binary/collect_reference.py \
  --python /path/to/pinned-cpython312-torch215/bin/python \
  --output /fresh/path/reference
python -B tests/rankn_i64_default_binary/qualify.py \
  --binary /path/to/1383-build/heptatorch \
  --build-report /path/to/1383-build/build.json \
  --reference /fresh/path/reference \
  --output /fresh/path/native
python -B tests/rankn_i64_default_binary/replay.py \
  --native /fresh/path/native \
  --reference /fresh/path/reference \
  --output /fresh/path/independent-replay.json
```

The native controller requires Linux `/proc` access to its own child and never
writes child memory. `--case-limit` is a debug option and cannot satisfy the
complete independent replay. The independent reader does not import the live
qualifier or its protocol decoder. It enumerates Cartesian broadcast
coordinates and mathematical I64 wraparound, takes expected default physical
layout from original Torch observations, follows real typed handles and alias
relationships, and compares complete archived Owner bytes.

The [archive manifest](evidence/manifest.json) binds every original file's exact
path, mode, bytes and digest. The archive contains all native request/response
frames and process exits, original main and huge-empty Torch observations,
producer/collector sources, stdout/stderr/process receipts and transfer
provenance, build receipts, fixed supporting sources and comparison receipts.
Complete Owner bytes are retained for every failed or read-only transaction,
all 158 added matrix cases plus fourteen selected inherited matrix cases,
and all twelve lifecycles. Other matrix cases retain hashes from their actual
live input-region comparisons; complete snapshots for those cases are not
claimed as archived.

```sh
python -B tests/rankn_i64_default_binary/restore.py --output /fresh/path/restored
python -B tests/rankn_i64_default_binary/replay.py \
  --native /fresh/path/restored/native \
  --reference /fresh/path/restored/oracle/reference \
  --output /fresh/path/archive-replay.json
python -B tests/rankn_i64_default_binary/compare_huge_empty.py \
  --reference /fresh/path/restored/huge-empty-oracle/reference \
  --native-control /fresh/path/restored/supplements/geometry-control.json \
  --output /fresh/path/huge-empty-comparison.json
```

This is finite I64 add/sub/mul and default-layout qualification. Huge-empty
domain gaps, dtype promotion, alpha/out/in-place variants, gradients, other
operators and the full PyTorch rewrite remain outside its closure claim.
