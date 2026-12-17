"""Complete original Saved/Tensor scanner bound to the exact2662 source."""
import ast
import hashlib
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "common2019_saved_domain_v1/offsets.py"
ORIGINAL_SHA = "0a1b088241b61ae649d39bdfe27b209fe4e837eed80dd90d49c90130ba84280b"
SOURCE = "7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853"
EDITS = (
    ('SOURCE="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"',
     'SOURCE="' + SOURCE + '"'),
    ('"exact current2019 and original800 source"', '"exact current2662 and original800 source"'),
    ('functions(current,2019)', 'functions(current,2662)'),
    ('"heptatorch.common2019.saved-domain.role-contract.v1"',
     '"heptatorch.write-views2662.generator131.saved-domain.role-contract.v1"'),
)

def derive(bind):
    raw = bind(ORIGINAL, ORIGINAL_SHA)
    text = raw.decode("utf-8")
    for before, after in EDITS:
        if text.count(before) != 1 or after in text:
            raise ValueError("one complete explicit2662 source-contract substitution")
        text = text.replace(before, after)
    inverse = text
    for before, after in reversed(EDITS):
        if inverse.count(after) != 1:
            raise ValueError("whole original offset source inverse cardinality")
        inverse = inverse.replace(after, before)
    if inverse.encode("utf-8") != raw:
        raise ValueError("entire original offset source recovered")
    functions = lambda value: {node.name: ast.dump(node, include_attributes=False)
        for node in ast.parse(value).body if isinstance(node, ast.FunctionDef)}
    before, after = functions(raw), functions(text)
    if before.keys() != after.keys() or {name for name in before if before[name] != after[name]} != {"source_contract"}:
        raise ValueError("all original row scanner and field-confusion controls unchanged")
    module = types.ModuleType("generator2662_complete_correct_original_offsets")
    module.__file__ = str(ORIGINAL)
    exec(compile(text, str(ORIGINAL) + ":explicit2662-source-contract", "exec",
                 dont_inherit=True, optimize=0), module.__dict__)
    if bind(ORIGINAL, ORIGINAL_SHA) != raw:
        raise ValueError("whole original offset source unchanged")
    proof = dict(original_sha256=ORIGINAL_SHA,
        derived_sha256=hashlib.sha256(text.encode()).hexdigest(),
        complete_original_inverse=True, changed_function_ASTs=["source_contract"],
        complete_original_row_scanner_unchanged=True,
        complete_original_field_selection_controls_unchanged=True,
        explicit_substitutions=[dict(before=a, after=b, count=1) for a, b in EDITS])
    return module, proof
