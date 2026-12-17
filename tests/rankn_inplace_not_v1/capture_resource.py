"""Identical bounded process profile for the explicitly unqualified capture only."""
import importlib.util
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("inplace_capture_resource_common", HERE / "common.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
ORIGINAL = HERE / "resource.py"
ORIGINAL_SHA = "c2d96607bc9dbb81fa6b63ff7694be7161b2d8160122a04b0011a797a0bade9a"


def derive():
    raw = ORIGINAL.read_bytes()
    c.need(c.sha(raw) == ORIGINAL_SHA, "complete unchanged qualified resource wrapper")
    edits = (
        ('KINDS = {"native": ("run.py", "native"),', 'KINDS = {"native": ("capture.py", "native"),', 1),
        ('source_only_plan=args.plan)',
         'source_only_plan=args.plan, runtime_qualified=False,\n'
         '        physical_reference_admission="BLOCKED", complete_original_wrapper_inverse=_CAPTURE_RESOURCE_INVERSE)', 1),
        ('status="PASS_BOUNDED_COMPLETE_INPLACE_GATE_PHASE"',
         'status="CAPTURE_RESOURCE_COMPLETED_WITHOUT_QUALIFICATION"', 1),
    )
    text = raw.decode()
    for before, after, count in edits:
        c.need(text.count(before) == count and after not in text, "exact capture-only routing and status changes")
        text = text.replace(before, after)
    inverse = text
    for before, after, count in reversed(edits):
        c.need(inverse.count(after) == count, "full resource wrapper inverse count")
        inverse = inverse.replace(after, before)
    c.need(inverse.encode() == raw == ORIGINAL.read_bytes(),
           "every original resource budget, PID, stream, cleanup and guard byte restored")
    proof = dict(original=dict(path=str(ORIGINAL), **c.identity(ORIGINAL)),
        effective_sha256=c.sha(text.encode()), complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, occurrences=n) for a, b, n in edits],
        all_original_resource_thresholds_and_exact_PID_EOF_logic_unchanged=True,
        runtime_qualified=False)
    module = types.ModuleType("inplace_unqualified_capture_exact_resource")
    module.__file__ = str(Path(__file__))
    module.__dict__["_CAPTURE_RESOURCE_INVERSE"] = proof
    exec(compile(text, str(ORIGINAL) + ":unqualified-capture", "exec", dont_inherit=True, optimize=0), module.__dict__)
    module.__doc__ = __doc__
    return module, proof


if __name__ == "__main__":
    c.need("--help" in sys.argv or ("--kind" in sys.argv and sys.argv[sys.argv.index("--kind") + 1] == "native"),
           "this independent wrapper only admits the complete unqualified native capture")
    module, _ = derive()
    module.main()
