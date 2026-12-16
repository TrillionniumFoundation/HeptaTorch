# Actual raw16 direct-leaf layout and Version observation

This is an independent actual Torch observation gate. It does not build or execute HeptaTorch and does not change the frozen acquire2440 runtime or typed3104 qualification.

The exact official CPU wheel and private-reference custody are inherited from the complete original typed-triangle Version probe. The new observer records 192 real public graphs and 1,536 backwards: Half and BFloat16, ranks 5 and 64, tril and triu, and direct, explicit identity, and three explicit identity views. Every trajectory keeps the original eight-operation sequence, retained old gradient, clear/rebind, whole physical/logical bytes, Versions, and Tensor/Storage identities.

Eight supplied leaf layouts are observed: contiguous exact Storage, contiguous with offset and padding, dense permutation, dense permutation with offset and padding, positive strides with holes, one zero-stride row axis, all-zero strides, and positive-stride overlap. Rank 5 uses six finite elements; rank 64 uses 33 elements and IEEE seeds. This is not the full eventual native layout matrix.

The actual supplied Tensor is created by the original raw-storage helper, detached before requires_grad is enabled, and is checked to be a leaf with no grad_fn. The direct graph uses that very Tensor as the triangular input. User-view cases call actual torch.as_strided, retaining the same original offset and strides. No hidden identity is inserted into the direct Torch graph.

First-gradient strides and Versions are observations. No single first Version or stride vector is imposed for the expanded domain. The complete original snapshot reader rebuilds every logical value from the entire retained physical Storage; gradients must retain the requested dtype/shape and independent Storage. Copies and accumulation are performed by the actual locked Torch implementation.

This distinction matters because the exact wheel source commit d0f2af8b66b20da4baa50644c0cd3f887a2eae2e has a layout-contract branch in torch/csrc/autograd/functions/accumulate_grad.h and torch/csrc/autograd/utils/grad_layout_contract.h. A dense non-contiguous leaf may require a real empty_strided/copy_ first-gradient path, while a contiguous contribution for other leaf layouts may be adopted directly. That source reading is a hypothesis to be resolved by this fresh execution, not a native or numerical result.

The 21 explicit source edits recover all 31,798 bytes of the original observer exactly. The workflow's 12 edits likewise recover the full original private-installation, supervision, readback, and archive workflow. Both original sources remain in the repository and are included in sparse checkout and archived evidence. The preflight executes the full source inverse, parses all pinned Python files, and checks all raw input addresses before any Torch execution.

At authoring time, only JavaScript whole-file inversion and static interface review have run. Python compilation, the private Torch gate, and final custody verification remain pending GitHub Actions. The workflow runs on main or hia/continuation-20261215 and retains the full original private interpreter, wheel, dependency reports, process receipts, streams, observations, and exact sources.
