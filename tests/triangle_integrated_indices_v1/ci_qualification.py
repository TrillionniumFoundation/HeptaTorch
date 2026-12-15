#!/usr/bin/env python3
"""Apply the unchanged original index CI predicates to the exact common image."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_triangle_indices_v1/ci_qualification.py"
ORIGINAL_SHA = "0721bb515b12786701e04761d2fc6679dc7ab27a0377cc2e5a3c0095a778b4d5"
EDITS = (
    ("PASS_COMPLETE_TRIANGLE_INDICES_BUILD_RECORD_RECHECK", "PASS_COMPLETE_TRIANGLE_INTEGRATED_BUILD_RECORD_RECHECK", 1),
    ("resource-native", "indices-resource-native", 4),
    ("resource-replay", "indices-resource-replay", 2),
    ("resource-counts-control", "indices-resource-counts-control", 3),
    ("heptatorch.triangle-indices.complete-ci-qualification.v1", "heptatorch.triangle-integrated.indices-ci-qualification.v1", 1),
    ('    bind(HERE / "ci_qualification.py", identity(HERE / "ci_qualification.py"))\n',
     '    bind(HERE / "ci_qualification.py", identity(HERE / "ci_qualification.py"))\n'
     '    bind(HERE.parent / "rankn_triangle_indices_v1/ci_qualification.py", identity(HERE.parent / "rankn_triangle_indices_v1/ci_qualification.py"))\n', 1),
)


def derive():
    original = ORIGINAL.read_bytes()
    if hashlib.sha256(original).hexdigest() != ORIGINAL_SHA:
        raise ValueError("entire fixed original index CI reader")
    source = original
    for old, new, count in EDITS:
        before, after = old.encode(), new.encode()
        if source.count(before) != count or after in source:
            raise ValueError("exact enumerated common-image CI derivation")
        source = source.replace(before, after)
    inverse = source
    for old, new, count in reversed(EDITS):
        before, after = old.encode(), new.encode()
        if inverse.count(after) != count:
            raise ValueError("exact complete CI derivation inverse")
        inverse = inverse.replace(after, before)
    if inverse != original or ORIGINAL.read_bytes() != original:
        raise ValueError("entire original CI reader is recovered unchanged")
    return source


_namespace = {"__name__": "heptatorch_combined_indices_ci", "__file__": str(HERE / "ci_qualification.py")}
exec(compile(derive(), str(HERE / "derived-ci-qualification.py"), "exec"), _namespace)
main = _namespace["main"]

if __name__ == "__main__":
    main()
