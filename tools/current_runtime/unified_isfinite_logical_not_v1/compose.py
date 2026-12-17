#!/usr/bin/env python3
"""Compose exact common2662, original isfinite layouts, and fixed logical_not60026."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = "7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853"
DONOR_PARENT = "021d62103c57c404f81f7de375fde2fb7507529412f1e1bae8fd4f3dcb8cb6cb"
DONOR = "4d78f900c395ba41c71514340b77cbcc75643e3715002a25ce60cc6ae5eaf37d"
ALIAS = "rankn_logical_not_previous_command"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
OWN_INPUTS = ("compose.py", "routes.py", "routes_original.py", "source-lock.json")


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def read(path, expected=None):
    path = Path(path)
    need(not path.is_symlink(), "ordinary complete source path: " + str(path))
    before = path.stat()
    need(stat.S_ISREG(before.st_mode), "regular complete source file")
    raw = path.read_bytes()
    after = path.stat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in fields),
         "input unchanged during complete read: " + str(path))
    need(expected is None or sha(raw) == expected, "fixed complete source identity: " + str(path))
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in matches}
    need(len(result) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)), "every unique complete HIA function")
    return result


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def renamed(body, old, new):
    first, second = ("fn " + old + "(").encode(), ("fn " + new + "(").encode()
    need(body.count(first) == 1 and second not in body, "one complete declaration-only alias")
    return body.replace(first, second, 1)


def closure(bodies, roots):
    todo, seen = list(roots), set()
    while todo:
        name = todo.pop()
        if name in seen:
            continue
        need(name in bodies, "all native transitive callees present: " + name)
        seen.add(name)
        todo.extend(x.decode() for x in re.findall(rb'"function":"([^"]+)"', bodies[name]))
    return {name: sha(bodies[name]) for name in sorted(seen)}


def source_paths():
    lock = json.loads(read(HERE / "source-lock.json"))
    return [*(HERE / name for name in OWN_INPUTS), *(ROOT / p for p in sorted(lock["producer_files"]))]


def check_candidate(parent, intermediate, source, donor, lock, finite, routing, readonly, contract):
    before, middle, after, donor_bodies = map(functions, (parent, intermediate, source, donor))
    need(len(before) == 2662 and len(middle) == 2665 and len(after) == 2671 and len(donor_bodies) == 2553,
         "complete fixed parent, intermediate, donor, and candidate populations")
    originals, aliases, wrappers, unused_lock, unused_inputs = finite.components()
    added_names = sorted(lock["logical_not_functions"])
    extra = {ALIAS, *added_names, *[item[0] for item in finite.TARGETS.values()]}
    need(set(after) == set(before) | extra and not set(before).intersection(extra), "exact nine added functions")
    for name in before:
        expected = donor_bodies["command"] if name == "command" else wrappers.get(name, before[name])
        need(after[name] == expected, "complete expected inherited function: " + name)
    for name in added_names:
        need(after[name] == donor_bodies[name] and sha(after[name]) == lock["logical_not_functions"][name],
             "same complete fixed60026 implementation body: " + name)
    need(after[ALIAS] == renamed(middle["command"], "command", ALIAS), "entire common dispatcher retained as alias")
    suffix = after[ALIAS] + b"".join(donor_bodies[name] for name in added_names)
    need(source.endswith(suffix), "complete deterministic logical_not suffix")
    restored_middle = source[:-len(suffix)].replace(after["command"], middle["command"], 1)
    need(restored_middle == intermediate, "every intermediate source byte restored")
    restored_parent = finite.inverse(restored_middle, PARENT)
    need(restored_parent == parent, "every common2662 source byte restored")
    need(sha(intermediate) == lock["isfinite_source_sha256"], "exact intermediate2665 identity")
    old_dependencies = lock["original_donor_dependencies"]
    need(len(old_dependencies) == 295 and set(lock["common_dependencies"]) == set(old_dependencies),
         "all original295 donor dependency names retained")
    recovered = {}
    for name, expected in old_dependencies.items():
        need(sha(middle[name]) == lock["common_dependencies"][name], "whole current dependency: " + name)
        if name in lock["declaration_only_alias_inverses"]:
            alias = lock["declaration_only_alias_inverses"][name]
            recovered[name] = renamed(middle[alias], alias, name)
        else:
            recovered[name] = middle[name]
        need(sha(recovered[name]) == expected, "whole original donor dependency inverse: " + name)
    need(len(lock["declaration_only_alias_inverses"]) == 6, "exactly the six explicit inherited dependency changes")
    actual_closure = closure(after, added_names)
    need(actual_closure == lock["complete_logical_not_dependency_closure"], "every actual transitive dependency is exactly locked")
    route_proof = routing.check(before, after)
    need(source.count(b'{"value":60026}') == 2 and b'{"value":60026}' not in parent,
         "only the new selector and response use60026")
    utility = types.SimpleNamespace(need=need)
    original_closures = readonly.readonly_closures(before, contract, utility)
    current_closures = readonly.readonly_closures(after, contract, utility)
    need(original_closures == current_closures, "complete original read-only closures unchanged")
    private = contract["readonly_closures"]["rankn_adview_common_private_base"]["opcodes"]
    projected_contract = dict(readonly_closures={name: dict(opcodes=private) for name in lock["projected_readonly_roots"]})
    projected_before = readonly.readonly_closures(before, projected_contract, utility)
    projected_after = readonly.readonly_closures(after, projected_contract, utility)
    need(projected_before == projected_after, "all five retained read-only closures unchanged")
    readonly_names = set()
    for proof in (current_closures, projected_after):
        for row in proof.values():
            readonly_names.update(row["names"])
    readonly_bodies = {name: sha(after[name]) for name in sorted(readonly_names)}
    need(all(before[name] == after[name] for name in readonly_names), "every complete read-only body unchanged")
    return dict(complete_parent_inverse=True, complete_intermediate_inverse=True,
                all_original295_dependency_inverses=True, declaration_only_alias_inverses=lock["declaration_only_alias_inverses"],
                actual_dependency_closure=actual_closure, complete_routing=route_proof,
                original_readonly_closures=current_closures, retained_readonly_closures=projected_after,
                complete_readonly_body_identities=readonly_bodies, original_readonly_allowlists_unchanged=True,
                changed_parent_functions=["command", *finite.TARGETS], added_functions=sorted(extra),
                unchanged_parent_functions=2658, every_retained60025_function_unchanged=True)


def compose(parent_path, donor_parent_path):
    inputs = {}

    def capture(path, expected=None):
        path = Path(path).absolute()
        raw = read(path, expected)
        row = identity(raw)
        need(str(path) not in inputs or inputs[str(path)] == row, "consistent complete source input")
        inputs[str(path)] = row
        return raw

    lock = json.loads(capture(HERE / "source-lock.json"))
    need(lock["schema"] == "heptatorch.unified-isfinite-logical-not.source-lock.v1"
         and lock["parent_source_sha256"] == PARENT and lock["donor_source_sha256"] == DONOR,
         "fixed common2662 and standalone60026 source lock")
    for name in OWN_INPUTS:
        capture(HERE / name)
    for relative, expected in lock["producer_files"].items():
        raw = capture(ROOT / relative, expected["sha256"])
        need(len(raw) == expected["bytes"], "complete frozen producer size")
    parent = capture(parent_path, PARENT)
    donor_parent = capture(donor_parent_path, DONOR_PARENT)
    need(len(parent) == 8800562 and len(donor_parent) == 7901524, "complete explicit input source sizes")
    finite = module(ROOT / "tools/current_runtime/rankn_isfinite_layout_v1/compose.py", "common2671_original_isfinite")
    donor_module = module(ROOT / "tools/current_runtime/rankn_logical_not_v2/compose.py", "common2671_original_donor")
    routing = module(HERE / "routes.py", "common2671_routing")
    readonly = module(ROOT / "tools/current_runtime/rankn_readonly_validation_v1/compose.py", "common2671_readonly")
    parser = module(ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py", "common2671_source_parser")
    intermediate, finite_report = finite.compose(parent_path, PARENT)
    donor, donor_report = donor_module.compose(donor_parent_path, DONOR_PARENT)
    need(sha(donor) == DONOR and len(functions(donor)) == 2553, "original complete standalone60026 donor reexecuted")
    middle, donor_bodies = functions(intermediate), functions(donor)
    added_names = sorted(lock["logical_not_functions"])
    alias = renamed(middle["command"], "command", ALIAS)
    source = intermediate.replace(middle["command"], donor_bodies["command"], 1)
    source += alias + b"".join(donor_bodies[name] for name in added_names)
    contract = json.loads(capture(ROOT / "tests/common2019_original35_v1/source-contract.json"))
    proof = check_candidate(parent, intermediate, source, donor, lock, finite, routing, readonly, contract)
    need(identity(source) == lock["candidate_source"], "complete fixed candidate2671 identity")
    parsed = parser.parse_source(source)
    controls = []
    bodies = functions(source)
    mutations = [
        ("retained60025_reallocated_to60026", "rankn_logical_binary_previous_command", b'{"value":60025}', b'{"value":60026}'),
        ("new_unary_handler_shadowed_by_retained", "command", b'"function":"rankn_logical_not_command"', b'"function":"stridedretain60025_command"'),
        ("retained_handler_body_changed", "stridedretain60025_command", b'{"value":1}', b'{"value":2}'),
        ("isfinite_layout_rule_changed", "rankn_f32_classify_layout", b'{"value":2}', b'{"value":1}'),
        ("complete_dependency_wrapper_bypassed", "typed_descriptor", b'"function":"f64ad_previous_typed_descriptor"', b'"function":"stridedretain60025_previous_tensor_row_release"'),
        ("new_truth_algorithm_changed", "rankn_logical_not_value", b'{"value":1}', b'{"value":2}'),
    ]
    for label, name, old, new in mutations:
        need(old in bodies[name], "meaningful complete-source private corruption site")
        mutated_body = bodies[name].replace(old, new, 1)
        candidate = source.replace(bodies[name], mutated_body, 1)
        try:
            check_candidate(parent, intermediate, candidate, donor, lock, finite, routing, readonly, contract)
        except ValueError as error:
            controls.append(dict(name=label, changed_function=name, original_function=identity(bodies[name]),
                                 mutated_function=identity(mutated_body), mutated_source=identity(candidate),
                                 expected_refusal=str(error), native_executed=False))
        else:
            raise ValueError("private source corruption was accepted: " + label)
    for prior in (finite_report, donor_report):
        for path, row in prior["inputs"].items():
            raw = capture(path, row["sha256"])
            need(len(raw) == row["bytes"], "complete original component input admitted")
    for path, row in inputs.items():
        need(identity(read(path)) == row, "all physical composition inputs remain unchanged")
    report = dict(schema="heptatorch.unified-isfinite-logical-not.source-admission.v1",
                  status="PASS_COMPLETE_SOURCE_INVERSES_ROUTES_DEPENDENCIES_AND_READONLY",
                  source_sha256=sha(source), source_bytes=len(source), functions=2671,
                  parent_source_sha256=PARENT, parent_functions=2662, intermediate_source=identity(intermediate),
                  intermediate_functions=2665, donor_parent_source_sha256=DONOR_PARENT,
                  donor_source=identity(donor), donor_functions=2553, composition_stages_added=2,
                  inherited_common20_stages_reexecuted=False, published_common_source_exactly_bound=True,
                  original_isfinite_composer_reexecuted=True, original_standalone60026_composer_reexecuted=True,
                  original_isfinite_report=finite_report, original_donor_report=donor_report,
                  original_native_source_parser_reexecuted=True, native_source_parser_functions=parsed["functions"],
                  complete_source_proof=proof, private_source_negative_controls=controls,
                  inputs=dict(sorted(inputs.items())), all_complete_inputs_unchanged=True,
                  native_executed=False, torch_executed=False, runtime_qualified=False,
                  previous_numerical_results_transferred=False, default_runtime_changed=False,
                  full_pytorch_rewrite_complete=False)
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True, help="Exact published common2662 aggregate")
    parser.add_argument("--donor-parent", type=Path, required=True, help="Exact2547 parent of standalone logical_not-v2")
    parser.add_argument("--output", type=Path, required=True, help="Fresh source-only output directory")
    args = parser.parse_args()
    need(__debug__, "assertions must be enabled")
    args.output.mkdir(parents=True, exist_ok=False)
    try:
        source, report = compose(args.parent, args.donor_parent)
        (args.output / "aggregate.hepta").write_bytes(source)
        (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    except BaseException as error:
        (args.output / "failure.json").write_text(json.dumps(dict(status="FAIL_SOURCE_COMPOSITION", error=repr(error),
             native_executed=False, torch_executed=False), sort_keys=True, indent=2) + "\n")
        raise
    print(json.dumps({key: report[key] for key in ("status", "source_sha256", "source_bytes", "functions",
                     "parent_source_sha256", "runtime_qualified")}, sort_keys=True))


if __name__ == "__main__":
    main()
