# Root review of the complex-leaf CFG repair

The root independently read all 88 original package files: 86 complete UTF-8 blobs and both complete compressed binary model objects. Binary bytes were fetched as base64 from the staging commit and matched the independent transport, SHA256 and Git object identity before the main ref update.

The exact source change deletes only the unreachable 62-byte `good` block. The six reachable blocks remain byte-identical. The source comparison correction is limited to seven source-identity scalar fields and four integer/string-key dictionary paths; all 672 descriptor words are checked before key conversion, followed by complete model equality. Original source V1 failure records remain intact.

The actual source gate passed in 38.007153528 seconds under its unchanged 180-second / 2-GiB limit. Source admission and the separate cold/native executions retain their own records. The complete large inverse/CFG/SSA products remain pinned at the host paths explicitly listed by the source package; this review does not claim they are embedded here. `ROOT_REVIEW.json` lists every full Git readback without re-encoding original execution records.
