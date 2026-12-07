# Shared native Half views and activations

This projection composes the complete 885-function `native_integration` source
with direct Half views, the associated arithmetic and unary repairs, and native
Half sigmoid, tanh, and exp. The result contains **898 HIA functions in 17 native
objects**. It has one dispatch path and one linked executable. The normal
partitioner determines the object boundary; this integration does not alter the
partitioner to retain the older sixteen-object layout.

The qualification target is **all 27 observers on the same two cold builds**:
the original nineteen plus eight additional full component matrices. A source
check, successful native build, or independent component qualification does not
qualify this shared image. `ci.py` starts with
`original19_qualification_pending=true` and `full_candidate_qualified=false`.
Only an actual successful run of all nineteen original observers clears the
first flag. Only completion of all 27 observers sets the second flag and writes
the final `SCOPED_PASS`. The qualification remains limited to the declared finite
matrices; `canonical_credit` and `full_pytorch_rewrite_complete` remain false.

## Composition and exact source admission

`project.py` reconstructs the exact 885-function source from fixed858, then
applies these pinned native transformations in order:

1. `opt_in_half_strided_view` adds the direct Half view routes and byte-offset
   lifetime checks.
2. `half_view_arithmetic` repairs square and reciprocal on direct Half views.
3. `half_view_unary` repairs negation, ReLU, and rounding on direct Half views.
4. `half_view_abs` supplies view-aware Half absolute value.
5. `half_sigmoid`, `half_tanh`, and `half_exp` add their native Half operations.

The existing Half sqrt implementation already belongs to 885. Its three native
bodies remain byte-identical, and the composition verifies the exact direct-view
dependencies required by `half_view_sqrt`; its complete observer is nevertheless
mandatory on the shared image.

All 885 predecessor function names remain present. Exactly ten existing bodies
change: `unary`, `to_command`, `to_strided_view`,
`public_f64_empty_strided_view`, `so_tensor_live`, `native_half_square`,
`native_half_reciprocal`, `half_neg_tensor`, `typed_relu_tensor`, and
`opt_in_half_round`. The other 875 bodies are byte-identical. Thirteen additional
functions implement the view helpers and operation dispatchers/kernels.

Each stage is checked against its own pinned dependency contract. Each also has
a complete byte inverse, including definition order and wrapper placement. The
entire reverse chain must recover the exact 885 source. Candidate admission
reconstructs fixed858 to 898 and compares the whole source, rather than accepting
only a matching function count or an allowed subset of functions.

`input-pins.json` binds 218 component inputs, including the original coordinator,
observers, build/partition helpers, and the historical physical-frame census
baseline. The baseline is checked before building, so a sparse checkout that
omits it fails during dependency admission. Its SHA256 is
`3429dfd62a41aa7039b74e66f74753863b36d9ae4bfe01bd22c3565b1cd90e83`.

Source-only controls reject seventeen invalid parents, candidates, duplicate
extensions, and changed declared dependencies. They also compile and invert all
27 observer adapters and the complete inherited coordinator. These controls
explicitly report that native numerical execution has not occurred.

## Original nineteen observers remain required

The inherited coordinator preserves these complete original suites:

| Group | Required observers |
| --- | --- |
| Unary and Half absolute value | `unary`, `half-scalar`, `half-rank2`, `half-transpose` |
| Inherited autograd and storage | `qualify`, `mixed`, `retain`, `seed_layouts` |
| Square | `square`, `square-seed-layouts` |
| Reciprocal | `reciprocal-autograd`, `reciprocal-strided`, `reciprocal-seed-layouts` |
| Half arithmetic | `half-rounding`, `half-sign`, `half-square`, `half-reciprocal`, `half-sqrt` |
| Empty views | `empty-f32-view` |

`inherited_ci.py` makes exact, counted replacements in the pinned original
nineteen-suite coordinator and requires a whole-file inverse. It changes source
and observer routing, the explicit 885/16 inventory admission to 898/17, report
paths, and the ten old requests whose successful new behavior is described
below. All original numerical matrices, resource controls, physical ownership
checks, and actual original predecessor executions remain required. In
particular, the inherited **59,810 original frames** remain the denominator;
the existing sign/frac reciprocal successors must still explain their added
frames through the original physical census.

`project.py` writes the original `sign-frac`, `half-scalar`, `half-rank2`,
`unary`, and `before-half-operations` stage sources without modification. The
inherited coordinator rebuilds their actual original executables and checks the
original digests wherever the original coordinator required them.

