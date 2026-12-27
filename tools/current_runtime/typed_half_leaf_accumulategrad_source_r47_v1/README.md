# Typed half leaf census: owned AccumulateGrad holder

This source increment accepts the canonical scalar F32 kind 63325 holder created by the existing owned graph API when it holds a tracked float16 or bfloat16 leaf. It preserves the old kind 17 copy and kind 44 view blocks. The holder is checked against its complete descriptor, current Owner slot generations, birth order, one enabled parent edge, separate private data and scratch Storage, private hold, Version and incoming-reference count before adding one leaf edge.

## Materialize

```sh
/usr/bin/python3 -I -S -B \\
  tools/current_runtime/typed_half_leaf_accumulategrad_source_r47_v1/materialize.py \\
  --base-assembly /absolute/capacity/candidate \\
  --base-index /absolute/capacity/STATIC_SOURCE_INDEX.json \\
  --output /absolute/fresh/output
```

The input is the full capacity source51eb assembly: source82, client14 and canonical-client14. Every one of its 110 complete files must have the recorded length and SHA256. The source index may use new absolute file paths and explicit parent-index locators, as the completed CI15 run does. The original index is retained unchanged; PORTABLE_INDEX_BINDING.json records every locator projection. All non-locator fields remain exact, including all14 limits and all source counts. The frozen-parent content pin remains exact.

The entry loads the original 18,797-byte builder from the supplied assembly, applies the two exact whole-function edits in SPEC.json, and runs its original complete64 source gate. All function ABIs, unit imports/exports and the module DAG remain unchanged; the other63 units and all28 client files remain byte-identical. It replays the unchanged 191-state source model and emits a complete110 forward/inverse record. The output's complete110 content must match the recorded source-v2 endpoint 0d7b2fdb.

## Controls and scope

The declared stage uses 180 seconds and 2 GiB. A caller must enforce and record these actual limits; the CLI itself does not claim to install a cgroup. No compiler, linker, native image, Torch worker or numerical population is executed by this package.

APPLY_SOURCE.original.py and CONTROL_UPGRADE.original.json preserve the original source-v2 controller and its earlier model correction. PORTABLE_ENTRY_INVERSE.json contains the complete before/after controller and all seven exact reversible edits. SPEC.json, SOURCE_MODEL.py and ACTUAL_CASE397_CENSUS.json retain their original bytes. The original source-v1 model failure and the native case397 cleanup failure are not erased by this package.

RECORDED_SOURCE_HANDOFF.json identifies the actual ai395 source-v2 result. It does not qualify a new execution of this portable entry, a new CI run or a new native image. Those results remain separate. The frozen 318, 3043 and retained-cast populations and their comparisons are unchanged.
