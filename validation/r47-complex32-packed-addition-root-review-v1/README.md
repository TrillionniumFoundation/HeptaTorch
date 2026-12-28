# C32 packed gradient addition: actual integer HIA component

The original dtype13 path treated two packed F16 components as one F64 word. The candidate decodes the real and imaginary halves independently, invokes the unchanged original HIA conversion and addition routines, then packs the two F16 results.

The executed component completed 3,957 controls and rejected five source mutants. An independent integer half-lattice oracle covers signed zero, subnormals, infinities, NaNs and ties-to-even rounding. The original frozen case 792 yields the exact three expected raw gradient arrays; Owner binding and version flow were not executed by this arithmetic component.

The root reviewer read all 22 Git members, checked the complete before/after inverse, matched 20 aggregate function bodies against the pinned current 4,460-function definition index, and read the complete original rng03 support file to verify the remaining two functions. The compressed proof bytes were read and checked; its 719,900-byte decoded contents were checked by the executed original model entry, not independently decompressed in the root review.

Model execution took 4.571307739999611 seconds (4.267875858 CPU seconds); the bounded child completed in 5.015079231990967 seconds with exit 0. Original budgets remain 60 CPU seconds, 90 wall seconds, and 2 GiB address space. The original VM and primitive whitelist were unchanged.

This is a real HIA arithmetic implementation and its component evidence. C32 construction, strict Owner admission, public dispatch, full SOURCE, original 65-child construction and native 3043-case qualification remain open.
