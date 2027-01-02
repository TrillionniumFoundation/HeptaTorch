# PolynomialLR: exact dispatcher repair and new native build

This increment repairs the first PolynomialLR complete native build. The parent 8be9928b execution 70795 compiled 46 units, then the original compiler returned exit 2 with empty stdout/stderr for f64_normalization_math_r46_v1. It did not link an image.

The only HIA change is one branch in linearlr_value_v1: the Polynomial wrapper's legacy branch now enters constant_dispatch instead of start. constant_dispatch is the entry of the complete existing ConstantLR body. The entire original ConstantLR/LinearLR suffix, its operations, and all other 4,675 runtime functions are unchanged. The complete before/after function, exact math-unit inverse, original CFG reachability, and full 113-member relation are preserved.

## Actual independent observations

- Producer 66234: exact source relation PASS, no native or model execution.
- Original function diagnostic v1: rejected its own newline precondition before starting a compiler; preserved unchanged.
- Function diagnostic v2: 17 exact bodies, 9 compile successes and 8 refusals. Seven of those refusals used a diagnostic unit with an unnecessary blank line for zero imports. They are not additional production HIA defects.
- Repair probe 25425: full repaired math unit plus the eight earlier refused isolated bodies compiled successfully, using canonical zero-import unit formatting. All nine original compiler invocations remain individually recorded. No model or application ran.
- Complete113 source 69384: PASS under 10 CPU seconds, 15 wall seconds, 256 MiB; child CPU 3.309617 s and wall 3.437446062 s. Only runtime, math unit, manifest, and PROFILE differ among the 113 package members.
- Complete64 source-call census 45037: 27,523 imported call occurrences before and after, with every ordered imported call unchanged. 10 CPU / 15 wall / 256 MiB retained.
- New native65 46205: all 64 new compilations and one link PASS in 112.841837124 s, retaining 600 s aggregate wall, 120 s per tool, 4 GiB RLIMIT_AS and all original 14 source/object/image/stack limits.
- New MACHINE64 26336: all 64 objects, all 27,523 imported calls, the linked image, and complete stack paths independently read back; CPU 6.460332 s, wall 6.750336596 s, exit 0 and both actual pipe EOF. Required stack 471,744 B.

The new runtime is 16,263,294 B / 8c1a9eb304e6becef5af178132709f4cf7d7850e3ffa0a7dfd57bb5df79a9920, with 4,676 core functions / 45,398 blocks / 215,552 instructions / 64 units. The actual new image is 16,404,480 B / c96549777305b88a6f4eca8bb75aa1508f59b437b2929a12cb6cce03edf3e7c2, within the unchanged 16,777,216 B image cap.

## Exact reconstruction and audit inputs

The parent 8be9928b complete113 carrier is preserved by delivery 3d47a2ae21f248ae1a5413a296d89e37bd4b3819, including its 16 transport parts and complete index. PREPARE_DISPATCH_COMPLETE113.v2.py accepts --package, --entry, --patch and --output, binds that complete parent and PATCH.json, constructs the full successor and invokes the original full64 source checker. The frozen actual successor PROFILE and ENTRY are included here. A new output path is a new physical identity; generated provenance is not claimed to be the historical filesystem observation. COMPLETE_SOURCE_RELATION.json contains every changed complete member and the exact runtime/function inverse. The parent entry, constructor, source limits and reference algorithm have not been substituted.

The fixed reference is the strict 24-case / 199-observation execution 46974, fully preserved by delivery d9abae1d3de2a987a91dee7d3f17a18295abe530. Earlier incomplete or resource-failed reference identities remain failures. No reference was rerun for this repair.

## Qualification boundary and remaining custody

This delivery records source checking, actual local native construction and complete machine readback. It does not grant aggregate cgroup, full SOURCE, whole Owner, application, or full PyTorch qualification. PolynomialLR's public native 24-case comparison remains to be run against this exact new image. The numeric scope remains the declared finite scalar profile; Tensor learning rates, complex learning rates, and arbitrary precision integer domains are not covered.

The original partial native cold tree, exact isolated-probe files and new native cold tree are retained locally and bound by their complete original reports. Their complete binary transport capsule is a subsequent additive delivery; this core does not claim that all binary bytes are already in Git. The entire compressed 4,196,935 B MACHINE proof is included losslessly and independently bound here. All original report bytes, including nanosecond observations, are preserved verbatim; the summary contains only safe scalar counts and references.
