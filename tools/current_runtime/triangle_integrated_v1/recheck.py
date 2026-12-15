#!/usr/bin/env python3
"""Read all complete combined-build records using the frozen paired reader."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_triangle_indices_v1/recheck.py"
ORIGINAL_SHA = "58970eb3579627f593f50917a94b549f597843b4b3354b4913347e4e393ccb4c"
EDITS = (
    ('SOURCE = "42a223174a489bc6e87850ac3c4601805cc9ba7e5bf9412012e7e89e6be2e450"',
     'SOURCE = "c557f392d5e0c56e37fe03296dc1d8cbe579f54ab4a15e1106dafd7283fea60e"', 1),
    ('NATIVE = "fce4d606f4ce7e802fa6f20a8f3bf7bb40244b607c1179de6922f14772e4e0b9"',
     'NATIVE = ""', 1),
    ('    parser.add_argument("--output", type=Path, required=True)\n',
     '    parser.add_argument("--output", type=Path, required=True)\n'
     '    parser.add_argument("--native-sha256", required=True)\n', 1),
    ('    args = parser.parse_args()\n',
     '    args = parser.parse_args()\n    global NATIVE\n    NATIVE = args.native_sha256\n', 1),
    ('    need, identity, read = helper.need, helper.identity, helper.read\n',
     '    need, identity, read = helper.need, helper.identity, helper.read\n'
     '    need(len(NATIVE) == 64 and all(c in "0123456789abcdef" for c in NATIVE), "explicit complete expected native identity")\n', 1),
    ('"PASS_TRIANGLE_INDICES_PAIRED_COLD_BUILD_ONLY"', '"PASS_TRIANGLE_INTEGRATED_PAIRED_COLD_BUILD_ONLY"', 1),
    (' == 2313', ' == 2322', 3),
    ('"complete original paired indices build"', '"complete original paired integrated build"', 1),
    ('    bind(__file__)\n',
     '    bind(__file__)\n    bind(HERE.parent / "rankn_triangle_indices_v1/recheck.py")\n', 1),
    ('"heptatorch.triangle-indices.complete-build-recheck.v1"', '"heptatorch.triangle-integrated.complete-build-recheck.v1"', 1),
    ('"PASS_COMPLETE_TRIANGLE_INDICES_BUILD_RECORD_RECHECK"', '"PASS_COMPLETE_TRIANGLE_INTEGRATED_BUILD_RECORD_RECHECK"', 1),
)


def derive():
    original = ORIGINAL.read_bytes()
    if hashlib.sha256(original).hexdigest() != ORIGINAL_SHA:
        raise ValueError("exact complete original paired build reader")
    source = original
    for old, new, count in EDITS:
        before, after = old.encode(), new.encode()
        if source.count(before) != count or after in source:
            raise ValueError("exact complete reader derivation")
        source = source.replace(before, after)
    inverse = source
    for old, new, count in reversed(EDITS):
        before, after = old.encode(), new.encode()
        if inverse.count(after) != count:
            raise ValueError("exact complete reader derivation inverse")
        inverse = inverse.replace(after, before)
    if inverse != original or ORIGINAL.read_bytes() != original:
        raise ValueError("complete original reader recovered unchanged")
    return source


_namespace = {"__name__": "heptatorch_triangle_integrated_derived_reader", "__file__": str(HERE / "recheck.py")}
exec(compile(derive(), str(HERE / "derived-recheck.py"), "exec"), _namespace)
main = _namespace["main"]

if __name__ == "__main__":
    main()
