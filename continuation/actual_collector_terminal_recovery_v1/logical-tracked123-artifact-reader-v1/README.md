# Exact actual123 original-report reader

This is a new, bounded reader for one new artifact. It does not replace, reopen, or modify the old tracked115 reader or any earlier archive/log budget. The root owns budget R125 and remains the only ref writer and CI initiator. This candidate author has performed no artifact GET, job-log GET, storage download, CI trigger, or ref mutation.

## Fixed source and original bytes

The source is run **51446512745**, job **158976921256**, head **3223a65c25a477a7e7369b398bdb614fba6d974b**. Its successful original terminal records two INDEX-only reports. Their full original report bodies have not been read by this candidate author. An INDEX record is not admitted as a complete report.

Artifact **17709869160**, named **public-logical-tracked-owner-source-51446512745-1**, has exactly **24,123,176 bytes** and SHA-256 **c59c2f3d8a76253bf3dd87ea8168cdf358809d8999be132f77d3fc39035a5334**. These values were also checked against the complete, already-captured original terminal. No new artifact metadata request was needed.

| Role | Exact ZIP member | Original bytes | Git blob SHA | SHA-256 | Raw part count |
| --- | --- | ---: | --- | --- | ---: |
| main | controls/source-report.json | 2,598,387 | e313ab751742bd18afbef66bd0dd3100faa9a5ea | 4537ec72c7140b7a659da9fd3f1618ce5202f4b41a74dc356f7bcb7e32e89c41 | 7 |
| tracked | controls/tracked-owner-source/source-report.json | 1,563,713 | 34fbc182c1db988d048e06250a49d96c583b6c92 | 7c7ba5bfce48ee9a152796005adc5e993a35a04ccc3e206a4f9023b6fa9e70e6 | 4 |

The source workflow uploads one plain directory through upload-artifact at ea165f8d65b6e75b540449e92b4886f43607fa02. Complete pinned Action, Toolkit 2.3.2, archiver 7.0.1, and archiver-utils 5.0.2 sources prove how the directory root is removed and the leading slash is sanitized. The two exact names above have no leading scope-directory component. The runtime still verifies both names and both complete identities; it has no suffix, basename, or fuzzy fallback. All ZIP member headers undergo the original path, duplicate, type, encryption, and name checks before either target is opened. Only the two selected member bodies are decompressed.

## New limits and preserved bounds

The old reader at c4586b9d2217f9359513c4008d9b51d762482605 had a 2 MiB archive/member contract. That contract is incompatible with this different 24 MB artifact and the 2.6 MB main report. The root explicitly authorized a new contract using the exact already-known artifact and member sizes. The original files and budgets stay unchanged.

| Bound | New contract |
| --- | --- |
| Archive | Exactly 24,123,176 bytes, with one extra byte read to detect overflow and full fixed digest verification |
| Main member | At most, and expected exactly, 2,598,387 bytes |
| Tracked member | At most, and expected exactly, 1,563,713 bytes |
| Combined target bodies | Exactly 4,162,100 bytes |
| Complete ZIP headers | At most 8,192 entries |
| Member name | At most 4,096 UTF8 bytes; original canonical path and type guards |
| Console | Original 2,097,152-byte cap with original 65,536-byte reserve |
| Console frame body | Original 16,384-byte UTF8 boundaries |
| Immutable raw report part | At most 400,000 bytes, cut only between UTF8 codepoints |
| Git blob API reply | At most 800,000 bytes, full EOF and metadata/body verification |
| Artifact network | One fixed API GET and one allowed-host storage GET; no retries |
| Blob network | Eleven POSTs and eleven whole GETs, one pair per part; no retries |
| Shared capture wall time | Original 240 seconds, socket at most 30 seconds |
| Workflow capture | Original timeout 240 seconds plus kill-after 30 seconds; step five minutes |
| Workflow offline SOURCE | Original timeout 120 seconds plus kill-after 30 seconds; step three minutes |
| Job | Original ten minutes |

The legacy `MAX_MEMBER = 2097152` remains solely for the unchanged original eighteen offline controls. Production selection uses `EXACT_MEMBER_LIMITS`. Direct API 200 downloads are rejected: this new session explicitly requires the one API redirect and one storage request authorized by the root.

## SOURCE before any artifact request

The complete original `source_controls` function is byte-for-byte preserved. Of the original 23 top-level function/class regions, 19 remain byte-identical. The changed four are the fixed request reader, new-artifact download binding, capture coordinator, and main dispatch. Full before/after functions, all literal edits, and whole forward/inverse replays are retained in `full-derivation-routes.json`.

