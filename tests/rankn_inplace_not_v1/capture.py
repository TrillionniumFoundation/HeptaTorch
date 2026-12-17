"""Unqualified native capture; complete same-host physical reference admission remains blocked."""
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("inplace_capture_common", HERE / "common.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
ORIGINAL = HERE / "run.py"
ORIGINAL_SHA = "96a071b360d08a12bf557ba3e23b09efba522d00ea8a92c902dc03b5c8fc78b3"


def derive():
    raw = ORIGINAL.read_bytes()
    c.need(c.sha(raw) == ORIGINAL_SHA, "complete unchanged qualified native gate")
    edits = (
        ('set(binding.source_paths(args)) | {args.reference_lock.absolute()}',
         'set(binding.source_paths(args)) | set(_DIAGNOSTIC_REFERENCE.source_paths()) | {args.reference_lock.absolute()}', 1),
        ('reference = c.load(HERE / "reference.py", "inplace_run_complete_actual_reference")',
         'reference = _DIAGNOSTIC_REFERENCE', 1),
        ('status="PASS_ALL289_ACTUAL_RECIPES_INPLACE_ALIASES_AND_COMPLETE_OWNER_CONTROLS"',
         'status="CAPTURE_COMPLETE_PHYSICAL_REFERENCE_ADMISSION_BLOCKED"', 1),
        ('pure_owner_replay_completed=False, full_pytorch_rewrite_complete=False)',
         'pure_owner_replay_completed=False, full_pytorch_rewrite_complete=False,\n'
         '            runtime_qualified=False, qualified_reference_admission="BLOCKED",\n'
         '            complete_qualified_run_source_inverse=_DIAGNOSTIC_DERIVATION,\n'
         '            qualified_native_gate_executed=False, original_Torch_capture_reused=True)', 1),
        ('status="FAIL_NATIVE_ATTEMPT_RETAINED"',
         'status="FAIL_UNQUALIFIED_NATIVE_CAPTURE_RETAINED"', 1),
    )
    text = raw.decode()
    for before, after, count in edits:
        c.need(text.count(before) == count and after not in text, "one explicit diagnostic routing/label replacement")
        text = text.replace(before, after)
    inverse = text
    for before, after, count in reversed(edits):
        c.need(inverse.count(after) == count, "whole qualified native inverse count")
        inverse = inverse.replace(after, before)
    c.need(inverse.encode() == raw == ORIGINAL.read_bytes(), "every qualified native gate byte restored unchanged")
    reader = c.load(HERE / "capture_reference.py", "inplace_capture_explicit_unqualified_reference")
    proof = dict(original=dict(path=str(ORIGINAL), **c.identity(ORIGINAL)),
        effective_sha256=c.sha(text.encode()), complete_original_source_inverse=True,
        edits=[dict(before=a, after=b, occurrences=n) for a, b, n in edits],
        all_original_numeric_Owner_protocol_OOM_CAS_source_build_and_EOF_predicates_unchanged=True,
        original_qualified_reference_reader_modified=False,
        physical_reference_admission="BLOCKED_REQUIRES_FULL_FRESH_SAME_HOST_READER",
        runtime_qualified=False)
    module = types.ModuleType("inplace_explicit_unqualified_full_native_capture")
    module.__file__ = str(Path(__file__))
    module.__dict__.update(_DIAGNOSTIC_REFERENCE=reader, _DIAGNOSTIC_DERIVATION=proof)
    exec(compile(text, str(ORIGINAL) + ":unqualified-capture", "exec", dont_inherit=True, optimize=0), module.__dict__)
    module.__doc__ = __doc__
    return module, proof


if __name__ == "__main__":
    c.need(sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__, "isolated capture with all predicates")
    module, _ = derive()
    module.main()
