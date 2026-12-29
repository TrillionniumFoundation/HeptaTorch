# F32 multi-axis sum native regression, R53

run.py executes a frozen 76-case plan against one complete fourteen-file client and one explicitly hashed native ELF. Required arguments are --client, --binary, --output and --label. Use a fresh output directory for every run.

Run the same plan with candidate/client14 and candidate/canonical-client14, then preserve the same-plan R51 baseline results.

The independent oracle enumerates source/output coordinates, accumulates exactly representable dyadic F32 values, and expands explicit backward seeds. HIA native commands perform every tensor operation and gradient computation. This finite analytic regression does not establish general PyTorch reference qualification.

Coverage includes rank-zero through rank-four input; nonadjacent, reordered, negative and empty axis tuples; list dimensions; functional sum; both keepdim choices; tracked and untracked input; zero-sized dimensions; transpose input; shared sum/product graphs; retained second backward; duplicate/out-of-range/type rejection; malformed native mask, reserved bits and keep flags; same-session recovery; ordinary sum and legacy/multi-axis mean controls.

Each case records a fresh native transport, complete output and gradient byte comparisons, shapes, Owner audits, clean process termination and complete request/response frame readback. Client/native input hashes are checked before and after execution. Failed cases and traces remain in their original output directories; any case, frame, EOF, cleanup or identity failure returns nonzero.

## Recorded results

Candidate matching and canonical clients each passed 76/76. The unchanged R51 matching and canonical clients each passed 4/76; their 72 failures remain visible as baseline evidence. All four runs completed with zero stderr and unchanged client/native hashes.

evidence/NATIVE_RESULTS.json.gz contains the complete four reports and frozen plan. evidence/TRACE_FRAMES.tar.xz preserves every original test output, raw request/response frame stream, frame index, transport record, process log, case result and summary. TRACE_INDEX.json inside the archive records every member hash. Packaging reopened the archive and verified every member and its unchanged source bytes.

The complete traces contain 7,234 verified frames across 304 native cases, including 5,549 candidate frames. The oracle is independent coordinate projection and exact dyadic sums/adjoints.
