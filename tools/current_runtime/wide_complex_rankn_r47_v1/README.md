# Wide complex rank-N tracked leaf and integer conversion

This increment extends the current R47 HIA implementation for complex64 and
complex128 tracked rank-N leaves and conversion. The immutable base is the
joint C32 fill and wide low-rank integer endpoint with source index 1d958c1f.

## Exact implementation

INTEGRATE.py composes eight existing HIA functions and the literal-command
dtype whitelist in both complete clients. High-rank type admission remains
bounded by rank 64. Every existing graph, Owner, storage, generation, version
and geometry check stays active. All aggregate ABIs, 64 physical units and 14
original limits are unchanged. The source adds 14 instructions.

## Native evidence

Fresh original 65-process cold compilation and linking passed. Image 1f31cbe1
is 16,769,024 bytes, with 8,192 bytes remaining under the original 16 MiB limit.
Each client independently passes all 24 selected original high-rank integer
cases and all 34 previous regression cases, using the unchanged reference
observations, strict comparer, full Owner captures and native replay.

Actual Owner full-HIA controls also pass four positive and sixteen negative
checks. The controls explicitly cover unchanged enable, disabling the leaf,
illegal flag, rank 65, invalid requires state, graph kind, absent view row,
storage loss, invalid storage offset and wrong dtype. The first two harness
revisions and their mistaken expectations remain in the evidence archive.

## Remaining failure boundary

All 12 selected original high-rank complex64/128 to complex32 cases still
mismatch here. Dense/empty construction and forward conversion now match;
backward reaches a retained-gradient type gate for complex64 and an invalid
16-byte scalar load/store for complex128. Four strided source cases still
reject. These original observations and actual Owner traces are retained.

This is a scoped native implementation increment. It does not qualify the
complete original3043 population or close the full PyTorch replacement goal.
ACTUAL_RESULTS.json states exact selections, results and remaining failures;
EVIDENCE_LOCATION.json binds the full lossless archive and member index.
