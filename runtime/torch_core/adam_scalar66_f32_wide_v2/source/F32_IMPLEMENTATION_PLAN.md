# Binary64 option evaluation with F32 Adam parameters

## Scope and authority

This note specifies the additive HTOPT066 implementation under review. HTOPT065 keeps its existing F32 rejection and all earlier public behavior. The candidate must use the complete frozen 3786-function parent and preserve its entire inverse. The lost temporary disk's old 3802-function source and native build outputs have not been recovered; a reconstructed candidate is a new derivation until whole bytes are proved equal.

The source authority is PyTorch 2.15.0+cpu, git d0f2af8b66b20da4baa50644c0cd3f887a2eae2e, with AVX2 and one thread in the original fixed environment. Twelve complete official files are retained with Git blob and SHA256 identities in source-lock.json. Source reasoning does not grant numerical qualification.

## Scalar boundaries to preserve

| Operation | Python scalar computation | First F32 conversion | F32 tensor operation |
|---|---|---|---|
| Coupled Adam decay | weight_decay remains binary64 | alpha conversion in add kernel | grad + alpha * parameter; fixed vector add uses fmadd |
| AdamW decay | 1 - lr * weight_decay in binary64 | scalar multiplication coefficient | parameter multiplied by narrowed factor |
| First moment | 1 - beta1 in binary64 | LerpKernel weight.to<scalar_t>() | existing lerp operation and vector/tail behavior |
| Second moment scale | beta2 remains binary64 | mul scalar operand | existing moment * narrowed beta2 |
| Second moment increment | 1 - beta2 in binary64 | PointwiseOps value.to<scalar_t>() | existing addcmul operation order |
| Bias corrections | 1 - beta**step in Python scalar binary64 | none yet | retained wide configuration |
| Denominator divisor | sqrt(bias_correction2) in binary64 | divisor converted to F32 | sqrt(moment) / narrowed divisor |
| Epsilon | eps remains binary64 | scalar addition operand | existing F32 denominator addition |
| Final update coefficient | lr / bias_correction1 in binary64 | addcdiv value.to<scalar_t>() | existing F32 multiply/divide/add order |

The mathematical subtraction and division must precede narrowing. Replacing 1 - beta64 with 1 - float32(beta64) changes inputs even for commonplace options. For beta=.9, these produce F32 words 3dcccccd and 3dccccd0 respectively; for beta=.999, 3a83126f and 3a831200. For beta=.99999999, beta32 is exactly one while the correctly ordered complement is nonzero. These examples describe IEEE expression evaluation, not observed Torch outputs.

The relevant primary sources are torch/optim/adam.py, aten/src/ATen/native/cpu/LerpKernel.cpp, aten/src/ATen/native/Lerp.h, aten/src/ATen/native/cpu/PointwiseOpsKernel.cpp, aten/src/ATen/native/cpu/BinaryOpsKernel.cpp and aten/src/ATen/native/ufunc/add.h at the locked commit.

## Vector and type constraints

The fixed Loops.h vectorized loop processes two vectors at a time. AVX2 float vectors have eight elements, so 15, 16 and 17 elements exercise the vector/tail boundary. The new plan also includes three-element F32 input, a mixed F32/F64 group profile and beta values whose independent F32 representation is one.

BinaryOpsKernel.cpp uses direct division for ordinary F32. Its reduced-floating reciprocal branch cannot be imported into the F32 path. TensorIterator.cpp, TypeProperties.cpp, ScalarOps.h and OpMathType.h establish scalar conversion and floating result-type behavior; an explicit F32 tensor remains F32 when paired with these Python scalars.

The scalar expression in ufunc/add.h is self + alpha * other; its vector implementation explicitly uses fmadd. Compiler contraction for scalar tails must be resolved by the actual fixed reference. An unconditional FMA candidate is provisional until the complete matrices compare.

## Planned native derivation

Reuse the parent's wide option/configuration and 128-byte scratch power path. Add an HTOPT066 selector and command chain; keep all old protocol routes intact. Clone the old F32 normal and AMSGrad kernels with narrowly scoped replacements for the six scalar boundaries above, leaving storage indexing, moment layout, lerp handling and state versions unchanged. Clone the wide parameter decay helper so multiplication and subtraction happen in binary64 before narrowing its factor. Accept F32 or F64 in the new preflight before allocation; reject other dtypes before state planning. Mixed groups dispatch each parameter by its dtype while using the same full-width group options.

Carry full function originals, complete forward/reverse diffs, whole-parent inverse, grammar/SSA/call-arity reports and two original-limit native builds. Run the old frozen regressions unchanged except source/image identity binding and run the new public mixed dtype comparison against the independent fixed reference.

## Qualification boundaries

The new frozen reference source contains 48 cases, 384 cycles and 9312 snapshots. It preserves the complete old 33-file reference and nested old 20-file source gates, all fourteen Torch fields and twelve native fields, strict signed-zero byte comparison, eight-cycle lazy/set/zero/reuse semantics, three groups, held gradients and held states, and scalar default-dtype changes. Only the first five inventory option words change to Q/d; AMSGrad, maximize and reserved keep their original positions. The entire old tensor and execute functions are byte-identical.

Actual collection remains under the existing original private lock, complete 17467-file private and 12567-member official custody, eleven original provenance predicates, same private Python process, unchanged process audit, 1200-second child limit and 3600-second H outer limit.

Four already observed platform Python scalar pow deviations from the correctly rounded pow192 result remain an explicit compatibility issue. Finite binary64 options can also yield nonfinite F32 arithmetic outside this finite-observation matrix. Neither the source check nor this note closes all optimizer inputs, layouts, dtypes, modes or the full PyTorch rewrite.
