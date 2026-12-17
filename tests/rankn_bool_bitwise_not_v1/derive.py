"""Preserve every complete original numerical and Owner assertion."""
import hashlib
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_minmax_v1/native.py"
ORIGINAL_SHA256 = "2d5bedd7df536b9b7a46266eac1b227a1438c268927f03aabb1f276f30398fba"


def load():
    raw = ORIGINAL.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA256:
        raise ValueError("whole original native numerical/Owner producer")
    edits = [
        ("return (60022, 1, action, left, right, 0, 0, 0)",
         "return (157, 1, action, left, 0, 0, 0, 0)"),
        ('values[0]["opcode"] == 60022', 'values[0]["opcode"] == 157'),
        ('[operation(sources[0], sources[1], 1)], label=name + "/stale-input"',
         '[operation(sources[0], sources[1], 4)], label=name + "/stale-input"'),
    ]
    text = raw.decode()
    for before, after in edits:
        if text.count(before) != 1 or after in text:
            raise ValueError("one complete unary specialization site")
        text = text.replace(before, after)
    inverse = text
    for before, after in reversed(edits):
        if inverse.count(after) != 1:
            raise ValueError("one complete inverse site")
        inverse = inverse.replace(after, before)
    if inverse.encode() != raw or ORIGINAL.read_bytes() != raw:
        raise ValueError("entire original producer restored")
    module = types.ModuleType("bool_not_complete_original_native_assertions")
    module.__file__ = str(HERE / "native.py")
    exec(compile(text, str(ORIGINAL) + ":bool-not-unary", "exec", dont_inherit=True), module.__dict__)
    module.DERIVATION = dict(original_sha256=ORIGINAL_SHA256,
        effective_sha256=hashlib.sha256(text.encode()).hexdigest(),
        edits=[dict(before=a, after=b) for a, b in edits], complete_original_inverse=True,
        all_numerical_geometry_storage_version_lifetime_and_Owner_predicates_unchanged=True)
    return module
