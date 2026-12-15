"""Complete reversible source derivation of the frozen AD gates for exact2322."""
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / "rankn_triangle_autograd_v1"
PARENTS = {
    "native.py": "ccc223ba9fd7e745f82d832f40b8ebec8d17c76bee0355b2a3f3a959e0dd10f9",
    "replay.py": "8eced79baaec0f4c015d25d5d23446d8322d1ca89147117a75c90e2e96888945",
    "resources.py": "fe39b511fb42cf07c427ac0b5035fdce633a8316d3cb9207fc61fe3ee54beb03",
    "negative.py": "7bd723344e54aa926793f5b9bdac235adad23f7f54f4fe160c9b955e32be87e4",
}
SEMANTICS = {
    "native.py": ("command", "Runner", "empty", "compare", "check_wire", "states",
                  "gradients", "execute", "controls"),
    "replay.py": ("json_lines", "Replay", "inventory"),
    "resources.py": ("recipes", "encode", "verify_limit", "LimitedRunner", "operand",
                     "leaf", "inspect", "ones", "execute"),
    "negative.py": (),
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def derive(name):
    need(name in PARENTS, "one enumerated complete original gate")
    original = (PARENT / name).read_bytes()
    need(sha(original) == PARENTS[name], "entire frozen original gate: " + name)
    raw_spec = (HERE / "edits.json").read_bytes()
    specification = json.loads(raw_spec)[name]
    need(specification["parent_sha256"] == PARENTS[name], "exact declared original identity")
    source = original
    for edit in specification["edits"]:
        old, new = edit["before"].encode(), edit["after"].encode()
        need(old and new and source.count(old) == 1 and new not in source,
             "one exact reversible edit: " + edit["name"])
        source = source.replace(old, new, 1)
    inverse = source
    for edit in reversed(specification["edits"]):
        old, new = edit["before"].encode(), edit["after"].encode()
        need(inverse.count(new) == 1, "one exact complete inverse: " + edit["name"])
        inverse = inverse.replace(new, old, 1)
    need(inverse == original, "complete original gate inverse, including all untouched bytes")
    def bodies(raw):
        text = raw.decode()
        return {node.name: ast.get_source_segment(text, node) for node in ast.parse(text).body
                if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    before, after = bodies(original), bodies(source)
    need(all(before[key] == after[key] for key in SEMANTICS[name]),
         "all complete numerical, transport, Owner, resource and lifecycle predicates unchanged")
    allowed = {"bind", "producer_paths", "main"} if name == "native.py" else {"main"}
    need(set(before) == set(after) and all(before[key] == after[key] for key in before if key not in allowed),
         "only explicit admission, producer binding and report scope functions change")
    def main_control(raw):
        text = raw.decode()
        main = next(node for node in ast.parse(text).body
                    if isinstance(node, ast.FunctionDef) and node.name == "main")
        loops = [ast.get_source_segment(text, node) for node in ast.walk(main)
                 if isinstance(node, (ast.For, ast.While))]
        numbers = [(type(node.value).__name__, node.value) for node in ast.walk(main)
                   if isinstance(node, ast.Constant) and type(node.value) in (int, float, bool)]
        return loops, numbers
    control_before, control_after = main_control(original), main_control(source)
    need(control_before == control_after, "all complete population/execution loops and numeric denominators unchanged")
    need((PARENT / name).read_bytes() == original and (HERE / "edits.json").read_bytes() == raw_spec,
         "all complete derivation inputs unchanged")
    return source, dict(schema="heptatorch.triangle-integrated-autograd.gate-derivation.v1",
        parent_file=name, parent_bytes=len(original), parent_sha256=sha(original),
        derived_bytes=len(source), derived_sha256=sha(source), specification_sha256=sha(raw_spec),
        complete_original_inverse=True, complete_semantic_bodies_unchanged=list(SEMANTICS[name]),
        complete_main_loop_bodies_unchanged=len(control_before[0]), main_numeric_constants_unchanged=True,
        allowed_changed_functions=sorted(allowed), numerical_expectation_changes=False,
        native_executed=False, torch_executed=False)
