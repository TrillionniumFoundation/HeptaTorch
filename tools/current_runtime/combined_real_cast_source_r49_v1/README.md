# Combined alpha-capacity, complex-retained, and real low-cast source

This package layers the two exact HIA function replacements from
`real_source_low_cast_r47_v1` onto the complete 110-file output of
`alpha_complex_retained_source_r47_v1`. It retains the original 64 compilation
units, all 14 resource limits, the module DAG, every import/export and function
signature, and the native SSA bound of 2047. All 28 Python client files remain
byte-identical to the parent.

The parent index is frozen in `PARENT_SOURCE_INDEX.json` (33,861 bytes,
SHA-256 `db418a5574f587c94038f0ce157a437555e0e991ff8161563c6f1e12ffa45282`).
This is the combined alpha/complex source; the 272-function capacity pass is not
rerun by this package.

## Exact increment

| Function | Owning unit | Change |
| --- | --- | --- |
| `cast_public_to_copy_r48_v1` | `normalization_cast_forward_r46_v1.hepta` | Routes the existing tracked, grad-enabled, rank-at-most-four F32/F64 conversion subset into the existing floating conversion implementation. |
| `normalization_cast_real_gradient_layout_r47_v1` | `normalization_cast_high_r46_v1.hepta` | Uses the existing complex-component layout decision for the corresponding low-rank real parents while preserving the original half/BF16 layout trace. |

Both complete before/after function bodies and every exact edit are identical to
those in the original low-cast proposal. `PATCH_SPEC.json` changes only its parent
binding, owner-file endpoint hashes, schema, and original-spec provenance. There
are no new functions or imports. The other 4,453 function bodies are checked
byte-for-byte against this combined parent, which preserves the previously
applied capacity and retained-gradient bodies.

| Source | Functions | Blocks | Instructions | External calls | Units |
| --- | ---: | ---: | ---: | ---: | ---: |
| Alpha + complex parent | 4,455 | 44,236 | 210,532 | 24,988 | 64 |
| This candidate | 4,455 | 44,238 | 210,555 | 24,992 | 64 |
| Exact delta | 0 | +2 | +23 | +4 | 0 |

Only the aggregate runtime, manifest, and two owning unit files change. The
complete forward/inverse proof restores all 82 source files and all 28 client
files to their exact parent bytes. The native image and the original 224-case
low-rank qualification require execution on this new candidate; this source
package assigns neither from an earlier image.

## Controller and proof chain

`SOURCE.py` pins the original source controller, its support files, the new
complete parent index, and the local patch/adapter files. It accepts relocated
absolute file locators in a supplied parent index; every other index field must
match the frozen index exactly. The original stage then binds all 110 actual
files below the explicit `--base-assembly` to the frozen content hashes.

`ADAPTER.json` lists seven exact, reversible edits to the original source
controller: the parent index pin, parent schema, output schema labels, candidate
name, success/failure labels, and an error label. The complete original and
adapted controllers are pinned, and applying the inverse must recover the whole
original controller. The output retains the resulting controller bundle for
inspection. This is an explicitly adapted controller, not a claim of unchanged
controller bytes.

The original `MODEL.py`, `NATIVE_SSA_CAPACITY_GUARD.py`, `SSA_CHECK.original.py`,
`SSA_DECLARATION_UNIQUENESS.py`, `SSA_PROFILE.json`, and common source utilities
remain unchanged. The adapted original stage executes:

- Complete parent/candidate source validation with the original builder and
  unchanged 64-unit resource checks.
- Exact two-function forward/inverse edits and whole-owner endpoint checks.
- Unchanged 64-unit ABI, ownership, imports, exports, and module dependencies.
- Full parent and candidate native SSA scans, plus complete declaration
  uniqueness over 4,455 aggregate functions and 4,483 unit function instances.
- The original bounded routing/layout model: 13,860 dispatch states, including
  216 new dispatch states; 1,920 layout states; 1,116 rejection states; and all
  nine mutation controls.
- Complete 110-file forward/inverse, actual output readback, and unchanged-input
  checks. Numeric conversion and native Owner execution are separate stages.

The outer controller additionally requires the exact final totals above,
rechecks all 110 candidate members, and writes explicit locator-projection and
controller-adapter proofs. `test_source.py` covers three accepted inputs and ten
rejected mutations of hashes, counts, limits, membership, locator form,
provenance, JSON uniqueness, or controller/adapter bytes.

## Reproduce

Use the complete parent assembly produced by `alpha_complex_retained_source_r47_v1`
and a fresh, separate output directory. The parent may be relocated; its bytes
must match the frozen index.

```sh
python3 -I -S -B tools/current_runtime/combined_real_cast_source_r49_v1/test_source.py
python3 -I -S -B tools/current_runtime/combined_real_cast_source_r49_v1/SOURCE.py \
  --base-assembly /absolute/path/to/alpha-complex/candidate \
  --base-index /absolute/path/to/alpha-complex/STATIC_SOURCE_INDEX.json \
  --output /absolute/path/to/fresh-combined-real-cast
```

The final source assembly is `<output>/source/candidate`, and its complete index
is `<output>/source/STATIC_SOURCE_INDEX.json`. The outer and inner `REPORT.json`
and `HANDOFF.json` record distinct statuses and source bindings. Full inverse,
SSA, declaration, ABI/DAG, model, and function-binding proofs reside in
`<output>/source/`.

This route keeps 64 units. A separate high-rank candidate using a different unit
layout has no qualification effect here. The original low-cast proposal's
remaining high-rank population also remains outside this two-function increment.

## Recorded execution

The complete source gate ran successfully on the current executor in
32.623 seconds with a 180-second supervisor wall limit and a 2-GiB address-space
limit. Both controller statuses passed; the process exited 0 and stderr was
empty. This records the actual executor and imposed process limits without
inheriting an earlier host or cgroup identity.

The resulting source index is 35,193 bytes, SHA-256
`de3cb0b3a9cd10fb34d9fbf4f18d6f05266a35651bb007b5b4839e3f50e74590`.
The complete original model also passed: 216 new and 13,644 preserved dispatch
states, 440 new real-parent layout-copy states, and 960 unchanged complete
half/BF16 layout traces. Both complete native-SSA scans reached at most 2047.
The standalone portable-boundary controls passed again during evidence capture.

`evidence/SOURCE_PROCESS.json`, `SOURCE_REPORT.json`,
`ORIGINAL_STAGE_REPORT.json`, and `STATIC_SOURCE_INDEX.json` preserve the actual
execution, input bindings, source totals, and candidate identity.
`SOURCE_PROOFS.tar.xz` contains the actual adapter, locator, bounded-model,
function-binding, and original ABI/DAG proofs; its index pins every archived
member and records a complete readback. The large full-source inverse, complete
SSA, and declaration proofs were generated and validated in that execution.
Their exact hashes remain recorded, and the source entry regenerates them;
their bytes are not embedded in this small evidence archive.

No compiler or native process ran inside this source gate. Cold-build and native
qualification remain unset in this package, including any later candidate that
layers additional high-rank changes onto this source.
