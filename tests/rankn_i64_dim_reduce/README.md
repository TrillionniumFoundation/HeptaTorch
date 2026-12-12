# Native rank-N I64 single-dimension reductions

This gate executes opcode `151` in the complete **1,394-function HIA runtime**.
It compares CPU I64 `sum`, `prod`, `amin` and `amax` along one signed dimension
with actual, independently captured official PyTorch `2.15.0+cpu` observations
at git `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. See the exact
[finite protocol](../../tools/current_runtime/rankn_i64_dim_reduce_v1/PROTOCOL.md).

## Actual complete result

| Observation | Actual result |
| --- | ---: |
| Physical inputs captured from fixed Torch | 1,334 |
| Valid-axis reduction selections | 108,368 |
| Successful matrix outputs: exact shape, strides and physical bytes | 107,776 |
| Expected empty-selected-axis extrema errors | 592 |
| Additional invalid signed-axis errors | 480 |
| Native frames / clean native processes | 11,052 / 43 |
| Successful reductions including alias lifecycle checks | 107,888 |
| Whole-Owner refused / read-only transactions | 1,207 / 22 |
| Original request / response stream bytes | 29,898,153 / 98,166,976 |
| Archived physical matrix batches / complete lifecycles | 13 / 7 |
| Logical Owner bytes compared across refused transactions | 3,604,974,832 |
| Logical Owner bytes compared across read-only transactions | 15,378,528 |

The unchanged `base_cases.py` retains all 1,263 earlier physical fixtures. The
successor adds a complete positive/negative axis sweep for every rank `0..64`
and six multiple-empty-axis fixtures. It exercises both `keepdim` values,
scalar dimension semantics, contiguous/permuted/gapped/overlapping/broadcast
and singleton layouts, both I64 extrema, negative values and wraparound.

[qualify.py](qualify.py) imports no Torch and executes no HIA interpreter.
It starts the actual HIA-built ELF, retains every request/response and checks
each output's actual physical Storage bytes, geometry, zero offset/version,
and fresh Tensor/Storage/Version identities. Every input's full descriptor,
Storage/Version and high-rank geometry regions are compared before and after
operations. Batches of at most 32 outputs avoid introducing an unrelated
simultaneous-output resource requirement during the all-axis sweep.

Seven lifecycles release the original and last input alias before reading
all independent outputs, then alias an output and release its original handle.
All public Tensors and geometry owners must be reclaimed. Eight late failures
check full rollback after result allocation, alias creation, releases and a
legacy mutation. Header, reserved-word, keepdim, dtype, handle and precedence
refusals preserve the exact committed Owner, including its actual pointer.

## Independent complete readback

[replay.py](replay.py) imports neither the live qualifier nor a HIA interpreter.
It independently enumerates Cartesian coordinates and performs unbounded
integer arithmetic followed by modulo-`2^64` conversion. It derives shapes and
strides, follows actual handles and alias groups, and compares every native
result with both this arithmetic and the original Torch observations. It also
checks that every captured axis/action/keepdim selection appears in the actual
native request stream, including all 592 empty-axis and 480 invalid-axis errors.

The [independent report](evidence/independent-replay.json) covers all **11,052
frames**, **128,065,129 framed bytes**, every archived complete Owner and the
selected physical before/after/lifecycle observations. This verifies original
execution evidence; it does not claim another native run.

## Actual allocation failure and recovery

The separate [resource driver](resources.py) records the native child's actual
**56 MiB soft/hard `RLIMIT_AS`** after its first response. Legal rank-3 and
rank-64 zero-stride inputs have eight physical data bytes but require a
**128 MiB** fresh reduction output. All four actions with both `keepdim`
values return allocation status `3`: **16 actual refusals**, each with full
Owner rollback. The same process subsequently passes **64** small referenced
reductions and fully releases their ownership, over **26** original frames.
The [resource report](evidence/resource-report.json) and independent
[resource replay](evidence/resource-replay.json) retain their separate counts.

The first resource setup used a single extent `16,777,216`, exceeding opcode
147's unchanged per-dimension maximum `262,144`. The runtime correctly returned
shape status `2` before reduction. This is retained as a **test setup failure**,
not an allocation-failure pass, under
`native/resources-initial-geometry-refusal/`. Its source, request, response,
traceback and receipt are preserved. The corrected legal shape is
`[1,4096,4096]`, with extra singleton axes for rank 64; no runtime limit changed.

## Exact build and inherited regressions

| Artifact | SHA-256 |
| --- | --- |
| Complete HIA source | `1721b78b0d367c385bd8bcc3a95921eb8b71622d8c3e34f128be10be6f8acb90` |
| Executed ELF | `96e86769bc8df9bb3f1c8eac27246746759de1da549b1c7824ac6c34bb219c07` |
| Original Torch observations | `3b5b2b4ce13d107000f52f5d013dde0c39a066c1e64cac02623a2cb6517db197` |

[build_binding.py](build_binding.py) verifies these exact identities, **27
freshly compiled objects**, all **28** actual compiler/linker processes, native
tool bytes, compile/link inputs and outputs, clean stderr/EOF and unchanged
source. The complete cold products, compiler, linker and independent cold-build
comparison are included in the archive.

The same image passes the unchanged **1,656-case Tensor** gate (**25,019
frames**, **35,123 physical Owner observations**) and finite legacy coexistence
(**423 frames**, **1,494 checks**). Their [Tensor receipt](evidence/inherited-tensor-report.json),
[legacy receipt](evidence/inherited-legacy-report.json) and complete raw
outputs are retained. The explicit adapters replace only exact new-build
admission; earlier test bodies remain unchanged. These finite regressions do
not establish the complete original 35-group gate.

## Reproduce or restore

Build using the [implementation instructions](../../tools/current_runtime/rankn_i64_dim_reduce_v1/README.md).
Use fresh output directories for each command:

```sh
python3 -I -S -B tests/rankn_i64_dim_reduce/qualify.py \
  --binary /path/to/build/heptatorch --build-report /path/to/build/build.json \
  --reference /path/to/fixed-reference --output /fresh/path/native
python3 -I -S -B tests/rankn_i64_dim_reduce/replay.py \
  --native /fresh/path/native --reference /path/to/fixed-reference \
  --output /fresh/path/replay.json
python3 -I -S -B tests/rankn_i64_dim_reduce/resources.py \
  --binary /path/to/build/heptatorch --build-report /path/to/build/build.json \
  --reference /path/to/fixed-reference --output /fresh/path/resources
python3 -I -S -B tests/rankn_i64_dim_reduce/replay_resources.py \
  --native /fresh/path/resources --output /fresh/path/resource-replay.json
python3 -I -S -B tests/rankn_i64_dim_reduce/restore.py \
  --output /fresh/path/restored
```

The [manifest](evidence/manifest.json) binds **15,423 selected original files**,
**364,546,702 uncompressed bytes**, and the **12,212,116-byte** archive. This
includes all primary reference/native/resource streams, the failed resource
setup, complete cold products and both inherited regression outputs. Shared
pinned helpers remain in the repository at their unchanged paths. The
restorer verifies every path, regular-file type, digest, length and mode.
Use `restored/native/full`, `restored/reference` and
`restored/native/resources` to replay the restored originals. Debug
`--case-limit` executions cannot satisfy the complete independent reader.

This is finite CPU, no-gradient I64 qualification for one selected dimension.
Multiple-dimension APIs, dtype overrides, floating/mixed dtypes, out/in-place
forms, autograd, accelerators and complete upstream contracts remain separate.
No full upstream declaration or full-system completion count is increased.
