#!/usr/bin/env python3
"""Merge complete2468 and mapped2462 without changing either fixed-parent patch."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
CURRENT = HERE.parent
ROOT = CURRENT.parents[1]
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTIONS = 2469
PARENT_FUNCTIONS = 2468
IEEE_FUNCTIONS = 2462
COMMON_FUNCTIONS = 2461
PREFIX = "hianestedint32publicaddirectieeecomparebitwise"
ARGUMENTS = ("parent", "parent_admission", "ieee_parent", "ieee_admission")
CHANGED = ("tdl60011_prepare_direct", "tt60011_backward")
ADDED = ("tdl60011_layout_accumulation_pass",)
OPERATOR_CHANGED = ("rankn_i64_compare_command", "rankn_i64_bitwise_command")
OPERATOR_ADDED = (
    "rankn_int32_compare_combine", "rankn_int32_compare_fill",
    "rankn_int32_compare_tensor", "rankn_int32_compare_dispatch",
    "rankn_int32_bitwise_fill", "rankn_int32_bitwise_tensor", "rankn_int32_bitwise_dispatch")
CFG_CHANGED = ("tdl60011_contains", "tdl60011_descriptor_valid")
ORIGINAL2461 = dict(bytes=7613085,
    sha256="78e70d3f0b61012d60907f804f0eb89edf9e35b926eebc6f83dd085bf947399f")
MODULES = {
    "nested_options_int32_public_ad_direct_layout_compare_bitwise_v1/compose.py":
        dict(bytes=26810, sha256="8a36da4de14f350f16d7a97e122f28faa59097918d9e7fef19627422d12d6d5e"),
    "nested_options_int32_public_ad_direct_ieee_v1/compose.py":
        dict(bytes=30658, sha256="6a2c5546e3e4ab5620a393eccc6e4faf6257c18838846a537916355808353097"),
    "typed_triangle60011_direct_ieee_v1/patch.py":
        dict(bytes=19445, sha256="c62b49c5c0166c87e908fc9eb01de5279251f3f38ccc9867307a7c4c4d6b5fe5"),
    "typed_triangle60011_direct_cfg_v1/patch.py":
        dict(bytes=15950, sha256="6748297a0e540bd8cd8d00141213d4ae674a0e1d8412fe800be5628fc65a3a21"),
}


def need(ok, reason):
    if not ok:
        raise ValueError("complete2469 operand-layout and operator union: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def read(path):
    path = Path(path).resolve(strict=True)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "ordinary complete single-link input")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_nlink", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and
         all(getattr(before, key) == getattr(after, key) for key in fields),
         "all bytes stable throughout the complete read")
    return raw


def capturing():
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "whole fixed input: " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "same entire repeated input")
        return raw
    return inputs, capture


def load(path, label):
    path = Path(path).resolve(strict=True)
    raw = read(path)
    spec = importlib.util.spec_from_file_location(label, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(read(path) == raw, "whole imported producer remains unchanged")
    return module


def capture_proof(capture, proof, key="inputs"):
    for path, fact in proof[key].items():
        capture(path, fact)


def layers(capture):
    for relative, fact in MODULES.items():
        capture(CURRENT / relative, fact)
    parent = load(CURRENT / "nested_options_int32_public_ad_direct_layout_compare_bitwise_v1/compose.py",
                  "ieee2469_complete_original2468")
    ieee = load(CURRENT / "nested_options_int32_public_ad_direct_ieee_v1/compose.py",
                "ieee2469_complete_original2462")
    _, mathematical, structural = ieee.layers(capture)
    need(parent.FUNCTIONS == PARENT_FUNCTIONS and ieee.FUNCTIONS == IEEE_FUNCTIONS
         and ieee.PARENT_FUNCTIONS == COMMON_FUNCTIONS
         and parent.HEADER == ieee.HEADER == mathematical.HEADER == structural.HEADER == HEADER
         and parent.PREFIX == "hianestedint32publicaddirectlayoutcomparebitwise"
         and ieee.PREFIX == "hianestedint32publicaddirectieee"
         and tuple(ieee.MATH_CHANGED) == tuple(mathematical.CHANGED) == CHANGED
         and tuple(ieee.ADDED) == tuple(mathematical.ADDED) == ADDED
         and tuple(ieee.CFG_CHANGED) == tuple(parent.CFG_CHANGED) == tuple(structural.CHANGED) == CFG_CHANGED
         and ieee.PARENT_SOURCE == structural.ORIGINAL2461 == ORIGINAL2461
         and mathematical.PARENT_FUNCTIONS == COMMON_FUNCTIONS
         and mathematical.FUNCTIONS == IEEE_FUNCTIONS
         and set(structural.PARENT_FUNCTIONS) == {2461, 2462, 2465, 2468}
         and FUNCTIONS not in structural.PARENT_FUNCTIONS,
         "both full original constructors and unchanged strict mathematical/CFG parent domains")
    need(not set(CHANGED) & set(OPERATOR_CHANGED + CFG_CHANGED)
         and not set(ADDED) & set(OPERATOR_ADDED)
         and len(set(CHANGED + OPERATOR_CHANGED + CFG_CHANGED)) == 6
         and len(set(ADDED + OPERATOR_ADDED)) == 8,
         "two mathematical edits and one pass are disjoint from both full operator deltas and CFG repair")
    return parent, ieee, mathematical, structural


def modules(capture):
    parent, _, _, _ = layers(capture)
    return parent.modules(capture)


def closure(functions, roots, parser):
    reached, external, pending = set(), set(), list(roots)
    while pending:
        name = pending.pop()
        if name in reached or name in external:
            continue
        if name not in functions:
            external.add(name)
            continue
        reached.add(name)
        pending.extend(parser.direct(functions[name]))
    return dict(functions=sorted(reached), external=sorted(external))


def check_sources():
    inputs, capture = capturing()
    parent, ieee, mathematical, structural = layers(capture)
    left, right = parent.check_sources(), ieee.check_sources()
    need(left["schema"] == "heptatorch.nested-options-int32-public-ad-direct-layout-compare-bitwise.source-controls.v2"
         and left["status"] == "PASS_COMPLETE2468_BITWISE_CFG_SOURCE_CONTROLS"
         and left["functions"] == PARENT_FUNCTIONS
         and left["all_original_source_control_bodies_and_fixed_parents_unmodified"]
         and left["complete_regenerated2465_2443_2440_inverses_and_intermediate2468_inverse_required"]
         and left["complete_final2468_CFG_required"],
         "whole exact2468 source gate including both full operator descendants and structural repair")
    need(right["schema"] == "heptatorch.nested-options-int32-public-ad-direct-ieee.source-controls.v1"
         and right["status"] == "PASS_COMPLETE2462_DIRECT_IEEE_SOURCE_CONTROLS"
         and right["functions"] == IEEE_FUNCTIONS and right["parent_functions"] == COMMON_FUNCTIONS
         and right["changed_parent_functions"] == list(CHANGED + CFG_CHANGED)
         and right["added_functions"] == list(ADDED)
         and right["full_intermediate_mapped2462_and_independent_CFG_inverses_required"]
         and right["original_shared_IEEE_pass_body_preserved"]
         and right["actual_existing_bound_operand_geometry_preserved"],
         "whole exact2462 source gate and real bound-operand layout semantics")
    common = left["complete_intermediate2468_source_controls"]["complete_original2465_source_controls"]["complete_original2461_source_controls"]
    need(canonical(common) == canonical(right["complete_original_direct2461_source_controls"])
         and canonical(left["complete_CFG_source_controls"]) == canonical(right["complete_CFG_source_controls"]),
         "both complete constructors use the same entire frozen2461 framing and exact CFG source gate")
    for source in (left, right):
        need(source["source_only"] and not any(source[key] for key in (
            "native_built", "native_executed", "actual_Torch_executed",
            "runtime_qualified", "full_pytorch_rewrite_complete")),
            "complete parent source controls carry no numerical qualification")
        capture_proof(capture, source)
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all fixed source inputs remain unchanged")
    return dict(
        schema="heptatorch.nested-options-int32-public-ad-direct-ieee-compare-bitwise.source-controls.v1",
        status="PASS_COMPLETE2469_IEEE_COMPARE_BITWISE_SOURCE_CONTROLS",
        functions=FUNCTIONS, parent_functions=PARENT_FUNCTIONS,
        ieee_functions=IEEE_FUNCTIONS, common_functions=COMMON_FUNCTIONS,
        complete_original2468_source_controls=left,
        complete_original2462_source_controls=right,
        complete_common_original2461_source_controls=common,
        changed_parent_functions=list(CHANGED), added_functions=list(ADDED),
        changed_ieee_parent_functions=list(OPERATOR_CHANGED),
        added_ieee_parent_functions=list(OPERATOR_ADDED),
        complete_both_parent_admissions_and_every_ancestor_required=True,
        exact_corrected2461_common_source_reconstruction_required=True,
        strict_original_mathematical_patch_and_CFG_count_domains_unmodified=True,
        original_unfixed2461_source_retained_by_complete_inverses=True,
        all_original_2468_and2462_same_image_populations_and_resources_required=True,
        complete_actual_operand_math_and_all_original_operator_bodies_required=True,
        all_current_function_CFGs_and_full_native_call_graph_required=True,
        inputs=inputs, source_only=True, native_built=False, native_executed=False,
        actual_Torch_executed=False, runtime_qualified=False,
        old_image_qualification_transferred=False, full_pytorch_rewrite_complete=False)


def restore_ordered(current, original, changed, added, expected_raw):
    need(set(changed) <= set(original) and set(added) == set(current) - set(original)
         and not set(changed) & set(added),
         "complete source inverse names and exact appended population")
    restored = dict(current)
    for name in changed:
        restored[name] = original[name]
    for name in added:
        del restored[name]
    need(list(restored) == list(original) and restored == original,
         "the original complete function order and every body restored")
    raw = HEADER + b"".join(restored.values())
    need(raw == expected_raw, "whole original source including header and every byte restored")
    return raw


def compose(parent, parent_admission, ieee_parent, ieee_admission):
    paths = {name: Path(value).resolve(strict=True)
             for name, value in zip(ARGUMENTS, (parent, parent_admission, ieee_parent, ieee_admission))}
    inputs, capture = capturing()
    parent_constructor, ieee_constructor, mathematical, structural = layers(capture)
    left_raw, right_raw = capture(paths["parent"]), capture(paths["ieee_parent"])
    left_proof = json.loads(capture(paths["parent_admission"]))
    right_proof = json.loads(capture(paths["ieee_admission"]))
    need(left_proof["schema"] == "heptatorch.nested-options-int32-public-ad-direct-layout-compare-bitwise.source.v2"
         and left_proof["status"] == "PASS_COMPLETE2468_BITWISE_CFG_SOURCE_INVERSES"
         and left_proof["functions"] == PARENT_FUNCTIONS
         and left_proof["prefix"] == parent_constructor.PREFIX
         and left_proof["source"] == identity(left_raw)
         and left_proof["source_sha256"] == identity(left_raw)["sha256"]
         and left_proof["complete_original_admission_objects_preserved_without_omitting_fields"]
         and left_proof["complete_intermediate_inverse"]
         and left_proof["complete_direct2461_inverse"]
         and left_proof["complete_compare2444_inverse"]
         and left_proof["complete_CFG_and_bitwise_transformations_commute_on_the_whole_parent"]
         and left_proof["all2468_functions_have_only_reachable_blocks"]
         and left_proof["complete_original_clone_planner_and_Owner10_19_preserved"]
         and left_proof["dense_bound_operand_layout_IEEE_correction_not_in_this_image"],
         "complete original2468 source and its explicitly historical unfixed operand-layout scope")
    need(right_proof["schema"] == "heptatorch.nested-options-int32-public-ad-direct-ieee.source.v1"
         and right_proof["status"] == "PASS_COMPLETE2462_DIRECT_IEEE_SOURCE_INVERSES"
         and right_proof["functions"] == IEEE_FUNCTIONS
         and right_proof["prefix"] == ieee_constructor.PREFIX
         and right_proof["source"] == identity(right_raw)
         and right_proof["source_sha256"] == identity(right_raw)["sha256"]
         and right_proof["parent_functions"] == COMMON_FUNCTIONS
         and right_proof["parent"] == ORIGINAL2461
         and right_proof["complete_parent_inverse"]
         and right_proof["complete_parent_inverse_identity"] == ORIGINAL2461
         and right_proof["complete_original2461_and_every_ancestor_constructor_reexecuted"]
         and right_proof["complete_original2461_admission_equal_without_omitting_fields"]
         and right_proof["every_current_block_reachable"]
         and right_proof["actual_existing_bound_operand_geometry_preserved"]
         and right_proof["same_layout_calls_complete_original_IEEE_pass"]
         and right_proof["mathematical_two_pass_read_Version_capacity_write_single_bump_cleanup_preserved"]
         and right_proof["changed_parent_functions"] == list(CHANGED + CFG_CHANGED)
         and right_proof["added_functions"] == list(ADDED),
         "whole mapped2462 source including its independent exact CFG and mathematical inverses")
    for source in (left_proof, right_proof):
        need(source["source_only"] and not any(source[key] for key in
             ("native_built", "native_executed", "actual_Torch_executed",
              "runtime_qualified", "full_pytorch_rewrite_complete")),
             "both full source admissions are retained without transferring numerical qualification")
        capture_proof(capture, source)
    rebuilt_left, repeated_left = parent_constructor.compose(
        *(Path(left_proof["arguments"][name]) for name in parent_constructor.ARGUMENTS))
    rebuilt_right, repeated_right = ieee_constructor.compose(
        *(Path(right_proof["arguments"][name]) for name in ieee_constructor.ARGUMENTS))
    need(rebuilt_left == left_raw and rebuilt_right == right_raw
         and canonical(repeated_left) == canonical(left_proof)
         and canonical(repeated_right) == canonical(right_proof),
         "both complete original source constructors and every admission field independently reexecuted")
    common_proof = right_proof["complete_original_direct2461_source_admission"]
    left_common = left_proof["complete_original2465_source_admission"]["complete_original_direct2461_source_admission"]
    need(canonical(common_proof) == canonical(left_common)
         and common_proof["source"] == ORIGINAL2461
         and left_proof["complete_direct2461_inverse_identity"] == ORIGINAL2461,
         "one exact original2461 source and all identical common admission fields including input paths")
    original_constructor, _, _ = ieee_constructor.layers(capture)
    original_raw, repeated_common = original_constructor.compose(
        *(Path(common_proof["arguments"][name]) for name in original_constructor.ARGUMENTS))
    need(identity(original_raw) == ORIGINAL2461
         and canonical(repeated_common) == canonical(common_proof)
         and original_raw == capture(Path(right_proof["arguments"]["parent"]), ORIGINAL2461),
         "the entire actual frozen2461 and all its ancestors reconstructed again")
    capture_proof(capture, common_proof)
    corrected_raw, corrected_proof = structural.apply(original_raw, ORIGINAL2461, COMMON_FUNCTIONS)
    need(corrected_proof["functions"] == COMMON_FUNCTIONS
         and corrected_proof["source"] == identity(corrected_raw)
         and corrected_proof["parent"] == ORIGINAL2461
         and corrected_proof["complete_parent_inverse"]
         and corrected_proof["complete_parent_inverse_identity"] == ORIGINAL2461
         and corrected_proof["changed_parent_functions"] == list(CFG_CHANGED)
         and corrected_proof["added_functions"] == corrected_proof["removed_functions"] == []
         and corrected_proof["every_current_block_reachable"],
         "the common corrected2461 is built using the original strict2461 structural API")
    capture_proof(capture, corrected_proof, "complete_inputs")
    *_, parser, ssa, calls = parent_constructor.modules(capture)
    original, common, left, right = (parser.functions(raw)
        for raw in (original_raw, corrected_raw, left_raw, right_raw))
    for functions, raw, count in ((original,original_raw,COMMON_FUNCTIONS),
            (common,corrected_raw,COMMON_FUNCTIONS), (left,left_raw,PARENT_FUNCTIONS),
            (right,right_raw,IEEE_FUNCTIONS)):
        need(len(functions) == count and HEADER + b"".join(functions.values()) == raw,
             "strict parser covers every byte and every complete source function")
    need(list(common) == list(original)
         and {name for name in original if original[name] != common[name]} == set(CFG_CHANGED)
         and list(left) == list(common) + list(OPERATOR_ADDED)
         and list(right) == list(common) + list(ADDED)
         and {name for name in common if common[name] != left[name]} == set(OPERATOR_CHANGED)
         and {name for name in common if common[name] != right[name]} == set(CHANGED)
         and set(left) - set(common) == set(OPERATOR_ADDED)
         and set(right) - set(common) == set(ADDED)
         and all(left[name] == right[name] == common[name] for name in common
                 if name not in OPERATOR_CHANGED + CHANGED),
         "exact two disjoint deltas on the whole common corrected2461 with no undeclared existing-body change")

    after = {name: right[name] if name in CHANGED else body for name,body in left.items()}
    for name in ADDED:
        need(name not in after, "new mapped pass does not collide with any full operator parent body")
        after[name] = right[name]
    candidate = HEADER + b"".join(after.values())
    need(len(after) == FUNCTIONS and parser.functions(candidate) == after
         and list(after) == list(left) + list(ADDED)
         and {name for name in left if left[name] != after[name]} == set(CHANGED)
         and {name for name in right if right[name] != after[name]} == set(OPERATOR_CHANGED)
         and all(after[name] == left[name] for name in left if name not in CHANGED)
         and all(after[name] == right[name] for name in right if name not in OPERATOR_CHANGED)
         and all(parser.abi(after[name]) == parser.abi(common[name])
                 for name in CHANGED + OPERATOR_CHANGED),
         "all2466 original2468 bodies and2460 original2462 bodies remain exact; only2+1 mathematical source delta")
    left_inverse = restore_ordered(after, left, CHANGED, ADDED, left_raw)
    right_inverse = restore_ordered(after, right, OPERATOR_CHANGED, OPERATOR_ADDED, right_raw)
    common_inverse = restore_ordered(after, common, CHANGED + OPERATOR_CHANGED,
                                    OPERATOR_ADDED + ADDED, corrected_raw)
    original_inverse = restore_ordered(after, original, CHANGED + OPERATOR_CHANGED + CFG_CHANGED,
                                      OPERATOR_ADDED + ADDED, original_raw)
    alternate = dict(right)
    for name in OPERATOR_CHANGED + OPERATOR_ADDED:
        alternate[name] = left[name]
    need(set(alternate) == set(after) and alternate == after
         and HEADER + b"".join(alternate[name] for name in after) == candidate,
         "independent construction from whole2462 reproduces every final body in the original2468 union order")
    for name in CFG_CHANGED:
        need(after[name] == left[name] == right[name] == common[name],
             "already corrected structural bodies are unchanged in both parents and the merged image")
    ledger = json.loads(capture(CURRENT / "typed_triangle60011_direct_ieee_v1/source-edits.json",
                               ieee_constructor.MODULES["typed_triangle60011_direct_ieee_v1/source-edits.json"]))
    function_inverses = {}
    for row in ledger["complete_function_inverses"]:
        name = row["name"]
        restored = mathematical.edited(after[name], row["edits"], True)
        need(name in CHANGED and identity(left[name]) == row["before"]
             and identity(after[name]) == row["after"] and restored == left[name] == common[name],
             "each complete mathematical caller retains its original literal full-function inverse")
        function_inverses[name] = dict(before=identity(left[name]), after=identity(after[name]),
            complete_original_body_recovered=True, edits=row["edits"])
    need(set(function_inverses) == set(CHANGED), "both and only mathematical existing-body inverses")
    inherited = ledger["complete_inherited_pass_inverse"]
    need(inherited["destination"] == ADDED[0]
         and mathematical.edited(after[inherited["destination"]], inherited["edits"], True) ==
             original[inherited["original"]]
         and after[inherited["original"]] == left[inherited["original"]] ==
             right[inherited["original"]] == common[inherited["original"]],
         "new mapped pass reverses to the complete unchanged original IEEE accumulation pass")

    imported = {}
    for name, fact in left_proof["complete_Owner_import_body_identities"].items():
        need(after[name] == left[name] == right[name] == common[name] == original[name]
             and identity(after[name]) == fact,
             "every complete Owner aggregate import unchanged across all sources")
        imported[name] = fact
    need(len(imported) == 19
         and left_proof["complete_Owner_support"] == right_proof["complete_Owner_support"] ==
             corrected_proof["complete_Owner_support"]
         and imported == right_proof["complete_Owner_import_body_identities"]
         and imported == corrected_proof["complete_Owner_support"]["aggregate_imports"]
         and parser.external(after) == parser.external(left) == parser.external(right) ==
             parser.external(common) == parser.external(original),
         "ten complete Owner definitions, nineteen imported bodies and full runtime external ABI remain exact")
    retained, displaced = {}, {}
    for label, source, source_proof, allowed in (
        ("original2468",left,left_proof,CHANGED),
        ("original2462",right,right_proof,OPERATOR_CHANGED)):
        retained[label], displaced[label] = {}, {}
        for name, fact in source_proof["retained_complete_native_roots"].items():
            need(identity(source[name]) == fact, "every recorded complete parent root actually matches its source")
            if name in allowed:
                displaced[label][name] = dict(before=fact, after=identity(after[name]),
                    full_original_body_recovered_by_complete_parent_inverse=True)
            else:
                need(after[name] == source[name], "every untouched recorded full parent root remains unchanged")
                retained[label][name] = fact
    need(all(after[name] == left[name] for name in OPERATOR_CHANGED + OPERATOR_ADDED),
         "all complete comparison/bitwise operator gateways and seven private kernels remain byte-identical")
    for source, source_name in ((left,"original2468"),(right,"original2462")):
        need(all(after[name] == source[name] for name in source
                 if name not in (CHANGED if source is left else OPERATOR_CHANGED)),
             "complete unaffected source population remains exact: " + source_name)
    current_CFG = {}
    for name, body in after.items():
        ssa.check_ssa(name, body)
        need(len(parser.abi(body)["parameters"]) <= 16, "complete native callable arity")
        current_CFG[name] = structural.cfg(body)
        need(not current_CFG[name]["unreachable"], "every current function block reachable from its own entry")
    need({name:current_CFG[name] for name in left if name not in CHANGED} ==
         {name:row for name,row in left_proof["complete_current_CFG"].items() if name not in CHANGED}
         and {name:current_CFG[name] for name in right if name not in OPERATOR_CHANGED} ==
         {name:row for name,row in right_proof["complete_current_CFG"].items() if name not in OPERATOR_CHANGED},
         "all unchanged whole CFGs agree with both independently regenerated parent proofs")
    closures = {}
    for label, source, roots in (
        ("complete_mapped_backward",right,CHANGED + ADDED),
        ("complete_comparison_and_bitwise",left,OPERATOR_CHANGED)):
        old_closure = closure(source,roots,parser)
        new_closure = closure(after,roots,parser)
        need(old_closure == new_closure
             and all(after[name] == source[name] for name in old_closure["functions"]),
             "entire inherited transitive kernel closure unchanged: " + label)
        closures[label] = dict(roots=list(roots), complete_closure=new_closure,
            complete_function_identities={name:identity(after[name]) for name in new_closure["functions"]},
            every_parent_closure_body_identical=True)
    outer = closure(after,("command",),parser)
    need(set(OPERATOR_CHANGED + ADDED) <= set(outer["functions"]),
         "the real full public dispatcher reaches comparison, bitwise and mapped backward")
    rng = capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta",
        dict(sha256="7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"))
    audit = calls.audit(after,calls.functions(rng))
    family = {name:sorted(set(parser.direct(body)) & {"ua_family","tosgd_family"})
              for name,body in after.items()
              if set(parser.direct(body)) & {"ua_family","tosgd_family"}}
    selectors = [name for name,body in after.items()
                 if re.search(rb'const\(\) \{"value":4088\}',body)]
    need(not family and not selectors, "no session-family selector reintroduced by the combined source")

    required = dict(left_proof["required_same_image_tests"])
    for name,value in right_proof["required_same_image_tests"].items():
        need(name not in required or canonical(required[name]) == canonical(value),
             "all overlapping complete numerical, lifetime and resource obligations agree")
        required[name] = value
    need(left_proof["original_resource_limits_bytes"] == right_proof["original_resource_limits_bytes"] ==
             [20 << 20,128 << 20]
         and left_proof["original_comparison_resource_limit_bytes"] == 24 << 20
         and left_proof["original_bitwise_resource_limit_bytes"] == 56 << 20
         and not left_proof["new_noncontiguous_public_user_view_source_present"]
         and not right_proof["new_noncontiguous_public_user_view_source_present"]
         and left_proof["no_gradient_Version_reset_or_synthetic_Tensor_identity"]
         and right_proof["no_gradient_Version_reset_or_synthetic_Tensor_identity"]
         and left_proof["original_optimizer_noncontiguous_parameter_domain_not_extended"]
         and right_proof["no_new_public_domain_beyond_the_complete_original2461"],
         "all exact current public domains, Version policy and20/128/24/56MiB resource bounds preserved")
    required.update(
        complete_original2468_and2462_populations_on_one2469_image_required=True,
        complete_all_parent_source_inverses_and_two_current_cold_builds_required=True,
        complete_current104_graphs832_backwards1664_phases_and_original3104_required=True,
        exact16_raw16_operand_model_migrations_and_88_unchanged_records_required=True,
        complete_comparison_and_bitwise_original_and_Int32_populations_required=True,
        full_clone_forward4944_resource12_and_AD906_resource12_required=True,
        full_F32_interop5436_and_owned_lifecycle720_required=True,
        all_original_private_Torch_custody_and_complete_physical_Owner_replays_required=True,
        real_same_Owner_current_direct_layout_AD_comparison_and_bitwise_both_orders_required=True,
        original20MiB128MiB24MiB56MiB_and_all_late_rollback_predicates_unchanged=True,
        original_failed_source_builds_and_model_verdicts_remain_failed=True,
        neither_sibling_cold_or_numerical_qualification_transferred=True)
    static = check_sources()
    need(canonical(static["complete_original2468_source_controls"]) ==
             canonical(left_proof["complete_static_preflight"])
         and canonical(static["complete_original2462_source_controls"]) ==
             canonical(right_proof["complete_static_preflight"]),
         "full static and actual parent-composition source gates agree field for field")
    capture_proof(capture, static)
    flat_roots = {}
    for entries in retained.values():
        for name,fact in entries.items():
            if name in CHANGED + OPERATOR_CHANGED:
                continue
            need(flat_roots.setdefault(name,fact) == fact and identity(after[name]) == fact,
                 "every untouched recorded root common to either complete parent retains one exact body")
    capture(HERE / "compose.py")
    for path,fact in inputs.items():
        need(identity(read(path)) == fact, "all complete source and admission inputs unchanged after final audits")

    return candidate, dict(
        schema="heptatorch.nested-options-int32-public-ad-direct-ieee-compare-bitwise.source.v1",
        status="PASS_COMPLETE2469_IEEE_COMPARE_BITWISE_SOURCE_INVERSES",
        functions=FUNCTIONS, prefix=PREFIX, source=identity(candidate),
        source_sha256=identity(candidate)["sha256"],
        arguments={name:str(path) for name,path in paths.items()},
        parent_functions=PARENT_FUNCTIONS, parent=identity(left_raw),
        ieee_functions=IEEE_FUNCTIONS, ieee_parent=identity(right_raw),
        common_functions=COMMON_FUNCTIONS, common_parent=identity(corrected_raw),
        original_common_parent=ORIGINAL2461,
        complete_original2468_source_admission=left_proof,
        complete_original2462_source_admission=right_proof,
        complete_original2461_source_admission=common_proof,
        complete_corrected2461_source_admission=corrected_proof,
        both_complete_parent_constructors_and_every_ancestor_reexecuted=True,
        complete_both_original_admissions_equal_without_omitting_fields=True,
        complete_common_original_and_corrected2461_independently_reconstructed=True,
        complete_parent_inverse=True, complete_parent_inverse_identity=identity(left_inverse),
        complete_ieee_parent_inverse=True, complete_ieee_parent_inverse_identity=identity(right_inverse),
        complete_common_parent_inverse=True, complete_common_parent_inverse_identity=identity(common_inverse),
        complete_original_common_inverse=True, complete_original_common_inverse_identity=identity(original_inverse),
        complete_both_parent_constructions_commute_in_final_union_order=True,
        changed_parent_functions=list(CHANGED), added_functions=list(ADDED),
        unchanged_parent_functions=2466,
        changed_ieee_parent_functions=list(OPERATOR_CHANGED),
        added_ieee_parent_functions=list(OPERATOR_ADDED), unchanged_ieee_parent_functions=2460,
        changed_common_functions=list(CHANGED + OPERATOR_CHANGED),
        added_common_functions=list(OPERATOR_ADDED + ADDED), unchanged_common_functions=2457,
        changed_original_common_functions=list(CHANGED + OPERATOR_CHANGED + CFG_CHANGED),
        added_original_common_functions=list(OPERATOR_ADDED + ADDED),
        unchanged_original_common_functions=2455,
        complete_mathematical_function_inverses=function_inverses,
        complete_original_mapped_pass_inverse=inherited,
        complete_original_backward_regions=right_proof["complete_original_backward_regions"],
        complete_two_already_corrected_CFG_bodies_preserved=True,
        strict_original_mathematical_patch_and_CFG_count_domains_unmodified=True,
        no_original_patch_invoked_with_2469_or_relaxed_parent_admission=True,
        retained_complete_native_roots=flat_roots,
        complete_unchanged_parent_recorded_roots=retained,
        complete_explicit_parent_recorded_root_dispositions=displaced,
        complete_Owner_support=corrected_proof["complete_Owner_support"],
        complete_Owner_import_body_identities=imported,
        complete_native_call_audit=audit,
        complete_current_CFG=current_CFG, every_current_block_reachable=True,
        complete_kernel_closures=closures, complete_actual_outer_dispatch_closure=outer,
        complete_original_operator_and_mapped_backward_transitive_bodies_preserved=True,
        complete_original_clone_planner_Owner10_19_and_external_ABI_preserved=True,
        complete_original_first_binding_copy_layout_Version_and_user_view_domains_preserved=True,
        complete_original_same_layout_IEEE_body_preserved=True,
        actual_existing_bound_operand_geometry_preserved=True,
        complete_mapped_two_pass_preflight_write_bump_and_cleanup_preserved=True,
        dense_bound_operand_layout_IEEE_correction_present=True,
        dense_bound_operand_layout_IEEE_correction_not_in_this_image=False,
        historical_opposite_scope_retained_only_in_complete_original2468_admission=True,
        complete_original_I64_and_Int32_comparison_and_bitwise_math_bodies_preserved=True,
        new_noncontiguous_public_user_view_source_present=False,
        no_gradient_Version_reset_or_synthetic_Tensor_identity=True,
        original_optimizer_noncontiguous_parameter_domain_not_extended=True,
        original_resource_limits_bytes=[20 << 20,128 << 20],
        original_comparison_resource_limit_bytes=24 << 20,
        original_bitwise_resource_limit_bytes=56 << 20,
        complete_original2468_same_image_requirements=left_proof["required_same_image_tests"],
        complete_original2462_same_image_requirements=right_proof["required_same_image_tests"],
        required_same_image_tests=required,
        original16_expected_gradient_rows_require_exact_current_mathematical_migration=True,
        actual_mathematical_migration=right_proof["actual_mathematical_migration"],
        explicit_current_domain_migration=right_proof["explicit_current_domain_migration"],
        native_contract=right_proof["native_contract"],
        complete_static_preflight=static,
        no_session_family_selector=True,
        selector_census=dict(functions=FUNCTIONS,family_callees=family,selector_offset_functions=selectors),
        inputs=inputs, source_only=True, native_built=False, native_executed=False,
        actual_Torch_executed=False, old_image_evidence_transferred=False,
        numerical_or_resource_qualification_transferred=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)


def main():
    need(__debug__, "all complete source assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-sources", action="store_true")
    for name in (*ARGUMENTS,"output"):
        parser.add_argument("--" + name.replace("_","-"), type=Path)
    args = parser.parse_args()
    if args.check_sources:
        need(all(getattr(args,name) is None for name in (*ARGUMENTS,"output")),
             "source-only controls take no native input")
        proof = check_sources()
        print(json.dumps({key:proof[key] for key in
            ("status","functions","parent_functions","ieee_functions","common_functions")},sort_keys=True))
        return
    need(all(getattr(args,name) is not None for name in (*ARGUMENTS,"output")),
         "both complete parent sources and admissions plus one fresh output are required")
    source,proof = compose(*(getattr(args,name) for name in ARGUMENTS))
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(
        json.dumps(proof,sort_keys=True,indent=2,allow_nan=False) + "\n")
    need(read(args.output / "aggregate.hepta") == source, "complete final HIA source read back byte for byte")
    print(json.dumps({key:proof[key] for key in ("status","functions","source")},sort_keys=True))


if __name__ == "__main__":
    main()
