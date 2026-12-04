# F64 abs strided source recovery

This is an unqualified next feature, after F64 rounding strided. Preserve the exact numerical kernels and F64 gradient-constructor refusal. Only two existing selectors in opt_in_round_f64 gain op26 alongside 19 through 22. The pre-reset HIA SHA-256 is 62605625d022f98e2411bd0486be3b9494ed33a0e2f109e992856a2b1638906e. Two pre-reset cold builds had source 4cf8b45a6f0320fc88a88e6ed7fcc2a02c92211b4f8e489c506b8a65e66288e8 and native ELF 3a752a49c99a3158f8873a23201f4310c4d7d4a901628d15db8a4577f6d146f7. Those raw build files were lost, so they must be reproduced. No Torch/native numerical qualification was started before the reset.

## Planned qualification to reconstruct

Reuse pinned opt_in_f64_unary_strided generic layouts/exhaustion through isolated function namespaces with OPERATIONS={26:abs}; do not modify existing helpers. Reuse all original 160 geometries and add 96 special-word cases: 12 word patterns across eight layouts. Words are positive/negative zero, positive/negative infinity, signaling NaNs 7ff0000000000001 and fff0000000000123, quiet NaNs 7ff8000000000456 and fff8000000000789, positive/negative minimum subnormal and positive/negative maximum finite. Each special-word fixture fills its complete backing with one exact word, while the original 160 arbitrary-word fixtures independently check address traversal.

The eight special geometries are scalar offset5 backing9; shape(7) stride(3) offset2 backing23; shape(3,4) stride(1,3) offset2 backing16; overlap shape(3,3) stride(1,1) offset1 backing8; shape(2,3,4) stride(0,1,0) offset2 backing8; channels-last shape(2,3,2,4) stride(24,1,12,3) offset3 backing54; shape(1,2,1,3) stride(99,1,17,2) offset2 backing12; empty shape(2,0,3,4) stride(24,12,4,1) offset2^40 backing8.

Add four high-offset fixtures: scalar offset65536 backing65538; shape(5) stride(3) offset65536 backing65552; shape(2,3) stride(9,2) offset4096 backing4115; empty shape(0,3) stride(2^31,1) offset(2^48+17) backing8. Total 260 abs layout cases with parent and actual Torch checks.

Reuse opt_in_abs/qualify_common.py inputs and observe unchanged, with original run_positive comparators from opt_in_frac_f32/f64 in isolated abs opcode namespaces. Full original matrix is F32 351 + F64 637 =988; run every case on parent and candidate and compare both against fresh Torch.

For the shared handler, run all original 640 F64 rounding strided cases on parent and candidate using opt_in_rounding_f64 WORDS, not frac WORDS. Require entire request and response streams byte-identical in addition to Torch byte/layout checks and unchanged input/ownership.

Run two original F64 payload sets over all six original opt_in_abs/qualify_current800_views LAYOUTS+ALIASES, on both images: 24 observations. Payload1 is original frac WORDS[:6]. Payload2 is 8000000000000000, fff0000000000123, 7ff0000000000321, fff8000000000007, 8000000000000001, 7ff0000000000000. Reuse original view_snapshot for full physical captures before/after releasing the source, retain original parent layout refusals, map candidate refusals to exact successful successors, and retain outputs after both inputs release.

Additional 27 rows: invalid handles0/1 on both images; F64 grad constructor refuses5 on both; four unsupported abs dtype refusals on both (bool,I64,F16,BF16); actual current dense F32 abs gradient success on both (values 0,-0,1,-1,2.5,-3.75 with ones seed); stale handles on both; four original F32 layout refusals on both; candidate three-output request-local abs chain. Include successful-prefix invalid-suffix whole-owner rollback for each old F64 view success.

One actual strided abs OOM/recovery using the unchanged generic exhaustion predicate. Require two independent cold builds with identical object records and ELF bytes, fixed source/build checks before/after, all eleven original Torch provenance predicates, process EOF/exit receipts and complete archive member readback. No PASS can be reported until all actual runs finish and raw evidence is retained.
