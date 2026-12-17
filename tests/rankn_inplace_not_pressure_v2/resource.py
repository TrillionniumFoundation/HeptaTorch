"""All original outer budgets, with explicit pressure-v2 phase entry validation."""
import importlib.util
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "rankn_inplace_not_v1"
spec = importlib.util.spec_from_file_location("inplace_pressure_v2_resource_common", SOURCE / "common.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
ORIGINAL = SOURCE / "resource.py"
ORIGINAL_SHA = "c2d96607bc9dbb81fa6b63ff7694be7161b2d8160122a04b0011a797a0bade9a"


def admit_entry(kind, path):
    names = {"native": ("run.py", "capture.py"), "pure": ("replay.py", "capture_replay.py")}
    return kind in names and path in {HERE / name for name in names[kind]}


def derive():
    adapter = c.load(HERE / "adapter.py", "inplace_pressure_v2_resource_adapter")
    raw = ORIGINAL.read_bytes()
    c.need(c.sha(raw) == ORIGINAL_SHA, "complete fixed original outer resource wrapper")
    edits = (
        ("HERE = Path(__file__).resolve().parent", "HERE = _ORIGINAL_HERE", 1),
        ("Path(command[4]).absolute() == HERE / script", "_ADMIT_ENTRY(args.kind, Path(command[4]).absolute())", 1),
        ('status="PASS_BOUNDED_COMPLETE_INPLACE_GATE_PHASE"', 'status=_TERMINAL_STATUS(command)', 1),
        ("source_only_plan=args.plan)",
         'source_only_plan=args.plan, pressure_profile=_PRESSURE_PROFILE, complete_outer_resource_source_inverse=_PRESSURE_RESOURCE_INVERSE,\n'
         '        literal_unqualified_capture=Path(command[4]).name.startswith("capture"),\n'
         '        numerical_qualification_granted_by_resource_wrapper=False)', 1),
    )
    text, inverse = adapter.apply(raw, edits, "whole original outer resource wrapper")
    profile = dict(path=str(HERE / "pressure-profile.json"), **c.identity(HERE / "pressure-profile.json"))
    module = types.ModuleType("inplace_pressure_v2_complete_original_resource")
    module.__file__ = str(Path(__file__))
    module.__dict__.update(_ORIGINAL_HERE=SOURCE, _ADMIT_ENTRY=admit_entry,
        _PRESSURE_PROFILE=profile, _PRESSURE_RESOURCE_INVERSE=inverse,
        _TERMINAL_STATUS=lambda command: ("CAPTURE_RESOURCE_COMPLETED_WITHOUT_QUALIFICATION"
            if Path(command[4]).name.startswith("capture") else "PASS_BOUNDED_COMPLETE_PRESSURE_V2_PHASE"))
    exec(compile(text, str(ORIGINAL) + ":explicit-pressure-v2-entry", "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module, inverse


if __name__ == "__main__":
    c.need("--help" in sys.argv or ("--kind" in sys.argv and sys.argv[sys.argv.index("--kind") + 1] in ("native", "pure")),
           "only the two complete original native and pure phases")
    module, _ = derive()
    module.main()
