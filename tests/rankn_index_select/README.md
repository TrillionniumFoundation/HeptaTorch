# Native rank-N index_select qualification

This suite qualifies protocol 154 on the complete **1,434-function HIA runtime**.
The runtime performs indexing, allocation, byte copying, dtype preservation,
rollback and ownership in native HIA. Python constructs independent inputs,
collects actual Torch results, observes a native child and independently reads
its original evidence.

## Frozen implementation and reference

| Identity | SHA-256 |
| --- | --- |
| Complete HIA source | `277323709c31f9ae4c863d290da9820541b7dcd7f604baae357dc8c2dcc5b8b7` |
| Actual native ELF | `69c5f7e735139a2eaef0c27834c37f565bd31b8e555b4bc095b5ad757cdafad7` |
| Main compressed Torch observations | `1c59909bd46cf7fbc595dab31ed7af4c29cbf8fb11fe199b4e659cd0ba1c8488` |
| Supplemental compressed Torch observations | `46264e2f61b8f322406db1adf6f078c3fd00f4e01420f594eeadd93b341589bc` |

`build_binding.py` verifies all 27 fresh objects, source partitions, compiler
and linker identities, their actual successful processes and EOFs, complete
source and linked image. The selected profile is `index_select1434` in
`tools/current_runtime/rankn_current/build.py`.

Both reference collections actually executed CPython 3.12 and CPU Torch
`2.15.0+cpu`, build `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`, with AVX2 and one
thread. Their complete gzip JSONL observations, process stdout/stderr, exit/EOF
receipts and memory maps are retained. Three actual loaded package members
(`torch/__init__.py`, the Python extension and `libtorch_cpu.so`) were hashed
before and after execution; all match the repository's pinned official-wheel
member inventory. This is a three-member identity check. It does not newly
qualify the complete installation, pip/PEP610 custody or original35 provenance
gate.

## Executed populations

| Population | Cases | Successful results | Expected refusals |
| --- | ---: | ---: | ---: |
| Main rank/dtype/layout/index matrix | 3,948 | 2,676 | 1,272 |
| Bool-copy and ordered-overflow supplement | 346 | 334 | 12 |
| Total independent Torch cases | 4,294 | 3,010 | 1,284 |

The main native run executed 11,968 framed transactions. The supplement executed
1,049. The native observer compares exact output dtype, shape, strides, offsets,
logical bytes and actual physical Storage bytes; it also reads every input-owned
region before and after selection. Refused frames must preserve the entire
committed Owner byte for byte. Output release must reclaim public and geometry
owners. Every original request and response is preserved. Main structural
snapshots include 222 successful results; the supplemental physical run retains
all 334 successful result snapshots. Full independent frame replay separately
checks each complete numerical/refusal population and its archived physical
snapshots. A finite CPU matrix is not full PyTorch API qualification.

The additional control run executes 119 protocol/lifetime frames and 37 resource
frames. It covers 12 result/alias lifetimes, malformed versions/actions/reserved
fields, stale/wrong-kind handles, unsupported index dtypes, gradient refusal,
same-frame references, late transaction rollback and cleanup. Six actual
allocation failures run under an observed 24 MiB address-space limit, one for
each source dtype, followed by six successful small rank-64 recoveries in that
same process. The resource request has tiny zero-stride inputs but requires
16,777,216 output elements. A separate pure reader validates all original
control frames, full rollback blobs, surviving aliases, the observed process
limit and actual recovery values. Ten mutations of actual response records are
rejected by the semantic reader.

## Defects found and repaired

The original 1,431-function candidate returned raw noncanonical Bool bytes for
every copy path. Actual Torch comparisons exposed **314 mismatching main-matrix
cases**: the CPU copy kernel canonicalizes nonzero Bool bytes on some routes,
while direct copies preserve them. The original native failure retains its
literal requests/responses and exact earlier image identity; it remains a
failure. Its complete contemporaneous producer snapshot was not captured and
is not reconstructed from a later driver.

The corrected HIA follows the pinned CPU route conditions: rank-0/rank-1 direct
copies, the contiguous dimension-1 path, the large two-dimensional transpose
copy shortcut, and the joint contiguous-slice threshold. Generic Bool copy
canonicalizes every byte. Supplemental cases exercise lengths around 32, 64,
128 and 32,768 plus transpose sizes around 3,600 elements. They keep signalling
NaNs, signed zero, I64 extrema and noncanonical Bool bytes as literal physical
inputs instead of casting them through a host numeric model.

A second real compatibility gap concerned zero-element output shapes. The
pinned implementation refuses a dimension-product prefix that overflows an
unsigned 64-bit value even when a later dimension is zero. A prefix of `2^63`
followed by zero remains valid; `2^64` and larger overflowing prefixes refuse.
The corrected HIA uses ordered checked multiplication. All 12 measured
overflow refusals, early-zero successes and huge-empty stride-overflow cases
remain in the frozen reference populations.

## Run

Use fresh output directories. Native execution and readback require Linux
x86-64 and the existing read-only own-child observer. These commands use an
already completed `index_select1434` cold build:

```sh
python3.12 -I -B tests/rankn_index_select/run.py \
  --binary /absolute/build/native/heptatorch \
  --build-report /absolute/build/native/build.json \
  --reference /absolute/main-reference \
  --output /absolute/new-main-run

python3.12 -I -B tests/rankn_index_select/run.py \
  --binary /absolute/build/native/heptatorch \
  --build-report /absolute/build/native/build.json \
  --reference /absolute/supplement-reference \
  --case-set supplement --output /absolute/new-supplement-run

python3.12 -I -B tests/rankn_index_select/controls.py \
  --binary /absolute/build/native/heptatorch \
  --build-report /absolute/build/native/build.json \
  --reference /absolute/main-reference \
  --output /absolute/new-controls

python3.12 -I -B tests/rankn_index_select/replay.py \
  --native /absolute/new-main-run --reference /absolute/main-reference
python3.12 -I -B tests/rankn_index_select/replay.py \
  --native /absolute/new-supplement-run --reference /absolute/supplement-reference \
  --case-set supplement
python3.12 -I -B tests/rankn_index_select/controls_replay.py \
  --native /absolute/new-controls --reference /absolute/main-reference
python3.12 -I -B tests/rankn_index_select/reader_controls.py \
  --native /absolute/new-main-run --reference /absolute/main-reference
```

`--case-filter` selects a diagnostic subset and changes the status to
`PASS_DIAGNOSTIC_SUBSET`; it cannot produce complete matrix qualification.
`cases.py:mathematical_result` is a separately labelled development proposal,
not the numerical oracle and not used by the native qualification. Native
expectations come exclusively from the frozen actual Torch observations.

The supported operation remains bounded CPU no-grad indexing with six storage
dtypes, rank 0–64, I64 scalar/vector indices and fresh C-contiguous output.
Int32 indices, gradients, accelerators, other dtypes and the full public schema
remain outside this opcode's contract. The 2,590 declaration, 688 derivative
and 17 system-contract denominators are unchanged.
