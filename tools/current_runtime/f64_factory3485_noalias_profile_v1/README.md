# Alias-free F64 cold-build profile

This profile binds the complete E48 source, the deterministic 30-unit
partition, two independent native cold builds and the original artifact-only
runtime reader. Its fixed source is 11,598,882 bytes with SHA256
`e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d`.

The whole cold-consumer lock is
`2b335d98d95f941f818564f40373d84446117ea3000250d2ffd61d431ae95fe5`,
covering all 66 files of `portable_f64_factory3485_noalias_cold_v1`.
The required profile is `SOURCE_DERIVED_FRESH_COLD_3485_NOALIAS` and the
module prefix is `hiafactory3485noalias`.

`derive_profile.py` records eight exact source and path edits to the previous
complete profile and reconstructs every original byte in reverse. All
original declarations remain; only the explicit source-size and metadata-path
literals change inside three functions. The original 96-artifact population,
both-cold requirement, physical file checks, strict JSON parsing, complete
source context checks and original process budgets remain active.

The source interpreter is selected from both actual cold plans. It must be
the exact CPython 3.12.16 executable and physical record used by both source
runs. The caller's interpreter is not substituted. `runtime_binding.py`,
`source_interpreter.py`, the original dense partitioner and the original
source-process runner retain their full fixed bytes.

Actual isolated helper execution passed the full 66-file consumer binding,
all eleven previous refusals and the additional stale-BF-lock refusal. Both
original source children passed their permanent child audit boundary and
subsequent parent continuation checks. Complete metadata-recipe generation,
inverse and Python compilation passed without executing its qualification
function. Each child retains the original 1,200-second limit, 15-second
cleanup, 4 GiB address-space limit and one CPU.

These helper results are source-consumer checks. Admission still requires
the actual two complete native builds and their original records. The
original numerical groups and thresholds are unchanged, and no previous
source's numerical qualification transfers to E48.

Complete execution records and original bytes are preserved under
`reports/f64_factory3485_noalias_profile_v1/complete-consumer-v1`.
