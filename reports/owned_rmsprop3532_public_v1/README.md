# Owned RMSprop: complete production build and normal public qualification

The complete **3532-function production source** was built twice from fresh
directories with the unchanged source, compiler, linker, supervisor, and
resource gates. Its public RMSprop interface was then executed through ordinary
stdin/stdout requests and compared with the fixed PyTorch installation. The
result is **29 cases, 144 cycles, 1521 tensor snapshots, 16731 metadata fields,
5076 F32 words, and zero differences**. An independent decoder also consumed
all **6393 saved request/response frame pairs** and matched every reported
snapshot to the actual public response bytes.

## Exact source and executable

| Item | Bytes | SHA256 |
| --- | ---: | --- |
| Complete source, 3532 functions | 11464199 | `1b6aac54a8684a847a8f016b2459632114e269b09335e8edb0738f6243d07420` |
| Both complete native images | 12943360 | `8b4f5f6923440b2e0bea4b0b789c24833454a1d1189ad8ece3c31ddacfc8206c` |
| Frozen public plan | 43474 | `dbb035c6b4ea01abd78adfd2e7d5bb1c1eb1f10a9cb6145e41c04ab8865268a2` |
| Complete fixed reference observations | 964039 | `70e8eb5258bfb8dd07a468e3a860fd047a36502a1fe0e6458647e6a3b6967b0e` |
| Complete actual native observations | 1003085 | `4a0abae8d71ad307154522a9a007f894c9aad15e060c604f54678545a50c30b2` |
| Complete exact comparison | 83686 | `ddd878b380f63d8f404db3ff32c277d2caa66effe1a41464e05c4c04a8cd7c5a` |

The source checkpoint is `965ea4cb53be25711c1acc2dedd5d96ad7f6c36c`, integrated
on main as `7c4c1049f353e4755a56e41de77e429b8f61f1e7`. The full source inverse
recovers the exact 3487-function parent. All 16 original mathematical helpers
and 3485 unaffected parent functions remain byte-identical. The two changed
dispatch bodies have complete original aliases. Source qualification and the
function-wide SSA / typed-call / CFG checks are recorded in
`build/source-admission.json`.

Both independent builds contain 31 units and the same 100 complete products,
including file bytes and modes. Their first and second native-build phases
took 40.388618 and 40.985282 seconds. The original 1200-second per-phase
deadline, 16 MiB image, 64 objects, 8192 instructions, 256 functions per unit,
and 8 MiB stack limits were preserved. The complete original resource
implementation and PID-incarnation, pidfd, cleanup, and dual-stream EOF
predicates were retained. Reports preserve the complete receipts and sampled
resource results, including the actual process identities.

## What the public matrix exercises

The matrix executes kind 4 through opcodes 71–79: creation, step, zero_grad,
group inventory, parameter publication, state inventory/publication, normal
release, and add_group. It assigns and reads gradients through public 92/91
and reads Tensor results through public 13/96/94/98 responses. It uses finite
CPU F32 parameters and gradients, contiguous vectors, rank-zero scalars, a
matrix, empty tensors, and ordinary parameter groups.

The cases cover all combinations of centered, momentum, weight decay, and
maximize; exact F64 option inheritance; alpha 0, 0.5, 0.99, and 1; epsilon
outside the square root; zero learning rate; tiny positive F64 momentum and
weight decay; None, defined zero, reuse, and empty-gradient transitions;
all four independent initialized state masks; and a normal add_group.

All four state slots are checked independently in every complete 80-byte
inventory response. Masks 6, 14, 22, and 30 represent the plain, centered,
momentum, and combined states. Uninitialized state has mask 0. The comparison
checks lazy initialization and every parameter/state version increment,
including the two in-place updates of square_avg and momentum_buffer. Held
state and gradient publications are read after normal optimizer release and
then released normally. These observations qualify the exercised ordinary
public behavior.

Every snapshot includes these 12 fields: dtype, element_size, shape, strides,
numel, storage_bytes, storage_offset, version, requires_grad, is_leaf,
retains_grad, and logical_hex. Each F32 logical word is compared byte for byte.
The protocol decoder separately verifies all actual literal inputs, exact
group-option words, parameter membership, mutation sequences, state
generation/publication pairs, and ordinary releases. It checks complete raw
frame lengths, envelope status, per-frame hashes, and all response bytes.
All observations use public protocol responses; no process-memory observation
is used.

## Reference custody and scope

The actual fixed wheel is `2.15.0+cpu`, build
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. The separate inventory commit is
`31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`. The interpreter path comes from
the original complete package's `common.load_pins`, and the actual reference
process ran under the original lock, custody checks, and supervisor.
The complete before/after installation custody files are each 12636109 bytes,
SHA256 `0e033c5195f77e27931f40ab642aaebdc53f109dc1f5d6e2964b83dd1808ba92`,
and are byte-identical. The actual reference PID was 2603672. All 29 native
sessions exited normally with zero stderr and complete stdout/stderr EOF.

The RMSprop operation order and state semantics are defined by the fixed
official [rmsprop.py](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/optim/rmsprop.py)
and [optimizer.py](https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/optim/optimizer.py).
The public profile here uses the default **F32 scalar step state**.

The original 26-case mathematical fixture is unchanged. This public matrix
inherits its **25 cases compatible with F32 scalar step state** and adds four
public API cases. The mathematical case using an F64 scalar step remains
qualified in the original mathematical fixture and is **not counted as a
public API pass here**. Default-F64 scalar-step selection, broader dtypes,
sparse gradients, GPU, foreach, capturable/differentiable execution, strided
parameter profiles, and all unexercised API domains remain outside this
public qualification. Neither the fixture nor this public matrix establishes
completion of the whole PyTorch rewrite.

## Complete saved evidence

The H retention root is
`/tmp/HeptaTorch-rmsprop-public3532-H-v1`. `retained-artifacts.json` inventories
553 complete source/build/observation files by whole byte count, SHA256, and
mode. Both native builds, all native products, complete parent/new sources,
and both full installation custody files are retained there.

`portable-observations/manifest.json` describes a deterministic, lossless ZIP
containing **317 original files / 7097774 uncompressed bytes**: complete native
and reference observations, all actual public binary request/response
transcripts, every frame ledger, every case report, actual process streams,
and all original build-phase process streams and receipts. The 458276-byte
ZIP has SHA256
`b0ecb2878b70e2fc7e8b6cb5742ff62a918a39378b42d751fb2675db9f33199c`.
Its complete base64 encoding is split into ordered text parts for portable
repository storage. Nothing is truncated, sampled, or tolerance-filtered.

From the repository root, recover the saved data and repeat the complete
saved-observation comparison and public-response decode with:

```sh
python3 -I -S -B tests/owned_rmsprop3532_public_v1/recover_evidence.py \
  --repository . --output /tmp/heptatorch-rmsprop3532-saved-replay
```

Use a fresh output directory. This command verifies every part, archive byte,
and recovered file, then replays all public observations. It executes no new
HIA or Torch process and grants no qualification to a newly built binary.
The actual full production build and numerical qualification remain bound to
the exact identities and original receipts above.

The durable evidence also retains one failed comparison-controller attempt:
the wrapper omitted creation of its process-log directory and failed before
starting the comparator. The sole fix creates that directory. The comparator
itself remained byte-identical. The corrected comparison ran as PID 2650393,
exited 0, produced 183 stdout bytes and zero stderr, and reached both EOFs in
1.513633 seconds. The original native/reference runs were not repeated.
