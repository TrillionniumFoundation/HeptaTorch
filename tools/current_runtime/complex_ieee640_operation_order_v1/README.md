# Complex scalar IEEE operation order: one HIA function

This source packet fixes the measured IEEE edge-case mismatch between the bounded real-tensor/complex-scalar implementation and the already captured PyTorch 2.15.0+cpu reference (git d0f2af8b66b20da4baa50644c0cd3f887a2eae2e).

## Exact change

The capacity-partition parent has runtime SHA-256 35fce1ae3495b512a0315de1bb6aaeb727244bff967f48aa5867063238905f88 and manifest 05a0bf78275da45122ed3e1f3376b927f0746a90a72348c2ebb90006f5e877bc. Only complex_scalar_binary_forward_v1 changes. The 6,977-byte admission/allocation/layout prefix and 460-byte exit suffix are identical. The original multiply and forward-division branch survives with an exact local-parameter alpha rename. The existing complex_scalar_lane_v1 and every other one of the 3,769 functions remain byte-identical. Unit05 is unchanged; unit19 adds its already exported div64 import. No helper is added or moved.

Add evaluates real + complex(1,+0) * scalar for both operand orders. Forward sub evaluates real + complex(-1,+0) * scalar; reflected sub evaluates scalar + complex(-1,+0) * real. The default alpha remains a real Scalar during negation, so its later complex conversion has positive imaginary zero. Reflected division evaluates the reciprocal in the original real width before complex multiplication. Full source operation order is retained for signed zero, infinity and NaN cases.

## Actual results on the new physical image

New runtime: dfa963f4196171850ac710d23aa2652106493438875275e83ebffb610db966c6.
New manifest: dc830547d1c778549b0f9748d364d96b8338a9cf84a1fff10c17d1f50470e08b.
New ELF: 13,950,976 bytes / 4f7f605fa9299400c97b58803b7b21d1e29ac0c8ebcd289ed630f434bec2b1e0.

The original 31-unit builder actually compiled all 32 tools from cold inputs. Its complete 66 products, streams, relocations and stack-inspector result were read back. All 14 limits are unchanged: 31,410 external call sites out of 32,768, maximum object 806,672 bytes; unit19 has 6,988 instructions and 255 signatures. There are still 3,770 runtime functions.

| Frozen group | Result on this image |
| --- | --- |
| IEEE640 | 640/640, 20,480 frames, 1,280 component comparisons, 13,440 metadata comparisons |
| Published forward complex32 | 32/32, 1,560 frames |
| Published reflected complex32 | 32/32, 1,560 frames |
| Selection114 plus parameter controls29 | 114/114 and29/29, 3,875 frames |
| Existing unary/layout/mean/extra/AD/owner/targeted matrix | 322/322 |
| Existing nested-view matrix | 24/24, 1,626 frames |

The frozen 293,268-byte IEEE fixture has unchanged SHA-256 312271e8c2c7b3e612bee493c13d1566947c8be6d68f5c3479ff50bc5782b353. Its 4-ULP limit, exact finite/zero/infinity sign checks and nonfinite classification policy were not edited. NaN sign and payload are preserved as observations but are not comparison criteria. Only 852 of 1,280 component words are bit-identical; the accepted policy is explicitly broader than bit equality.

The original 526/640 result and all114 failed identities are retained. A complete finite arithmetic-order model reproduces all640 old native observations and predicts all640 new-reference comparisons under the frozen policy. The rejected negative-zero-alpha hypothesis has22 failures; its complete model observations remain in this packet. This model is an independent finite check, not a proof of all IEEE arithmetic.

## Exact subject binding

The whole fixture file remains unchanged. The new native worker and comparer are derived by explicit whole-file reversible identity adapters. The new worker reports the actual dfa963 source and4f7f ELF, while the reference keeps its original35fc subject metadata. An independent subject-binding.json records this relationship. All non-main numerical and frame-comparison helper functions are AST-identical. The already successful Torch capture was read again; no new Torch capture was run for this candidate.

The earlier initial Torch launch remains historically UNKNOWN and was fenced by ROOT using the documented runtime operation. The completed reference is the separate job1a29616402d-d253-1561. New native candidate testing is job1a2963034bd-d253-16cc; cold build is1a2962bc8d7-d253-166a, whole cold readback1a2962d7ae0-d253-169c, selection1a296317412-d253-16e2 and regressions322+24 job1a296352132-d253-1707. None was replayed.

## Restore and reproduce

Run with a new output directory:

```sh
python3 -I -S -B verify.py --output /new/source-review --restore --replay-model
```

The reader verifies every public file, a single CRC64 XZ stream, every complete selected original and its mode, full function/unit/manifest and worker/comparer inverses, exact finite report populations, and then runs the frozen model afresh. Restored filesystem identities are new; historical identities stay separately recorded.

For complete source reproduction, provide the complete capacity candidate and original toolchain as explicit external inputs:

```sh
python3 -I -S -B verify.py --output /new/source-reproduction --restore --replay-model \
  --basis /capacity/materialized-v1/candidate \
  --toolchain /capacity/census-v2/basis/toolchain
```

The original builder and inspector are pinned in source/generate.py. The generator reads and hashes the complete parent runtime and31 units, changes exactly one body and one import, performs the whole-source inverse, and reproduces the complete33 source/manifest products. It never compiles or executes a native image during this public verification.

## Custody and scope

This is a complete **selected source-and-report packet**, with full selected originals, independent public restoration and source/model reproduction. It does not yet include every raw native frame, native object or the entire installed Torch distribution. Those complete native/raw originals remain frozen on H and will be published as a separate custody increment. The source packet does not treat missing large payloads as already shipped.

The validated domain is the frozen no-AD F32/F64 real Tensor with a complex scalar and the listed existing functional regressions. Generic complex construction, complex AD, arbitrary IEEE inputs, global owner proofs, source33, original35, default promotion and the full PyTorch rewrite remain unqualified. The fixed upstream source excerpts are included with their PyTorch license and exact revision provenance.
