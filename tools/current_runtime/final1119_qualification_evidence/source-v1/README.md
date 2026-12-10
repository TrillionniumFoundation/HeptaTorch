# Final 1119 PReLU and nan_to_num qualification sources

This batch publishes frozen qualification sources and actual source-admission
results. It does not grant native numerical qualification. Both execution chains
wait for the one actual 1119 cold build and will run their complete producers and
pure readers on that exact executable. No earlier image's result transfers.

## Exact candidate

| Role | SHA-256 |
| --- | --- |
| 1,119-function HIA source | `a34c68c178956dab15d130ace1fae98b6465c6548ab255b6a80409e48e3d2a17` |
| Candidate project | `133597d8e6b774081b44d72bc9b7631991539a7c833ec7d4c8b78e40bca97bf0` |
| Candidate source contract | `027193c3e00baaf07470d8e9b0ec78eb7d1fa103940d2c84c5c1e12686be839a` |
| PReLU qualification contract | `7122fc741fdce3dec8d29ff68931363a8641609190be16a4fb31ce737e680329` |
| nan_to_num qualification contract | `cc602a34082e99cc84bb4fa6374e5d2180ed89132913650dc1db09fce2b3d65d` |

Both source sealers actually reconstructed the complete original-800 source
chain from the final candidate. PReLU source admission took 291.0818 seconds;
nan_to_num took 290.2938 seconds. Both coordinators ended with authoritative exit
0, complete durable stdout and stderr, and zero stderr bytes. The full process
receipts, source manifests, inverse proofs and source controls accompany this
batch. Syntax checks alone were not used as completion evidence.

## Frozen gates

| Operator | Main cases | First backwards | Refusal cases | Lifecycle cases | Actual allocation-pressure gates required |
| --- | ---: | ---: | ---: | ---: | ---: |
| PReLU | 11,152 | 9,767 | 57 | 103 | 2 |
| nan_to_num | 9,872 | 4,936 | 204 | 43 | 2 |

PReLU preserves the previously published complete positive corpus and every
positive predicate. The final directory is a byte-identical copy of the 23
corrected fixture-v3 source files, with a newly admitted 1119 source contract.
The original unsupported private-scalar fixtures and their failures remain in
the earlier version. The explicit fixture derivation records the two corrected
PReLU refusal inputs; it does not claim those old input bytes were unchanged.
All 57 refusal cases and their statuses remain required. The new candidate also
contains the separately recorded PReLU block-parameter ABI correction; the old
1102 parser failure is not reclassified as a success.

nan_to_num has a new, independently frozen operator corpus. Its 9,872 cases cover
ranks 0-4, all eight presence masks, 34 raw F64 parameter boundaries, scalar
input/seed special-value cross products, vector tails, dense axis orders,
transposed, gapped, singleton, overlapping and zero-stride views, offsets, empty
shapes and independent seed layouts. Its 204 refusal inputs cover unsupported
dtypes, illegal presence bits and the reserved word. These bounded wire refusals
do not claim that PyTorch rejects supported operations outside native F32 scope.
The 43 lifecycle cases and two real OS allocation-pressure gates remain mandatory.

The nan_to_num reference-only run completed the entire frozen corpus and all
lifecycle/refusal/resource reference observations under CPython 3.12. All eleven
original oracle provenance checks and all 12,567 installed members passed before
and after that run. The source controls executed 27 corpus/source negative
controls and 36 framework inverse tamper refusals. Complete summary reports are
included here; the large raw reference observations remain on the execution host
and are not claimed to have been uploaded in this source batch.

Both pure readers consume every recorded request, response and full physical
Owner and replay the original numerical, metadata, alias, lifetime, rollback and
resource predicates without executing Torch or native programs. They reuse the
frozen comparison functions. They are not claimed to be independent mathematical
reimplementations of every predicate.

## One cold dependency, no fallback

The only accepted cold job is `1a260f365c8-10ced-507f`, rooted at
`integrated-activation1119/cold-v1`. Each dependent controller requires that job's
actual authoritative success record, complete chain and pair reports, both build
receipts, the exact candidate identities and byte-identical executable hashes.
Any failure, mismatched identity or bounded wait expiry prevents native execution.

The PReLU dependency job is `1a260fb89b0-10ced-50f9`; nan_to_num is
`1a260fb8de8-10ced-50fb`. Both wait without holding the oracle lock. Actual
qualification uses the paired private35 CPython 3.12 environment and its single
strict lock, so concurrent waiters cannot overlap reference execution. The
controller does not launch a replacement cold build or retry a failed suite.

At this source-publication checkpoint, both native suites and their complete
pure replays remain pending. The fixed oracle build and the larger project's
target commit are recorded separately. Global equivalence between those commits,
higher derivatives, other dtypes/backends and a complete PyTorch replacement are
not claimed.
