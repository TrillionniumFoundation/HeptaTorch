# Native F32 tanh on complete graph3348

This exact source producer joins the independent integer Q60 tanh component (three new functions and one complete forward-word replacement) to the frozen 3348 graph. It verifies the complete shared original forward function and reproduces every original3348 byte through an inverse, including its header and separators. All other3347 functions, the graph allocator, VJP, Version, Saved, Owner, F64 behavior and 57/58 protocol bodies remain byte-identical.

The component uses integer Q60 multiplication and division, a polynomial whose coefficients follow the differential identity t'=1-t*t, double-angle reconstruction, and direct binary32 ties-to-even packing. It does not use F64 tensor math or embed expected tensor words. Its original full source capsule, mathematical coefficients, source admission, and complete inverse are preserved as component files. Source admission alone is not numerical qualification.

Run python3 -I -S -B compose.py --parent EXACT3348 --output NEW_DIRECTORY. The original16 literal cases and all14 strict fields remain unchanged. The old3348 eight tanh failures remain immutable; this candidate requires independent cold builds and real strict observation.
