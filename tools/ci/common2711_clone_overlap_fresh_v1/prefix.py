"""Whole-source derivation of the nine original cold-build prerequisites."""
import ast
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL = ROOT / "tools/ci/common2699_full_gates_v1/run.py"
ORIGINAL_SHA = "6872156e91e4e0532e11cdb082ae1f13d0f9b4405399b8142c55a644d621b34e"
NAMES = (
    "restore-parent2662", "restore-inputs2671", "restore-inputs2699",
    "read-official-wheel-download", "read-official-wheel-completely",
    "source-donor2553", "cold-common2671", "cold-common2678", "cold-common2699",
)


def need(value, message):
    if not value:
        raise ValueError(message)


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(path.read_bytes() == raw, "whole imported coordinator unchanged")
    return module


raw = ORIGINAL.read_bytes()
need(hashlib.sha256(raw).hexdigest() == ORIGINAL_SHA, "entire actually successful original2699 coordinator")
original = load(ORIGINAL, "clone_overlap_fresh_complete_original2699_coordinator")


def derive():
    text = raw.decode()
    node = next(n for n in ast.parse(text).body
                if isinstance(n, ast.FunctionDef) and n.name == "make_plan")
    lines = text.splitlines(keepends=True)
    body = "".join(lines[node.lineno - 1:node.end_lineno])
    marker = "    stage('logical731-native',"
    need(body.count(marker) == 1, "single beginning of the old numerical stages")
    start = body.index(marker)
    old_tail = body[start:]
    new_tail = (
        "    need([row['name'] for row in stages] == " + repr(list(NAMES)) + ", "
        "'all nine complete original cold prerequisites in original order')\n"
        "    return dict(schema='heptatorch.common2711.fresh-nine-prerequisites.v1', "
        "output=str(output), stages=stages, source_inputs=before, "
        "cold_build_function_populations=[2671,2678,2699], "
        "historical_twenty_stage_execution_claimed=False)"
    )
    replacement = body[:start] + new_tail
    need(text.count(body) == 1 and replacement not in text,
         "unambiguous complete original planner replacement")
    derived = text.replace(body, replacement)
    need(derived.count(replacement) == 1 and derived.replace(replacement, body).encode() == raw,
         "entire original coordinator restores byte for byte")
    old_ast = ast.parse(text)
    new_ast = ast.parse(derived)
    unchanged = []
    for prior, current in zip(old_ast.body, new_ast.body):
        if isinstance(prior, ast.FunctionDef) and prior.name == "make_plan":
            continue
        need(ast.dump(prior, include_attributes=False) == ast.dump(current, include_attributes=False),
             "all original nonplanner definitions remain unchanged")
        if isinstance(prior, (ast.FunctionDef, ast.ClassDef)):
            unchanged.append(prior.name)
    need(len(old_ast.body) == len(new_ast.body), "complete original module structure")
    scope = dict(__name__="clone_overlap_fresh_derived_nine_prerequisites", __file__=str(ORIGINAL))
    exec(compile(derived, str(HERE / "derived-nine-prerequisites.py"), "exec"), scope)
    proof = dict(schema="heptatorch.common2711.whole-original-coordinator-inverse.v1",
        original_path=str(ORIGINAL.relative_to(ROOT)), original_bytes=len(raw),
        original_sha256=ORIGINAL_SHA, derived_bytes=len(derived.encode()),
        derived_sha256=hashlib.sha256(derived.encode()).hexdigest(),
        original_complete_planner_tail=old_tail, replacement_complete_planner_tail=new_tail,
        complete_original_coordinator_inverse=True, unchanged_definitions=unchanged,
        original_numerical_driver_not_invoked=True, prefix_stage_names=list(NAMES))
    need(ORIGINAL.read_bytes() == raw, "original coordinator remained unchanged")
    return scope["make_plan"], proof


make_plan, DERIVATION = derive()
