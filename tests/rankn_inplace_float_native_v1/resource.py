"""Complete original outer resource supervisor; numeric budgets are unchanged."""
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "rankn_inplace_not_v1"
spec = importlib.util.spec_from_file_location("float_resource_common", OLD / "common.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)


def derive():
    binding = c.load(HERE / "binding.py", "float_resource_whole_inverse")
    original = OLD / "resource.py"
    raw = original.read_bytes()
    c.need(c.sha(raw) == "c2d96607bc9dbb81fa6b63ff7694be7161b2d8160122a04b0011a797a0bade9a", "entire original exact-PID outer supervisor")
    edits = [
        ("HERE = Path(__file__).resolve().parent", "HERE = _ORIGINAL_HERE", 1),
        ('KINDS = {"native": ("run.py", "native"),', 'KINDS = {"native": ("capture.py", "native"),', 1),
        ('Path(command[4]).absolute() == HERE / script', 'Path(command[4]).absolute() == _CURRENT_HERE / script', 1),
        ('budget_scope="one complete 630-case native phase, complete raw replay, or whole nine-cold admission"',
         'budget_scope="one complete836-case noAD native phase, all839-session pure replay, or whole ten-cold admission"', 1),
        ('source_only_plan=args.plan)',
         'source_only_plan=args.plan, complete_original_resource_source_inverse=_COMPLETE_RESOURCE_INVERSE,\n        physical_reference_admission="BLOCKED", runtime_qualified=False)', 1),
        ('status="PASS_BOUNDED_COMPLETE_INPLACE_GATE_PHASE"',
         'status="FLOAT_LITERAL_PHASE_COMPLETED_WITHOUT_PHYSICAL_REFERENCE_QUALIFICATION"', 1),
    ]
    text, inverse = binding.apply(raw, edits, "entire original resource limits and exact-PID process observer")
    module = types.ModuleType("float_complete_original_resource")
    module.__file__ = str(Path(__file__))
    module.__dict__.update(_ORIGINAL_HERE=OLD, _CURRENT_HERE=HERE, _COMPLETE_RESOURCE_INVERSE=inverse)
    exec(compile(text, str(original) + ":explicit-float-entry", "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module, inverse


if __name__ == "__main__":
    module, proof = derive()
    module.main()
