#!/usr/bin/env python3
"""Compose the exact capacity2409 and complete2379 sources using four private layout helpers."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CURRENT = HERE.parent
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTIONS = 2413
PARENT_FUNCTIONS = 2409
DONOR_FUNCTIONS = 2379
COMMON_FUNCTIONS = 2375
PREFIX = "hianestedint32publicadcapacitylayout"
ARGUMENTS = ("parent", "parent_admission", "layout_parent", "layout_admission")
PARENT_SHA = "fbf366e66cb0f5d40b9dd854b07a1f12e97ef961f99db3c56f8de5a155d14169"
COMMON_SHA = "6ef9da0805e89ec8ee556fddaeb8c985121dcd12861ea22b064d6a5fd0928ddd"
CONTRACT = "HOLD_PENDING_COMPLETE_ACTUAL_BOUNDARY_AND_PARENT_POPULATIONS"
ADDED = ("rankn_int32_binary_permuted_strides", "rankn_int32_binary_reorder",
         "rankn_int32_binary_layout", "rankn_int32_binary_empty_permuted_strides")
CHANGED = ("rankn_int32_binary_tensor",)
COMMON_CHANGED = (
    "command", "partial_apply_node", "gradient_direct", "partial_check_node",
    "scalar_previous_incoming_mark_preserve_targets", "expm1_previous_incoming_describe",
    "rankn_triangle60010_command", "rankn_expand225_command", "storage_capacity")
MODULES = {
    "nested_options_int32_public_ad_capacity_v1/compose.py": "1f8da7d25967d7f29ff5389fc2e23c87a42432086db270310010d092b237605e",
    "nested_options_int32_binary_empty_layout_v1/compose.py": "4df7d7b5beab71fd90ee8b76572827b34a0485bede7a75c7e39e42e2c60cc75c",
    "rankn_int32_binary_empty_layout_v1/patch.py": "732332e5406d8fbae1c271b9f537633e2eeb9d6ef7abcc22a620d2d9846a9623",
    "rankn_int32_binary_layout_v1/patch.py": "c3f7943b8d35c6388825feb87bea4d9a32beb2422e7fee4b3856a183f3786301",
}


def need(ok, reason):
    if not ok:
        raise ValueError("complete2413 private layout: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def read(path):
    path = Path(path).resolve(strict=True)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "ordinary complete single-link source input")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and
         all(getattr(before, name) == getattr(after, name) for name in fields),
         "whole input stable throughout complete read")
    return raw


def load(path, label):
    path = Path(path).resolve(strict=True)
    raw = read(path)
    spec = importlib.util.spec_from_file_location(label, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(read(path) == raw, "complete imported source producer unchanged")
    return module


def capturing():
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "whole fixed source or admission: " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "all repeated whole inputs unchanged")
        return raw
    return inputs, capture


def modules(capture):
    for relative, pin in MODULES.items():
        capture(CURRENT / relative, dict(sha256=pin))
    recipient = load(CURRENT / "nested_options_int32_public_ad_capacity_v1/compose.py",
                     "layout2413_complete_capacity2409_parent")
    donor = load(CURRENT / "nested_options_int32_binary_empty_layout_v1/compose.py",
                 "layout2413_complete_empty2379_donor")
    patch = load(CURRENT / "rankn_int32_binary_empty_layout_v1/patch.py",
                 "layout2413_exact_empty2379_patch")
    _, owner_constructor, capacity_patch, primitives, parser, calls = recipient.modules(capture)
    need(recipient.FUNCTIONS == recipient.PARENT_FUNCTIONS == PARENT_FUNCTIONS
         and recipient.ARGUMENTS == ("parent", "parent_admission")
         and recipient.PREFIX == "hianestedint32publicadcapacity"
         and donor.FUNCTIONS == DONOR_FUNCTIONS and donor.PARENT_FUNCTIONS == 2378
         and donor.ARGUMENTS == ("parent", "parent_admission")
         and donor.PREFIX == "hianestedint32binaryemptylayout"
         and patch.PARENTS == (2378,) and patch.ORIGINAL2375_SHA == COMMON_SHA
         and tuple(patch.ADDED) == (ADDED[-1],) and tuple(patch.CHANGED) == (ADDED[0],),
         "both entire exact parent constructors and fixed donor inverse")
    return recipient, donor, patch, owner_constructor, capacity_patch, primitives, parser, calls


def imported(capture, patch, primitives, parser):
    ledger, data, inputs = patch.static_sources()
    for path, fact in inputs.items():
        capture(path, fact)
    previous, prior = data["previous"], data["prior_bodies"]
    need(previous.PARENTS == (COMMON_FUNCTIONS,) and previous.PARENT_SHA == COMMON_SHA
         and tuple(previous.ADDED) == ADDED[:3] and tuple(previous.CHANGED) == CHANGED,
         "the complete original2375-to2378 private layout constructor")
    bodies = {name: (data["gateway"] if name == ADDED[0] else prior["added"][name])
              for name in ADDED[:3]}
    bodies[ADDED[-1]] = data["kernels"]
    original = prior["previous_bodies"]["added"][CHANGED[0]]
    tensor = prior["tensor"]
    old_call, new_call = (b'"function":"rankn_f32_binary_layout"',
                         b'"function":"rankn_int32_binary_layout"')
    need(original.count(old_call) == tensor.count(new_call) == 1
         and original.replace(old_call, new_call, 1) == tensor
         and tensor.replace(new_call, old_call, 1) == original
         and primitives.abi(original) == primitives.abi(tensor),
         "the complete original binary tensor changes exactly one private layout callee")
    native = b"".join(bodies.values())
    need(tuple(primitives.functions(native)) == ADDED
         and b"".join(primitives.functions(native).values()) == native,
         "all four exact complete donor functions and no extra source")
    for name, body in {**bodies, CHANGED[0]: tensor}.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "complete native ABI parameter bounds")
    need(data["gateway"].split(b"block reversed_scan(", 1)[1] ==
         prior["added"][ADDED[0]].split(b"block reversed_scan(", 1)[1]
         and bodies[ADDED[-1]].count(b'byte_step:u64 = const() {"value":4}') == 1
         and bodies[ADDED[-1]].count(b'wr_data_width:u64 = const() {"value":4}') == 1
         and bodies[ADDED[-1]].count(b'wr_eight:u64 = const() {"value":8}') == 1
         and bodies[ADDED[-1]].count(b'width:u64 = const() {"value":8}') == 1,
         "the whole nonempty algorithm, signed empty4-byte data and eight-byte geometry")
    return ledger, data, bodies, original, tensor, native


def check_sources():
    inputs, capture = capturing()
    recipient, donor, patch, owner_constructor, capacity_patch, primitives, parser, calls = modules(capture)
    parent_static = recipient.check_sources()
    need(parent_static["status"] == "PASS_COMPLETE2409_CAPACITY_SOURCE_CONTROLS"
         and parent_static["functions"] == PARENT_FUNCTIONS
         and parent_static["complete_owner_function_count"] == 10
         and parent_static["complete_owner_import_count"] == 19
         and parent_static["original_F32_source_controls"] == 12
         and parent_static["original_Int32_retained_view_source_controls"] == 14
         and parent_static["original_capacity_source_controls_still_required"] == 6
         and not parent_static["runtime_qualified"],
         "every complete capacity2409 static proof and separately compiled Owner contract")
    donor_static = patch.check_sources()
    need(donor_static["status"] == "PASS_COMPLETE_INT32_BINARY_EMPTY_LAYOUT_SOURCE_INVERSES"
         and donor_static["whole_original_function_inverses"] == 3
         and donor_static["rejected_source_control_count"] == 12
         and donor_static["complete_previous_source_check"]["rejected_source_control_count"] == 12
         and donor_static["complete_previous_source_check"]["whole_original_function_inverses"] == 4
         and donor_static["complete_previous_source_check"]["complete_prior_binary_source"]
             ["rejected_source_control_count"] == 7
         and donor_static["complete_previous_source_check"]["complete_prior_binary_source"]
             ["prior_unary_source_control_count"] == 7
         and donor_static["nonempty_whole_original_suffix_preserved"]
         and donor_static["whole_original_I64_and_F32_bodies_unchanged"]
         and donor_static["full_binary_contract"] == CONTRACT,
         "all complete original2379,2378,binary and unary source predicates")
    for proof in (parent_static, donor_static):
        for path, fact in proof["inputs"].items():
            capture(path, fact)
    ledger, data, bodies, original, tensor, native = imported(capture, patch, primitives, parser)
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete static inputs remain unchanged")
    return dict(schema="heptatorch.nested-options-int32-public-ad-capacity-layout.source-controls.v1",
        status="PASS_COMPLETE2413_CAPACITY_LAYOUT_SOURCE_CONTROLS",
        functions=FUNCTIONS, parent_functions=PARENT_FUNCTIONS, donor_functions=DONOR_FUNCTIONS,
        common_functions=COMMON_FUNCTIONS, parent_source_sha256=PARENT_SHA, common_source_sha256=COMMON_SHA,
        added_functions=list(ADDED), changed_functions=list(CHANGED),
        complete_capacity_parent_static_preflight=parent_static,
        complete_layout_donor_static_preflight=donor_static,
        complete_imported_function_identities={name: identity(body) for name, body in bodies.items()},
        complete_original_tensor=identity(original), complete_derived_tensor=identity(tensor),
        complete_four_function_fragment=identity(native), exact_tensor_callee_edits=1,
        complete_original_capacity_patch_and_Owner_unit_preserved=True,
        complete_both_source_and_admission_reconstructions_required=True,
        original12_empty_and12_private_layout_controls_preserved=True,
        source_only=True, native_executed=False, actual_Torch_executed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False, inputs=inputs)


def compose(parent, parent_admission, layout_parent, layout_admission):
    paths = {name: Path(value).resolve(strict=True)
             for name, value in zip(ARGUMENTS, (parent, parent_admission, layout_parent, layout_admission))}
    inputs, capture = capturing()
    recipient, donor, patch, owner_constructor, capacity_patch, primitives, parser, calls = modules(capture)
    parent_raw = capture(paths["parent"], dict(sha256=PARENT_SHA))
    parent_admission_raw = capture(paths["parent_admission"])
    parent_proof = json.loads(parent_admission_raw)
    need(parent_proof["schema"] == "heptatorch.nested-options-int32-public-ad-capacity.source.v1"
         and parent_proof["status"] == "PASS_COMPLETE2409_CAPACITY_SOURCE_INVERSES"
         and parent_proof["functions"] == PARENT_FUNCTIONS
         and parent_proof["prefix"] == "hianestedint32publicadcapacity"
         and parent_proof["source"] == identity(parent_raw)
         and parent_proof["source_sha256"] == PARENT_SHA
         and parent_proof["complete_original2409_source_reconstructed"]
         and parent_proof["complete_original2409_admission_reexecuted"]
         and parent_proof["complete_original2405_and_F32_2388_and_common2384_inverses_reexecuted"]
         and parent_proof["changed_parent_functions"] == ["storage_capacity"]
         and parent_proof["added_functions"] == [] and parent_proof["unchanged_parent_functions"] == 2408
         and parent_proof["complete_parent_inverse"]
         and parent_proof["original_capacity_patch_bytes_unchanged"]
         and parent_proof["original_resource_limit_bytes"] == 20 << 20
         and parent_proof["original_resource_comparison_unchanged"]
         and parent_proof["no_session_family_selector"]
         and not parent_proof["original2366_capacity_numerical_qualification_transferred"]
         and not parent_proof["runtime_qualified"],
         "the exact complete receiving capacity2409 source and all retained original source contracts")
    rebuilt, regenerated = recipient.compose(
        *(Path(parent_proof["arguments"][name]) for name in recipient.ARGUMENTS))
    need(rebuilt == parent_raw and canonical(regenerated) == canonical(parent_proof),
         "every receiving2409 source byte and complete ancestor admission reproduced")
    layout_raw = capture(paths["layout_parent"])
    layout_admission_raw = capture(paths["layout_admission"])
    layout_proof = json.loads(layout_admission_raw)
    need(layout_proof["schema"] == "heptatorch.nested-options-int32-binary-empty-layout.source.v1"
         and layout_proof["status"] == "PASS_COMPLETE_NESTED_OPTIONS_INT32_BINARY_EMPTY_LAYOUT_SOURCE_INVERSES"
         and layout_proof["functions"] == DONOR_FUNCTIONS
         and layout_proof["prefix"] == "hianestedint32binaryemptylayout"
         and layout_proof["source"] == identity(layout_raw)
         and layout_proof["complete_parent_inverse"]
         and layout_proof["entire_original2378_and_all_ancestor_admissions_reexecuted"]
         and layout_proof["original_current_I64_and_F32_bodies_unchanged"]
         and layout_proof["original_command_constructor_fill_input_and_output_ownership_unchanged"]
         and layout_proof["nonempty_whole_original_suffix_preserved"]
         and layout_proof["full_binary_contract"] == CONTRACT
         and not layout_proof["runtime_qualified"] and not layout_proof["old_image_evidence_transferred"],
         "the entire explicit2379 donor and every original binary qualification limitation")
    rebuilt_layout, regenerated_layout = donor.compose(
        *(Path(layout_proof["arguments"][name]) for name in donor.ARGUMENTS))
    need(rebuilt_layout == layout_raw and canonical(regenerated_layout) == canonical(layout_proof),
         "all2379 source bytes and its complete2378/2375/earlier source admissions reproduced")
    for proof in (parent_proof, layout_proof):
        for path, fact in proof["inputs"].items():
            capture(path, fact)
    static = check_sources()
    for path, fact in static["inputs"].items():
        capture(path, fact)
    ledger, data, added, original_tensor, tensor, fragment = imported(capture, patch, primitives, parser)
    prior, previous = data["prior_bodies"], data["previous"]
    donor_functions = primitives.functions(layout_raw)
    need(len(donor_functions) == DONOR_FUNCTIONS
         and HEADER + b"".join(donor_functions.values()) == layout_raw
         and tuple(donor_functions)[-4:] == ADDED
         and all(donor_functions[name] == added[name] for name in ADDED)
         and donor_functions[CHANGED[0]] == tensor
         and layout_raw.endswith(data["kernels"]),
         "the five imported complete bodies actually occur in the fully regenerated donor")
    original2378 = primitives.once(layout_raw[:-len(data["kernels"])],
                                   data["gateway"], prior["added"][ADDED[0]])
    need(original2378.endswith(prior["kernels"]), "entire previous2378 private tail")
    common = primitives.once(original2378[:-len(prior["kernels"])], tensor, original_tensor)
    need(identity(common)["sha256"] == COMMON_SHA, "full donor2379-to2378-to-exact2375 inverse")
    restored2378, proof2378 = previous.apply(common, COMMON_FUNCTIONS)
    restored2379, proof2379 = patch.apply(restored2378, 2378)
    need(restored2378 == original2378 and restored2379 == layout_raw
         and proof2379 == layout_proof["complete_empty_layout_source_inverse"]
         and proof2378 == proof2379["complete_previous2378_source_proof"],
         "both original donor constructors and all source inverses run again over the restored common source")
    common_inputs = [Path(path) for path, fact in parent_proof["inputs"].items()
                     if fact["sha256"] == COMMON_SHA]
    need(len(common_inputs) == 1 and capture(common_inputs[0]) == common,
         "the receiving2409 ancestry contains the identical entire fixed2375 source")
    before, ancestor = primitives.functions(parent_raw), primitives.functions(common)
    need(len(before) == PARENT_FUNCTIONS and len(ancestor) == COMMON_FUNCTIONS
         and HEADER + b"".join(before.values()) == parent_raw
         and HEADER + b"".join(ancestor.values()) == common
         and set(ancestor) <= set(before) and not set(ADDED) & set(before)
         and before[CHANGED[0]] == ancestor[CHANGED[0]] == original_tensor,
         "complete receiving/common namespaces and the original whole tensor caller")
    common_changed = {name for name in ancestor if ancestor[name] != before[name]}
    need(common_changed == set(COMMON_CHANGED) and len(set(before) - set(ancestor)) == 34,
         "exact nine already-admitted capacity/AD/dispatch differences and34 existing receiving additions")
    common_differences = {}
    for name in sorted(common_changed):
        need(primitives.abi(ancestor[name]) == primitives.abi(before[name]),
             "unchanged original receiving policy ABI: " + name)
        common_differences[name] = dict(original=identity(ancestor[name]), current=identity(before[name]),
            abi=primitives.abi(before[name]), entire_current_parent_admission_reexecuted=True)
    for name, body in prior["frozen"].items():
        need(ancestor[name] == donor_functions[name] == before[name] == body,
             "whole current I64/F32 layout and normalizer policy: " + name)
    candidate = primitives.once(parent_raw, original_tensor, tensor) + fragment
    after = primitives.functions(candidate)
    need(len(after) == FUNCTIONS and tuple(after) == (*before, *ADDED)
         and HEADER + b"".join(after.values()) == candidate
         and candidate.endswith(fragment)
         and {name for name in before if before[name] != after[name]} == set(CHANGED)
         and all(after[name] == donor_functions[name] for name in (*ADDED, *CHANGED)),
         "only four exact donor helpers and one complete tensor callee change")
    inverse = primitives.once(candidate[:-len(fragment)], tensor, original_tensor)
    need(inverse == parent_raw and identity(inverse)["sha256"] == PARENT_SHA,
         "every candidate byte restores the exact complete receiving capacity2409 source")
    reconstructed_common = HEADER + b"".join(
        ancestor[name] if name in common_changed else before[name] for name in ancestor)
    need(reconstructed_common == common, "whole receiving-side common2375 inverse")
    original_capacity, capacity_body, policies, capacity_static = capacity_patch.source_check()
    need(before["storage_capacity"] == after["storage_capacity"] == capacity_body
         and ancestor["storage_capacity"] == original_capacity
         and parent_proof["complete_capacity_static_proof"] == capacity_static,
         "the entire already corrected capacity planner remains unchanged")
    for name, body in policies.items():
        expected = capacity_body if name == "storage_capacity" else body
        need(before[name] == after[name] == expected, "every full pool/clone/migrate/release body: " + name)

    closures = {name: primitives.closure(after, name) for name in (*ADDED, *CHANGED)}
    dependencies = sorted({name for closure in closures.values() for name in closure["functions"]})
    dependency_bodies = {}
    for name in dependencies:
        body = after[name]
        if name in ADDED or name in CHANGED:
            need(body == donor_functions[name], "entire donor root in the receiving closure: " + name)
            disposition = "complete_imported_donor_body"
        else:
            need(name in before and body == before[name], "whole existing receiving closure body: " + name)
            if name in donor_functions:
                need(primitives.abi(body) == primitives.abi(donor_functions[name]),
                     "whole shared dependency ABI: " + name)
                if body == donor_functions[name]:
                    disposition = "entire_donor_and_receiver_body_identical"
                else:
                    need(name in COMMON_CHANGED and name in common_differences,
                         "only the exact fixed ancestor policy differences may occur in a dependency")
                    disposition = "complete_preexisting_receiving_policy_preserved"
            else:
                need(name in set(before) - set(ancestor),
                     "a receiver-only dependency is an exact whole existing parent addition")
                disposition = "complete_preexisting_receiving_addition_preserved"
        dependency_bodies[name] = dict(receiving=identity(body), abi=primitives.abi(body),
            donor=identity(donor_functions[name]) if name in donor_functions else None,
            disposition=disposition)
    owner_raw, owners, owner_proof, portable = owner_constructor.owner_support(capture)
    need(owner_proof == parent_proof["complete_separately_compiled_owner_support"]
         and len(owners["definitions"]) == 10 and len(owners["imports"]) == 19
         and not set(owners["definitions"]) & set(before)
         and not set(owners["definitions"]) & set(after),
         "all ten separately compiled actual Owner bodies remain unchanged")
    old_signatures, signatures = (portable.parse_source(raw)["signatures"]
                                  for raw in (parent_raw, candidate))
    owner_imports = {}
    for name, signature in owners["imports"].items():
        need(name in before and name in after
             and old_signatures[name] == signature == signatures[name]
             and before[name] == after[name],
             "entire unchanged Owner import body and ABI: " + name)
        owner_imports[name] = identity(after[name])
    need(owner_imports == parent_proof["complete_Owner_import_body_identities"]
         and capture(CURRENT / owner_constructor.OWNER_UNIT,
                     dict(sha256=owner_constructor.MODULES[owner_constructor.OWNER_UNIT])) == owner_raw,
         "the complete original Owner10/19 support and physical source bytes are preserved")
    need(primitives.external(before) == primitives.external(after),
         "no new host or numerical external dependency")
    for name, body in after.items():
        parser.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "all2413 complete native ABI bounds")
    rng = capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta",
                  dict(sha256=recipient.MODULES["integrated_is_set_to1317_v1/rng03.hepta"]))
    call_audit = calls.audit(after, calls.functions(rng))
    family = {name: sorted(set(primitives.direct(body)) & {"ua_family", "tosgd_family"})
              for name, body in after.items()
              if set(primitives.direct(body)) & {"ua_family", "tosgd_family"}}
    selectors = [name for name, body in after.items()
                 if re.search(rb'const\(\) \{"value":4088\}', body)]
    need(not family and not selectors, "all2413 current per-node graph policies remain selected by node")
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every complete source/admission input remains unchanged")
    required = dict(parent_proof["required_same_image_tests"])
    required.update(original_binary2379_required_same_image_tests=layout_proof["required_same_image_tests"],
        full_binary_actual_boundary_B_and_C_required=True,
        original_and_current_I64_empty_layout_domain_qualification_required=True,
        all_original_I64_Int32_binary_populations_and_resource_controls_required=True,
        all_receiving_capacity2409_same_image_populations_required=True,
        no_original_binary_or_capacity_numerical_evidence_transferred=True)
    report = dict(schema="heptatorch.nested-options-int32-public-ad-capacity-layout.source.v1",
        status="PASS_COMPLETE2413_CAPACITY_LAYOUT_SOURCE_INVERSES",
        functions=FUNCTIONS, prefix=PREFIX, source=identity(candidate),
        source_sha256=identity(candidate)["sha256"],
        arguments={name: str(path) for name, path in paths.items()},
        parent=identity(parent_raw), parent_functions=PARENT_FUNCTIONS,
        parent_admission=identity(parent_admission_raw),
        donor=identity(layout_raw), donor_functions=DONOR_FUNCTIONS,
        donor_admission=identity(layout_admission_raw),
        common=identity(common), common_functions=COMMON_FUNCTIONS,
        complete_capacity_parent_admission=parent_proof, complete_layout_donor_admission=layout_proof,
        complete_static_preflight=static, complete_parent_inverse=True,
        complete_parent_inverse_identity=identity(inverse),
        complete_donor2379_and_original2378_and2375_inverses=True,
        complete_both_parent_sources_and_all_ancestor_admissions_reexecuted=True,
        complete_common2375_source_bytes_equal=True,
        complete_current_parent_SHA_fixed=True,
        complete_existing_common_policy_differences=common_differences,
        complete_existing_receiving_additions={name: identity(before[name])
                                              for name in sorted(set(before) - set(ancestor))},
        added_functions=list(ADDED), changed_parent_functions=list(CHANGED),
        unchanged_parent_functions=2408, exact_tensor_callee_edits=1,
        complete_imported_functions={name: identity(after[name]) for name in (*ADDED, *CHANGED)},
        complete_call_closures=closures, complete_dependency_bodies=dependency_bodies,
        complete_call_audit=call_audit, complete_separately_compiled_owner_support=owner_proof,
        complete_Owner_import_body_identities=owner_imports,
        complete_original_capacity_body_unchanged=True, original20MiB_resource_limit_retained=True,
        original_allocation_deallocation_clone_and_Owner_transaction_bodies_unchanged=True,
        original_I64_F32_layout_storage_arithmetic_and_input_bodies_unchanged=True,
        original_current_dispatch_graph_true225_root_Storage_Version_and_release_bodies_unchanged=True,
        nonempty_whole_original_suffix_preserved=True, empty_C_extension_source_present=True,
        new_opcodes=[], opcode=150, protocol_version=1, actions={"1": "add", "2": "sub", "3": "mul"},
        dtype_id=7, dtype_width=4, geometry_width=8, same_dtype_no_gradient_only=True,
        no_session_family_selector=True,
        selector_census=dict(functions=FUNCTIONS, family_callees=family,
                            selector_offset_functions=selectors),
        full_binary_contract=CONTRACT, required_same_image_tests=required, inputs=inputs,
        source_only=True, native_built=False, native_executed=False, actual_Torch_executed=False,
        old_image_evidence_transferred=False, original_failed_runs_requalified=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    return candidate, report


def main():
    need(__debug__, "all complete source assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in (*ARGUMENTS, "output"):
        parser.add_argument("--" + name.replace("_", "-"), type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(*(getattr(args, name) for name in ARGUMENTS))
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(
        json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    need(read(args.output / "aggregate.hepta") == source, "complete candidate source readback")
    print(json.dumps({key: report[key] for key in ("status", "functions", "source")}, sort_keys=True))


if __name__ == "__main__":
    main()
