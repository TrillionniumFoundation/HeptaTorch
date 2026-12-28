# Tracked complex-source cast dispatch

This increment changes one complete HIA function,
`cast_public_to_copy_r48_v1`. It routes tracked, grad-enabled C64/C128 sources to
the existing complex-aware normalization conversion path when the target is also
C64/C128, rank is at most four, and memory-format mode is 0 or 1. It adds ten
instructions and no blocks, functions, calls, imports, or exports.

The whole function preimage is 9,778 bytes / SHA-256
`e35fae10c2a93750f876a6b2a16cff4f090a3ade39cb24f48b1531fc9ad80e88`.
The complete replacement is 10,430 bytes / SHA-256
`a2d2255eb00e495d55ff5142648854f14126990773d7d303100e8ea2367f0bac`.
`PATCH_SPEC.json` contains both whole bodies, the reversible exact edit, and
whole-owner bindings for the complete `r51-flags` parent.

## Observed failure and scope

The expanded native diagnostic uses four C64/C128 source/target pairs, ranks
0/1/2/4, and direct or two-cast chains. On the actual unified `f3719a42...` image,
all 32 cases failed at public `.to` with opcode 108 / status 5. Source tensor
exports preserved both complex lanes in all 32 cases; every Owner audit and
cleanup passed. The earlier cross-dtype-only failures remain recorded in
`alpha_complex_retained_source_r47_v1` and are not relabeled as passes.

The exact HIA rejection path is:

1. The previous dispatcher does not select complex sources.
2. `to_copy_tensor` dispatches these extended dtypes to `half_cast_admit`.
3. Its tracked branch only accepts its separately constrained half-to-integer
   case. A tracked C64/C128 source reaches `terror(5)` before graph validation,
   allocation, or numeric conversion.

`trace_rejection.py` executes those three complete HIA function bodies under
explicit synthetic descriptor reads, records all calls, and binds 17 relevant
full function bodies. This is attribution of the early dispatch rejection; it
does not simulate native Owner acceptance.

The replacement passes through the existing `to_view_refresh`, full
`normalization_cast_graph_r46_v1`, local/header/metadata/Owner checks, allocation,
layout, two-lane conversion, and graph recording. None of those functions is
changed by this patch. The source/target restrictions, requires-grad flag,
grad-mode flag, rank bound, and mode bound remain independently testable.
No broad validator is weakened to make a new source dtype pass.

## Bounded model and source gate

`MODEL.py` executes both complete dispatcher bodies with the frozen original
HIA instruction interpreter in `FROZEN_VM.py`. It checks 29,800 states: 32 new
routes and 29,768 unchanged complete prior results. Every preallocation call
trace is identical before/after; the new instructions introduce no calls or
writes. Ten mutation controls cover both source bounds, target type and upper
bound, requires-grad, grad mode, rank, format mode, valid descriptor, and the
presence of the new route. Numeric kernels and native Owner acceptance are
explicitly outside this model.

`SOURCE.py` derives from the existing complete source controller. Its exact,
reversible adaptation is recorded in `CONTROLLER_ADAPTER.json`: this is a new
one-function gate with a new model, parent binding, count delta, and report
labels. The common helpers, builder, original SSA checker/profile, and declaration
checker remain unchanged and pinned. `FIXED_INPUTS.json` pins every support
file. The gate verifies all 110 actual parent files, all 4,455 function signatures,
the other 4,454 unchanged function bodies, 64 units, all 14 original limits,
the complete module DAG, all imports/exports, full SSA up to slot 2047, and all
4,483 unit function instances. The complete 110-file inverse must recover exact
parent bytes, and all 28 clients remain unchanged.

The frozen parent index is 33,376 bytes / SHA-256
`b722ee00b3858f13ef2eeae33896561d4c77ad6784897a7b3c02a430f38670d9`.
It is the integrated `r51-flags` source with 64 units and the original 14 limits.
An initial gate correctly rejected 28 generated Python bytecode-cache files in
the supplied client trees. `copy_parent.py` creates a fresh assembly from all
110 pinned files, validates every source byte, and records the excluded cache
files. It accepts no other unexpected file type and does not modify the input.
The exact-membership source gate itself is unchanged.

