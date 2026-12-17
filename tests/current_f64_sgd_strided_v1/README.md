# Fresh bounded F64 SGD layout reference

This is an independent 56-case literal input population for current3151. It does not reuse the numerical qualification of the older 56-case Saved suite.

The population contains 16 distinct layout recipes for each of neg, square, and multiplication by a held noAD scalar, plus eight raw special-value hole layouts. It covers rank0 through rank4, zero elements, 256 elements, positive storage offsets, transposes, axis permutations, singleton strides, and nonzero unused Storage words. Each case has seven actual events: three backward attempts, three SGD calls, and one gradient-binding clear. The complete corpus requires 392 events, 168 backward calls, 168 SGD calls, and 32 genuine Saved-version errors. Sixteen cases retain the target gradient. Every expected numerical value, bit pattern, geometry, identity, and Version must come from the fixed actual Oracle.

All original optimizer arguments, observed fields, independently held gradients, public parent releases, raw storage snapshots, and before/after Oracle/source predicates remain in the complete original collector. The original physical P8 reader runs before and after. The shared D lock must be the same real inode; the collector acquires it nonblockingly. Full stderr remains strictly empty. No prior warning event is admitted by this new scope.

The source preflight independently checks all literal input addresses are in bounds and unique. That input check is not a replacement for the native nonoverlap validator or a computation of expected numerical outputs. The production scope is the original contiguous domain plus the sufficient unchanged leaflayout2849_nonoverlap test; it does not claim arbitrary injective stride support.

At this publication, source text has only been constructed and its upper whole-source inverses checked in JavaScript. No new Python source preflight, Torch capture, native run, or raw replay is claimed yet.
