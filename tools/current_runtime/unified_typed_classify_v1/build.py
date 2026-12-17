#!/usr/bin/env python3
"""Cold-build common2678 through the complete original common2671 driver."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL_COMMON = HERE.parent / "unified_isfinite_logical_not_v1/build.py"
ORIGINAL_COMMON_SHA256 = "3ffbdde05b39de9dff20ede39b1e0f8159a6a3882e5f313898a549d0e9be6e9b"
EDITS = (
    ("common2671", "common2678"),
    ("unified-isfinite-logical-not2671-v1", "unified-typed-classify2678-v1"),
    ("hiau2671", "hiau2678"),
)
raw = ORIGINAL_COMMON.read_bytes()
if hashlib.sha256(raw).hexdigest() != ORIGINAL_COMMON_SHA256:
    raise ValueError("complete frozen common2671 cold builder")
source, records = raw.decode(), []
for before, after in EDITS:
    count = source.count(before)
    if count == 0 or after in source:
        raise ValueError("exact common builder specialization")
    source = source.replace(before, after)
    records.append(dict(before=before, after=after, occurrences=count))
inverse = source
for row in reversed(records):
    if inverse.count(row["after"]) != row["occurrences"]:
        raise ValueError("exact complete common builder inverse site")
    inverse = inverse.replace(row["after"], row["before"])
if inverse.encode() != raw:
    raise ValueError("entire original common2671 builder restores")
WRAPPER_DERIVATION = dict(original_path=str(ORIGINAL_COMMON), original_bytes=len(raw),
    original_sha256=ORIGINAL_COMMON_SHA256, derived_bytes=len(source.encode()),
    derived_sha256=hashlib.sha256(source.encode()).hexdigest(), edits=records,
    complete_original_common_builder_inverse=True,
    all_original_compiler_linker_process_and_source_predicates_unchanged=True)
scope = dict(__name__="common2678_complete_common_build", __file__=str(Path(__file__).resolve()))
exec(compile(source, str(HERE / "derived-common-build.py"), "exec"), scope)
_original_derive = scope["derive"]


def derive():
    derived, inherited = _original_derive()
    if ORIGINAL_COMMON.read_bytes() != raw:
        raise ValueError("complete original common driver unchanged")
    return derived, dict(inherited, complete_common_builder_wrapper_inverse=WRAPPER_DERIVATION)


scope["derive"] = derive


def main():
    result = scope["main"]()
    if ORIGINAL_COMMON.read_bytes() != raw:
        raise ValueError("complete original common driver unchanged after full cold build")
    return result


if __name__ == "__main__":
    raise SystemExit(main())
