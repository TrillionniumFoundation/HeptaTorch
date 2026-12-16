#!/usr/bin/env python3
"""Admit all complete2413 sources and change one bounded pool-growth block."""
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
FUNCTIONS = PARENT_FUNCTIONS = 2413
PREFIX = "hianestedint32publicadclone"
ARGUMENTS = ("parent", "parent_admission")
PARENT_SHA256 = "7bb0d3be92c901e5d0a516a0d46dcffe706d391644424215756fa28ca8a98d09"
MODULES = {
    "nested_options_int32_public_ad_capacity_layout_v1/compose.py": "5832f6744f6a5d943fe833902f8da69b892d73997189e787ab3f9296a1dd3556",
    "extent_clone_growth_v1/patch.py": "431446d1eef58f72e6f339c7f3a073aad0e6fdab33ceaf81255a4c39118d1111",
    "extent_clone_growth_v1/storage_capacity.hepta": "5c441124c10360e5cf674b1ec11e6db1740b58176f3c9839abbb2d684a46bfd8",
    "extent_clone_growth_v1/body-edit.json": "6f8bd356eb2a4041a3055d28856ec7ef0245dae6ec0e122df710c89d38933fe4",
    "extent_clone_growth_v1/README.md": "6cfd719f08a60896b8736ee65bd3a09f9fef405fae4e7f582d7e5caed3796ee4",
}


def need(ok, reason):
    if not ok:
        raise ValueError("complete2413 clone reserve: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def read(path):
    path = Path(path).resolve(strict=True)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "whole ordinary single-link input")
    raw = path.read_bytes()
    after = path.lstat()
    keys = ("st_dev", "st_ino", "st_mode", "st_size", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before,k) == getattr(after,k) for k in keys),
         "every complete input stable during read")
    return raw


def load(path, label):
    path = Path(path).resolve(strict=True)
    raw = read(path)
    spec = importlib.util.spec_from_file_location(label, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(read(path) == raw, "entire imported producer unchanged")
    return module


def capturing():
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key,value in expected.items()),
             "whole fixed source/admission: " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "unchanged repeated input")
        return raw
    return inputs, capture


def modules(capture):
    for path,pin in MODULES.items():
        capture(CURRENT / path, dict(sha256=pin))
    recipient = load(CURRENT / "nested_options_int32_public_ad_capacity_layout_v1/compose.py",
                     "clone2413_complete_layout_and_capacity_parent")
    patch = load(CURRENT / "extent_clone_growth_v1/patch.py", "clone2413_exact_bounded_reserve")
    prior, donor, donor_patch, owner_constructor, old_capacity, primitives, parser, calls = recipient.modules(capture)
    need(recipient.FUNCTIONS == FUNCTIONS and recipient.PARENT_FUNCTIONS == 2409
         and recipient.DONOR_FUNCTIONS == 2379 and recipient.COMMON_FUNCTIONS == 2375
         and recipient.PREFIX == "hianestedint32publicadcapacitylayout"
         and recipient.ARGUMENTS == ("parent", "parent_admission", "layout_parent", "layout_admission")
         and tuple(recipient.ADDED) == ("rankn_int32_binary_permuted_strides",
             "rankn_int32_binary_reorder", "rankn_int32_binary_layout",
             "rankn_int32_binary_empty_permuted_strides")
         and tuple(recipient.CHANGED) == ("rankn_int32_binary_tensor",)
         and patch.PARENT_SHA256 == PARENT_SHA256 and patch.PARENT_FUNCTIONS == FUNCTIONS,
         "complete exact receiving constructor and one fixed entire2413 source")
    return recipient, owner_constructor, patch, primitives, parser, calls


