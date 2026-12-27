# Original reference observations: exact recovery

The current-input preflight found the original 93,185,648-byte observations file missing. The original failure is retained in PREFLIGHT_BEFORE.json. Root located its exact single-part XZ archive in fixed commit f82aa76dbcbfdd6710103c654fc86021c101d226, read the complete index and part, checked their Git identities and SHA256, and uploaded the unchanged compressed bytes create-only.

RESTORE_REFERENCE.py ran once under the recorded isolated interpreter, 256 MiB address-space bound, 30-second CPU bound and 45-second alarm. It verified the whole compressed input, a single XZ stream, the exact decoded size/hash, and atomically created the missing path without replacing an existing file. The final file was fully read again, had one link, and matched 93,185,648 bytes / 368c0c101d2cf1b056f5177c553cec87ffcc7a3ff94d0e6313f8768a435bb51f. The complete PTY output records exit 0.

The subsequent actual preflight re-read all 17 original input entities, including the original interpreter, Owner, comparer and six reference-authority files. It executed the unchanged 1,489-byte reference check; all eleven recorded reference predicates passed and the original 318 selection from 3,043 observations matched. Both preflight reports are exact operator-produced bytes read back by root.

This restores existing reference evidence. It is not a fresh Torch run, source gate, cold build, native execution, or new 318 result. The archive remains at its original immutable repository path; this package records its pins rather than duplicating its large base64 part.