The new isolated CPython 3.12 SOURCE phase first runs all original eighteen cases and whole-reads their saved report. It then runs twenty-two new cases. They exercise real new ZIP/UTF8/HTTP-parsing functions with synthetic archives and a local fake opener. Cases include exact two-member selection while leaving an invalid-UTF8 shadow body unopened; missing/duplicate/unsafe members; both exact size limits; CRC, complete identity, and UTF8 rejection; real 2,598,387- and 1,563,713-byte fixtures; all eleven actual split-and-join paths; multibyte boundaries; all eleven fake POST/complete-GET pairs; malformed content, metadata, Base64, redirects, oversized replies, expired deadlines, request budgets, and complete manifest framing.

The source phase has no injected capture token. The complete SOURCE40 and SOURCE18 reports must both pass, match this exact program and request, and remain physically unchanged before the capture code exposes its token or calls the fixed artifact endpoint. No Python execution has occurred in the hosted authoring context; these forty controls are a mandatory gate in the proposed CI job.

The separate root decoder has eighteen hosted JavaScript SOURCE controls, all executed successfully during construction. They reconstruct 4,162,100 synthetic original bytes from eleven complete local IO fixtures; reject missing, duplicate, altered, or displaced frames; reject the wrong source, storage count, member, part path, receipt, and request; check both complete raw SOURCE reports; preserve a 19-digit timestamp inside a raw JSON string; and reject both per-part and whole-original byte tampering. These are explicitly synthetic controls, not actual recovered reports.

## Immutable original report parts

The capture token has exactly `actions: read` and `contents: write`. It is supplied only to the capture step as `HEPTA_ARTIFACT_BLOB_TOKEN`, popped from the environment, and never written into receipts, stdout, errors, or saved request objects. The additional contents permission is necessary to create immutable Git blobs. The implementation permits only:

- GET of the one fixed artifact API URL and one validated storage URL, with no Authorization or Cookie on the storage request.
- POST to `https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/blobs`.
- GET from that same fixed repository's Git blobs endpoint using each locally computed expected SHA.

It does not call ref, tree, commit, dispatch, or rerun endpoints. Blob wire payloads use Base64; the Git blob's bytes remain the original UTF8 report substring. The report is never JSON-decoded and reserialized for transport. Every POST must return the locally computed Git blob identity; its subsequent complete GET must match SHA, size, Base64 syntax, UTF8 roundtrip, and the original complete bytes plus all three identities.

Before the first blob POST, the reader constructs the entire prospective complete manifest and framed console stream, including complete raw SOURCE40/SOURCE18 reports. It rejects an overflow before any part upload. After all eleven real complete GETs, every receipt must exactly match the prospective manifest. Only then is the complete success manifest emitted. A failure emits a bounded failure receipt, closes the session without retry, and never emits a complete success manifest. All local raw archive/report/part bytes, SOURCE reports, intents, and receipts are retained through the existing pinned always-running upload-artifact step.

GitHub's documented endpoint permissions are at https://docs.github.com/en/rest/git/blobs and https://docs.github.com/en/rest/actions/artifacts . Token permissions are job-scoped; endpoint restriction and token handling are implemented by this fixed program.

## Root completion sequence

1. Review this READY and the immutable whole-byte candidate. Publish the new request, new workflow, program, supporting proof, and dependency files in the single root commit.
2. The new request path triggers one branch push run. The workflow and Python entry both require the expected repository, branch push, and first run attempt. The root's R125 ledger authorizes this initial activation only; the activation request must not be edited/reintroduced to open another session.
3. Confirm the SOURCE40 gate passed before any capture. The new job alone consumes the one new archive session. Old115, Owner, and original123 log/archive budgets remain closed.
4. Capture this new reader job's complete terminal once. Run `decodeLogicalTracked123ArtifactManifest` from `decode_complete_manifest.js` with the exact request and root helpers.
5. The decoder verifies the complete manifest, both complete original SOURCE report strings, the exact source/artifact, all complete part receipts, the original report identities, and ordered part paths. Manifest admission alone explicitly does not claim that the root has read either original report.
6. Run `readLogicalTracked123OriginalReports` with the ordinary whole Git-blob IO reader. It reads all eleven parts, verifies each complete part and offset, concatenates the original raw strings, and verifies each original report's complete three identities. Only then may the root inspect report semantics and close the two original INDEX-only evidence blockers.

This candidate makes no native, Torch execution, numerical qualification, or PyTorch-rewrite completion claim.
