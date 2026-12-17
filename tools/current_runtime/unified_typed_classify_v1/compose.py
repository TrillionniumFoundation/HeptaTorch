#!/usr/bin/env python3
"""Compose the unchanged typed-classification donor onto exact common2671."""
import argparse
import importlib.util
import json
from pathlib import Path
import types
import hashlib

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = "86b3f0c46811e6d310c669276334eb8c5b7090202ab9bef7e44a59cadb46fdc8"
DONOR_PARENT = "4d78f900c395ba41c71514340b77cbcc75643e3715002a25ce60cc6ae5eaf37d"
DONOR = "ef7434d951eb45054b0d783d2f9444ceabd6a1c9d071784198f49deac3ddf96f"
ALIAS = "rankn_typed_classify_previous_command"
PREVIOUS = HERE.parent / "unified_isfinite_logical_not_v1"
PREVIOUS_SHA256 = "32674637413501711159dd1b277bfaa8cce7be34389b2f27bbb7868df8c3c051"
OWN_INPUTS = ("compose.py", "routes.py", "source-lock.json")
_raw = (PREVIOUS / "compose.py").read_bytes()
if hashlib.sha256(_raw).hexdigest() != PREVIOUS_SHA256:
    raise ValueError("complete original common source reader and closure helpers")
_spec = importlib.util.spec_from_file_location("common2678_original_source_helpers", PREVIOUS / "compose.py")
original = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(PREVIOUS / "compose.py"), "exec"), original.__dict__)
need, sha, read = original.need, original.sha, original.read
identity, functions, renamed, closure, module = original.identity, original.functions, original.renamed, original.closure, original.module


def source_paths():
    lock = json.loads(read(HERE / "source-lock.json"))
    return [*(HERE / name for name in OWN_INPUTS), *(ROOT / name for name in sorted(lock["producer_files"]))]


def inverse(source, expected_parent_sha256=PARENT):
    need(expected_parent_sha256 == PARENT, "fixed complete common2671 parent")
    lock, bodies = json.loads(read(HERE / "source-lock.json")), functions(source)
    names = sorted(lock["typed_classification_functions"])
    need(len(bodies) == 2678 and ALIAS in bodies, "entire common2678 function population")
    suffix = bodies[ALIAS] + b"".join(bodies[name] for name in names)
    need(source.endswith(suffix), "complete ordered classification suffix")
    for name in [ALIAS, *names]:
        need(sha(bodies[name]) == lock["all_seven_donor_function_bodies"][name], "unchanged whole donor addition: " + name)
    need(sha(bodies["command"]) == lock["public_command_sha256"], "complete new public router")
    parent = source[:-len(suffix)].replace(bodies["command"], renamed(bodies[ALIAS], ALIAS, "command"), 1)
    need(identity(parent) == lock["parent_source"] and sha(parent) == PARENT, "every common2671 source byte restores")
    return parent


