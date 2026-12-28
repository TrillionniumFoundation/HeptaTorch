# Complex leaf export, copy gradients, and inline memory formats

These exact source changes address three observed failures on fresh original65 image 9b7dbdf3471026ecd859f199f54bbc70acd11b559ba2396d3f8f6db8258f6121. The original native observations are committed under validation/r47-complex-real-fresh65-native-diagnostics-v1.

1. The typed complex export dispatcher already validates strict complex ownership. The export routine incorrectly required normalization_cast_graph == 2, rejecting valid leaf/view graphs classified 1. It now accepts exactly 1 or 2, retaining the complete graph check and all dtype, width, range and output-capacity checks. publicinspect_lookup_v1 is unchanged.
2. A same-dtype public copy (kind 64162) previously marked first-gradient copy layout only for FP16/BF16. The exact range now includes types 5 through 8, so C64/C128 follow the existing first-copy version semantics. Other kinds, parent dtype matching and prior layout rules remain unchanged.
3. Both clients now route enabled-gradient inline C64/C128 channels_last operations directly to HIA command 108 with mode 2. The existing rank check handles mode 3 errors. Previously they issued mode 0 and attempted a second legacy command 143 copy. The original half route is unchanged; disabled-gradient, untracked and C32-target routes remain as before.

The controller composes these two HIA changes with the already executed public complex-real dispatcher patch. Aggregate delta against c6d8 is five instructions, with no new functions, blocks or call sites. The complete 64 units, original 65 compiler/linker children, 14 limits, 16 MiB image bound and 600-second/4-GiB process supervision remain fixed. All 110 inputs are byte-bound before composition; 104 files remain identical, two source units plus runtime/manifest and two client files change. The historical source82 client stays unchanged.

This directory freezes complete source endpoints and exact reversible edits. Static controls do not claim SOURCE or native success. New construction and native outcomes will be recorded separately, including failures.
