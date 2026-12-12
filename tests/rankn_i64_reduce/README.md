# Native rank-N I64 all-axis reductions

This finite qualification executes the complete **1353-function HIA-built
runtime**. Opcode `148`, version `1`, implements `1=sum`, `2=prod`, `3=amin`,
and `4=amax`. Every successful reduction returns a fresh rank-zero I64 Tensor;
protocol `147` reads and releases the actual native result. Expected values
come from a separately executed, fixed official `torch 2.15.0+cpu` process.

## Recorded result

| Observation | Actual result |
| --- | ---: |
| Independent physical input fixtures | 1,263 |
| Matrix input/action pairs | 5,052 |
| Matrix scalar results equal to actual Torch bytes | 4,922 |
| Expected empty amin/amax rejections | 130 |
| Additional native alias-lifecycle scalar results | 56 |
| Actual native request/response frames | 4,186 |
| Native processes with clean exit and response before stdin EOF | 41 |
| Full Owner rollback transactions | 250 |
| Logical Owner bytes compared for rollback | 174,756,000 |
| Read-only query/read transactions | 15 |
| Logical Owner bytes compared for read-only operations | 10,485,360 |

Every rank `0..64` has six layouts and three value families: `65 × 6 × 3 =
1,170` fixtures. Layouts are dense, gapped with offset, permuted, zero-stride
broadcast, overlapping strides, and singleton dimensions with `INT64_MAX`
strides. Values include negatives, both I64 limits, and sum/product wraparound.
Another 64 inputs are empty tensors at every positive rank, 22 explicit
vectors isolate edge cases, and seven explicit scalars cover integer limits
and zero. The real Torch reference also evaluates detached reverse-axis aliases
for every successful reduction and verifies unchanged source storage.

For **all 1,263 native inputs**, the driver compares every byte of the source
Tensor descriptor, public row, data Storage row and contents, Version row,
and extended geometry ownership and contents before/after result allocation.
All input query/read values, geometry, Storage/Version handles and counters
also remain unchanged.

Seven lifecycle cases cover ranks `0, 1, 4, 5, 16, 32, 64`. Each holds a source
and alias together, reduces the source, releases it, reduces the surviving
alias, releases all inputs, and continues reading independent scalar outputs.
A scalar output is also aliased and its original handle released before the
alias is read. Each case ends with zero public Tensors and geometry holds.

The 250 refusals cover versions/actions/all reserved words; zero, stale,
wrong-kind and unresolved local handles; all five other public dtypes at ranks
`0, 5, 64`; a gradient-bearing legacy F32 operand; and empty amin/amax.
Seven late failures follow valid prefixes that create geometry, aliases or
results, release a fresh result, mutate a legacy input, or release the original
source. Every failed response contains no successful prefix and preserves the
exact committed Owner pointer, length and bytes.

“Read-only input” means non-mutation of owned input regions. No new public
read-only Storage flag exists or is claimed here.

## Source and execution identity

| Artifact | SHA-256 / identity |
| --- | --- |
| Complete 1353 HIA source | `ce381ac5bf9ffcbcc55b91bd6de2d094d6bd2ee1acf8aa19d4fcfdd833764899` |
| Executed native ELF | `2dd3f26d8c4137809cecc6127d9ceff8ad77ca92814f599b0fd274d8d3e2e94c` |
| Actual Torch observations | `0ed3eaa71d41588bf1ed5fd7480c602aecc855b2f0fee9075c45b73764f219a4` |
| Official Torch CPU wheel | `2.15.0+cpu`, git `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e` |
| Reference process | Linux x86-64 CPython 3.12.16, `-I -B`, AVX2, one thread |

Before execution the driver verifies the actual cold-build source, manifest,
26 newly compiled objects, pinned native tools, process records and linked
image. It never imports Torch or interprets HIA/Python runtime implementations.
The [implementation and extra controls](../../tools/current_runtime/rankn_i64_reduce_v1/README.md)
also preserve the original 1347 unknown-opcode control and successful same-frame
create→148 local-reference→read chains.

Separate actual **1353** reruns, with unchanged controllers, are recorded in
[Tensor regression](../../evidence/rankn-i64-reduce-native-20261212/tensor-regression.json),
[legacy coexistence](../../evidence/rankn-i64-reduce-native-20261212/legacy-regression.json),
and [legacy replay](../../evidence/rankn-i64-reduce-native-20261212/legacy-replay.json).
Those receipts do not transfer native execution credit from the 1347 image.

## Reproduce

First generate an independent reference with the pinned CPU environment:

```sh
python tests/rankn_i64_reduce/collect_reference.py \
  --python /path/to/pinned-cpython312-torch215/bin/python \
  --output /fresh/path/reference
```

Build the candidate according to its implementation README, then run:

```sh
python -B tests/rankn_i64_reduce/qualify.py \
  --binary /path/to/1353-build/heptatorch \
  --build-report /path/to/1353-build/build.json \
  --reference /fresh/path/reference \
  --output /fresh/path/native
python -B tests/rankn_i64_reduce/replay.py \
  --native /fresh/path/native \
  --reference /fresh/path/reference \
  --output /fresh/path/independent-replay.json
```

Qualification requires Linux `/proc` access to the runner's own child. It reads
native Owner bytes and never writes child memory. `--case-limit` is a debugging
option; a partial run cannot satisfy the complete evidence replay.

## Original evidence and independent replay

[evidence/manifest.json](evidence/manifest.json) binds every original archive
member. The archive retains all framed native requests/responses and process
exit records; all actual reference observations, exact sources, stdout/stderr,
process receipt and remote transfer provenance; reused observer/transport
sources; and cold-build receipts. Native tools and duplicate whole-runtime
sources are not included; the implementation supplies deterministic composition
and cold-build commands.

Every refused/read-only transaction has complete original Owner bytes in the
archive. Seven selected numerical cases and all seven lifecycle cases also
retain complete structural Owner observations. Remaining numerical cases were
checked against actual live owned regions and retain the comparison hashes;
their complete memory snapshots are not claimed as archived.

The independent reader parses original frames without importing the live driver
or its wire decoder. It enumerates strided addresses, checks mathematical I64
wraparound against the actual Torch observations, verifies every native logical
read, follows public handles/aliases, derives refusal statuses, and verifies
complete archived Owner comparisons. It does not execute a runtime: its result
supplements the recorded native runs.

Restore and replay the published records into a fresh directory:

```sh
python -B tests/rankn_i64_reduce/restore.py --output /fresh/path/restored
python -B tests/rankn_i64_reduce/replay.py \
  --native /fresh/path/restored/native \
  --reference /fresh/path/restored/oracle/reference \
  --output /fresh/path/archive-replay.json
```

This scope is I64 all-axis reduction on the stated rank/geometry domain. It
does not qualify axis-selective reduction, `keepdim`, dtype promotion, floating
reduction, gradients, all operators, or complete PyTorch replacement.
