#!/usr/bin/env python3
"""Record the additional old overlap-leaf release refusal without reclassifying it."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE / "probe_native.py"
raw = ORIGINAL.read_bytes()
source = raw.decode()
EDITS = (
    ('active.call([(147, 1, 5, leaf)], "release-original-leaf")',
     'active.call([(147, 1, 5, leaf)], "original-release-gap", status=9)'),
    ('active.memory("all-reclaimed").population([], [])',
     'active.memory("unreleased-original-leaf").population([leaf], [leaf])'),
    ('complete_owner_rollbacks=2,',
     'complete_owner_rollbacks=3, original_release_status=9,'),
    ('all_owners_reclaimed=True, frames=active.calls, owners=active.owners)',
     'all_owners_reclaimed=False, process_exit_releases_only_process_memory=True, frames=active.calls, owners=active.owners)'),
)
for before, after in EDITS:
    if source.count(before) != 1 or after in source:
        raise ValueError("complete original counterexample recording")
    source = source.replace(before, after, 1)
inverse = source
for before, after in reversed(EDITS):
    if inverse.count(after) != 1:
        raise ValueError("complete counterexample recording inverse")
    inverse = inverse.replace(after, before, 1)
if inverse.encode() != raw:
    raise ValueError("all original source bytes recovered")
DERIVATION = dict(original_sha256=hashlib.sha256(raw).hexdigest(),
                  derived_sha256=hashlib.sha256(source.encode()).hexdigest(),
                  complete_original_inverse=True,
                  original_native_gap_is_still_FAIL=True,
                  original_unexpected_release_status9_preserved=True,
                  native_qualification=False,
                  edits=[dict(before=a, after=b, occurrences=1) for a, b in EDITS])
scope = dict(__name__="clone_overlap_original_counterexample_capture_v2", __file__=str(ORIGINAL))
exec(compile(source, str(HERE / "derived-original-counterexample-v2.py"), "exec"), scope)

if __name__ == "__main__":
    scope["main"]()
