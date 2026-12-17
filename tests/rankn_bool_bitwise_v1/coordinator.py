"""Complete original minmax coordinator with explicit bitwise inputs and ancestry."""
import hashlib
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_minmax_v1/run.py"
ORIGINAL_SHA256 = "7eae8a65302e97f4c0108a6174e66909824676df783bc14229bcb813bd0aa77b"


def need(ok, message):
    if not ok: raise ValueError(message)


def derive():
    raw = ORIGINAL.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == ORIGINAL_SHA256, "entire original reference/native coordinator")
    edits = [
        ('heptatorch.rankn-minmax.', 'heptatorch.rankn-bool-bitwise.', 3),
        ('tests/rankn_minmax_v1/', 'tests/rankn_bool_bitwise_v1/', 2),
        ('== 2058', '== 1395', 1), ('== 1029', '== 465', 1),
        ('== 2048', '== 1347', 1), ('== 10,', '== 48,', 1),
        ('"promotion-d0-d4-scalar00"', '"promotion-d1-d2-scalar00"', 1),
        ('"PASS_NATIVE_ACTUAL_TORCH_MINMAX"', '"PASS_NATIVE_ACTUAL_TORCH_BOOL_BITWISE"', 1),
        ('control = module(HERE / "controls.py", "minmax_full_controls")',
         'control = module(HERE / "controls.py", "minmax_full_controls")\ndomain = module(HERE / "domain.py", "bool_bitwise_all_dtype_handle_controls")', 1),
        ('("binary", "build-report", "parent-source", "reference", "output")',
         '("binary", "build-report", "parent-source", "reference", "output", "parent-build-report", "base-build-report", "common-build-report", "donor-parent-source")', 1),
        ('    s.pin_helpers()\n    samples, refs, ref_report = read_reference(args.reference)',
         '    s.pin_helpers()\n    binder.configure({name: getattr(args, name) for name in ("parent_build_report", "base_build_report", "common_build_report", "donor_parent_source")})\n    samples, refs, ref_report = read_reference(args.reference)', 1),
        ('        controls = control.controls(active, controlled, refs[controlled["id"]])',
         '        controls = control.controls(active, controlled, refs[controlled["id"]])\n        controls.update(domain.controls(active))', 1),
    ]
    text = raw.decode()
    for before, after, count in edits:
        need(text.count(before) == count and after not in text, "whole coordinator forward site: " + before)
        text = text.replace(before, after)
    inverse = text
    for before, after, count in reversed(edits):
        need(inverse.count(after) == count, "whole coordinator inverse site")
        inverse = inverse.replace(after, before)
    need(inverse.encode() == raw and ORIGINAL.read_bytes() == raw, "every complete original coordinator predicate restores")
    proof = dict(original_sha256=ORIGINAL_SHA256, effective_sha256=hashlib.sha256(text.encode()).hexdigest(),
                 complete_original_inverse=True, original_numeric_Owner_lifetime_and_reference_predicates_unchanged=True,
                 edits=[dict(before=a, after=b, occurrences=n) for a, b, n in edits])
    return text.encode(), proof


def load():
    body, proof = derive()
    module = types.ModuleType("bool_bitwise_entire_original_coordinator")
    module.__file__ = str(HERE / "run.py")
    exec(compile(body, str(ORIGINAL) + ":bool-bitwise", "exec", dont_inherit=True), module.__dict__)
    module.DERIVATION = proof
    return module
