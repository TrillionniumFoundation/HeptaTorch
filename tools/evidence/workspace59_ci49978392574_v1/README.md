# Fixed workspace59 artifact validator

Use `validate_workspace59(plan, archive, lookup)` from validator.py. The plan
is fixed-plan.json, or may be nested under the caller's `workspace59` key.
`archive` is an open `zipfile.ZipFile`; `lookup` maps every exact ZIP filename
to its `ZipInfo`. The caller must hash the full official ZIP and enforce the
fixed2,480,552,551-byte/SHA256 identity in the plan before accepting this result.
No checkout, subprocess, network request, original-path filesystem read or
native tool is invoked by this function.

The validator is derived from the complete fixed ci.py, native59.py,
pure59.py, stage.py, support.py, original pair and capture/restore sources at
commit03c0158c1743c698549fdac0672a92b097f84859. The plan contains all28 precise
source paths, full byte hashes, original modes and immutable Git blob IDs,
including the corrected5587-byte source index39ab7d5e.

It reads every required report in full: original pipeline, bootstrap, both
cold builds, both pair reports, source stage, native59, pure59, capture and
restore. All report input bodies are completely read through the captured
original file table and CI's complete-restore files, with original bytes,
modes and any recorded physical identities checked against the original
capture observations. It also hashes the entire749,652,748-byte tar,
checks every original native evidence member, all71 actual tool streams,
all five native frame wires and all ten decoded complete Owner endpoint
hashes. All63 original qualifier sources, eight derived files and the whole
original pair inverse are checked. Existing original per-group and whole
CI success predicates and report hashes are retained.

This is artifact validation. The native code and original numerical/Owner
semantic comparison functions do not execute again here. Raw Owner hashes
are read; the already completed CI independent semantic replay is joined
through its complete actual report, source and native input bindings. The
result states these boundaries explicitly and leaves original131,
original35 and the full rewrite false. Whole ZIP persistence and an eventual
new full archive restoration remain the caller's separate responsibilities.

The source has been compiled and its fixed plan checked against all28
complete cached source bodies. Full artifact execution is pending the
caller's official ZIP download; no source-only result claims that this
function has already accepted the actual ZIP.