## Reproduce

```sh
python3 -I -S -B tools/current_runtime/complex_source_cast_r49_v1/copy_parent.py \
  --assembly /absolute/path/to/r51-flags/candidate \
  --index /absolute/path/to/r51-flags/STATIC_SOURCE_INDEX.json \
  --output /absolute/path/to/fresh-clean-parent
python3 -I -S -B tools/current_runtime/complex_source_cast_r49_v1/SOURCE.py \
  --base-assembly /absolute/path/to/fresh-clean-parent/candidate \
  --base-index /absolute/path/to/r51-flags/STATIC_SOURCE_INDEX.json \
  --output /absolute/path/to/fresh-complex-source
```

`probe_native.py` tests the actual image with exact representable complex values,
forward output bytes, retained nonleaf gradients, leaf gradients, two backward
passes, graph retention, metadata, releases, and Owner audits. A successful
32-case run has 80 forward-byte checks and 160 gradient-byte checks. Its output
pins the actual image and all 14 client files. The separate original 224, 318,
and 3043 populations retain their original identities and are not assigned this
probe's results.

## Recorded source result

The complete source gate passed on the clean exact parent in 87.578 seconds,
with a 180-second supervisor wall limit and 2-GiB address-space limit, exit 0,
and empty stderr. The final source has 4,455 functions, 44,250 blocks, 210,702
instructions, 25,010 external calls, and 64 units. The index is 34,287 bytes /
SHA-256 `6cbb66c834216bc19e3be31429c1c15bdb7f55ff67767ea8a9ca41807cb307db`.
All complete source, model, ABI/DAG, resource, declaration, SSA, and inverse
gates passed; this is a source-only result.

The evidence includes the actual source report/process/index, the correctly
rejected cache-containing attempt, the exact clean-parent projection, and the
complete early-rejection attribution. `SOURCE_PROOFS.tar.xz` preserves the
bounded-model, function-binding, and ABI/DAG proofs with indexed member hashes
and a full archive readback. The large full-source inverse, SSA, and declaration
proof hashes are recorded; those proofs regenerate through `SOURCE.py` and are
not embedded in the small archive.

The pre-change diagnostic was also rerun with both complete client snapshots
from this candidate: each remained 0/32 at `.to` / status 5, with 32 successful
source-byte checks and 32 successful Owner audits. `NATIVE_BEFORE.tar.xz`
retains the preliminary run and both matching-client baseline runs, including
all native request/response frames, reports, process records, stdout, and
stderr. Its member index was checked by reading the whole archive back.

## Actual cold build and native result

The candidate was cold-built with the original 64 units and all 14 limits.
All 64 compiler processes and the linker exited 0; no object was reused. The
actual image is 16,723,968 bytes, leaving 53,248 bytes below the image limit,
SHA-256 `dcc3ebf79007a7625d6bd3774baa77b93b5a28bbd798e787efe806190914e0ab`.
`COLD_BUILD.tar.xz` preserves the original build report and all 65 stderr files.
Its index records complete readback of all 65 actual process inputs and outputs,
including all objects, the linker request, and the image. It also checks the
build's exact source and manifest bindings against this source index.

| Exact native population | Before, `f3719a42...` | After, `dcc3ebf7...` |
| --- | ---: | ---: |
| `client14`, same complete client files | 0/32, opcode 108 / status 5 | 32/32 |
| `canonical-client14`, same complete client files | 0/32, opcode 108 / status 5 | 32/32 |

Each successful client run checked 80 forward byte strings and 160 gradient byte
strings, including both complex lanes, same-type copies, cross-type copies,
retained middle/output nodes, source gradients, and accumulation across two
backward calls. All 32 cleanup-phase Owner audits passed per client, with no
release or close error. The two actual processes exited 0 in approximately
10.4 and 9.8 seconds. `NATIVE_AFTER.tar.xz` retains both complete executions,
including every native request/response frame, with full member readback.

This closes the measured dense-leaf/cast-chain C64/C128 dispatch and retained
backward population on this exact image. These cleanup-phase audits do not
qualify auditing a still-live graph; that remains a separate check. The source,
build, and native report files retain their original stage-specific statuses.
