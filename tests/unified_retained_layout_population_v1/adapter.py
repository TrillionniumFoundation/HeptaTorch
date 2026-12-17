"""Keep every original case predicate while changing only the new240 population."""
import ast
import importlib.util
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
spec = importlib.util.spec_from_file_location("layout240_gate_derivation", HERE / "derive.py")
derivation = importlib.util.module_from_spec(spec)
spec.loader.exec_module(derivation)
previous = derivation.load("tests/unified_retained_leaf_layout_v1/adapter.py", "layout240_complete2699_adapter")
OWN = ("derive.py", "cases.py", "reference.py", "collect_reference.py", "adapter.py", "run.py", "replay.py",
       "source-lock.json", "inputs-lock.json")


def local(name, label):
    spec = importlib.util.spec_from_file_location(label, HERE / name)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def engine():
    result = previous.engine()
    support = result.support
    old_paths = support.source_paths
    cases = local("cases.py", "layout240_complete_literal_cases")
    raw = derivation.original(derivation.OLD + "support.py").decode()
    edits = [
        ('"heptatorch.common2671.retained-coexistence.reference.v1"',
         '"heptatorch.common2699.retained-layout240.reference.v1"', 1),
        ('fixed["cases"] == len(rows) == 8', 'fixed["cases"] == len(rows) == 240', 1),
        ('fixed["calls"] == 40', 'fixed["calls"] == 1200', 1),
        ('len({row["id"] for row in observed}) == 8', 'len({row["id"] for row in observed}) == 240', 1),
        ('actual_cases=8, actual_logical_not_calls=40,', 'actual_cases=240, actual_logical_not_calls=1200,', 1),
        ('actual_backward_calls=16, actual_retention_calls=32,', 'actual_backward_calls=480, actual_retention_calls=960,', 1),
    ]
    text, reference_proof = derivation.specialize(raw, edits, "complete reference admission")
    tree = ast.parse(text)
    definition = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "read_reference")
    env = dict(support.__dict__, HERE=HERE, ROOT=ROOT, cases=cases)
    exec(compile(ast.Module(body=[definition], type_ignores=[]), str(HERE / "derived-reference-reader.py"), "exec"), env)
    support.cases = cases
    support.read_reference = env["read_reference"]
    support.source_paths = lambda: sorted(set(old_paths() + [HERE / name for name in OWN]))
    resource_text, resource_proof = derivation.specialize(support.workspace.derived,
        [("used<=80*(1<<20)", "used<=256*(1<<20)", 1)], "explicit240 population output budget")
    resource_tree = ast.parse(resource_text)
    check = next(node for node in resource_tree.body if isinstance(node, ast.FunctionDef) and node.name == "check_resources")
    resource_env = dict(support.workspace.scope)
    exec(compile(ast.Module(body=[check], type_ignores=[]), str(HERE / "derived-resource-profile.py"), "exec"), resource_env)
    def resources(output, initial=False):
        value = resource_env["check_resources"](output)
        support.need(not initial or value["output_free_bytes"] >= 640*(1<<20), "complete240 startup output budget")
        return value
    support.resources = resources
    result.POPULATION_SUPPORT_PROOF = dict(reference=reference_proof, resources=resource_proof,
        complete_original_case_engine_unchanged=True, full_Owner_and_wire_decoders_unchanged=True,
        startup_bytes=640*(1<<20), output_cap_bytes=256*(1<<20), running_reserve_bytes=384*(1<<20),
        fresh240_reference_required=True, old8_qualification_transferred=False)
    return result


def derive(kind):
    text, inherited = previous.derive(kind)
    edits = [
        ("retained-unary-coexistence.", "retained-layout240.", 1),
    ]
    if kind == "run":
        edits += [
            ("len(results) == 8", "len(results) == 240", 1),
            ("dict(logical_calls=40, retention_calls=32, backward_calls=16, gradient_getters=32,\n"
             "                                complete_prefix_rollbacks=64, old_F32_AD_refusals=40,\n"
             "                                malformed_retained_refusals=8, stale_capability_refusals=64)",
             "dict(logical_calls=1200, retention_calls=960, backward_calls=480, gradient_getters=960,\n"
             "                                complete_prefix_rollbacks=1920, old_F32_AD_refusals=1200,\n"
             "                                malformed_retained_refusals=240, stale_capability_refusals=1920)", 1),
            ("PASS_COMMON2699_RETAINED_UNARY_COEXISTENCE", "PASS_COMMON2699_RETAINED_LAYOUT240", 1),
            ("FAIL_RETAINED_COMMON2699_COEXISTENCE_ATTEMPT", "FAIL_COMMON2699_RETAINED_LAYOUT240_ATTEMPT", 1),
        ]
    else:
        edits += [
            ("PASS_COMMON2699_RETAINED_UNARY_COEXISTENCE", "PASS_COMMON2699_RETAINED_LAYOUT240", 1),
            ('report["cases"] == 8', 'report["cases"] == 240', 1),
            ('len(report["sessions"]) == 8', 'len(report["sessions"]) == 240', 1),
            ("PASS_COMPLETE_COMMON2699_RETAINED_UNARY_PHYSICAL_REPLAY", "PASS_COMPLETE_COMMON2699_RETAINED_LAYOUT240_PHYSICAL_REPLAY", 1),
            ("FAIL_RETAINED_COEXISTENCE_PURE_ATTEMPT", "FAIL_RETAINED_LAYOUT240_PURE_ATTEMPT", 1),
        ]
    source, proof = derivation.specialize(text, edits, "complete240 " + kind + " driver")
    proof.update(inherited_complete_image_adapter=inherited, original_case_functions_changed=False,
                 cases=240, logical_calls=1200, retention_calls=960, backward_calls=480,
                 complete_original_numerical_gradient_lifetime_rollback_EOF_predicates_unchanged=True)
    return source, proof


def native():
    source, proof = derive("run")
    value = types.ModuleType("layout240_complete_native")
    value.__file__ = str(previous.ORIGINAL / "run.py")
    value.__dict__.update(_load_complete_original_engine=engine)
    exec(compile(source, str(HERE / "derived-run.py"), "exec", dont_inherit=True, optimize=0), value.__dict__)
    value.DERIVATION = proof
    return value


def replay():
    source, proof = derive("replay")
    value = types.ModuleType("layout240_complete_pure")
    value.__file__ = str(previous.ORIGINAL / "replay.py")
    value.__dict__.update(_load_complete_current_native=native)
    exec(compile(source, str(HERE / "derived-replay.py"), "exec", dont_inherit=True, optimize=0), value.__dict__)
    value.DERIVATION = proof
    return value
