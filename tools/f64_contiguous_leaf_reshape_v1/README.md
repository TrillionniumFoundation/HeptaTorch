# Contiguous tracked-F64 reshape candidate

This isolated HIA increment adds native reshape for contiguous F64 owning leaf
or clone parents admitted by the existing F64 view-gradient machinery. Parent
and output rank remain 0..4, and the existing parent limit remains 256 elements.
Scalar and empty reshapes are included. This directory changes no default image,
full acceptance flag, or existing source33/original35 qualification.

The old dispatcher permits F64 opcode 113 only when `requires_grad == 0`.
Simply removing that check is insufficient: the generic alias allocator calls
`typed_descriptor` with F64, `requires_grad=1`, and `own=0`, which the existing
F64 descriptor wrapper also rejects with status 7.

The patch changes exactly two existing function bodies and adds one helper:

- `to_command` admits the already validated, contiguous tracked-F64 parent subset.
- `shape_alias` dispatches that subset to `f64reshape_alias_v1`.
- The helper allocates an untracked alias descriptor, binds the parent's storage
  and version, copies the already inferred strides, enables gradient metadata,
  records existing operation 44, retains the root, and validates the result with
  `f64permview_valid_v1`. Backward uses the existing F64 view scatter implementation.

All other function bodies are byte-identical. Dimension inference, element count
validation, and reshape stride calculation remain in the existing native path.
Only compilation units `scan3920v1_26` and `scan3920v1_27` change. The complete
31-unit partition and all 14 build limits remain in force.

`native-source.patch` is the readable function-level diff. The before/after body
files and helper are complete. `materialize.py` requires the exact original
manifest and source, creates a new directory, verifies the full body inverse,
and reconstructs all 33 source/manifest files to the exact candidate hashes.

After restoring the report archive, run:

```sh
python -I -S -B tools/f64_contiguous_leaf_reshape_v1/materialize.py \
  --basis RESTORED/frozen/original-paths/var/tmp/HeptaTorch-root-original35-NG-direct-v1/actual-v1/candidate/tools/current_runtime/source \
  --output NEW_SOURCE_DIRECTORY
```

The archive contains the exact builder, compiler, linker, inspector, all source,
31 compiled objects, link request, executable, process streams, and test traces.
The builder remains SHA-256
`7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46`.
Materialization is source reproduction only; it does not transfer qualification.

The focused suite remains **19 PASS / 1 FAIL**: releasing a clone that has a live
tracked view returns status 9. The old fixed image has the same refusal through
its pre-existing `as_strided` path. The test has not been removed or changed to
accept that refusal. Unsupported derived/view/noncontiguous parents and parents
above 256 elements remain outside this increment's admitted subset.
