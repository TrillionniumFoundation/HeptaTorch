# Current2154 native AD gates

The fixed profile contains 2154 functions and39 native units. Source SHA-256:
`96b2c9b1eaf1ec93d686dda4ec409fafd99310e3d5372c5b5e455c3ea88f2fd9`.
ELF SHA-256:
`82de1da5493849ae5393a536727619cd039268a60192a6746fb9388a29654b93`.
The 8,245,248-byte executable remains inside the original8 MiB admission limit.

`local-observation.json` records **128 actual native children and3,246 frames**.
All selected gates passed. `local-capture-manifests.json` contains every complete
selected capture-file identity. The complete qualification report is preserved
in `local-qualification.json.gz`. No new local Torch process was run.

| Gate | Actual denominator | Reference / expectation |
| --- | --- | --- |
| Original218 | 44 children; 736 frames; 2,554 Owner reads; 688 snapshots | 30 reverified historical fixed-Torch records and original native controls |
| Original branching | 12 cases; 84 backwards; 798 frames; 108 transactional rollbacks | Original exact dyadic model; optional fresh Torch path retained |
| Original IEEE | 52 cases; 208 backwards; 952 frames | Original raw16 model; all65,536 patterns for each dtype/opcode pair |
| Mixed independent leaves | 12 children; 404 frames; 1,336 Owner reads; 338 full ownership audits | Full historical A snapshots plus independently specified B data |
| Shared leaf | 8 children; 356 frames; 1,012 Owner reads; 196 full audits | Exact dyadic values, raw IEEE words and physical ownership invariants |
| Original raw replay | 44 full replays; 734 unique Owners; 32,155,104 rollback bytes | Unchanged original complete capture predicate |

Pure replay reads the44 captured children; it is not counted as new native
execution. Archived Torch observations remain historical. Native/model results
are not described as fresh Torch differential results.

## Preserved original predicates

`binding.py` adapts the pinned complete36-unit artifact reader through six
explicit count edits and proves a full source inverse. It binds all39 units,
40 compiler/linker processes and123 artifacts, the complete serialized link
request, fixed tools, source, ELF, physical files and process streams.

`chain44.py` changes only the fixed image profile and complete artifact binder
of the frozen native coordinator. Its entire original source is recovered by
the declared inverse. Numerical, Owner, lifecycle, rollback, population and
checkpoint predicates remain unchanged.

`replay.py` selects2154/39 units/123 artifacts in the frozen replay coordinator.
That coordinator still applies its complete inverse to the original replay
source. All per-case raw records, actual Owner bytes, ownership tables,
lifetime comparisons and complete populations are checked unchanged.

Branching and IEEE scripts are invoked directly from their original directories.
Their optional actual-Torch mode still fails if the pinned interpreter/reference
cannot run; it does not substitute the mathematical model.

## Executed interoperability boundaries

`mixed.py` interleaves the original A shared-parent Add, empty-chain and
empty-fanin recipes with B220/B221 for both dtypes. It checks all17 historical
A snapshot fields and alias/version relations while B executes. Every checkpoint
also audits the combined descriptor population, geometry associations, all
eight ownership tables, all Storage/Version/graph/ViewInfo/gradient counts and
every word of221 chain metadata. Twelve late-error transactions execute A and
B commands before failing and must restore the entire original Owner.

`shared.py` uses one actual leaf with A and B views. Both finite execution
orders produce the independently specified common gradient. Both getters
identify the same real gradient; clear/rebind through either entry preserves
old public gradients. The checker binds an IEEE gradient through B, verifies
A's refusal, releases the B graph, clears the IEEE binding and resumes A
backward through a private leaf. Every acquired public retain is released.

