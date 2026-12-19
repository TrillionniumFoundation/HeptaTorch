# Fixed failed Saved6 window 2 receipt ZIP relay

This independent source profile receives only artifact 17302203729 from original receipt run 50466134902, attempt 1, head db4ea7d0f3695ec7448681a309d3b50885901c42, job 155716597130. The complete original ZIP is 34,458,970 bytes with SHA-256 94f62cc521b081a9abbb326984053912a0955cd2b9b43bfd57278c3167958d0b. Both the parent run and the selected job failed. Their exact original failure is retained. The successful application run 50449630902 remains a separate historical result.

## Complete original bytes and failure evidence

The original writer saved its entire inventory and inventory root before the combined raw/encoded bound refused export. This relay reads the full failed receipt ZIP, all 789 expected ordinary members, its complete directory, original headers and extra/comment/descriptor bytes, and every original payload through CRC32, SHA-256 and EOF checks. It keeps all 786 originally planned files, including all 765 selected report files. No archived source is imported or run.

The ordinary member bound stays 64 MiB. Only the two original manifest/path/full-identity exceptions are admitted: selected/application/qualification/report.json and selected/application/report.json. The exact original manifest and both original full byte identities must match. All other members, including locally written metadata, stay within the ordinary bound. The entire expanded receipt must stay within the independent 384 MiB bound before inflation.

The original result object is compared in full with the complete original official log. Its failure status and before-update flags stay unchanged. In particular, its false decoded/received flags are not rewritten merely because this new relay later receives the files.

## Exactly two new bounded transports

The complete ZIP needs 45,945,296 base64 characters and cannot fit one 32 MiB payload budget. This new profile uses exactly two separate transport partitions; it does not reinterpret the old global limit as passed.

- Partition 0 retains raw ZIP parts 0 through 25, original byte interval [0,17550000), requiring 23,400,000 base64 characters. It also retains the complete original inventory, inventory root, original result, complete ZIP structure, current official metadata and failure diagnosis.
- Partition 1 retains parts 26 through 51, interval [17550000,34458970), requiring 22,545,296 base64 characters. It also pays for the complete final collection index.

Each raw part is at most 675,000 bytes and each canonical base64 text part at most 900,000 characters. Every payload and full index is counted before any Git write. Each transport must independently fit 32 MiB. The complete final collection is only written after both complete transport indexes and every payload have been created and read back byte for byte.

Only immutable blobs in this repository are created. No tree, commit, ref, workflow dispatch or source patch is written. The original application, compiler, native programs and Torch are not rerun. No token or temporary signed download URL is retained.

## Raw and encoded failure diagnosis

The new diagnosis recomputes the exact original raw total from all actual report bytes plus the actual inventory and root bytes. It also sums the original encoded-character records already present in the inventory and root.

The original combined refusal plus a proven raw PASS proves that the encoded bound failed. If the recorded encoded lower bound already exceeds the encoded limit, that independently proves its failure. If raw failed and the recorded lower bound does not resolve the encoded predicate, the encoded outcome remains UNKNOWN.

The root's original compressed stream was never emitted. A current reconstruction with the complete fixed original codec is retained separately, with original historical root encoding explicitly unobserved. Its numerical encoded total is not represented as an original measurement.

## Runtime and custody

Run the exact three-argument relay entry through the pinned workflow. The workflow binds every complete source file and uses isolated CPython 3.12. Downloaded contents are data only. Current before/after official metadata and physical observations are preserved separately from historical physical rows.

The whole source and ZIP are read again after all payload and partition-index readbacks, before the final collection index is created and read back. Logs contain only small complete hashed index locators and the final collection envelope. The always artifact preserves all attempted current outputs on success or failure.

This delivery is SOURCE_DRAFT. No Python, ZIP receive, native or Torch execution occurred during preparation. Actual expanded bytes, encoded transport usage and the original bound diagnosis remain pending. Numerical/application qualification remains HOLD for independent complete host receipt and application admission. The previously published fixed window 0/1 relay is unchanged.
