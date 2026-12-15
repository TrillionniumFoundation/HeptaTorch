# Guarded2191 complete layout: independent CI passed

GitHub Actions run [49546739070](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49546739070)
completed successfully on source commit
`a597432953ba9bbc162b9f19ee2729b184806814`, attempt 1.
The official run, job steps, artifact metadata and entire decoded job log
are retained alongside a separately executed verifier.

The independent runner rebuilt the pinned HIA compiler and linker, recovered
491 text inputs only after verifying all 93625 original archive members,
and produced two fresh runtime builds with 527 artifacts each. Both produced
the same 8347648-byte ELF
`7e9d7b59fb7c4da0d5eba593da4ee8758b85cac98f495a202c88d4cfce443c18`.

The complete gate passed 7050 native matrix cases (repeat2004, boundary432,
expand2814 and unfold1800), 6912 newly executed actual Torch references,
original protocol/dimension/AD/allocation controls, isolation8 and integration36.
Full expand Owner readback reconstructed all 21951 observations and 16274
unique Owners, covering 102845845872 logical raw bytes without sampling.
The before/after source, build and private-reference checks also passed.
This independent runner's complete private installation contains 17467 files;
its count is derived from its actual frozen installation manifest.

The final artifact is `16885238581`, 1255686067 bytes, SHA-256
`1123db681bc68a9798647e0eae28f90c0aa42143e8d9cb77f1985f0896d880eb`.
Its identity matches both the upload log and official artifact response.
The GitHub artifact currently expires at the timestamp preserved in
official-artifacts.json. This external check reads the complete decoded job
log and official metadata; it does not claim to have downloaded and rehashed
the artifact ZIP.

The original in-job gate record is retained unchanged, including its
pending-artifact fields. qualification.json resolves that pending condition
using the subsequent official successful run and finalized artifact.

This closes the independent-CI gate for the bounded guarded2191 layout
population. It adds no original35 cases and does not qualify the separate
217/220 mixed autograd graph or declare the full PyTorch rewrite complete.
