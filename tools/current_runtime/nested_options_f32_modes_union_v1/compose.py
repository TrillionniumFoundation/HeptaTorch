#!/usr/bin/env python3
"""Compose complete2469 and explicit-mode/wire2454 with strict full-source inverses.

Only source construction is performed. Every original native branch API is
reexecuted from the fixed actual2440 anchor; no old cold or numerical verdict is
transferred. The current IEEE, typed, comparison and bitwise bodies take
precedence because the two declared source deltas are disjoint.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CURRENT = HERE.parent
HEADER = "hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTIONS = 2483
PARENT_FUNCTIONS = 2469
DONOR_FUNCTIONS = 2454
COMMON_FUNCTIONS = 2440
PREFIX = "hianestedf32modesunion"
PROFILE = "nestedf32modesunion_2483"
ARGUMENTS = ("parent", "donor", "common", "rng", "owners")
LEDGER = dict(bytes=24466, sha256="cb4c2d274596d12443c59ec3c8e478ea99d16790a4bf3047347ba5b89bb3b877")
MODULES = {
    "direct": "typed_triangle60011_direct_layout_v1/patch.py",
    "compare": "rankn_int32_compare_v1/patch.py",
    "bitwise": "rankn_int32_bitwise_v1/patch.py",
    "math": "typed_triangle60011_direct_ieee_v1/patch.py",
    "cfg": "typed_triangle60011_direct_cfg_v1/patch.py",
    "modes": "f32_factory_explicit_modes_v1/compose.py",
    "wire": "f32_factory_mode_transport_v1/compose.py",
    "partition": "integrated_is_set_to1317_v1/partition_portable.py",
}


def need(ok, reason):
    if not ok:
        raise ValueError("complete2483 F32 source union: " + reason)


def identity(raw):
    if isinstance(raw, str):
        raw = raw.encode("ascii")
    need(type(raw) is bytes, "complete bytes or ASCII source")
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii")


def read(path):
    path = Path(path).resolve(strict=True)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "complete ordinary single-link source: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and
         all(getattr(before, name) == getattr(after, name) for name in fields),
         "every complete input remains stable during the read")
    return raw


def context():
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "whole fixed input identity: " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "every repeated complete input is identical")
        return raw
    raw = capture(HERE / "source-edits.json", LEDGER)
    ledger = json.loads(raw)
    need(ledger["schema"] == "heptatorch.nested-options-f32-modes-union.source-ledger.v1"
         and ledger["prefix"] == PREFIX and ledger["profile"] == PROFILE
         and ledger["exact_merged_function_count"] == FUNCTIONS,
         "complete fixed union source ledger")
    for relative, fact in ledger["complete_fixed_sources"].items():
        capture(ROOT / relative, fact)
    modules = {}
    for name, relative in MODULES.items():
        path = CURRENT / relative
        source = capture(path, ledger["complete_fixed_sources"][path.relative_to(ROOT).as_posix()])
        spec = importlib.util.spec_from_file_location("complete2483_" + name, path)
        module = importlib.util.module_from_spec(spec)
        exec(compile(source, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
        need(capture(path) == source, "complete imported module unchanged")
        modules[name] = module
    return inputs, capture, ledger, modules


def absorb(capture, proof):
    """Retain every complete source input of every nested original source proof."""
    need(isinstance(proof, dict), "complete original source proof object")
    for key, value in proof.items():
        if key in ("inputs", "complete_inputs"):
            need(isinstance(value, dict), "whole original source input mapping")
            for path, fact in value.items():
                need(isinstance(fact, dict) and "sha256" in fact,
                     "whole original input identity")
                capture(path, fact)
        elif isinstance(value, dict):
            absorb(capture, value)
        elif isinstance(value, list):
            for item in value:
                if isinstance(item, dict):
                    absorb(capture, item)


def render(functions):
    return (HEADER + "".join(functions.values())).encode("ascii")


def parsed(modes, raw, expected_count):
    text, functions, order = modes.split_source(raw)
    need(len(functions) == expected_count and list(functions) == order
         and render(functions) == raw and text.encode("ascii") == raw,
         "every source byte and complete original function order")
    return functions


def restore(candidate, original, changed, added, raw):
    need(set(changed) <= set(original) and set(added) == set(candidate) - set(original)
         and not set(changed) & set(added),
         "complete inverse has exact changed and appended name sets")
    inverse = dict(candidate)
    for name in changed:
        inverse[name] = original[name]
    for name in added:
        del inverse[name]
    need(list(inverse) == list(original) and inverse == original and render(inverse) == raw,
         "whole original source restored including order, header and every body")
    return identity(raw)


def source_union(modes, common_raw, left_raw, right_raw, changed_right, added_right):
    common = parsed(modes, common_raw, len(modes.split_source(common_raw)[1]))
    left = parsed(modes, left_raw, len(modes.split_source(left_raw)[1]))
    right = parsed(modes, right_raw, len(modes.split_source(right_raw)[1]))
    changed_left = [name for name in common if left.get(name) != common[name]]
    added_left = [name for name in left if name not in common]
    need(list(left) == list(common) + added_left
         and list(right) == list(common) + list(added_right)
         and {name for name in common if right[name] != common[name]} == set(changed_right)
         and set(right) - set(common) == set(added_right)
         and not set(changed_left) & set(changed_right)
         and not set(added_left) & set(added_right),
         "two complete source deltas have disjoint modifications and additions")
    need(all(modes.canonical_signature(common[name]) ==
             modes.canonical_signature(right[name]) for name in changed_right),
         "every replaced existing callable keeps its complete argument/result/effect ABI")
    candidate = dict(left)
    for name in changed_right:
        need(candidate[name] == common[name], "receiving body has no conflicting newer change")
        candidate[name] = right[name]
    for name in added_right:
        need(name not in candidate, "new donor name does not collide")
        candidate[name] = right[name]
    raw = render(candidate)
    need(list(candidate) == list(left) + list(added_right)
         and len(candidate) == len(left) + len(added_right)
         and {name for name in left if left[name] != candidate[name]} == set(changed_right)
         and all(candidate[name] == left[name] for name in left if name not in changed_right)
         and all(candidate[name] == right[name] for name in right if name not in changed_left),
         "every entire unaffected body in both parents remains unchanged")
    left_inverse = restore(candidate, left, changed_right, added_right, left_raw)
    right_inverse = restore(candidate, right, changed_left, added_left, right_raw)
    common_inverse = restore(candidate, common, changed_left + list(changed_right),
                             added_left + list(added_right), common_raw)
    edits = [dict(before=left[name], after=right[name], count=1) for name in changed_right]
    last = left[next(reversed(left))]
    appended = "".join(right[name] for name in added_right)
    need(appended, "nonempty whole appended donor population")
    edits.append(dict(before=last, after=last + appended, count=1))
    literal_inverse = modes.complete_inverse(left_raw.decode("ascii"), edits, raw.decode("ascii"))
    return raw, dict(
        common=identity(common_raw), parent=identity(left_raw), donor=identity(right_raw),
        source=identity(raw), common_functions=len(common), parent_functions=len(left),
        donor_functions=len(right), functions=len(candidate),
        receiving_changed_from_common=changed_left, receiving_added_from_common=added_left,
        donor_changed_from_common=list(changed_right), donor_added_from_common=list(added_right),
        changed_name_intersection=[], added_name_intersection=[],
        complete_parent_inverse=left_inverse, complete_donor_inverse=right_inverse,
        complete_common_inverse=common_inverse,
        whole_receiving_source_edits=edits, complete_literal_parent_inverse=literal_inverse,
        all_unaffected_parent_and_donor_bodies_byte_identical=True)


def check_sources():
    inputs, capture, ledger, modules = context()
    controls = {}
    for name in ("direct", "compare", "bitwise", "math", "cfg"):
        controls[name] = modules[name].check_sources()
        absorb(capture, controls[name])
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete fixed source inputs remain unchanged")
    return dict(schema="heptatorch.nested-options-f32-modes-union.source-controls.v1",
        status="PASS_COMPLETE2483_FIXED_NATIVE_BRANCH_SOURCE_CONTROLS",
        functions=FUNCTIONS, complete_source_ledger=LEDGER,
        complete_original_native_branch_controls=controls, inputs=inputs,
        source_only=True, whole_source_constructed=False, native_built=False,
        native_executed=False, actual_Torch_executed=False, runtime_qualified=False,
        old_image_qualification_transferred=False, public_qualification="HOLD")



def compose(parent_raw, donor_raw, common_raw, rng_raw, owners_raw):
    inputs, capture, ledger, modules = context()
    modes, wire = modules["modes"], modules["wire"]
    direct, compare, bitwise = modules["direct"], modules["compare"], modules["bitwise"]
    math, cfg, planner = modules["math"], modules["cfg"], modules["partition"]
    need(identity(parent_raw) == ledger["parent"]
         and identity(donor_raw) == ledger["donor"]
         and identity(common_raw) == ledger["common"],
         "the complete exact2469,2454 and actual2440 inputs")
    need(common_raw == capture(ROOT / "reports/f32_factory_explicit_modes_v1/original2440.hepta")
         and donor_raw == capture(ROOT / "reports/f32_factory_mode_transport_v1/complete-candidate2454.hepta"),
         "both immutable common and donor sources match their complete physical originals")
    need(rng_raw == capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta")
         and owners_raw == capture(CURRENT / "integrated_is_set_to1317_v1/owners.hepta"),
         "all bytes of the two unchanged support units")

    controls = {}
    for name in ("direct", "compare", "bitwise", "math", "cfg"):
        controls[name] = modules[name].check_sources()
        absorb(capture, controls[name])
    branches = {}
    def stage(name, raw, proof):
        need(identity(raw) == ledger["expected_native_branch_sources"][name]
             and proof["source"] == identity(raw),
             "entire independently reconstructed native branch: " + name)
        absorb(capture, proof)
        branches[name] = proof
        return raw

    direct_raw, direct_proof = direct.apply(common_raw, identity(common_raw))
    stage("direct2461", direct_raw, direct_proof)
    compare_raw, compare_proof = compare.apply(common_raw, identity(common_raw))
    stage("compare2444", compare_raw, compare_proof)
    bitwise_raw, bitwise_proof = bitwise.apply(common_raw, identity(common_raw))
    stage("bitwise2443", bitwise_raw, bitwise_proof)

    union2465, union2465_proof = source_union(
        modes, common_raw, direct_raw, compare_raw, compare.CHANGED, compare.ADDED)
    stage("union2465", union2465, union2465_proof)
    intermediate2468, intermediate2468_proof = source_union(
        modes, common_raw, union2465, bitwise_raw, bitwise.CHANGED, bitwise.ADDED)
    stage("intermediate2468", intermediate2468, intermediate2468_proof)
    final2468, cfg2468_proof = cfg.apply(intermediate2468, identity(intermediate2468), 2468)
    stage("final2468", final2468, cfg2468_proof)

    mapped2462, mapped_proof = math.apply(direct_raw, identity(direct_raw))
    stage("mapped2462", mapped2462, mapped_proof)
    final2462, cfg2462_proof = cfg.apply(mapped2462, identity(mapped2462), 2462)
    stage("final2462", final2462, cfg2462_proof)
    corrected2461, cfg2461_proof = cfg.apply(direct_raw, identity(direct_raw), 2461)
    absorb(capture, cfg2461_proof)
    need(cfg2461_proof["parent_functions"] == 2461
         and cfg2462_proof["parent_functions"] == 2462
         and cfg2468_proof["parent_functions"] == 2468,
         "unchanged structural patch is applied only in all three original explicit count domains")
    actual_parent, union2469_proof = source_union(
        modes, corrected2461, final2468, final2462, math.CHANGED, math.ADDED)
    stage("final2469", actual_parent, union2469_proof)
    need(actual_parent == parent_raw, "every supplied2469 source byte is independently reconstructed")

    actual_donor, donor_proof = wire.compose(common_raw, rng_raw, owners_raw)
    need(actual_donor == donor_raw and donor_proof["source"] == ledger["donor"]
         and donor_proof["functions"] == DONOR_FUNCTIONS,
         "the entire original2454 mode and wire source constructor is reexecuted")
    absorb(capture, donor_proof)
    common = parsed(modes, common_raw, COMMON_FUNCTIONS)
    parent = parsed(modes, parent_raw, PARENT_FUNCTIONS)
    donor = parsed(modes, donor_raw, DONOR_FUNCTIONS)
    need([name for name in common if parent[name] != common[name]] ==
             ledger["parent_changed_functions"]
         and [name for name in parent if name not in common] == ledger["parent_added_functions"],
         "all eleven current parent modifications and all twenty-nine additions are explicit")
    reservation = wire.reservation(parent, modes)
    candidate, union_proof = source_union(
        modes, common_raw, parent_raw, donor_raw,
        ledger["mode_changed_functions"], ledger["mode_added_functions"])
    need(identity(candidate) == ledger["source"], "entire deterministic complete2483 source")
    current = parsed(modes, candidate, FUNCTIONS)
    need(all(current[name] == parent[name]
             for name in ledger["parent_changed_functions"] + ledger["parent_added_functions"])
         and len(set(current) - set(common)) == 43
         and len([name for name in common if current[name] != common[name]]) == 13,
         "all newer IEEE, typed layout, comparison and bitwise bodies remain byte-identical")

    rng = modes.support_unit(rng_raw, "rng03")
    owners = modes.support_unit(owners_raw, "owners")
    parent_graph, parent_bodies = modes.linked_source_closure(parent, rng, owners)
    donor_graph, donor_bodies = modes.linked_source_closure(donor, rng, owners)
    current_graph, current_bodies = modes.linked_source_closure(current, rng, owners)
    owner_imports = {}
    for name, declared in owners["imports"].items():
        need(name in parent and name in current and parent[name] == current[name]
             and modes.canonical_signature(current[name]) == declared,
             "complete current Owner import body and argument/result/effect ABI: " + name)
        owner_imports[name] = dict(body=identity(current[name]), ABI=declared,
                                  whole_parent_body_unchanged=True)
    need(len(owner_imports) == 19, "all nineteen complete aggregate Owner import bodies retained")
    owner_proof = dict(
        rng_source=identity(rng_raw), owner_source=identity(owners_raw),
        rng_definitions={name:identity(body) for name,body in rng["definitions"].items()},
        owner_definitions={name:identity(body) for name,body in owners["definitions"].items()},
        complete_owner_imports=owner_imports,
        complete_support_unit_sources_unchanged=True,
        all_owner_import_bodies_and_full_ABIs_unchanged=True)

    protected = {}
    for name in ledger["protected_full_closure_roots"]:
        root = "runtime:" + name
        before = modes.reachable(parent_graph, [root])
        after = modes.reachable(current_graph, [root])
        need(before == after and all(parent_bodies[item] == current_bodies[item] for item in before),
             "complete transitive current numerical closure unchanged: " + name)
        protected[name] = dict(
            complete_reachable_functions=sorted(after),
            complete_body_identities={item:identity(current_bodies[item]) for item in sorted(after)},
            all_current_parent_bodies_and_edges_unchanged=True)
    wire_root = "runtime:f32_factory_modes_wire_backward"
    old_wire = modes.reachable(donor_graph, [wire_root])
    new_wire = modes.reachable(current_graph, [wire_root])
    changed_wire = sorted(name for name in old_wire & new_wire
                          if donor_bodies[name] != current_bodies[name])
    added_wire = sorted(new_wire - old_wire)
    removed_wire = sorted(old_wire - new_wire)
    need(len(old_wire) == 685 and len(new_wire) == 694
         and changed_wire == ["runtime:" + name for name in ledger["current_F32_transitive_changes"]]
         and added_wire == ["runtime:" + name for name in ledger["new_F32_reachable_dependencies"]]
         and removed_wire == ["runtime:" + name for name in ledger["removed_F32_reachable_dependencies"]],
         "the full donor dependency difference is exactly four newer bodies, ten added and one removed reachability")
    dependency_changes = {}
    for qualified in changed_wire:
        name = qualified.split(":", 1)[1]
        need(donor[name] == common[name] and current[name] == parent[name]
             and name in direct.CHANGED
             and modes.canonical_signature(donor[name]) == modes.canonical_signature(current[name]),
             "every changed mode dependency is the complete newer parent body with original direct-source inverse")
        dependency_changes[name] = dict(
            original_donor=identity(donor[name]), current_parent=identity(parent[name]),
            current=identity(current[name]), ABI=modes.canonical_signature(current[name]),
            unchanged_from_newer_parent=True,
            whole_inverse_provenance="complete_native_branch_admissions.direct2461.complete_function_inverses")
    wire_closure = dict(
        original_donor_reachable_count=len(old_wire), current_reachable_count=len(new_wire),
        original_donor_complete_identities={name:identity(donor_bodies[name]) for name in sorted(old_wire)},
        current_complete_identities={name:identity(current_bodies[name]) for name in sorted(new_wire)},
        changed_complete_dependencies=dependency_changes,
        added_reachable_dependencies=added_wire, removed_reachable_dependencies=removed_wire,
        full_old_donor_transitive_closure_byte_identical=False,
        every_other_shared_complete_dependency_byte_identical=True,
        donor_numerical_qualification_transferred=False)

    signatures = {name:modes.signature(body) for name,body in current.items()}
    need(not set(signatures) & set(rng["exports"]), "all current external export names are distinct")
    signatures.update({name:modes.signature(rng["definitions"][name]) for name in rng["exports"]})
    mode_names = ledger["mode_changed_functions"] + ledger["mode_added_functions"]
    mode_ssa = {name:modes.validate_ssa(current[name], signatures) for name in mode_names}
    prepared = direct.prepare()
    original_parser, original_ssa, original_calls = prepared[2:5]
    absorb(capture, dict(complete_inputs=prepared[0]))
    complete_bodies = original_parser.functions(candidate)
    need(list(complete_bodies) == list(current)
         and all(complete_bodies[name] == body.encode("ascii") for name,body in current.items()),
         "both complete original parsers consume every current body in identical order")
    complete_cfg = {}
    for name, body in complete_bodies.items():
        original_ssa.check_ssa(name, body)
        complete_cfg[name] = cfg.cfg(body)
        need(not complete_cfg[name]["unreachable"]
             and len(original_parser.abi(body)["parameters"]) <= 16,
             "all current complete functions retain unique SSA, exact block arity and fully reachable CFG")
    complete_call_audit = original_calls.audit(
        complete_bodies, original_calls.functions(rng_raw))
    need(len(complete_cfg) == FUNCTIONS
         and complete_call_audit["functions"] == FUNCTIONS
         and complete_call_audit["unique_ssa"] is True
         and complete_call_audit["full_call_arity"] is True,
         "the original complete native SSA and call audit covers all2483 functions")

    units = planner.partition(candidate, rng_raw, owners_raw, PREFIX)
    unit_facts = []
    for name, raw in units:
        parsed_unit = planner.build.parse_source(raw, unit=True)
        unit_facts.append(dict(name=name, **identity(raw),
            functions=len(parsed_unit["definitions"]), imports=len(parsed_unit["imports"]),
            blocks=parsed_unit["blocks"], instructions=parsed_unit["instructions"]))
    aggregate = planner.build.parse_source(candidate)
    aggregate_facts = {key:aggregate[key] for key in ("functions", "blocks", "instructions")}
    maxima = dict(source_bytes=max(row["bytes"] for row in unit_facts),
        definitions=max(row["functions"] for row in unit_facts),
        declared_functions=max(row["functions"] + row["imports"] for row in unit_facts),
        imports=max(row["imports"] for row in unit_facts),
        blocks=max(row["blocks"] for row in unit_facts),
        instructions=max(row["instructions"] for row in unit_facts))
    partition_proof = dict(prefix=PREFIX, units=unit_facts, aggregate=aggregate_facts, maxima=maxima)
    need(partition_proof == ledger["expected_partition"] and len(units) == 44,
         "all44 complete deterministic unit bytes and all original planner capacity checks")
    need(sum(row["blocks"] for row in complete_cfg.values()) == aggregate_facts["blocks"]
         and sum(body.count(b" = ") for body in complete_bodies.values()) ==
             aggregate_facts["instructions"],
         "independent complete control-flow and partition source censuses agree")

    constructor = identity(capture(HERE / "compose.py"))
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete source inputs remain unchanged through construction")
    proof = dict(
        schema="heptatorch.nested-options-f32-modes-union.source.v1",
        status="PASS_COMPLETE2483_F32_MODE_UNION_SOURCE_AND_INVERSES",
        profile=PROFILE, prefix=PREFIX, functions=FUNCTIONS,
        parent_functions=PARENT_FUNCTIONS, donor_functions=DONOR_FUNCTIONS,
        common_functions=COMMON_FUNCTIONS, source=identity(candidate),
        parent=identity(parent_raw), donor=identity(donor_raw), common=identity(common_raw),
        source_sha256=identity(candidate)["sha256"], constructor=constructor,
        complete_fixed_source_ledger=LEDGER,
        complete_original_native_branch_controls=controls,
        complete_native_branch_admissions=branches,
        complete_corrected2461_common_admission=cfg2461_proof,
        complete_F32_mode_and_wire_donor_admission=donor_proof,
        complete_union_source_admission=union_proof,
        complete_current_command_reservation=reservation,
        changed_parent_functions=ledger["mode_changed_functions"],
        added_functions=ledger["mode_added_functions"],
        unchanged_parent_functions=PARENT_FUNCTIONS - len(ledger["mode_changed_functions"]),
        complete_parent_inverse_identity=union_proof["complete_parent_inverse"],
        complete_donor_inverse_identity=union_proof["complete_donor_inverse"],
        complete_common_inverse_identity=union_proof["complete_common_inverse"],
        all_newer_parent_numeric_and_layout_bodies_byte_identical=True,
        complete_protected_parent_dependency_closures=protected,
        complete_current_F32_dependency_closure=wire_closure,
        complete_Owner_and_RNG_support=owner_proof,
        complete_current_link_graph=current_graph,
        complete_current_CFG=complete_cfg,
        complete_current_native_SSA_and_call_audit=complete_call_audit,
        complete_F32_mode_SSA_and_call_types=mode_ssa,
        complete_deterministic_partition=partition_proof,
        units=len(units), core_units=len(units)-2,
        default_factory_mode_flags=donor_proof["default_flags"],
        wire_record=donor_proof["wire_record"],
        required_same_image_tests=ledger["required_same_image_tests"],
        inputs=inputs, source_ancestry_scope=ledger["source_ancestry_scope"],
        complete_fixed_actual2440_anchor=True,
        all_original_native_branch_APIs_reexecuted=True,
        both_complete_parent_sources_independently_reconstructed=True,
        old_outer_cold_admission_reexecuted=False,
        original_frozen_source_files_modified=False,
        old_failed_build_or_numerical_verdicts_reclassified=False,
        numerical_predicates_or_native_resource_limits_changed=False,
        source_only=True, native_built=False, native_executed=False,
        actual_Torch_executed=False, old_numerical_qualification_transferred=False,
        runtime_qualified=False, public_qualification="HOLD", full_pytorch_rewrite_complete=False)
    return candidate, proof


def main():
    need(sys.version_info[:2] == (3, 12) and sys.flags.isolated
         and sys.flags.no_site and sys.dont_write_bytecode,
         "the pinned isolated CPython3.12 source interpreter without site or bytecode writes")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ARGUMENTS:
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    paths = {name:getattr(args, name).resolve(strict=True) for name in ARGUMENTS}
    output = args.output.resolve()
    need(not output.exists(), "a fresh complete source output directory")
    raw = {name:read(path) for name,path in paths.items()}
    original = {name:identity(value) for name,value in raw.items()}
    own = read(__file__)
    candidate, proof = compose(*(raw[name] for name in ARGUMENTS))
    proof["constructor"] = identity(own)
    proof["input_paths"] = {name:str(path) for name,path in paths.items()}
    proof["input_identities"] = original
    need(all(read(paths[name]) == raw[name] for name in ARGUMENTS)
         and read(__file__) == own, "all five complete explicit inputs and constructor unchanged")
    output.mkdir(parents=True, exist_ok=False)
    aggregate_path = output / "aggregate.hepta"
    admission_path = output / "source-admission.json"
    aggregate_path.write_bytes(candidate)
    report = json.dumps(proof, sort_keys=True, indent=2, allow_nan=False).encode("ascii") + b"\n"
    admission_path.write_bytes(report)
    need(read(aggregate_path) == candidate and read(admission_path) == report
         and canonical(json.loads(report)) == canonical(proof),
         "the complete aggregate and full source admission read back byte for byte")
    for path, fact in proof["inputs"].items():
        need(identity(read(path)) == fact, "all complete source dependencies remain unchanged after readback")
    print(json.dumps(dict(schema=proof["schema"], status=proof["status"],
        profile=PROFILE, prefix=PREFIX, functions=FUNCTIONS,
        source=proof["source"], parent=proof["parent"], donor=proof["donor"],
        units=proof["units"], core_units=proof["core_units"],
        partition_maxima=proof["complete_deterministic_partition"]["maxima"],
        complete_source_admission=identity(report),
        input_paths=proof["input_paths"], output=str(output),
        source_only=True, native_built=False, native_executed=False,
        runtime_qualified=False, public_qualification="HOLD"), sort_keys=True))


if __name__ == "__main__":
    main()
