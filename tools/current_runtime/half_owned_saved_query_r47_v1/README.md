# Half and bfloat16 saved-view queries

This source increment updates only `native_f32_owned_graph_query_r46_v1` in `scan3920v1_27`, relative to source index `0d7b2fdbc62fa13893b07bce6532a82c2c89261f545cc40e9693d0a176d98eb6`.

The actual original case 397 reports twelve saved-attribute differences: size, storage offset and stride before backward and after each of three backward calls. Its explicit-offset F16 AsStrided view reaches the original query's dtype 0/4 guard and receives status7. The increment adds the existing low-rank tracked half/BF16 view domain (physical dtype 5/6, rank 0..4, kind 44, requires 1, live 1, nonzero birth, flags 1). Action 4 admits origin 111 and converts the stored byte offset using width 2. Actions 5/6 admit named views through the unchanged full 128-byte private saved-axis reader and its exact origin 113/112 match. Original F32/F64 branches, holder validation, storage/Owner checks, geometry, error handling and output protocol remain in their original paths.

## Exact source contract

`SPEC.json` contains the complete 108197-byte before and 111713-byte after function, all five unique byte splices, complete pins and limits. `TRANSFORM.py` applies/reverses those splices only when the complete function matches. `VERIFY.py` independently verifies the complete endpoint, full SSA/branch/call signatures, original 95 unchanged blocks, original effect order, four added getw reads, and no new callee or import. The projected owner count is 8047→8092 instructions and 256 signatures. The original 64-unit source gate remains mandatory.

The simultaneous case 400 change belongs to `typedview2765_view_structure` in a different owner. The combined producer must check both exact preimages, both application orders across all 82 source and 28 client files, generate the actual complete inverse and run the original 64/14 gate. This package does not claim that combined result.

## Independent actual verification

`records/REPORT.json` and `records/ACTUAL_AUTHORITY.json` preserve the complete read-only verification request, real PTY result and source records. The full source checks and bounded interpreter exited 0. There are 201 newly constructed controls plus one original case 397 descriptor, and 132 F32/F64 output-and-primitive-trace equivalences. F16/BF16 byte offsets 2 and 6 become element offsets 1 and 3. Named-axis controls execute the unchanged full reader, including signed axes, origin/action mismatches, normalized uniqueness, Transpose repeated axes, owner/birth/header/role checks and zero tail.

`QUERY_MODEL.py` starts at sg_fields/ax_fields after the unchanged public holder checks. Its private_hold/slot primitives are explicit modeled premises; it is not an Owner replay or native qualification. The original descriptor snapshot and new actual 12-field difference are separately pinned. The original reference and population are not edited. None-presence helper support is not extended. No source-gate, cold-build or native result is claimed here.

## Interfaces

- `TRANSFORM.load_spec(raw)`, `transform_function(raw, spec, reverse=False)`, `transform_container(raw, spec, reverse=False)`.
- `VERIFY.verify(spec_raw, evidence_raw)` returns a source-only report and rejects unknown source bytes.
- `QUERY_MODEL.verify(VERIFY, spec_raw, evidence_raw, census_raw)` returns bounded source-model results.

All integer literals are parsed by Python integers. Complete raw source bodies remain text, with no floating-point roundtrip.