def check_candidate(parent, source, donor, lock, prior_lock, routing, readonly, contract):
    before, after, donated = map(functions, (parent, source, donor))
    names = sorted(lock["typed_classification_functions"])
    need((len(before), len(after), len(donated)) == (2671, 2678, 2560), "whole fixed source populations")
    need(set(after) == set(before) | {ALIAS, *names} and not set(before).intersection({ALIAS, *names}), "exactly seven new names")
    for name, body in before.items():
        need(after[name] == (donated["command"] if name == "command" else body), "complete inherited function: " + name)
    need(after[ALIAS] == renamed(before["command"], "command", ALIAS) == donated[ALIAS], "whole retained common dispatcher")
    need(all(after[name] == donated[name] for name in [ALIAS, *names]), "all seven donor bodies identical")
    need(inverse(source) == parent, "complete common parent inverse")
    aliases, old = prior_lock["declaration_only_alias_inverses"], lock["original_donor_dependencies"]
    need(aliases == lock["declaration_only_alias_inverses"] and len(aliases) == 6, "original six explicit common aliases")
    need(len(old) == 297 and set(old) == set(lock["common_dependencies"]), "all original297 donor dependencies")
    changed = []
    for name, expected in old.items():
        need(sha(before[name]) == lock["common_dependencies"][name], "whole actual common dependency: " + name)
        restored = renamed(before[aliases[name]], aliases[name], name) if name in aliases else before[name]
        need(sha(restored) == expected, "whole old donor dependency inverse: " + name)
        if sha(before[name]) != expected:
            changed.append(name)
    need(sorted(changed) == sorted(aliases), "exactly six changed dependencies")
    actual = closure(after, names)
    need(actual == lock["complete_classification_dependency_closure"], "every actual native transitive dependency locked")
    routes = routing.check(before, after)
    need(parent.count(b'{"value":60027}') == 0 and source.count(b'{"value":60027}') == 2, "only selector and response add60027")
    utility = types.SimpleNamespace(need=need)
    old_ro = readonly.readonly_closures(before, contract, utility)
    new_ro = readonly.readonly_closures(after, contract, utility)
    need(old_ro == new_ro, "entire original read-only closures unchanged")
    private = contract["readonly_closures"]["rankn_adview_common_private_base"]["opcodes"]
    projected = dict(readonly_closures={name: dict(opcodes=private) for name in lock["projected_readonly_roots"]})
    old_retained = readonly.readonly_closures(before, projected, utility)
    new_retained = readonly.readonly_closures(after, projected, utility)
    need(old_retained == new_retained, "all original retained read-only closures unchanged")
    ro_names = {name for proof in (new_ro, new_retained) for row in proof.values() for name in row["names"]}
    need(all(before[name] == after[name] for name in ro_names), "every complete read-only body unchanged")
    return dict(complete_parent_inverse=True, all_seven_complete_donor_functions_unchanged=True,
        all_original297_dependency_inverses=True, declaration_only_alias_inverses=aliases,
        actual_dependency_closure=actual, complete_routing=routes, original_readonly_closures=new_ro,
        retained_readonly_closures=new_retained, complete_readonly_body_identities={n: sha(after[n]) for n in sorted(ro_names)},
        original_readonly_allowlists_unchanged=True, changed_parent_functions=["command"],
        added_functions=[ALIAS, *names], unchanged_parent_functions=2670,
        every_retained60025_and_logical_not60026_function_unchanged=True, original_isfinite_layout_repairs_unchanged=True)


