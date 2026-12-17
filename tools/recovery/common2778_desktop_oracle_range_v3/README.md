# Exact-origin short-body recovery, version 3

This is a transport-only successor to the failed version 2 attempt. It does not
change the original Oracle installation checks, 600-second pip stage, or any
native, reference or numerical acceptance predicate.

The original job `1a28351381b-774e-1480` failed after 554.5958859678358 seconds.
Range 8 advertised 1,048,576 bytes with the expected HTTP 206, exact original URL,
strong ETag and Content-Range, but ended at 1,032,192 bytes. The strict length
check rejected it. Thirty-eight ranges succeeded; 161 were never started after
the global stop. Version 2 remains FAIL, including all original bytes and logs.

The new output is only
`/tmp/HeptaTorch-common2778-desktop-oracle-inputs-v3`. The complete old producer
is retained as `original-range.py`. The new driver proves its whole-file inverse:
only the explicit transport timeout and complete source/census hooks change in
the old supervisor entry. The original HTTP request/response, identity, PID,
starttime, pidfd, process cleanup and both EOF predicates retain their bodies.

Before any request, every old file and each of the 38 successful parts is
rehashed with its physical identity. Successful parts are copied to the new
canonical partition with complete original request/response bytes and explicit
origin records. They are not relabeled as new requests. Each missing range
allows at most two **new** requests. Only a short body or typed connection
failure permits a second attempt; changed URL, ETag, range, length, encoding,
HTTP error, certificate failure, cancellation and output errors do not.
Every failed attempt remains separately recorded.

The final acceptance still requires all 200 disjoint ordered ranges, all
209,530,490 original bytes, SHA256
`0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3`,
and the CRC of all 13,337 original ZIP members. The complete failed v2 tree is
checked again before success.

The explicit new transport profile has 16 concurrent requests, 1 MiB ranges,
45-second socket timeout, a finite 7,200-second parent deadline, 800 MiB output
cap with a 768 MiB early stop, and unchanged 3 GiB startup / 2 GiB running disk
and memory floors. The deadline accounts for the observed roughly 40 MB in
554 seconds and at most two new attempts for each missing range. This describes
network transport time; it is not a claim of numerical work or of the original
single-request download passing.

`check.py` executes the complete original header refusals and explicit offline
tiny-file/copy/retry fixtures. It rejects malformed origins and verifies finite
retry dispatch. Its stubs are marked, and it cannot qualify an actual wheel.
`run.py --execute --output <the exact new output>` requires that actual fixture
report and unchanged producer identities first. All actual download results,
installation, and subsequent HIA qualifications remain separate.