def check_sources():
    inputs,capture = capturing()
    recipient,owner_constructor,patch,primitives,parser,calls = modules(capture)
    parent_static = recipient.check_sources()
    need(parent_static["status"] == "PASS_COMPLETE2413_CAPACITY_LAYOUT_SOURCE_CONTROLS"
         and parent_static["functions"] == FUNCTIONS
         and parent_static["complete_original_capacity_patch_and_Owner_unit_preserved"]
         and parent_static["complete_both_source_and_admission_reconstructions_required"]
         and parent_static["original12_empty_and12_private_layout_controls_preserved"]
         and not parent_static["runtime_qualified"], "all complete receiving source contracts")
    for path,fact in parent_static["inputs"].items():
        capture(path,fact)
    original,replacement,policies,static = patch.source_check()
    need(static["status"] == "PASS_COMPLETE_EXTENT_CLONE_SOURCE_INVERSE"
         and static["complete_function_inverse"] and static["literal_source_edits"] == 1
         and len(policies) == 13 and len(static["all12_preserved_policy_functions"]) == 12
         and static["arithmetic_source_checks"]["complete_scalar_cases"] == 21561
         and static["previous_complete_tail_source_inverse"]["complete_function_inverse"]
         and identity(original) == dict(bytes=5720,
             sha256="bb824fea8e66e3e5182cd80a01642d7e68d6b9d0994718dbbb2db3a98030b662")
         and identity(replacement) == dict(bytes=6301,
             sha256="5c441124c10360e5cf674b1ec11e6db1740b58176f3c9839abbb2d684a46bfd8"),
         "entire prior tail planner inverse and bounded single-block successor")
    for path,fact in static["complete_inputs"].items():
        capture(ROOT/path,fact)
    parser.check_ssa("storage_capacity", original)
    parser.check_ssa("storage_capacity", replacement)
    owner_raw,owners,owner_proof,portable = owner_constructor.owner_support(capture)
    need(len(owners["definitions"]) == 10 and len(owners["imports"]) == 19
         and owner_proof["complete_original_owner_unit_unchanged"]
         and owner_proof["actual_transaction_route"] == ["step","tensor_step","step_impl","entry"]
         and owner_proof["complete_trial_constructor_route"] == ["step_impl","make_trial","clone_state"],
         "entire original Owner transaction and complete clone routes retained")
    capture(HERE/"compose.py")
    for path,fact in inputs.items():
        need(identity(read(path)) == fact, "every complete static input unchanged")
    return dict(schema="heptatorch.nested-options-int32-public-ad-clone.source-controls.v1",
        status="PASS_COMPLETE2413_CLONE_SOURCE_CONTROLS", functions=FUNCTIONS,
        parent_functions=PARENT_FUNCTIONS, parent_source_sha256=PARENT_SHA256,
        changed_function="storage_capacity", functions_added=0,
        complete_parent_static_preflight=parent_static, complete_clone_static_proof=static,
        complete_separately_compiled_owner_support=owner_proof,
        complete_pool_policy_count=12, complete_owner_function_count=10, complete_owner_import_count=19,
        all_original2413_static_controls_required=True, all_original_resource_limits_unchanged=True,
        inputs=inputs, source_only=True, native_executed=False, actual_Torch_executed=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)


