# High-rank Half/BFloat16 Adam source candidate bcf7293f

This is a new isolated HIA source candidate for ordinary Half/BFloat16 Adam/AdamW parameters of rank 5 through 64. Its completed gate is the original complete 113-file / 64-unit source and SSA check. It has not yet passed native compilation, MACHINE64, numerical public API execution, or a whole-Owner qualification.

## Exact parent and change

The parent is the complete 0b78d42f source profile from the independently repaired combined Adam/RMSprop/Adagrad package. The Adagrad alpha repair is retained byte for byte. The parent runtime is 15,993,805 bytes, SHA256 0b78d42fd8ff0ae4a27224c5828bc89a51464258f36148a2dd116f363c63d937.

The candidate changes 26 existing complete functions and adds 38 functions. Thirty existing low-precision arithmetic/layout functions move, with complete bodies unchanged, from unit26 to the existing f64_normalization_math unit. Nine complete units change. There are still exactly 64 units, with all 4,588 original public ABI headers retained. The resulting core contains 4,626 functions, 44,972 blocks and 212,856 instructions. All original 14 bounds remain unchanged.

The new paths use two-byte Half/BFloat16 storage and explicit high-rank shape/stride access. They preserve the validated v7 scalar rounding, NaN, maximum and addcdiv bodies. Scope-specific low-precision state validators are used from the Adam path. The global private_tensor and owned_rankn_adam counts implementations are retained. Existing Adam scalar65/scalar66 numeric entry routes are retained; the new preflight is selected from the public scalar67 path. The RMS held-only release patch being prepared separately is absent here.

The high-rank materialization plan uses full u64 axis vectors. Three stride vectors and one temporary order vector need at most 2,048 bytes for rank64. The complete unchanged owners.hepta allocates a separate 5,056-byte scratch buffer for tensor_step. The new length check occurs before the candidate's configuration and step writes. COMPLETE_SCRATCH_CALL_CONTEXT.json contains the complete relevant source bodies. SCRATCH_SOURCE_REVIEW.json records finite interval and call-edge checks; it is not a proof over arbitrary Owner states.

## Completed actual observations

The first construction identity, session33898, failed after the original parent source gate because the new constructor incorrectly required uniqueness of all private support function names across modules. Its complete failure report, stdout, stderr and terminal remain in actual-source-v1.

CONSTRUCT_COMPLETE113.v2.py changes that construction check to use the original exported provider set while leaving local support definitions in their original modules. The complete old/new controller relationship is preserved. No HIA body was changed for this repair.

The new construction identity, session81834, completed with exit0, both output streams at EOF, no stderr, and the original process group absent. Its outer observed CPU was 7.471838 seconds and wall time 7.515402767 seconds. Its original source envelope remained 60 CPU seconds / 90 wall seconds / 2 GiB. It is a local source diagnostic, without a hard aggregate cgroup claim.

The resulting runtime is 16,091,283 bytes, SHA256 bcf7293f6aacc85c64f73a0128e363c8b17679540fa14c3b5ec9b233823b920b. PROFILE.json is 29,401 bytes, SHA256 9def2c9ccb7bd1168838ba5f293fcdd3da7ad76b583aa791c84cd313b2ad452d. ENTRY.py is 11,421 bytes, SHA256 8e13dc8f85ecb4ac11372c412f96e4715365729e13a461733af11b69dbf50ae8.

The complete source proof has 6,796,861 decoded bytes, SHA256 59240b26e67069fc7b900460314934579d75890f94e68c6626d3f79c510652ab. Its exact zlib carrier is 1,013,764 bytes, SHA256 1fa6f6319f5facd24023ac19a0fa9193c5fc0ba952a652afc280d9a7fba50474. All 16 original parts have been frozen and read back from Git. A separate actual Python readback restored the complete stream with checksum/EOF checks, compared all 113 source files on each side, replayed all 54 full-body relations and the whole aggregate runtime inverse, and checked every changed complete unit. That readback used 1.365847575 CPU seconds / 1.433185047 wall seconds.

## Rebuild from the fixed complete parent

Supply the exact complete 0b78 package and its ENTRY.py, available from the parent combined-source alpha delivery. No old native image is used.

```sh
python3 CONSTRUCT_COMPLETE113.v2.py --package /absolute/0b78/package --entry /absolute/0b78/ENTRY.py --frozen prepared-source-v1 --output /absolute/new-output
```

The frozen directory must contain the exact DELTA.json and PARTITION_PLAN.json from this delivery. The constructor checks all parent inputs, applies complete-function changes, reconstructs the full runtime and units, preserves the support modules, writes all 113 files and then runs the original source gate with the precisely rebound ENTRY.

To restore the complete relation and compare both packages:

```sh
python3 complete-source-relation/READ_COMPLETE_RELATION.v1.py --frozen complete-source-relation --delta prepared-source-v1/DELTA.json --parent /absolute/0b78/package --candidate /absolute/new-output/package --output /absolute/new-relation-readback
```

The original runner and its captured REQUEST contain historical local paths. For another execution, use a new independent request and output identity; do not relabel or overwrite either completed source identity.

## Pending actual gates

The next unique native64+link and MACHINE64 execution is assigned to source_continuation. Then the fixed lawful 12-case / 108-stage public cohort will include all four existing rank5 references and the original eight low-rank references, using the new image and an isolated client. Rank17 and rank64 need additional lawful public observations before claiming numerical coverage of that domain. Normal state publication, checkpoint reuse, public53, optimizer close and garbage collection remain actual execution obligations. Existing low-rank successes are not inherited by this candidate.

No damaged Owner input, malformed wire request, native application or source VM was executed in this source preparation. Historical failures remain failures. No production default, registry, main ref or old image is modified by this delivery.
