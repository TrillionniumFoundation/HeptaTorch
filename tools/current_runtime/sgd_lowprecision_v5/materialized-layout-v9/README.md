# Materialized lowprecision SGD layout: isolated source and first numerical component

The actual native 502 BFloat16 fixture with shape [2,33], parameter strides [33,1], and gradient strides [0,1] produced momentum word 0xffff at logical index 64; the fixed Torch observation produced 0x7fc0. The same actual Torch intermediate observation keeps index 31 at 0xffff. These distinct scalar and vector conversions must remain distinct.

This candidate changes only the existing `r57_sgd_lowp_loop_v5` body. During fill with both maximize and decay, the binary geometry input uses the already allocated effective tensor layout. The negative operation continues to use the original gradient geometry. Six pure instructions are added. Every existing float operation, rounding helper, data load/store, signature, import and export is retained.

## Actual source and process outcomes

The frozen parent is runtime 502e99cd1a3ae0675d701e2a5adf21e74aba6fd5ce69b6e5201c1307ed91da5b. The isolated result is 15,869,839 bytes / 3625a03be0d08625fca7ada37424ba972606e3f1ed75e9d31353c97510823547, with 4,540 functions, 44,565 blocks and 210,296 assignment instructions across 64 units.

Source preparation passed at 3.153184 waited CPU seconds. The complete113 constructor finished the files, original64 checks and full inverse proof, then failed its original resource assertion: 12.538660 CPU seconds exceeds 10. It exited 1 with both EOFs and no final REPORT.json. This failure and its complete files are retained.

A separate read-only process subsequently verified all113 physical inputs, every original source gate, the full runtime reverse to 502, and identical unit24 imports/exports/206 signatures with exactly one of111 bodies changed. It passed at 3.182811 CPU /3.346896 wall seconds under the original 10/15/20-second, 256 MiB contract. This component result does not convert the earlier constructor into an atomic resource pass.

## Actual BF16 component

The exact original case19 was executed using the unchanged 7,092-byte source VM and the complete fixed HIA rounding providers. One VM counted 3,259,196 cumulative steps. Waited CPU was 20.077390 seconds, wall 20.384458 seconds; exit0, both EOFs, reaped.

Nine complete comparisons covered negative, fused decay, clone-equivalent fields and unchanged parameter/gradient fields. Logical words and physical storage words both matched the already observed fixed Torch reference. The negative inner extent remains33/mask2. The binary materialized extent is66/mask3, whereas the old broadcast geometry is33/mask2. No Torch or native image was executed in this component.

The component is a private production-call observation. Complete public transactions, host Owner lifecycle, whole frontend, new native image and global qualification remain separate.

## Complete custody

Concatenate decoded capsule parts in INDEX order and verify the complete ZIP: 9,640,511 bytes / f56a60b5940c57e22acb956d84f5edf77dd79e940bcce258b9a0f34f3c8cb618. All181 members and56,614,171 decoded bytes were fully read with CRC/SHA256/Git identity/EOF checks and final source rereads. The19 parts and INDEX were individually frozen and whole-read from Git.

The capsule includes the complete113 package, full preparation, full constructor failure and inverse, independent read-only pass, and every first BF16 component state/trace/source body. It also includes the exact42 reference report and original20 case definitions. The already published actual Torch42 ledger is 1c755fecf384fb7aa3e349f24b30c051d18a3fa6.

The remaining reference cohort is a separate continuation. Its first controller exposed the absence of a redundant rank field in the40 synthetic reference records before any VM execution; that history remains unchanged. Prepared v3 uses the full shape length, requiring any explicit rank to agree. Its complete source inverse is included; remaining actual results are delivered separately. The two completed original fixtures are not restarted.

All original resource limits, image cap, old public profiles and qualification counters remain unchanged.
