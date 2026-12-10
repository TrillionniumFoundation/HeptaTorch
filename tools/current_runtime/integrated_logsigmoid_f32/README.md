# One native source for the integrated activations and LogSigmoid

This projection combines the exact1027 Softplus/SiLU/LeakyReLU source with the
corrected1029 LogSigmoid component over their common exact1020 ancestor. It
produces1036 HIA functions. Six complete1027 bodies change, nine functions are
appended, and the other1021 original bodies remain byte for byte unchanged.

The backward dispatch order is LogSigmoid71, SiLU69, Softplus70, then the original
1009 implementation. The existing outer SiLU forward wrapper remains unchanged;
the LogSigmoid selector is composed with the original parameterized unary path.
The new source preserves every complete component math body and adds graph71 to
the existing direct-gradient predicate, keeping direct negative-zero gradients.

The saved input and actual forward buffer use the existing slots280 and288.
Graph71 adds its own incoming-gradient layout path ahead of the unchanged
Softplus/SiLU and LeakyReLU layout branches. The preallocation predicate includes
all prior graph operations and graph71. Existing ownership, release, rollback and
epoch functions remain unchanged.

The projector binds both whole component sources, verifies their common parent,
and independently restores the exact1027 bytes. Source controls remove shared
hooks, lose the SiLU fallback, alter component mathematics, reverse Leaky layout,
or corrupt the function census. Both production inverse and admission must reject
every corrupted candidate.

Source sealing and two cold builds are separate from numerical qualification.
Every operator matrix, mixed graph, lifecycle and memory-failure check must run on
this1036 image before its bounded integration is qualified. Existing1027 or1029
results do not transfer. This package does not replace the canonical800 source or
close any complete PyTorch declaration or system contract.
