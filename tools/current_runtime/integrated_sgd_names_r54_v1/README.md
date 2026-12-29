# Named SGD parameters and checkpoint metadata

This increment implements named parameter iterables, explicit `param_names`,
group naming consistency, and checkpoint name inheritance for the two selected
R53 Python clients. Numerical updates and momentum tensors remain in the HIA
process. The canonical client also receives the complete existing primary SGD
implementation, including its native stateful update path. Its complete Adam
source remains byte-identical.

The fixed native comparison passed on image
`b7c2cf460eacb4fdfdcc75809bb54c5baf2a268bb0eba57a14f989700c9818b6`:

| Population | Primary client | Canonical client |
| --- | ---: | ---: |
| Original named-SGD baseline | 4 / 56 | 4 / 56 |
| Named-SGD increment | 56 / 56 | 56 / 56 |
| Unchanged original SGD lifecycle regression | 26 / 26 | 26 / 26 |

All 276 native processes exited cleanly. All 12,892 request/response frame
pairs were reread in full. The original baseline failures, every case result,
all transport bytes, and all controller stdout/stderr remain in the complete
evidence archive. The same fixed expectations were used before and after.

## Behavior

Named tuples provide names through their first field and native parameters
through their second. Tuple-derived names override explicit group names.
Names may be repeated or non-string metadata, as in the pinned upstream
implementation. A group cannot mix named tuples and unnamed parameters.
Constructor and `add_param_group` enforce consistency between groups.

Checkpoint loading remains positional: names never reorder parameters.
Saved names are copied into the loaded groups. When a saved group omits names,
the current group's names remain attached. Loading may produce mixed naming
presence across groups, matching the upstream load path; that path does not
reuse the constructor's naming restriction. A normal `state_dict` preserves
the upstream shallow sharing of the live name list.

## Source and reference custody

The complete upstream `optimizer.py`, `sgd.py`, and license are retained under
`upstream/` from PyTorch revision
`31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`. Both unmodified Python modules were
executed for all 56 reference scenarios on the explicitly identified existing
`torch 2.10.0+cpu` tensor backend, commit
`449b1768410104d3ed79d3bcfe4ba1d65c7f22c0`. This is a source-level optimizer
reference on that backend, not execution of a native wheel for the pinned
upstream revision. The full provenance is retained in the reference report.

`compose.py` starts from the complete 110-file source index
`6ca4eb49ca8245fd5a1c7c22095b808cc4e7f361f65095f22b6f5eae890515f5`.
It replaces four complete primary SGD methods, adds one complete helper,
and promotes the resulting complete SGD implementation to the canonical
client. Complete before/after client files and method bodies are retained.
The inverse restores every original file exactly; all 82 source/staging files
and all 14 original build limits are unchanged.

The resulting source index is
`5fd93123a50f0efb2c9aa6201c0fb1195960661552059e9f82d8bdfee79c6dee`.
This client increment uses the already recorded fresh R53 64-compiler/one-link
build. It does not claim another cold build, complete SOURCE admission, the
original 3,043-case qualification, or the full optimizer/PyTorch contract.

Run `compose.py --base BASE --output CANDIDATE` with Python `-I -S -B`.
`BASE` contains the exact original `candidate/` tree and `SOURCE_INDEX.json`.
Run `tests/integrated_sgd_names_r54_v1/qualify.py` with `--base BASE`,
`--candidate CANDIDATE`, `--native-build BUILD`, and a fresh `--output`.
The qualifier executes all original and updated populations and preserves
every result, including the expected nonzero baseline process exits.

## Continuous integration entry

`ci.py` accepts a restored R53 package and its complete fresh cold-build
record. It preserves the package index, stages the exact composition index
separately, and runs the unchanged composer and 276-process qualifier.
`make r54-sgd-test` uses this entry after `make r53-integrated-native`.

The R53 workflow runs it after the original cold build, machine readback and
842-case qualification, retaining every child record. Its 40-minute limit
and read-only repository permission remain. The entry was executed in full:
112/112 named cases and 52/52 original regressions passed; the original
8/112 baseline remains recorded. All 276 native processes and 12,892 frame
pairs were checked again. `evidence/ci-entry-v1/` retains the complete capture
records and entry checks. This local entry run performs no additional cold
build and is separate from the earlier successful R53 remote CI run.
