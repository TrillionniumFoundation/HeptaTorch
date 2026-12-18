# Dense native partition and real capacity validation

The production aggregate remains 10,890,086 bytes / bc040a9fe493c4e3ac94d959a82414c1f0df10f0efb9df39954e16465eae7548 with all 3,324 HIA functions and the exact diagnostic Owner unchanged. Import-aware partitioning reduces the native unit count from 63 to 28. The original compiler/linker and all existing source, function, instruction, block, stack, object, request and image limits remain unchanged.

## Actual production builds

The first two cold children under /data/heptatorch-root-dense-partition-r132-v1 independently compiled all 28 units and linked the complete executable. All 91 generated products, including modes, are identical. Their native image is 12,312,576 bytes / 73c21c4510629b935278ffa7c63eb5e713f3a572bc4020bcf87c2e17fb3fc62e. The outer v1 controller is correctly retained as FAILED because its later capacity fixture failed. The successful child reports are not rewritten as a successful outer job.

The v2 attempt also preserves its real failure. The original fixture used four 4,096-instruction functions. Replacing unsupported bare int.add with explicit int.add.wrap did not make those oversized functions acceptable to the pinned compiler.

## Actual capacity diagnosis and correction

The independent 13-input diagnostic ran the pinned native compiler on every complete unit. The tested single-function chains at 1, 32, 128, 256, 512 and 1,024 instructions compiled successfully; the tested 2,048, 4,096 and 8,192 cases were refused. Two 4,096-instruction functions and a 4,096-instruction function split into 64 blocks were also refused. Sixteen 512-instruction functions and sixty-four 128-instruction functions both compiled successfully at exactly 8,192 instructions per unit. These observations do not assert an unmeasured exact per-function maximum.

The final fixture uses 32 real 512-instruction dependent wrapping-add functions. It preserves the added total of 16,384 instructions. Its complete source is 11,574,332 bytes / 79041655a2eca04029608e694768ab090bf99b7003de4dc0e5b5f6396ff61989 and has 3,356 functions. The legacy partition needs 67 units and is rejected by the unchanged 64-object gate. The dense partition needs 30 units and compiles/links successfully into 12,705,792 bytes / b794429a02ba528ceb7c0865eb1f75c84dd0eb08157fae5236d4ccac7ed97a8f, with 97 complete products.

Final job 1a286acfc3b-774e-3c17 authoritatively succeeded with exit 0, 1,772 complete stdout bytes and empty stderr. It rereads the exact already-completed original production pair and verifies every product and source unit against the new preparation; it does not claim to rerun those two children. The capacity image is a newly executed complete cold build. Both earlier failures, exact launch requests, complete terminals, original source and diagnostic evidence are retained here.

This establishes complete-source partitioning and real native build capacity. Application numerical, protocol and Owner qualification belongs to the exact executable on which it ran. The canonical whole-PyTorch declaration, derivative and subsystem gates remain separate; no old image's runtime qualification is transferred by this build result.
