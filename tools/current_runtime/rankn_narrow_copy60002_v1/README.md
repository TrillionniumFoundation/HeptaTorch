# narrow_copy60002: independent CPU forward implementation

This package implements the ordinary CPU `narrow_copy(Tensor self, int dim,
SymInt start, SymInt length) -> Tensor` forward behavior on the fixed main
`7fbd4dc05fa0be49bd1658b52cfdf32a6bdabe88` 2269-function source.
The independent candidate contains 2276 functions and uses wire 60002.
It does not replace the default 800-function application or any earlier report.

## Implemented scope

The finite implementation supports rank 1 through 64 and the existing public
F32, Bool, I64, F64, Half and BF16 dtypes. The input is a valid noAD descriptor;
the result has independent contiguous Storage, geometry and Version. The source
is not mutated. Empty outputs allocate the result descriptor without reading
source data. Dim/start/length checking preserves the frozen upstream order,
including start validation before a negative-length error. There is no temporary
public view and no new Owner allocator or rollback policy.

For Bool, the implementation follows the frozen upstream CPU path: a contiguous
source is copied as raw bytes; a noncontiguous source's logical values become
canonical zero or one when the upstream path makes its contiguous copy. The
native test model represents this distinction explicitly. The official reader
does not normalize bytes, Version, stride or any other observed field.

Autograd, `out`, symbolic dimensions, sparse layouts and accelerators are outside
this implementation. The retained derivative declaration is
`slice_backward_wrapper(grad, self.sym_sizes(), dim, start, start + length, 1)`
with `auto_linear`; it is not implemented here. Internal function counts are
not native-API or derivative qualification counts.

## Exact source and actual local results

The complete parent is 7,087,677 bytes with SHA256
`184a9f2dca5a07c1d460b1caf53c24eff8679903fddcec64e6d1712f622f2839`.
The complete candidate is 7,105,735 bytes with SHA256
`bac325283d202f6c1f65a5fdcce14d8ee56ba09c630028fcb9e5215dca0d8125`.
The composer preserves all 2268 non-dispatcher parent bodies and function order,
keeps the complete old dispatcher under its new delegation name, and verifies
the complete parent byte inverse. Seven functions are added in total.

The original parser produced 2276 functions, 24,379 blocks, 98,739 instructions
and 41 partitions. The own cold build compiled 41 fresh objects and linked once
using the fixed main compiler and image16 linker. The resulting ELF is
8,691,712 bytes with SHA256
`f9e30ae680006faf89d022bb5bc7284002a1f00fd6ad8eb1d1c845c88c426583`.
The complete cold reader consumed 129 original artifacts plus two copied tools
and checked all 49 original input records. No candidate was executed by cold.

The finite native suite actually completed 72 recipes in both release orders:
144 lifecycles, 2160 protocol frames, 3168 complete Owner observations, 1152
snapshots and 19,584 field observations. The independent retained-record replay
then consumed all 2030 output files and every Owner CAS block without executing
the application. The test uses the original full transport, eight-table Owner
observer and independent wire decoder. It retains erroneous-argument controls,
late-frame rollback, stale-handle refusal, source/output independence and final
reclamation. This is a finite native-versus-model result, not an official Torch
comparison or whole-declaration qualification.

Two earlier test-reader failures remain in the original archive. The first
expected a permanent page in the completely empty initial Owner; the actual
initial state has its sentinel node and zero pages. The second expected query
Version zero after a real fill; the query correctly returned Version one. Only
the explicit reader expectations were corrected, with complete before/after
sources retained. The HIA candidate remained unchanged across these runs.
The tool display of the full native parent terminal was truncated; no complete
parent-stdout claim is made. All 144 child protocol/Owner records are retained.

## Reproducible source, cold and finite native entry points

`compose.py --parent PARENT2269 --output NEW_SOURCE` performs source-only
composition and complete inverse checks. `cold.py` requires isolated Python
`-I -S -B` and explicit `--repository`, `--parent`, `--compiler`, `--linker` and
`--output`. It uses the pinned main image16 wrapper and native lock; the old
8 MiB linker is only an ancestor. Its original limits remain 1536 MiB address
space, 900 CPU seconds, 64 MiB files, 512 MiB free space and a 16 MiB image.
`--check-only` performs no compilation or application execution.

The test directory is `tests/rankn_narrow_copy60002_v1`. Its original native
`source-lock.json` is SHA256
`ed9cddc39a9e0de7bef5cad55fe4ebc3cb952c78bee3d79cf133f8246e6d1983`.
`qualify.py` takes `--repository`, `--source-package`, `--build-report`,
`--binary`, `--output` and `--source-lock-sha256`. `--build-report` names the
original `native/build.json`; the source package is this directory.
`replay.py` takes the same repository/package/build binding, `--execution`,
`--output` and `--source-lock-sha256`, and launches no application.

## Official reference entry: prepared, not executed

`derive_reference.py` preserves the complete fixed clone collector ancestor
through 20 explicit whole-text inverses. Its new worker records the actual
`torch.narrow_copy`, all 17 raw snapshot fields, separate Storage/Tensor
identities, five argument errors and both release orders. It does not prescribe
actual exception text, output bytes or Version values.

`prepare_reference.py --repository REPOSITORY --output NEW_STAGING_REPOSITORY
--source-lock-sha256 LOCK_SHA` runs under `python -I -S -B`. It copies the exact
seven local sources and six complete fixed repository dependencies into a new
repository with the real relative path `tests/rankn_narrow_copy60002_v1`.
It creates no Torch installation and runs no Tensor operation. Its standalone
reference lock SHA256 is
`1bbd4f02e4e1511d1ccea0cb091b37e8c4d4978ce9a2d2c91d670d24d6c81998`.
The actual source-only staging and all 12 Python AST checks have passed.

Once a separately verified private official installation and its original copy
manifest exist, run that staging repository's `collect_reference.py` under
`python -I -S -B` with `--repository`, `--prefix`, `--copied-manifest`, `--output`
and the exact `--source-lock-sha256`. It supervises one real private
`python3.12 -I -B reference.py` for at most 900 seconds using the unchanged
process-tree supervisor. The worker takes the original strict lock before
importing Torch and verifies all 12,567 immutable installed members before and
after, the whole wheel, private Python/support identities and original copy
manifest. All observed exceptions and partial records remain visible.

`compare_reference.py` is a pure reader with explicit `--repository`,
`--reference-capture`, `--native`, `--pure-report`, `--output` and
`--reference-source-lock-sha256`. It requires the complete actual reference
custody and raw process streams, all native physical records and a complete
independent native replay. It compares all 19,584 actual fields directly with
zero Version exceptions and zero byte/layout normalization, and preserves every
difference before failing. Actual official reference and comparison are both
pending. No historical reference or image qualification transfers to this API.

## Original archive recovery

`restore_archives.py` accepts an immutable carrier index, its full SHA256, an
objects directory keyed by actual Git blob IDs, and a new output directory.
It reconstructs the complete original archive, validates every interval and
the whole archive, and reads every regular tar member. It never runs a product
or claims to recreate original inode identities. Cold and native-history
archives are separate; old failures and partial effects remain preserved.
