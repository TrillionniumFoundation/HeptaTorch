# Complete3485 entry parameter repair

This source-only layer derives `bf03720529a4afca0dc18f7294f4b60e8335ec8c4c4ba3c87697a0dab3f262e8` (11,582,524 bytes) from the complete final parent `8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f` (11,582,508 bytes). The change is sixteen bytes overall.

Eight FE functions acquired new entry blocks in the earlier source repair. Their function headers retained the old formal names. The fixed native parser assigns signature names the first value slots, and requires each entry parameter to have the corresponding signature slot and type. Matching arity and types alone did not satisfy that requirement. The earlier Python source gates did not enforce this additional entry-name relationship.

## Exact change

Only the parameter-name spelling in the first `fn` header of these eight complete functions changes:

- `f64ad_geometry`
- `halfmmad2962_previous_tensor_row_release`
- `halfmmad2962_previous_dtype_original_graph_node_release`
- `halfscalar2975_previous_tensor_row_release`
- `halfscalar2975_previous_dtype_original_graph_node_release`
- `ranknmmad3128_gc_selected`
- `f64binaryad_previous_dtype_original_graph_node_release`
- `f64binaryad_previous_tensor_row_release`

Each header now uses the existing entry block's names in the same positions. The function names, argument count, ordered types, return types, effects, entry labels, every block byte and every instruction and call remain unchanged. All other 3,477 complete functions remain byte-for-byte identical. The full 3,485-function order remains identical. The inverse restores the complete old 8c029 source, including every old header, and compares all original bytes.

The original parent remains a distinct source identity. Its existing source reports and failed native attempt remain valid records of that identity. This layer grants no numerical result and does not declare the uncompilable parent a working native equivalent.

## Actual verification

The complete source CLI actually exited 0 in 14.3776 seconds under CPython 3.12.16, `-I -S -B`, active assertions, one CPU, a 120-second CPU limit, 4 GiB address-space limit and 180-second wall deadline. Its complete stdout was 391 bytes, stderr was empty, and both streams reached EOF.

The new uniform gate checks every one of the 3,485 function headers against its actual entry block. It does not special-case the eight repaired functions. The unchanged original factory `original_static_gates`, through the unchanged full `static_gates.py` wrapper, then checks every complete function with the original SSA checker, dense parser, call arity/DAG checker and SSA slot checker. The original sixteen-parameter and highest-slot 2,047 limits stay active.

The independent controls CLI actually exited 0 in 36.3673 seconds. It repeated a full forward transform, a full inverse and the complete entry census, and required 28 refusals. These include reverting each repaired header individually, changing a previously untouched function's formal name, reordered names, changed types, changed arity, duplicate names or entry blocks, a missing entry, omitted or duplicate whole functions, extra top-level bytes, truncated source, changed block instructions, a substituted original checker, symbolic links, shared input inodes and changed bound inputs.

The archive preserves the complete two real process requests, source versions, streams, terminals, all output reports, both whole sources, both source gzip files and the complete per-function provenance. A negative-control symbolic link is represented by explicit metadata; it is never followed or recreated during archive inspection.

## Original constraint sources

The package retains the complete fixed source files, with SHA256 and Git blob checks:

- `TrillionniumFoundation/Hepta@f33d8da316de8fdf27b504371f1a5310997ff548`, `tools/generate_hia_selfhost.py`: the complete `parse_params` function checks the signature slot and the entry slot/type.
- The same fixed Hepta commit, `tools/hia_selfhost_names.py`: the exact-name table allocates sequential value slots and reuses the slot for a matching name.
- `TrillionniumFoundation/HeptaTorch@0eed51343a919fdf15775ef25a3b4135dfda0519`, `tools/stack_budget/adapt.py`: the stack adaptation explicitly verifies that all existing function ASTs except its two declared output-interface adaptations remain unchanged.

These are full source inputs, not extracted replacement implementations. The producer does not execute or rebuild the native compiler. The separately supervised native diagnosis and subsequent complete cold builds have their own receipts.

## Interfaces

`source_paths()` returns the complete eleven-file producer closure: `source.py`, `inputs.json`, the six unchanged source-checking files and the three complete native-contract source files. `controls.py` is a separate verification CLI.

`transform(parent, bind=None)` accepts the complete parent bytes and returns `(candidate_bytes, proof)`. It checks the eight exact edits, every unchanged function, the whole inverse, all entry bindings and all fixed dependency bytes. Its proof explicitly says that the original static gate pipeline has not yet been run.

`inverse(candidate, bind=None)` accepts the complete repaired source bytes and returns `(complete_parent_bytes, inverse_proof)`. It never substitutes a selected historical alias for the actual whole parent.

`prove(parent, candidate, bind=None)` repeats the full transform and inverse against those exact bytes, then actually executes all original static gates. The optional `bind` callable uses the existing `bind(path, expected_sha256=None)` interface; the producer independently checks the whole physical bytes and identities too.

`check_entry_parameters(raw)` applies the uniform entry-name/type rule to all 3,485 complete functions. It is an additional front-end prerequisite and does not replace any original checker.

```sh
python3.12 -I -S -B tools/current_runtime/f64_factory3485_entry_parameters_v1/source.py --parent /absolute/complete-old8c029.hepta --output /absolute/fresh-source-output
python3.12 -I -S -B tools/current_runtime/f64_factory3485_entry_parameters_v1/controls.py --parent /absolute/complete-old8c029.hepta --candidate /absolute/fresh-source-output/aggregate.hepta --output /absolute/fresh-control-output
```

The source CLI emits `parent8c029.hepta`, `aggregate.hepta`, both full gzip copies, `entry-parameters.json`, `function-provenance.json` and `report.json`. The `units: 30` field identifies the expected downstream partition; this CLI does not emit compilation units. The complete source consumer must independently regenerate and check the full partition before any new cold build.

No original source gate, numerical test, Owner predicate, case population, resource recipe, timeout or runtime default is modified. Native compilation, both cold builds, original33, all35, F64 and the complete fixed reference environment remain separate required stages for this new source identity.

