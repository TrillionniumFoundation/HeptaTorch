# Exact tracked115 artifact report reader

This is a new independent single-session reader for artifact 17700487853 from
run 51423955406, job 158899378244, source head
fcdbb14bfe1fca23a5b24e03410e355a899c235e. The original 115 job log is closed.
The earlier R104 archive session and its budget remain permanently closed.

The actual tracked SOURCE job and its own validator passed, but the original
2 MiB console retained this large report as INDEX only. This reader recovers
the unchanged original report bytes. It does not rerun the original controls,
execute a model, or grant numerical qualification.

## Fixed objects and bounds

| Object | Bytes | SHA-256 |
| --- | ---: | --- |
| Whole original ZIP | 1920130 | e97a9dc1b361e23e7a7738e53c2950c71ca73905b44d97bb466795adc18ef364 |
| Original controls/source-report.json | 1563857 | bbf49e08421a3a6e50d24525ee07bd390abd3c0042626df1c2b9abdd34f40fe4 |

The report Git blob must be 82fd972f9790eeae9bd46d178c85c6200fe1f72c.
ZIP and target bounds remain 2 MiB; one extra byte may be consumed only to detect
a violated bound. Directory metadata is limited to 8,192 entries and each member
name to 4,096 UTF-8 bytes.

The complete ZIP is read to EOF and checked against its fixed byte count and
SHA-256 before directory admission. Canonical relative POSIX paths, duplicate
canonical names, links, special files, encryption and traversal are checked.
Only the unique member equal to, or ending in, controls/source-report.json is
decompressed. The unique suffix accommodates the uploader's archive root
without guessing it. The fixed whole ZIP and exact report identities bind the
selected bytes, and the actual full member name is retained.

The target requires exact declared size, stored/deflated compression, complete
EOF, ZIP CRC, all three report identities and a strict UTF-8 round trip.
No extract, extractall, testzip or other-member decompression is performed.

## Single activation and session

Only this directory's exact session-request.json path triggers the workflow
on hia/continuation-20261215. Changing the reader, README or workflow alone does
not automatically download the artifact again. There is no workflow_dispatch.
Both job and program require run attempt 1; capture additionally checks the
repository, push event and branch.

The request is hard-bound in reader and bootstrap. An altered request fails
before any archive request unless a separately reviewed code successor also
changes that binding. Root remains the sole ref writer and must retain the
closed-session receipt. A failed or interrupted opened session does not
authorize retry, job rerun, R104 reopening, another ID or another endpoint.

Permissions are actions: read and contents: read. Checkout credentials are not
persisted. Exact source reads, compilation and eighteen offline SOURCE controls
precede the step that receives the read token.

At most one GET targets the fixed GitHub artifact ZIP endpoint. Redirects and
retries are not followed automatically. One302/307 may supply an HTTPS location
on the request's closed storage hostname list. A new storage Request carries
neither Authorization nor Cookie, and a further redirect is refused.
Signed URLs, queries, tokens and credential header values are never printed or
saved. Environment proxy settings are not used.

Socket operations are bounded to 30 seconds. Capture has a 240-second external
timeout and 30-second kill grace. Offline SOURCE has 120 seconds plus 30 seconds.
Repository paths are not written; all runtime evidence uses a fresh directory
under the runner temporary directory.

## Complete JSON-escaped UTF-8 transport

After whole-byte verification the original raw report is split into at most
16 KiB UTF-8 parts at character boundaries. Each JSON envelope contains original
part text, ordinal, original byte offset and all three identities. The report
is never parsed and reserialized, filtered, shortened or regenerated.

The prefix is TRACKED115-ARTIFACT-REPORT followed by one JSON object. One begin,
all ordered part records and one end are required. The entire stream, including
GitHub command-disable/enable lines, is assembled and measured before its first
report part is written. It must fit 2 MiB with 64 KiB reserved for nonpayload
console material. Overflow fails with zero report parts; no case is dropped.

GitHub command processing is disabled while raw-derived JSON is emitted.
Its fresh delimiter is checked absent from the entire encoded data and carries
no credential. Complete raw ZIP, raw report, source controls, directory metadata,
frame stream and session receipts are retained in the reader job artifact.

decode_complete_frames.js reconstructs only the new reader job's complete
sequence. It verifies every ordinal, offset, part identity, whole identity and
fixed session/artifact context. It preserves large integer lexemes by joining
original UTF-8 strings without parsing or reserializing the recovered report.

## SOURCE and review state

The eighteen offline controls cover a valid ZIP, duplicate/path/traversal/link
errors, missing/double/oversized target, ZIP/report identity errors, CRC failure,
invalid UTF-8, exact escaped UTF-8 reconstruction across a part boundary,
console overflow, redirect credential/host restrictions, disabled automatic
redirects and an existing session directory.

The author completed hosted source construction, full Git blob readback and
nine hosted decoder checks. No actual CPython SOURCE, artifact session, archive
download or job-log retrieval occurred while authoring. Actual Python 3.12
compilation and all 18 controls remain mandatory CI gates before token exposure
and before the independent artifact session opens. No independent peer review
is claimed in this package.
