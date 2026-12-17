# Retained F64 optimizer parameters

The fixed PyTorch reference build is 2.15.0+cpu, git d0f2af8b66b20da4baa50644c0cd3f887a2eae2e. Its torch/optim/optimizer.py accepts a parameter when param.is_leaf or param.retains_grad for the ordinary non-differentiable optimizer. The existing current3147 F64 SGD path rejects every non-leaf parameter.

This successor retains the complete current3147 implementation and changes only the F64 SGD leaf predicate, F64 gradient-zero selection, and opcode8 public-argument admission. It permits a validated non-leaf parameter whose retain-grad flag is enabled. Three private read-only selectors preserve the existing sidecar owner, incarnation and flag checks. Invalid selectors return false without writing error or Owner state. Existing public validators and rejection paths continue to handle rejected inputs.

The complete literal HIA is retained in retained-optimizer.hepta. Every literal body must equal its exact, reversible derivation from the whole current3147 source. All 3,144 other functions remain byte-identical. The F64 gradient store stays eight bytes. SGD arithmetic, gradient binding, finite learning-rate validation, contiguous-layout check, parameter and gradient Version handling, Saved Tensor behavior and release routines are unchanged. The original zero path retains its 256-element limit; the existing SGD geometry domain is not reduced.

The producer regenerates the complete3147 parent from all eight original ancestors, checks every3150 function, and proves all new selector dependency closures have no state writes or external calls. The paired builder preserves all previous whole-builder inverses and original object-comparison, toolchain, resource and process rules.

The first Primary structure check passed whole-source parsing, SSA, call ABI/DAG, and read-only dependency closure checks in 3.554 seconds. That check did not run the complete parent composer or native code. Paired native builds and a new fixed-reference retained-parameter numerical suite are still required. No existing full56,32 or105 result is transferred to this new source.

Official fixed source: https://github.com/pytorch/pytorch/blob/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e/torch/optim/optimizer.py
