# Recovered shared CPU source

`run.json` is the original source-only execution receipt from the new ROG
workspace. Its SHA-256 is
`2b629456339fb16e5a3aaf656d6fc67015a06657f454f050ff19c02c23a27888`.
All 1,936 recorded input files were checked unchanged before completion.

The resulting aggregate has 841 HIA functions and 16 compilation units:
`e1277c28d0011c5f2f08de744e6a321231dfe28ec53c0a59b63f76dd63c072e1`.
It combines the pinned spatial/AD source, floating pointwise operators,
axis product and extrema, the current800 runtime repairs and public F64
views, and native F64 square/reciprocal/sign. The two bias-first command
constants move from126 to133; signbit retains126.

This receipt records `SOURCE_CHECKED_NATIVE_NOT_RUN`. It does not establish
native numerical, ownership, allocation-refusal, or whole-PyTorch coverage.
It grants no schema, derivative, or subsystem credit. Later cold builds and
actual locked-Torch runs must retain their own original receipts.

The former execution workspace disconnected before its fourth publication.
Its previously observed845/848 results are not substituted for execution
of this newly reconstructed source. Recovered count/logical source files
and the explicitly reconstructed composer retain their separate recovery
notes and identities.
