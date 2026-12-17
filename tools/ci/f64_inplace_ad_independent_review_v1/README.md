# Independent F64 in-place AD source review

The reviewed v1 and v2 source paths contain no definite new blocker found by this review. This is a source-only result; it grants no native, numerical, lifetime, allocation or physical Oracle qualification.

The review checked 87 complete function-body records covering 85 distinct names, including the actual Saved/graph-parent code, gradient binding and accumulation, temporary collection, incoming-edge accounting, and supplied cleanup bodies. Every reviewed body matched its declared byte count and SHA-256. The complete v2 emitter was independently reversed to the exact complete v1 emitter; the explicit parent identity correction and first retained-gradient branch are recorded separately.

The private record keeps the original `record_body` Saved values and both real parent edges. The first new nonleaf retained gradient uses policy 2 of the existing full gradient-copy helper, producing independent contiguous storage with Version 0. Existing bound gradients and other nodes retain the complete previous accumulation path.

The final legacy destruction alias chain was not independently expanded through every old function. Actual native testing remains necessary for dropped public parents, Saved-version changes, first and repeated retained gradients, temporary cleanup, and failure rollback. The review makes no claim that those cases have already run.

`result-v1.json` contains the exact immutable source references, all 87 body pins, the complete emitter inverse result, the bounded findings, and the outstanding runtime checks. No production or gate file was modified.