def compose(parent_path, donor_parent_path):
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).absolute()
        raw = read(path, expected)
        need(str(path) not in inputs or inputs[str(path)] == identity(raw), "consistent full source input")
        inputs[str(path)] = identity(raw)
        return raw
    lock = json.loads(capture(HERE / "source-lock.json"))
    need(lock["schema"] == "heptatorch.unified-typed-classify.source-lock.v1" and lock["parent_source"]["sha256"] == PARENT
         and lock["donor_source"]["sha256"] == DONOR, "fixed complete common and donor lock")
    for name in OWN_INPUTS:
        capture(HERE / name)
    for name, pin in lock["producer_files"].items():
        need(identity(capture(ROOT / name, pin["sha256"])) == pin, "whole original producer: " + name)
    parent, donor_parent = capture(parent_path, PARENT), capture(donor_parent_path, DONOR_PARENT)
    need(identity(parent) == lock["parent_source"] and identity(donor_parent) == lock["donor_parent_source"], "whole fixed input sizes")
    prior_lock = json.loads(capture(PREVIOUS / "source-lock.json"))
    need(prior_lock["candidate_source"] == identity(parent), "exact published common2671 source")
    donor_module = module(ROOT / "tools/current_runtime/rankn_typed_classify_v1/compose.py", "common2678_complete_donor")
    donor, donor_report = donor_module.compose(donor_parent_path, DONOR_PARENT)
    need(identity(donor) == lock["donor_source"] and donor_module.inverse(donor) == donor_parent, "whole2553-to2560 donor inverse")
    before, donated = functions(parent), functions(donor)
    names = sorted(lock["typed_classification_functions"])
    source = parent.replace(before["command"], donated["command"], 1) + renamed(before["command"], "command", ALIAS)
    source += b"".join(donated[name] for name in names)
    routing = module(HERE / "routes.py", "common2678_complete_routes")
    readonly = module(ROOT / "tools/current_runtime/rankn_readonly_validation_v1/compose.py", "common2678_original_readonly")
    contract = json.loads(capture(ROOT / "tests/common2019_original35_v1/source-contract.json"))
    proof = check_candidate(parent, source, donor, lock, prior_lock, routing, readonly, contract)
    need(identity(source) == lock["candidate_source"], "fixed complete common2678 source")
    parser = module(ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py", "common2678_original_parser")
    parsed = parser.parse_source(source)
    bodies, controls = functions(source), []
    mutations = (
        ("retained60025_reallocated", "rankn_logical_binary_previous_command", b'{"value":60025}', b'{"value":60027}'),
        ("logical_not60026_changed", "rankn_logical_not_command", b'{"value":1}', b'{"value":2}'),
        ("new_handler_shadowed", "command", b'"function":"rankn_typed_classify_command"', b'"function":"rankn_logical_not_command"'),
        ("integral_preserve_layout_replaced", "rankn_typed_classify_layout", b'"function":"rankn_clone_common_layout"', b'"function":"rankn_minmax_layout"'),
        ("classification_value_changed", "rankn_typed_classify_value", b'{"value":1}', b'{"value":2}'),
        ("dependency_wrapper_bypassed", "typed_descriptor", b'"function":"f64ad_previous_typed_descriptor"', b'"function":"stridedretain60025_previous_tensor_row_release"'))
    for label, name, old, new in mutations:
        need(old in bodies[name], "meaningful private source corruption")
        changed = bodies[name].replace(old, new, 1)
        candidate = source.replace(bodies[name], changed, 1)
        try:
            check_candidate(parent, candidate, donor, lock, prior_lock, routing, readonly, contract)
        except ValueError as error:
            controls.append(dict(name=label, changed_function=name, original_function=identity(bodies[name]),
                                 mutated_function=identity(changed), mutated_source=identity(candidate), expected_refusal=str(error)))
        else:
            raise ValueError("private source corruption accepted: " + label)
    for path, pin in donor_report["inputs"].items():
        need(identity(capture(path, pin["sha256"])) == pin, "whole original donor input")
    for path, pin in inputs.items():
        need(identity(read(path)) == pin, "all complete physical inputs unchanged")
    return source, dict(schema="heptatorch.unified-typed-classify.source-admission.v1",
        status="PASS_COMPLETE_SOURCE_INVERSES_ROUTES_DEPENDENCIES_AND_READONLY", source_sha256=sha(source),
        source_bytes=len(source), functions=2678, parent_source_sha256=PARENT, parent_functions=2671,
        donor_parent_source_sha256=DONOR_PARENT, donor_parent_functions=2553, donor_source=identity(donor), donor_functions=2560,
        composition_stages_added=1, published_common_source_exactly_bound=True, original_donor_composer_reexecuted=True,
        original_donor_report=donor_report, complete_source_proof=proof, private_source_negative_controls=controls,
        original_native_source_parser_reexecuted=True, native_source_parser_functions=parsed["functions"],
        inputs=dict(sorted(inputs.items())), all_complete_inputs_unchanged=True, native_executed=False, torch_executed=False,
        runtime_qualified=False, previous_numerical_results_transferred=False, default_runtime_changed=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--donor-parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--report-only", action="store_true")
    args = parser.parse_args()
    need(__debug__, "assertions enabled")
    args.output.mkdir(parents=True, exist_ok=False)
    try:
        source, report = compose(args.parent, args.donor_parent)
        if not args.report_only:
            (args.output / "aggregate.hepta").write_bytes(source)
        (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    except BaseException as error:
        (args.output / "failure.json").write_text(json.dumps(dict(status="FAIL_SOURCE_COMPOSITION", error=repr(error),
            native_executed=False, torch_executed=False), sort_keys=True, indent=2) + "\n")
        raise
    print(json.dumps(dict(status=report["status"], source_sha256=sha(source), source_bytes=len(source),
                          functions=2678, aggregate_written=not args.report_only, native_executed=False), sort_keys=True))


if __name__ == "__main__":
    main()