For seventeen observers, `inherited_replay.py` retains the earlier source
admission and existing-successor adapters as an explicitly identified first
stage. A separate complete byte inverse adapts exactly ten object-count checks
from 16 to 17: one each for Half scalar and transpose, and two each for Half
sign, square, reciprocal, and sqrt. Every complete object identity and cold
build comparison remains present. The sixteen-case reciprocal seed matrix is
byte-identical and receives no numeral substitution. Each run saves both
adapter stages and their SHA256 identities in `observer-adapter.json` and
`shared-artifact-adapter.json`.

### Ten actual original-request successors

The original candidate-side refusal requirements affected by the new native
behavior are handled by `legacy_replay.py`. Each control still executes the
original request against the actual old executable and requires its old status
7 refusal before executing the same request against 898.

| Original suite | Original request | Required new outcomes |
| --- | --- | --- |
| `half-rank2` | Half abs on rank-three, empty-row, and empty-column inputs | Six successes: three layouts for each of F16 and BF16 |
| `half-rank2` | Direct Half transpose, constructor 111, original 80-byte payload | Two successes: F16 and BF16 |
| `half-rounding` | Direct Half identity view, constructor 111, original 80-byte payload | Two successes: F16 and BF16 |

The two original over-cap rank-two controls remain actual refusals. The earlier
two transpose-abs successors in `half-rank2` also remain required. Thus the
legacy adapter accounts for all twelve original guarded controls as ten
successes and two retained refusals, in addition to those earlier successors.

Successors preserve the original request bytes after normalizing only the
runtime-assigned handle. They compare physical and logical bytes with the locked
Torch oracle, require exact geometry, enforce fresh storage for abs and shared
storage/version for views, and check input preservation, release lifetime,
failed-prefix rollback, and stale-handle refusal. Original wire streams and
explicit original/observed/added frame counts remain available. The original
independent observers and their refusal expectations are unchanged in place.

## Eight additional full matrices

| Observer | Cases | Required controls and coverage |
| --- | ---: | --- |
| `direct-half-view` | 1,843 | 1,600 newly accepted Half cases, four exhaustive cases, 81 backward cases, 34 controls, two actual allocation controls |
| `half-view-arithmetic` | 844 | Square and reciprocal, four mutation controls, four allocation controls, twelve terminal transports |
| `half-view-unary` | 2,184 | Seven unary operations, six mutation controls, six allocation controls, nine terminal transports |
| `half-view-sqrt` | 422 | Two mutation controls, two allocation controls, six terminal transports |
| `half-view-abs` | 336 | All 72 actual predecessor cases, two mutation/allocation/budget controls, original other-dtype fallbacks |
| `half-sigmoid` | 916 | 970,686 elements, mathematical reference, complete encoding census, all 72 actual old refusals |
| `half-tanh` | 1,120 | 977,418 elements, mathematical reference, complete encoding census, all 72 actual old refusals |
| `half-exp` | 871 | 969,201 elements, mathematical reference, complete encoding census, all 72 actual old refusals |

These eight matrices contain 8,536 cases. Each activation must execute every one
of the 65,536 input encodings of both Half dtypes through the vector, scalar,
and 31-element tail paths. All eleven independent oracle provenance checks,
operation-specific numerical checks, ownership rules, allocation recovery,
bounded refusal controls, fallback routes, and terminal transport checks remain
in the full original observers.

`replay.py` adapts only complete shared-source admission and the required number
of native objects. For arithmetic and sqrt, the subordinate artifact-admission
helper also has its own complete inverse. No original component file is edited.
The original abs predecessor and the common original sigmoid/tanh/exp
predecessor are rebuilt and exercised; independently qualified result files do
not substitute for those executions.

## Reproduce

Prepare fixed858 with the repository's fixed-toolchain preparation flow and
install the locked CPU Torch oracle with its installation report. Then use a
fresh output directory outside the checkout:

```sh
python3 -I -S -B tools/current_runtime/native_view_integration/ci.py \
  --prepared-runtime /tmp/heptatorch-20261207-fixed858 \
  --oracle-python /tmp/heptatorch-20261207-oracle/bin/python \
  --install-report /tmp/heptatorch-20261207-pytorch-install.json \
  --output /workspace/scratch/6888e8c96ac8/run-view89827 \
  --jobs 1
```

