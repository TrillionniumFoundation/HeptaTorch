# Native rank-N I64 broadcast add/sub/mul

This qualification executes the **1365-function HIA-built runtime** through
opcode `149`, version `1`, actions `1=add`, `2=sub`, `3=mul`. Both inputs are
I64, rank `0..64`, with right-aligned broadcasting. Arithmetic wraps modulo
`2^64`. Each result has independent Tensor, Storage, Version and geometry
ownership and an explicit canonical **C-contiguous** layout.

## Actual result and output-layout scope

| Observation | Recorded result |
| --- | ---: |
| Independent paired fixtures | 2,401 |
| Matrix input/action pairs | 7,203 |
| Successful results equal to real Torch values and explicit C clone | 7,011 |
| Expected incompatible-broadcast rejections | 192 |
| Default Torch result strides differing from the C contract | **4,602** |
| Native frames | 7,599 |
| Native processes with clean exit and responses before stdin EOF | 78 |
| Successful native operations including lifecycle/chains/recovery | 7,041 |
| Complete Owner rollback transactions | 364 |
| Logical Owner bytes compared for rollback | 254,444,736 |
| Read-only transactions / logical Owner bytes compared | 17 / 11,883,408 |

The real fixed Torch process records the **original default output** shape,
strides, offset, physical storage bytes and logical values, then separately
records `clone(memory_format=torch.contiguous_format)`. Native results match
the explicit C clone. The 4,602 differences are retained and counted: this
increment does **not** claim default `torch.add/sub/mul` stride identity.

Every rank has eleven operand modes and three value families, giving 2,145
fixtures. Modes include dense/permuted/mixed layouts, gaps, zero strides,
overlapping strides, either-side scalars, rank promotion, alternating-axis
broadcasting, maximum singleton strides, the same Tensor twice, and shared
Storage aliases. Families include negatives, both I64 extrema, and overflow.
Another 256 fixtures cover empty-left, empty-right, empty-both and incompatible
shapes at every positive rank.

Every input's complete descriptor, public row, data Storage row and bytes,
Version row and extended geometry ownership/bytes is compared before/after
native operations. All successful results have fresh ownership and canonical
output strides. Eight lifecycle cases include ranks `0,1,4,5,16,32,64` and an
empty rank-64 result. Both inputs are released before reading the outputs; an
output is then aliased and its original handle released before the alias is
read. All cases end with zero public Tensors and extended geometry holds.

Three successful same-frame chains create both inputs, pass local references
to `149`, and query/read its result. Refusal controls cover malformed headers,
all reserved words, invalid/stale/wrong-kind handles on either side, lookup
and dtype precedence, all five other public dtypes at ranks `0,5,64`, legacy
gradient-bearing operands, zero-versus-two incompatibility and eight late
transaction failures after allocation, mutation or release prefixes.

The resource process has a verified **56 MiB soft/hard RLIMIT_AS**. Two tiny
zero-stride inputs legally broadcast to a 128 MiB I64 result. All three
operations return resource status `3` with complete rollback; subsequent
scalar add/sub/mul succeed and their owners are reclaimed.

## Exact sources and independent reference

| Artifact | Identity |
| --- | --- |
| Complete HIA source SHA-256 | `2240e7d0100a660013a7783aacdfd9800e24a79992357b0b7777e2d486b4e4b4` |
| Executed ELF SHA-256 | `5cb37c7ffb1eac55cf3bc20ab21642ac51b2ff1a81193ddeb2fce136c3cfac63` |
| Actual Torch observations SHA-256 | `1556c63ab5bfa70dfbff1c1809bbbdb5736d2a126347027751ff38da7c31c481` |
| Official CPU Torch | `2.15.0+cpu`, git `d0f2af8b66b20da4baa50644c0cd3f887a2eae2e` |
| Reference process | Linux x86-64 CPython 3.12.16, isolated `-I -B`, AVX2, one thread |

The driver binds the actual cold source, manifest, 26 fresh objects, native
compiler/linker and successful process/link receipts before executing tests.
It never imports Torch or interprets a HIA implementation. Reused transport,
Owner observer and build verifier sources are pinned and included in evidence.
See [the implementation](../../tools/current_runtime/rankn_i64_binary_v1/README.md)
for the parent unknown-opcode control and separate explicit-protocol geometry
boundaries, including count overflow and leading/trailing zero-size dimensions.

Fresh 1365 regression receipts are separate:
[Tensor matrix](../../evidence/rankn-i64-binary-native-20261212/tensor-regression.json),
[legacy coexistence](../../evidence/rankn-i64-binary-native-20261212/legacy-regression.json),
[legacy replay](../../evidence/rankn-i64-binary-native-20261212/legacy-replay.json).

## Reproduce and replay original evidence

```sh
python tests/rankn_i64_binary/collect_reference.py \
  --python /path/to/pinned-cpython312-torch215/bin/python \
  --output /fresh/path/reference
python -B tests/rankn_i64_binary/qualify.py \
  --binary /path/to/1365-build/heptatorch \
  --build-report /path/to/1365-build/build.json \
  --reference /fresh/path/reference \
  --output /fresh/path/native
python -B tests/rankn_i64_binary/replay.py \
  --native /fresh/path/native \
  --reference /fresh/path/reference \
  --output /fresh/path/independent-replay.json
```

The runner requires Linux `/proc` access to its own child; it never writes child
memory. `--case-limit` is for debugging and cannot satisfy full evidence replay.
The reference environment and complete native build are described above and in
the implementation README.

[The manifest](evidence/manifest.json) binds every original archive member:
all native frames and process exits, original Torch observations/sources and
stdout/stderr/process receipt, remote transfer provenance, fixed helper sources,
and native build receipts. Complete Owner bytes are retained for every failed
or read-only transaction, 14 selected matrix cases, and all eight lifecycles.
Other matrix cases retain the hashes from their actual live input-region
comparisons; their complete memory snapshots are not claimed as archived.

The independent replay uses a separate frame reader, enumerates Cartesian
broadcast coordinates and mathematical I64 wraparound, preserves and verifies
the original default Torch layouts, follows real public handles and alias
relationships, and compares complete archived Owner bytes. It supplements
actual native execution and does not execute a runtime itself.

```sh
python -B tests/rankn_i64_binary/restore.py --output /fresh/path/restored
python -B tests/rankn_i64_binary/replay.py \
  --native /fresh/path/restored/native \
  --reference /fresh/path/restored/oracle/reference \
  --output /fresh/path/archive-replay.json
```

Two preliminary harness observations remain in the archive. The first
incorrectly expected exhaustion at 64 public slots; the Owner correctly grew
its slot table and the next operation succeeded. The second captured
`/proc/<pid>/limits` immediately after fork, before pre-exec child setup, so the
receipt showed inherited unlimited limits. Final qualification samples and
checks both limits after the first real native response, then exercises the
bounded allocation failure and recovery. The original probe controllers,
resource frames, Owner observations and receipts remain available, separately
labelled and excluded from final pass counts. The HIA source and ELF were
unchanged throughout these harness corrections.

This is a bounded I64 broadcast/C-layout qualification. It does not close
default Torch layout compatibility, dtype promotion, alpha/out/in-place
variants, gradients, other operator families, or the full PyTorch rewrite.