| Operation | Exact inherited behavior checked |
| --- | --- |
|217 getter of already-public gradient | Acquires one public retain; exactly its encoded8-byte descriptor word changes |
|220/221 getter of already-public gradient | Same handle and byte-identical Owner |
|218 backward into a bound IEEE gradient | Status9 and complete rollback |
|218 backward with tagged221 root | Status9 and complete rollback |
|221 backward with untagged218 root | Status7 and complete rollback |
|211 release of tagged221 root | Status9 and complete rollback; valid release uses221 |
|Late invalid command after successful A+B backwards | Status7 and complete rollback |

These contracts belong to unchanged HIA bodies. The tests preserve their
differences and do not claim arbitrary cross-family root interoperability.

## Reproduce

First run `tools/current_runtime/dual_autograd_v1/build.py` as documented in
that directory. All evidence output directories must be new.

```sh
python3 -I -S -B tests/dual_autograd_v1/chain44.py \
  --profile dual2154 --build build/dual-autograd2154-v1/native \
  --output /new/evidence/chain44
python3 -I -S -B tests/typed_backward_branching_v1/run.py \
  --binary build/dual-autograd2154-v1/native/heptatorch --output /new/evidence/branch12
python3 -I -S -B tests/typed_backward_ieee_v1/run.py \
  --binary build/dual-autograd2154-v1/native/heptatorch --output /new/evidence/ieee52
python3 -I -S -B tests/dual_autograd_v1/mixed.py \
  --profile dual2154 --build build/dual-autograd2154-v1/native --output /new/evidence/mixed12
python3 -I -S -B tests/dual_autograd_v1/shared.py \
  --profile dual2154 --build build/dual-autograd2154-v1/native --output /new/evidence/shared8
```

Compute the SHA-256 of the **new** `chain44/report.json`, then bind that exact
external pin in replay:

```sh
python3 -I -S -B tests/dual_autograd_v1/replay.py \
  --profile dual2154 --build build/dual-autograd2154-v1/native \
  --native /new/evidence/chain44 --native-report-sha256 EXACT_NEW_REPORT_SHA256 \
  --output /new/evidence/replay
python3 -I -S -B tests/dual_autograd_v1/qualify.py \
  --profile dual2154 --build build/dual-autograd2154-v1/native \
  --chain44 /new/evidence/chain44 --branch12 /new/evidence/branch12 \
  --ieee52 /new/evidence/ieee52 --mixed12 /new/evidence/mixed12 \
  --shared8 /new/evidence/shared8 --replay /new/evidence/replay \
  --output /new/evidence/qualification
```

The read-only collector recomposes the whole source, verifies complete parent,
donor and common2019 inverses, rebinds every current build artifact and gate
input/physical identity, reads every selected capture file, then rechecks all
file populations. It writes complete capture manifests, a full report and a
compact summary. Missing or partial runs cannot produce PASS.

## Local checker development and limits

Earlier development captures remain in the ignored build directory. They
exposed incorrect assumptions in the new checker: treating217 getter as
read-only, using status7 for A semantic-domain refusal, and attempting211
release on a tagged221 root. The final checker enforces the exact inherited
public-retain, status9 and221-release contracts. The HIA source/ELF did not
change during those corrections. Only the complete `shared8-v5` run enters
the local qualification; partial/failed runs do not enter its denominators.

The concurrent `unified_autograd_v1` instead isolates session families. This
package demonstrates the listed mixed subset and does not claim exhaustive
global validator equivalence. General DAGs, higher-order AD, arbitrary mixed
roots, broader shapes/dtypes and a complete PyTorch replacement remain outside
scope. Original2019/F32/Live32 regression qualification is not transferred to
this image. All original frozen gates remain unchanged on disk.

The newer isolated-family empty-query fix in commit
`5f7ecc23cfec3450ba2c5c2f568c8d72e6409d30` changes selector persistence;
2154 has no such selector. Its corrected2166/2185 observations are not
included in this qualification. This package's empty-gradient reads after
clear are checked directly for byte-identical Owner state, while arbitrary
session-family equivalence remains outside its demonstrated scope.