`--observer-output` can place complete observer streams in a separate fresh
directory. `--oracle-lock` accepts a shared advisory lock when other qualification
jobs use the same Torch resource budget. Separate output filesystems require
512 MiB native and 2 GiB observer headroom at entry; a shared filesystem requires
their combined 2.5 GiB. Before every child starts, a fresh capacity observation
requires 64 MiB native and 128 MiB observer headroom (or 192 MiB combined). These
observations are retained in `storage-preflight.json` and per-stage
`*.storage.json` receipts. They do not reserve space against unrelated concurrent
writers. The coordinator also reserves a terminal failure receipt before
building. Two candidates are built from fresh source partitions;
their complete source, all seventeen objects, and linked executable must match.
Inputs and final native artifacts are rehashed after all observers finish.

The oracle Python argument preserves its absolute virtual-environment entry
path; it does not resolve the `bin/python` symlink to the system interpreter.
Before source controls or cold builds, an actual subprocess checks that
`sys.prefix` differs from `sys.base_prefix`, identifies the requested environment,
and imports Torch from that environment at version `2.15.0+cpu`. Its JSON and
process receipt are retained on both success and refusal. This early environment
check does not replace the eleven independent provenance checks in each complete
observer.

`run.json` is the aggregate 27-suite ledger. `inherited19.json` retains the full
nineteen-suite ledger and process receipts. Successful original19 qualification
is not copied from an earlier 885 execution. An interrupted or failed run remains
failed; a corrected run requires a fresh output directory.

## Complete shared-image qualification

The complete 27-observer run passed on two fresh 898-function cold builds,
each containing all seventeen native objects. Its source SHA256 is
`bfee021ec49bd3032845f04cf5d89176160e9c7b38904bb9520b1b2fbaedbc23`
and its ELF SHA256 is
`5edafda30043f1b9277d7eb5e6e9d3084a08ae8ce170c2d646a1d50df063ea8b`.
All nineteen inherited observers and all eight additional observers ran against
that same new image. All seventeen source rejection controls, all 27 observer
adapter inverses, and the complete inherited coordinator inverse passed. The
original 59,810 inherited-frame denominator is unchanged; the observed 59,832
frames include only the already specified 22-frame reciprocal-successor delta.
The eight additional complete matrices contain 8,536 cases, including each
activation's six complete encoding censuses and independent mathematical checks.
Actual old executables still execute their required predecessor controls.

The [execution receipt](execution.json) records `SCOPED_PASS`,
`original19_qualification_pending=false` and `full_candidate_qualified=true`.
This qualification covers exactly the 27 declared finite matrices. It retains
`canonical_credit=false` and `full_pytorch_rewrite_complete=false`; it does not
close the complete PyTorch declarations or system contracts.

The [complete archive](evidence/qualified-20261207-4686/manifest.json) contains
all 3,251 files of the execution, totaling 684,142,096 uncompressed bytes: both
cold builds, every actual predecessor, full observer streams and receipts,
fixed inputs, and executed source snapshots. Five XZ parts total 34,105,796
bytes with SHA256
`864ca45d3c85ec7a6d388440a6231261dc11e372e4f6aa6f37863255bc427d88`.
Every member's bytes, length and mode were read back by the archive verifier.
Repeat that integrity check without extracting or executing contents:

```sh
python3 -I -S -B tools/current_runtime/native_integration/archive.py --verify \
  tools/current_runtime/native_view_integration/evidence/qualified-20261207-4686
```

### Earlier failed executions remain failed

The first full attempt failed because its coordinator resolved the requested
virtual environment's Python entry to the system interpreter. A second attempt
passed fifteen inherited observers but ran out of space while executing Half
square, reciprocal, sqrt and empty-F32-view. Its four local failure writers also
ran out of space, leaving zero-length JSON files. The original stderr, raw
partial streams and outer durable failure are preserved in the
[complete failed-attempt archive](evidence/enospc-20261207-4686/manifest.json).
Its archive readback pass does not change its execution status of `FAIL`.

The successful new run retains the virtual-environment entry, checks the
environment before building, applies the storage headroom checks above, and
uses a separate observer filesystem. It reruns all 27 suites from two fresh
cold builds; no earlier component pass or partial attempt supplies qualification
credit to this result.

### Raw request review for subsequent unary integration

A separate read-only review of all 142 candidate-image sessions parsed 359,276
actual request/response frames. All 8,439 queried unary calls had either a
proved type or an explicit invalid-zero-handle refusal; there were no parse
errors, type conflicts or unresolved valid types. It found two actual Bool/I64
reciprocal refusals in `half-rounding/regression-native`, at frames 39 and 65.
The corresponding predecessor requests and status-7 responses are retained.
Any later integral-reciprocal integration must give those original requests
explicit successful successors while preserving the other regressions and
their handle-generation history. The old matrices contain no operation-13
request. The review script and full report are retained as additional receipts
inside the complete archive; this review is separate from numerical execution.
