# F64 SGD strided parameter successor

This source draft has not yet passed whole-source admission, cold compilation or native numerical tests. Its exact parent is the actual current3150 source: 10,302,012 bytes, SHA256 `c10a6fbb04ea49ed4ad0d7cb3357786ac6fd35b2bba4f55ae0d255d104d7e2b3`.

The only changed existing function is `f64sgd2971_step`. At its existing layout gate, after the full original node/parameter/learning-rate checks and before gradient binding or any write, it calls one new read-only helper. The helper preserves the complete original `is_contiguous` acceptance. Only its false branch calls the entire unchanged `leaflayout2849_nonoverlap` predicate, whose whole 13-function closure is pinned.

This adds validated transposed and hole-bearing layouts whose active strides satisfy the inherited strict extent-separation predicate. It does not claim every mathematically injective stride pattern. Empty and size-one dimensions retain the original contiguous behavior. Nonempty overlapping layouts remain rejected. Negative strides and invalid storage geometry remain governed by the complete old node/geometry validator.

The numerical loop, complete gradient binding, learning-rate domain, Version preflight, logical `tget`/`taddr`, eight-byte stores, one final Version increment, all graph fields and all public dispatcher functions stay byte-identical. `previous-step.hepta` preserves the entire old function, and the graft requires exact whole-parent inversion and exact equality of every other old body.

The complete actual3150 source inspection and all 180 captured bodies are in `tools/reviews/f64_sgd_strided3150_v1/evidence/actual-source-read-v1`. New source/numeric qualification will be recorded separately. Original SGD32 on actual3147 is an independent unchanged regression and is not inherited by this candidate.
