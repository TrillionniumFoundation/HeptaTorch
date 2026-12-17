# Integrated3294 live-descriptor scanning

This HIA component applies the exact standalone3233 live-descriptor guard to the complete integrated3293 parent e1bc4dc0bb93229d324dd370de67daa4ca50f428d53f6a2ec7e5a8b27215fef1. The original scanner called a stateful selected predicate on already released descriptors while looking for a live child. That could set error 1 before reaching a valid later child, preventing release of a still-live input Tensor.

Exactly one scanner call now enters ranknheldplain3232_live_selected. A descriptor with live word 304 equal to zero returns zero without calling selected; every nonzero word still uses the complete original selected predicate. The helper neither clears an earlier error nor changes counters, parent matching, loop bounds, Saved objects or collection semantics. The complete original scanner body and the unique callsite inverse are retained.

The producer proves full recovery of all 3,293 parent functions and bytes, adds one helper and changes one original function. The combined shared-gradient, detach and nonleaf operation bodies, outer partial/fill guards and their full fallbacks remain unchanged. Native and actual-PyTorch gates qualify the exact new image separately. The held-direct-matmul partial58 interaction is explicitly pending its dedicated gate; no previous image qualification is transferred.
