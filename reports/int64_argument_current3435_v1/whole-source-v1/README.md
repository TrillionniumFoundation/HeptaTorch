# Int64 argument source composition

The published Bool/ordinary57 source now has a complete, independently derived Int64 argument repair candidate. The candidate is 11,276,410 bytes, SHA256 `3fde9c0e479cd05307b0ee11f3d1242be93853f83237053b8741f80544858d7e`, with 3,435 functions. Only `ranknmm_restore_v1_previous_argument` changes; the other 3,434 complete bodies, every ABI and function order are preserved.

The hosted composer actually ran against all four fixed parent source parts. It applied one whole-function replacement, checked both complete inverse constructions, ran the original SSA and block checks for every function, and checked the complete call graph. The separate 3,015-check source review was replayed against 23 complete fixed units. Full source parts, full function provenance, executable review code and the original draft are preserved here.

The standalone component is `tools/current_runtime/int64_argument_current3435_v1`. Its Python composer requires the exact parent and candidate identities. Its 14 normal public boundary cases retain the original mathematical inputs and expectations. Those cases are an execution plan; this publication does not claim their runtime results.

Python execution, HIA interpretation, a regenerated native partition, cold compilation, actual native and fixed Torch comparison are still pending for this candidate. No existing application result, default runtime selection or qualification is changed.
