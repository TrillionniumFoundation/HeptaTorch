# Frozen backward-error observations and preserved first candidate

This package retains the independently executed PyTorch reference, the shared observer, all sixteen cases and the first native source proposal. The reference contains 32 actual backward-error events at ranks 5 and 64. It records retained-gradient values, object and Storage relationships, held aliases and error-time state changes without prescribing a gradient formula.

The first native proposal passed its earlier numerical regressions and passed **0/16 of the new error scenarios**. Its captured gradient was rolled back by the outer transaction, and transposed fill and grad=None had additional admission gaps. The original source, failed reports and raw traces remain preserved.

The qualified successor is [rankn_error_grad_r41_v2](../rankn_error_grad_r41_v2/README.md). It uses these same frozen observations. Exception categories and gradient side effects are compared; complete exception text and absolute cross-process pointer values remain recorded observations, not equality claims. The original scope is in [SCOPE.json](SCOPE.json).
