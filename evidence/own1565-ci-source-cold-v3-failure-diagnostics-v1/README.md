# Original own1565 CI failure diagnostics

This package proposes one new, read-only diagnostic workflow for ROOT review.
It does not retry or rerun the original product workflow.

The original product commit is cb661b85b272759dbcaa3fcb9b25cdaf10d0ee8b.
Its run 49344264769, attempt 1, job 151847661173 finished with conclusion
failure. The job ran from 2026-12-14T17:26:32Z to 17:27:43Z. Step 8 reported
launcher-execution failure. The full original job log is 130,734 bytes,
SHA256 db1054b9639971ca5d0830b9bdd01ed8df6b038339db1189da689f4a04c06940.
The outer report preserves SOURCE=null and cold=null. Its preceding artifact,
product materialization and environment derivation phases reported exit 0; the
actual 5,835-byte derivation exactly matched the frozen c8140618... identity.
The actual disk gate reported 90,877,407,232 available bytes against 16 GiB.
Those observations do not establish why the child failed.

## Exact original artifact

Artifact 16785514437 is named own1565-ci-source-cold-v3-49344264769-1.
Its complete ZIP is 42,445,567 bytes with SHA256
43cfd641221c9189db40c76423b500a7d1e975924555de6fa856e904f7915268.
The original upload log declared 1,049 files. The original run/artifact metadata
and full job log are retained in this review. The connector download returned a
file reference rather than inline bytes; the local executor was unavailable.
A separate generic metadata URL was explicitly rejected and was not retried;
the successful original run-artifact collection supplies the frozen record.

## Proposed diagnostic execution

The sole active workflow leaf is
.github/workflows/own1565-ci-source-cold-v3-diagnostics.yml.
It triggers only on branch pushes changing that exact workflow. It uses the
original GET-only download and redirect credential separation. It first reads
the exact failed original run and artifact metadata, then downloads the entire
ZIP and checks its complete length and SHA256.

It parses the complete ZIP central directory, rejecting duplicate or noncanonical
paths, links, special files, encryption and unsupported compression. It never
extracts or executes a member. It emits the complete directory and original
bytes for the explicit 67-path set in diagnostic_paths(): outer pipeline
stdout/stderr/result/failure, each of four adapter launchers, execution status
and disk/alias records, and SOURCE/cold requests, streams and child receipts.
Every present selected file is emitted in full with SHA256 and CRC/EOF checks;
each absent requested path is explicitly listed. No suffix search selects
arbitrary historical source reports or controls.

The original bounds remain 300 seconds, 60 CPU seconds, 512 MiB address space,
10 workflow minutes and 8,192-byte transport chunks. A selected file may be at
most 2 MiB; all selected files at most 8 MiB; complete directory JSON at most
4 MiB. Declared ZIP directory bounds are 20,000 members, 2 GiB per member and
32 GiB total uncompressed. Oversize or malformed input produces a recorded
failure, never truncated success. The already fixed compressed ZIP is below the
earlier 64 MiB transport scope.

This job does not emit the whole 42 MiB ZIP. It verifies that whole archive
locally but emits only its complete directory and the complete selected bodies.
Unselected member bodies are not decompressed or assigned individual content
hashes. The separately frozen whole-ZIP transport is retained as an inactive
review file; it is not installed in .github/workflows by this manifest.

## Derivation and readback

The 13 metadata changes from the previously completed witness transport are
preserved in complete-transport-derivation.json. The 14 subsequent complete
diagnostic changes are preserved in diagnostic-workflow-complete-derivation.json;
both full source endpoints and whole inverse are present.

The bounded V8 receiver independently reconstructs every part, checks all
metadata, exact 67-path selection, full directory, absent set, each selected
whole body and original run failure. It preserves selected JSON as raw bytes,
so inode and nanosecond values are not rounded by JavaScript parsing. ZIP mode
fields are not promoted to historical physical metadata.

V8 syntax construction and complete literal forward/inverse checks passed.
Python AST, diagnostic execution and actual artifact body readback have not
occurred. Only ROOT may publish the workflow. No Actions dispatch, rerun,
H process, source change, ref write or original qualification is included.
