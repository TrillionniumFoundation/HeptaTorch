# Explicit scalar and AVX2 Softplus mathematics

This successor preserves the failing1017 source and changes only four Softplus
bodies, adding three native helpers. It leaves the command65549 and graph70
wire contracts, beta/threshold conversion order, saved-input ownership and
grad-first contribution layout unchanged.

The retained failure is case1473 of the unchanged2984-row matrix: a16-element
default-parameter input returned minimum positive subnormal where the actual
AVX2 reference returned zero. Neither the input matrix nor the exact-zero rule
is relaxed.

The existing TensorIterator phase helper identifies each16-element vector
body and scalar tail using actual descriptor geometry. Forward uses input
strides; backward uses incoming-gradient then saved-input strides. The vector
negative exponential reuses the unchanged previously implemented SLEEF body;
the new positive exponential preserves its F32 polynomial, fused operation
order and two power-of-two scaling operations.

For very small nonnegative arguments, the SLEEF log1p double-float division
first forms a rounded half value before scaling it by two. The vector helper
preserves that underflow behavior. Scalar elements retain the original native
log1p reduction. Non-tiny finite comparisons retain rtol2e-6/atol2e-7, with
exact zero/infinity classification and signs and NaN classification. Actual
backend intermediate observations are kept separately by probe_backend.py.

Primary source anchors are from PyTorch d0f2af8b66b20da4baa50644c0cd3f887a2eae2e
and its exact SLEEF submodule5a1d179df9cf652951b59010a2d2075372d67f68.
The SLEEF exponential polynomial and operation order are transcribed under
the Boost Software License in upstream/sleef-LICENSE.txt; the complete upstream
source and its copyright notices are preserved alongside it.

project.py verifies all1013 other complete function bodies are unchanged and
inverts the full1020 source through the retained1017,1009 and original800
chain. source_controls.py exercises20 concrete production source refusals.
build_pair.py runs two independent cold21-unit builds and the original
physical build admission. Source/build evidence is not numerical qualification.

The unchanged full2984/2216 main matrix and separate lifecycle, scalar-refusal,
real forward/backward OOM, independent physical-readback and cross-operator
integration gates remain required. No full PyTorch contract is promoted here.
