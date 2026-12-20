# Public F64 strided autograd source build

This entry composes the integrated scan/view lifecycle runtime, tracked F64
permutation views, binary operations through those views, and tracked F64
`as_strided` views. Tensor arithmetic and differentiation execute in HIA. Python
checks the source composition, supervises native tools, and supplies independent
test expectations.

## Build and reproduce

From the repository root, select the completed 3924-function basis and its full
HIA aggregate. The basis directory contains the original native toolchain and
its completed `native-first` output. These two inputs retain their exact pins
in `profile.json`.

```sh
make -f Makefile \
  -f tools/current_runtime/f64_strided_public_v1/Makefile.inc \
  native-f64-strided-reproduce \
  HT_F64_STRIDED_BASIS=/absolute/path/to/completed/native-first \
  HT_F64_STRIDED_AGGREGATE=/absolute/path/to/3924/aggregate.hepta \
  HT_F64_STRIDED_OUTPUT=/absolute/path/to/new-output \
  HT_F64_STRIDED_PYTHON=python3 \
  HT_F64_STRIDED_WORKERS=4
```

The output directory must be new. `native-f64-strided-build` performs the same
source chain and two fresh native builds without the numerical matrices.
The second Makefile argument selects this explicit candidate. The repository's
default runtime and the existing scan/view entry retain their definitions.

All 168 repository source inputs are pinned and checked before and after the
run. Four source stages preserve their complete function inverses and the
original compiler limits. Each native build compiles 31 units and links a new
image, using 32 original tool processes without object reuse. Pair readback
compares all 34 products and both complete link requests. Source and numerical
phases retain 1200-second budgets; each native phase retains its original
1200-second total, 120-second per-tool limit, and 60-second outer cleanup budget.

## Completed execution

The original public invocation completed in 135.343897281 seconds with exit 0,
zero stderr, and all 12 phases successful. Both independent builds produced the
same 13,770,752-byte native image:

`ab343edc242afa0ae5ba4b040d1a88354c4e6179e028756e10b7e5b308269626`

The full HIA aggregate has 3949 functions and 12,997,142 bytes:

`d1caba58814172741d56c96c827c67a840384fe3e3ce3e68a91db5b553c0f55e`

The reachable runtime has 3745 functions and 11,856,163 bytes:

`926250861e2ee4ec96d0abd0ec469e83229fd713c7d088dd06599d9ce015f4b8`

The newly built first image executed all five frozen matrices:

| Matrix | Actual result |
| --- | ---: |
| F64 strided gradients and refusal controls | 16 / 16 |
| F64 permutation gradients | 8 / 8 |
| Binary permutation gradients | 9 / 9 |
| Existing integration regressions | 260 / 260 |
| Existing F64 lifecycle matrix | 52 / 52 |
| Total | 345 / 345 |

These are new executions on this public output. Reports in
`evidence/actual-public-ab343-v1/reports` preserve phase receipts, source
admission, both native builds, pair readback, and numerical results.

## Original records

The complete original gzip container is preserved as base64 parts. It contains
3211 original files, totaling 281,886,713 bytes, including the actual command,
supervisor output, all source inputs, all four prepared source stages, both
native compilations, exact requests and responses, and every numerical case.
The compressed container is 45,608,539 bytes with SHA-256
`1ca923f2d435792faf107157e83a9f1eccc88a61049d0fa0ef4bb30e76e576c8`.

Verify every original byte and mode without rerunning native code:

```sh
python3 -I -S -B tools/current_runtime/f64_strided_public_v1/verify_archives.py
```

Add `--restore /absolute/path/to/new-restore` to recover the complete records.
Restoration preserves original file contents and modes; its files have new
physical identities. The verifier does not transfer numerical qualification
to restored or rebuilt physical outputs.

## Remaining scope

The new F64 strided path admits dense tracked leaf parents, ranks through four,
and at most 256 parent and view elements, with every view address within the
parent's logical address set. Overlap accumulates gradients in view order;
unselected parent positions receive zero. Existing Saved, retain, lifetime,
rollback, and capacity checks remain active.

The 52-case matrix includes three explicit unsupported derived-view activation
cases. Their clean refusals remain refusal controls. Nested or non-leaf F64
view parents, larger dimensions, and complete PyTorch API/device/distributed
parity remain separate implementation work. This entry does not close the
repository's full-acceptance gates or promote the default runtime.
