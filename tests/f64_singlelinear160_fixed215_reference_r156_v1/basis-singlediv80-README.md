# Fixed215 F64 division with exactly one gradient leaf

80 literal cases project the 40 distinct-parent original division cases to each gradient side. Geometry, strides, offsets, physical bits, retained gradients and literal lifetime actions remain fixed. Only left-gradient cases 36, 39, 42 and 45 replace the old Saved-error action with a success action using the same seed index 1 and retain_graph=False, because their mutated numerator is not a Saved dependency.

The complete original F64 collector is inverted with exactly three substitutions: operator dispatch, graph node classification, and the new action's unchanged seed/retain routing. No expected numeric value, Version, layout or lifecycle snapshot is computed by this package. Released no-gradient operands retain the original collector's public None observation.

All original fixed215 provenance, eleven predicates, actual PID/argv, single-thread AVX2/RNG checks and complete 17467-private/12567-official before/after custody checks remain required. The inherited division and sub reference source inverses are included in full. This package does not qualify a native implementation.