def compose(parent, parent_admission):
    paths = {name:Path(value).resolve(strict=True)
             for name,value in zip(ARGUMENTS,(parent,parent_admission))}
    inputs,capture = capturing()
    recipient,owner_constructor,patch,primitives,parser,calls = modules(capture)
    parent_raw = capture(paths["parent"],dict(sha256=PARENT_SHA256))
    parent_admission_raw = capture(paths["parent_admission"])
    parent_proof = json.loads(parent_admission_raw)
    need(parent_proof["schema"] == "heptatorch.nested-options-int32-public-ad-capacity-layout.source.v1"
         and parent_proof["status"] == "PASS_COMPLETE2413_CAPACITY_LAYOUT_SOURCE_INVERSES"
         and parent_proof["functions"] == FUNCTIONS
         and parent_proof["prefix"] == "hianestedint32publicadcapacitylayout"
         and parent_proof["source"] == identity(parent_raw)
         and parent_proof["source_sha256"] == PARENT_SHA256
         and parent_proof["complete_parent_inverse"]
         and parent_proof["complete_donor2379_and_original2378_and2375_inverses"]
         and parent_proof["complete_both_parent_sources_and_all_ancestor_admissions_reexecuted"]
         and parent_proof["complete_original_capacity_body_unchanged"]
         and parent_proof["original_current_dispatch_graph_true225_root_Storage_Version_and_release_bodies_unchanged"]
         and parent_proof["nonempty_whole_original_suffix_preserved"]
         and parent_proof["empty_C_extension_source_present"]
         and parent_proof["no_session_family_selector"]
         and not parent_proof["runtime_qualified"],
         "entire frozen2413 parent, source identity and full layout/reduction/AD contracts")
    rebuilt,regenerated = recipient.compose(
        *(Path(parent_proof["arguments"][name]) for name in recipient.ARGUMENTS))
    need(rebuilt == parent_raw and canonical(regenerated) == canonical(parent_proof),
         "every receiving2413 source byte and all complete ancestor admissions reexecuted")
    for path,fact in parent_proof["inputs"].items():
        capture(path,fact)
    static = check_sources()
    for path,fact in static["inputs"].items():
        capture(path,fact)
    candidate,capacity = patch.apply(parent_raw,FUNCTIONS,PARENT_SHA256)
    before,after = primitives.functions(parent_raw),primitives.functions(candidate)
    need(len(before) == len(after) == FUNCTIONS and tuple(before) == tuple(after)
         and HEADER + b"".join(before.values()) == parent_raw
         and HEADER + b"".join(after.values()) == candidate,
         "all complete2413 function names, order and source coverage")
    changed = [name for name in before if before[name] != after[name]]
    need(changed == ["storage_capacity"] and capacity["added_functions"] == []
         and capacity["unchanged_functions"] == FUNCTIONS - 1
         and capacity["status"] == "PASS_COMPLETE_EXTENT_CLONE_GROWTH_SOURCE_INVERSE"
         and capacity["parent"] == identity(parent_raw)
         and capacity["source"] == identity(candidate)
         and capacity["complete_receiving_source_inverse"]
         and capacity["source_proof"] == static["complete_clone_static_proof"],
         "one actual planner change and every other complete receiving function retained")
    original,replacement,policies,capacity_static = patch.source_check()
    need(before["storage_capacity"] == original and after["storage_capacity"] == replacement
         and candidate.count(replacement) == 1
         and candidate.replace(replacement,original,1) == parent_raw
         and capacity_static == static["complete_clone_static_proof"],
         "every byte restores the complete original2413 source and full parent admission")
    need(len(policies) == 13 and all(before[name] == body for name,body in policies.items())
         and all(after[name] == body for name,body in policies.items() if name != "storage_capacity"),
         "all twelve full extent, alignment, header, allocation, clone, migrate and free policies")
    owner_raw,owners,owner_proof,portable = owner_constructor.owner_support(capture)
    need(owner_proof == parent_proof["complete_separately_compiled_owner_support"]
         and owner_proof == static["complete_separately_compiled_owner_support"]
         and len(owners["definitions"]) == 10 and len(owners["imports"]) == 19
         and not set(owners["definitions"]) & set(before)
         and not set(owners["definitions"]) & set(after),
         "all actual Owner bodies remain in the unchanged separate production unit")
    old_signatures,new_signatures = (portable.parse_source(raw)["signatures"]
                                     for raw in (parent_raw,candidate))
    imported = {}
    for name,signature in owners["imports"].items():
        need(name in before and name in after and before[name] == after[name]
             and old_signatures[name] == signature == new_signatures[name],
             "complete unchanged Owner import body and ABI: " + name)
        imported[name] = identity(after[name])
    need(imported == parent_proof["complete_Owner_import_body_identities"]
         and capture(CURRENT/owner_constructor.OWNER_UNIT,
             dict(sha256=owner_constructor.MODULES[owner_constructor.OWNER_UNIT])) == owner_raw,
         "all nineteen exact current Owner imports and the complete physical Owner unit")
    retained = {}
    roots = tuple(dict.fromkeys((
        "command","entry","alloc","clone_state","so_state_migrate","so_extent_release",
        "object_size","so_state_size","so_state_header","to_view_root_retain","to_view_base_release",
        "rankn_triangle60010_command","rankn_expand225_command","triangle60011_tensor",
        "triangle60011_backward","partial_apply_node","gradient_direct","partial_check_node",
        *recipient.ADDED,*recipient.CHANGED)))
    for name in roots:
        need(name in before and name in after and before[name] == after[name],
             "complete retained actual numerical/AD/true-view/layout/Owner root: " + name)
        retained[name] = identity(after[name])
    need(primitives.external(before) == primitives.external(after), "no new external dependency")
    for name,body in after.items():
        parser.check_ssa(name,body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "all complete native ABI parameter bounds")
    rng = capture(CURRENT/"integrated_is_set_to1317_v1/rng03.hepta",
                  dict(sha256="7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"))
    call_audit = calls.audit(after,calls.functions(rng))
    family = {name:sorted(set(primitives.direct(body)) & {"ua_family","tosgd_family"})
              for name,body in after.items() if set(primitives.direct(body)) & {"ua_family","tosgd_family"}}
    selectors = [name for name,body in after.items()
                 if re.search(rb'const\(\) \{"value":4088\}',body)]
    need(not family and not selectors, "all current per-node/shared/nested graph policy roots retained")
    capture(HERE/"compose.py")
    for path,fact in inputs.items():
        need(identity(read(path)) == fact, "all complete inputs unchanged")
    required = dict(parent_proof["required_same_image_tests"])
    required.update(clone_growth_original_forward_cases=4944,
        clone_growth_original_forward_resource_sessions=12,
        clone_growth_original_forward_replay_and_count_control=True,
        clone_growth_original_autograd_cases=906, clone_growth_original_backward_successes=3624,
        clone_growth_original_autograd_resource_sessions=12,
        clone_growth_original_autograd_limits_bytes=[20 << 20,128 << 20],
        clone_growth_complete_original906_physical_replay=True,
        clone_growth_all_expected_original_refusals_and_rollback_unchanged=True,
        all_original2413_layout_reduction_AD_and_binary_domains_remain_required=True,
        no_original_numerical_or_resource_qualification_transferred=True)
    report = dict(schema="heptatorch.nested-options-int32-public-ad-clone.source.v1",
        status="PASS_COMPLETE2413_CLONE_SOURCE_INVERSES",
        functions=FUNCTIONS,prefix=PREFIX,source=identity(candidate),
        source_sha256=identity(candidate)["sha256"],
        arguments={name:str(path) for name,path in paths.items()},
        parent=identity(parent_raw),parent_functions=PARENT_FUNCTIONS,
        parent_admission=identity(parent_admission_raw),
        complete_original2413_source_and_admission_reexecuted=True,
        complete_original2413_source_admission=parent_proof,
        complete_parent_inverse=True,complete_parent_inverse_identity=identity(parent_raw),
        changed_parent_functions=changed,added_functions=[],unchanged_parent_functions=FUNCTIONS - 1,
        complete_clone_patch=capacity,complete_clone_static_proof=capacity_static,
        complete_static_preflight=static,
        complete_unchanged_capacity_callers=capacity["complete_unchanged_capacity_callers"],
        complete_separately_compiled_owner_support=owner_proof,
        complete_Owner_import_body_identities=imported,retained_complete_native_roots=retained,
        complete_call_audit=call_audit,no_session_family_selector=True,
        selector_census=dict(functions=FUNCTIONS,family_callees=family,selector_offset_functions=selectors),
        complete_original_alloc_clone_migrate_release_bodies_unchanged=True,
        original_numerical_VJP_dispatch_true225_Storage_Version_layout_and_release_bodies_unchanged=True,
        original_initial_pool_and_slot_growth_unchanged=True,
        original_tail_discount_and1GiB_bound_unchanged=True,
        source_pool_growth_above_initial="3/2 with bounded increment before16-byte alignment and addition",
        original_resource_limits_bytes=[20 << 20,128 << 20],
        original_resource_comparisons_unchanged=True,
        original_failure_run=49677131068,actual_failure_diagnostic_run=49687143762,
        original_failed_runs_requalified=False,old_image_evidence_transferred=False,
        required_same_image_tests=required,inputs=inputs,
        source_only=True,native_built=False,native_executed=False,actual_Torch_executed=False,
        runtime_qualified=False,full_pytorch_rewrite_complete=False)
    return candidate,report


def main():
    need(__debug__,"complete source assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in (*ARGUMENTS,"output"):
        parser.add_argument("--"+name.replace("_","-"),type=Path,required=True)
    args = parser.parse_args()
    source,report = compose(args.parent,args.parent_admission)
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"aggregate.hepta").write_bytes(source)
    (args.output/"source-admission.json").write_text(
        json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
    need(read(args.output/"aggregate.hepta") == source,"complete candidate source readback")
    print(json.dumps({key:report[key] for key in ("status","functions","source")},sort_keys=True))


if __name__ == "__main__":
    main()
