# Whole-function compilation capacity

This additive source-only component repartitions the frozen v9 HIA program. The complete runtime and every one of its 3,770 function bodies remain byte-identical. It changes only which of the existing 31 compilation units contains each complete function, then rebuilds each affected unit's declarations, exports and manifest binding.

## Measured result

| Quantity | Frozen v9 | Repartitioned | Unchanged limit |
| --- | ---: | ---: | ---: |
| External call relocations | 32,722 | 31,397 | 32,768 |
| Relocation headroom | 46 | 1,371 | |
| Largest object, bytes | 1,039,832 | 806,672 | 1,048,576 |
| Unit27 object, bytes | 1,039,832 | 805,536 | 1,048,576 |
| Core function bodies | 3,770 | 3,770 | |
| Compilation units | 31 | 31 | 64 objects |

The actual fresh cold build completed all 31 compiler processes and the linker with exit zero, complete output, and empty stderr in 12.516584555618465 seconds. The original builder and stack inspector were used unchanged. A separate reader then reread all 66 complete source/object/link/image products, checked every relocation section, and reran the complete original stack inspector. All 3,770 core machine-code lengths and decoded frames matched the old census. The maximum stack path remains 362,544 bytes; the required stack including the original reserve remains 366,640 bytes.

The largest new object is scan3920v1_14. This creates substantial relocation and object space. Other limits still matter: the maximum observed unit has 8191 instructions, 2555 blocks, and 256 definitions-plus-external signatures. The result does not claim unlimited future capacity or an optimal partition.

## Exact identities

- Complete runtime: 35fce1ae3495b512a0315de1bb6aaeb727244bff967f48aa5867063238905f88
- Old manifest: 6bdda3fa035b2e2d981461c0fc9667ee8a0e556c66c6ccb6eae7d4022364e8a8
- New manifest: 05a0bf78275da45122ed3e1f3376b927f0746a90a72348c2ebb90006f5e877bc
- New ELF, 13946880 bytes: 65e2169ef1b3e5136483e584ff5aeda7cfc906a1e8f83cc7bc51e4a644bfb144
- Actual build report: 0e6de276bbc5180ae1be3bd01b30189b0599e6474b1f5e29b5dd7e099368fe07
- Independent native readback report: ce46298c052047095e4d96c00f03a8f91f343a5f20f578f0945d375c1846ab2b

## Source reproduction

Run the public verifier with a complete, pinned v9 candidate containing tools/current_runtime/source, the original build.py and the original stack inspector:

    python3 -I -S -B tools/current_runtime/whole_function_capacity_v1/verify.py --basis-candidate /ABS/frozen-v9-candidate --output /ABS/fresh-capacity-replay

The output directory must be new. The verifier first restores every selected record from the complete transport and checks all member bytes, modes, gzip CRC and EOF. It independently binds all 35 source/tool input files by the complete census, copies them into a new physical work identity, executes materialize.py and controls.py, and compares all 35 recreated candidate products and the complete inverse/census/control outputs with the actual recorded outputs. It does not run the compiler, the native program, Torch, or any historical generator workload.

The pinned input used for the producer was ai395:/var/tmp/HeptaTorch-numeric-complex-binary-v1/candidate-v9. The existing complex_scalar_binary_source_v1 component separately describes that baseline. This packet deliberately does not embed its 12 MB runtime or the new native objects/ELF. Missing or different baseline bytes are a refusal, not a reason to substitute another runtime.

For record-only recovery:

    python3 -I -S -B tools/current_runtime/whole_function_capacity_v1/restore.py --output /ABS/fresh-capacity-records

The direct materializer is also available:

    python3 -I -S -B materialize.py --basis /ABS/basis-containing-candidate --census /ABS/records/inputs/census.json --plan /ABS/records/inputs/placement.json --output /ABS/new-materialization

A fresh native build can then use that materialization's unchanged original builder and the pinned compiler/linker with the same original arguments and limits. cold_controller.py and verify_cold.py retain the complete actual build and readback procedures. A newly built image has a new physical identity and does not inherit any earlier numerical or paired-build qualification.

## Complete checks

430 functions move as whole unchanged bodies. The full original builder checks exact runtime coverage, one definition per core function, all exports, complete parameter/result/effect equality for every imported signature, declared callees, and the actual acyclic module dependency graph. Definitions plus external signatures count toward the original 256-signature limit. All original 14 bounds remain intact.

The inverse retains every original unit envelope, declaration and function order and reconstructs every complete old unit and the old manifest byte-for-byte from the new complete global body map. Both support units remain byte-identical. The source checker records all inputs before and after and rejects changed inputs.

Ten negative controls cover a body-byte change, external signature change, missing callee declaration, missing runtime body, import cycle, changed fixed support source, incomplete placement, unknown target unit, increased limit, and changed runtime identity. No old GuardVM, API gate, source33 stage callback, reference, assertion or default entry is modified.

## Scope

This is a source repartition and one fresh cold with complete native readback. The selected source/cold records are complete within their stated archive. The full native products and later finite tensor regressions remain separate evidence. The packet does not claim a strict paired admission, source33, original35, global owner proof, default promotion, or a complete PyTorch rewrite. See CUSTODY.md for the exact storage boundary and retained earlier failure.
