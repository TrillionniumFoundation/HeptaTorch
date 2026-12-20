# Public F64 clone-parent view source build

This entry reconstructs the F64 clone-parent view runtime from the completed
3924-function basis. It composes the integrated scan/view lifecycle source,
permutation views, binary view gradients, bounded strided views, view matmul,
and the published dense-clone parent extension. Tensor arithmetic and reverse
propagation execute in HIA. Python checks complete source identities, supervises
the original compiler/linker, and evaluates independent scalar expectations.

## Build and reproduce

From a repository checkout containing this entry and its pinned source inputs:

```sh
make -f Makefile \
  -f tools/current_runtime/f64_clone_parent_public_v1/Makefile.inc \
  native-f64-clone-parent-reproduce \
  HT_F64_CLONE_PARENT_BASIS=/absolute/path/to/completed/native-first \
  HT_F64_CLONE_PARENT_AGGREGATE=/absolute/path/to/3924/aggregate.hepta \
  HT_F64_CLONE_PARENT_OUTPUT=/absolute/path/to/new-output \
  HT_F64_CLONE_PARENT_PYTHON=python3 \
  HT_F64_CLONE_PARENT_WORKERS=4
```

The output must be new. `native-f64-clone-parent-build` performs all source
stages, both cold builds and complete pair readback without numerical matrices.
The Makefile include is explicit. The repository default, old matmul entry and
old strided entry retain their separate identities and original behavior.

The profile admits 207 repository files: the 182 fixed matmul-entry inputs,
20 published clone-parent source/checker inputs, and five new entry files.
The parent profile and the entry's eleven reversible textual edits are retained.
The clone-parent source comes from commit
`39da4fefb083cecd6f2686aa6de6dc0a3a146927`; the source and checker files are unchanged.
The 19 frozen binding/test inputs match the earlier public matrices.

All 69 fixed basis materials are retained in the complete archive. Six source
stages preserve complete inverses, signatures, original source bodies outside
the explicit changes, and all 14 compiler/linker/stack limits. Both cold builds
compile all 31 units; no objects are reused. The 64 original tool processes
produce 34 byte-identical products, with both full link requests reconstructed.
Each source and numerical phase retains a 1200-second timeout. Native phases
retain the original 1200-second total, 120-second per-tool and 60-second outer
cleanup budgets. The whole invocation uses the unchanged 4980-second controller.

## New actual execution

The public Python entry completed in 154.160933971 seconds: exit 0, zero stderr,
17 successful phases and 435 passing cases. The two Makefile target expansions
were independently checked against that actual invocation, without executing a
second numerical run.

| Matrix | Actual result |
| --- | ---: |
| Existing integration regressions | 260 / 260 |
| Existing F64 lifecycle cases | 52 / 52 |
| F64 strided gradients and refusal controls | 16 / 16 |
| F64 permutation gradients | 8 / 8 |
| Binary permutation gradients | 9 / 9 |
| F64 view matmul | 18 / 18 |
| Dense clone-parent views, tested at depths 1 and 2 | 36 / 36 |
| Dense clone-parent view matmul, tested at depths 1 and 2 | 36 / 36 |
| Total | 435 / 435 |

Each new matrix uses its previously published checker unchanged. The cases cover
overlap, zero strides, scalar and empty views, rank-four geometry, the existing
256-element boundary, rejected capacity and bounds, independent clone storage,
view aliasing, signed zero, sums and products, retained gradients, repeated
backward, stale Saved versions, rollback and freed-graph retries. Matmul also
covers shared and independent clone parents, identical views, vectors and batch
broadcasting. Reference values and gradients use scalar coordinate enumeration.

Both fresh native images are 13,783,040 bytes with SHA256
`6035a774219f89be4a979812e636b1885abb78b3a6a20364cb5006e270cb4a81`.
The full source is 13,008,559 bytes / 3950 functions:
`72eb61974f3faedb46dafff42483b2eb7466944ae5cb5df7c677a7160842faa8`.
The reachable source is 11,867,580 bytes / 3746 functions:
`4a264ffe57512b1ed960bf41d02cb860533e55406af6f2e1f528ee10862427d5`.
The 32,353 external calls and 358,816-byte maximum stack path remain within the
original bounds; the original 4,096-byte reserve remains active.

## Complete originals and independent readback

`evidence/actual-public-clone-v1` retains the complete reports, command lines,
receipts, and one exact gzip container. Its 4111 original files total
431656597 bytes. The 70859069-byte container has SHA256
`5d6d572b9575ba8a27c91345153bb7a66dab0ad3493b1ea18ee86b8517c7c034`. Every encoded part, decoded range, original member, mode and
complete gzip stream was read back. A separate process restored every member.
A further independent reader checked all 17 receipts, fixed inputs, six source
stages, both 31-unit builds, all 34 products, both full link requests and all
eight matrix reports from the restored originals.

```sh
python3 -I -S -B tools/current_runtime/f64_clone_parent_public_v1/verify_archives.py \
  --restore /absolute/path/to/new-restore
python3 -I -S -B tools/current_runtime/f64_clone_parent_public_v1/verify_actual.py \
  --restored /absolute/path/to/new-restore/public-actual-v1
```

The restored `artifact-1` directory contains every frozen repository input and
the entry. `artifact-2/basis` contains the completed basis, and
`artifact-2/full-aggregate.hepta` contains its full source. These paths can be
supplied to a fresh invocation with an unused output directory. Restoration and
readback do not execute native tensor operations or confer a new physical
execution qualification.

## Scope

This entry admits bounded F64 views whose dense clone-parent chain ends in a
leaf. The finite matrices test clone depths 1 and 2, ranks through four and the
existing 256-element boundary. Arbitrary other nonleaf parents, other dtypes,
additional operators, device backends, distributed behavior and complete
PyTorch parity remain separate work. Existing refusal controls stay active.
No historical physical qualification is transferred, the default runtime is
not promoted, and full-rewrite acceptance remains open.
