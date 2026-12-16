#!/usr/bin/env python3
"""Compose the two exact acquire2440 descendants and restore each complete parent and their common source."""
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
FUNCTIONS = 2465
PARENT_FUNCTIONS = 2461
COMPARISON_FUNCTIONS = 2444
COMMON_FUNCTIONS = 2440
COMMON_SHA = "c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e"
PREFIX = "hianestedint32publicaddirectlayoutcompare"
PARENT_PREFIX = "hianestedint32publicaddirectlayout"
COMPARISON_PREFIX = "hianestedint32compare"
COMMON_PREFIX = "hianestedint32publicadacquire"
ARGUMENTS = ("parent", "parent_admission", "comparison_parent", "comparison_admission")
PARENT_CHANGED = tuple([
    "tt60011_legacy_leaf",
    "tt60011_identity",
    "tt60011_direct_leaf",
    "tt60011_backward",
    "tt60011_command217",
    "tt60011_command221",
    "tb220_private_gradient",
    "u1542_rankn_adview_admit",
    "u1542_rankn_adview_or_original_descriptor_valid"
])
PARENT_ADDED = tuple([
    "tdl60011_layout_bounds",
    "tdl60011_dense",
    "tdl60011_same_layout",
    "tdl60011_layout_obeys",
    "tdl60011_contains",
    "tdl60011_descriptor_valid",
    "tdl60011_copy_dense",
    "tdl60011_prepare_direct",
    "tdl60011_first_valid",
    "tdl60011_leaf_valid",
    "tdl60011_chain_leaf",
    "tdl60011_source_leaf",
    "tdl60011_leaf_lookup",
    "tdl60011_grad_valid",
    "tdl60011_gradient_valid",
    "tdl60011_gradient_lookup",
    "tdl60011_drop_gradient",
    "tdl60011_retained_publish",
    "tdl60011_publish_gradient",
    "tdl60011_get_grad",
    "tdl60011_output_like"
])
CHANGED = tuple([
    "rankn_i64_compare_command"
])
ADDED = tuple([
    "rankn_int32_compare_combine",
    "rankn_int32_compare_fill",
    "rankn_int32_compare_tensor",
    "rankn_int32_compare_dispatch"
])
MODULES = {
    "nested_options_int32_public_ad_direct_layout_v1/compose.py": {
        "bytes": 27109,
        "sha256": "ce87cd2d5a4ff8c9f9687cd9a40ee346a0262fa6a2e1f367af75b05b282c29d3"
    },
    "nested_options_int32_compare_v1/compose.py": {
        "bytes": 21477,
        "sha256": "d89dbb5bc222ebf73fdc043aac6162ee2dbd42170859b25db2b27efe61f18168"
    },
    "nested_options_int32_public_ad_acquire_v1/compose.py": {
        "bytes": 20844,
        "sha256": "e91b5cdd3e4915b5bdfd246296977c72c4b664c81dda9ef672914c1b5b38c303"
    },
    "typed_triangle60011_direct_layout_v1/patch.py": {
        "bytes": 38249,
        "sha256": "0176571bd3d81c2fc9ac74348387e849b2a343994356c9dc663112637c385853"
    },
    "typed_triangle60011_direct_layout_v1/source-edits.json": {
        "bytes": 57886,
        "sha256": "afd5a463b75798e362d9bdec69e62b2dc9bdf02c807e1a80433194a82df01c7e"
    },
    "rankn_int32_compare_v1/patch.py": {
        "bytes": 22521,
        "sha256": "0beb86f328997ec2156ebe507ee422920092572d88d4456402fd15f339702c26"
    },
    "rankn_int32_compare_v1/source-edits.json": {
        "bytes": 15155,
        "sha256": "24cbd1872d52bad87015084cc68ae572da424a6f48b53780c83d07c40451d12d"
    }
}

def need(ok, reason):
    if not ok:
        raise ValueError("complete2465 direct-layout/comparison union: " + reason)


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
         all(getattr(before, name) == getattr(after, name) for name in fields),
         "every complete input stable throughout reading")
    return raw


def load(path, label):
    path = Path(path).resolve(strict=True)
    raw = read(path)
    spec = importlib.util.spec_from_file_location(label, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(read(path) == raw, "entire imported source producer unchanged")
    return module


def capturing():
    inputs = {}
    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "complete fixed source input: " + str(path))
        need(inputs.setdefault(str(path), fact) == fact, "unchanged repeated complete input")
        return raw
    return inputs, capture


def layers(capture):
    for relative, pin in MODULES.items():
        capture(CURRENT / relative, pin)
    parent = load(CURRENT / "nested_options_int32_public_ad_direct_layout_v1/compose.py",
                  "direct_compare2465_complete_left2461_constructor")
    comparison = load(CURRENT / "nested_options_int32_compare_v1/compose.py",
                      "direct_compare2465_complete_right2444_constructor")
    common = load(CURRENT / "nested_options_int32_public_ad_acquire_v1/compose.py",
                  "direct_compare2465_complete_common_acquire2440_constructor")
    left_common, left_patch = parent.layers(capture)
    right_common, right_patch = comparison.layers(capture)
    need(parent.FUNCTIONS == PARENT_FUNCTIONS and parent.PREFIX == PARENT_PREFIX
         and parent.PARENT_FUNCTIONS == COMMON_FUNCTIONS and parent.PARENT_SHA == COMMON_SHA
         and parent.ARGUMENTS == ("parent", "parent_admission")
         and tuple(parent.CHANGED) == PARENT_CHANGED and tuple(parent.ADDED) == PARENT_ADDED
         and comparison.FUNCTIONS == COMPARISON_FUNCTIONS and comparison.PREFIX == COMPARISON_PREFIX
         and comparison.PARENT_FUNCTIONS == COMMON_FUNCTIONS
         and comparison.ARGUMENTS == ("parent", "parent_admission")
         and tuple(comparison.CHANGED) == CHANGED and tuple(comparison.ADDED) == ADDED,
         "both complete fixed sibling constructors with exact9+1 changes and21+4 additions")
    for module in (common, left_common, right_common):
        need(module.FUNCTIONS == COMMON_FUNCTIONS and module.PREFIX == COMMON_PREFIX
             and module.ARGUMENTS == ("parent", "parent_admission") and module.HEADER == HEADER,
             "the same complete acquire2440 source producer through every constructor path")
    need(left_patch.PARENT_FUNCTIONS == right_patch.PARENT_FUNCTIONS == COMMON_FUNCTIONS
         and left_patch.FUNCTIONS == PARENT_FUNCTIONS and right_patch.FUNCTIONS == COMPARISON_FUNCTIONS
         and left_patch.PARENT_SHA == COMMON_SHA
         and right_patch.PARENT_PROFILE == "nestedint32publicadacquire_2440"
         and left_patch.HEADER == right_patch.HEADER == parent.HEADER == comparison.HEADER == HEADER
         and tuple(left_patch.CHANGED) == PARENT_CHANGED and tuple(left_patch.ADDED) == PARENT_ADDED
         and tuple(right_patch.CHANGED) == CHANGED and tuple(right_patch.ADDED) == ADDED
         and len(PARENT_CHANGED) == 9 and len(CHANGED) == 1
         and len(PARENT_ADDED) == 21 and len(ADDED) == 4
         and not set(PARENT_CHANGED).intersection(CHANGED)
         and not set(PARENT_ADDED).intersection(ADDED),
         "unchanged strict2440 native patch contracts and disjoint complete deltas")
    return parent, comparison, common, left_patch, right_patch


def modules(capture):
    parent, comparison, common, left_patch, right_patch = layers(capture)
    return common.modules(capture)


def closure(fs, roots, primitives):
    seen, external, todo = set(), set(), list(roots)
    while todo:
        name = todo.pop()
        if name in seen or name in external:
            continue
        if name not in fs:
            external.add(name)
            continue
        seen.add(name)
        todo.extend(primitives.direct(fs[name]))
    return dict(functions=sorted(seen), external=sorted(external))


def check_sources():
    inputs, capture = capturing()
    parent, comparison, common, left_patch, right_patch = layers(capture)
    left, right, base = parent.check_sources(), comparison.check_sources(), common.check_sources()
    need(left["schema"] == "heptatorch.nested-options-int32-public-ad-direct-layout.source-controls.v1"
         and left["status"] == "PASS_COMPLETE2461_DIRECT_LAYOUT_SOURCE_CONTROLS"
         and left["functions"] == PARENT_FUNCTIONS and left["parent_functions"] == COMMON_FUNCTIONS
         and left["changed_parent_functions"] == list(PARENT_CHANGED)
         and left["added_functions"] == list(PARENT_ADDED)
         and left["complete_original2440_source_inverse_still_required"]
         and left["complete_original_clone_planner_and_Owner10_19_preserved"]
         and left["complete_original_user_view_constructor_scatter_and_IEEE_regions_preserved"]
         and left["new_noncontiguous_direct_leaf_source_present"]
         and left["new_noncontiguous_public_user_view_source_present"] is False
         and left["original_noncontiguous_direct_refusals_require_explicit_current_domain_migration"],
         "whole direct-only2461 source controls and explicit historical refusal migration")
    need(right["schema"] == "heptatorch.nested-options-int32-compare.source-controls.v1"
         and right["status"] == "PASS_COMPLETE2444_INT32_COMPARE_SOURCE_CONTROLS"
         and right["functions"] == COMPARISON_FUNCTIONS and right["parent_functions"] == COMMON_FUNCTIONS
         and right["changed_parent_functions"] == list(CHANGED) and right["added_functions"] == list(ADDED)
         and right["complete_original2440_source_inverse_still_required"]
         and right["original_I64_comparison_math_and_Bool_layout_unchanged"]
         and right["complete_original_clone_planner_and_Owner10_19_preserved"]
         and right["all_original_resource_limits_and_numerical_populations_required"],
         "whole2444 comparison controls including complete original signed64 and Bool-layout bodies")
    need(base["schema"] == "heptatorch.nested-options-int32-public-ad-acquire.source-controls.v1"
         and base["status"] == "PASS_COMPLETE2440_PUBLIC_ACQUIRE_SOURCE_CONTROLS"
         and base["functions"] == COMMON_FUNCTIONS
         and canonical(left["complete_original_acquire2440_source_controls"]) == canonical(base)
         and canonical(right["complete_original_acquire2440_source_controls"]) == canonical(base),
         "entire common source-control object identical without omitting any ancestor field")
    need(right["complete_int32_comparison_source_controls"]["rejected_source_control_count"] == 9
         and right["complete_int32_comparison_source_controls"]["complete_prior_unary_source"]["rejected_source_control_count"] == 7
         and len(left["complete_direct_layout_source_controls"]["complete_function_inverses"]) == 9
         and len(left["complete_direct_layout_source_controls"]["complete_parent_clones"]) == 12
         and canonical(left["complete_frozen_HIA_source_framing"]) ==
             canonical(left["complete_direct_layout_source_controls"]["complete_frozen_HIA_source_framing"])
         and len(left["complete_frozen_HIA_source_framing"]["sources"]) == 11,
         "both complete native source-control populations retained")
    for proof in (left, right, base):
        need(proof["source_only"] and not any(proof[name] for name in
             ("native_built", "native_executed", "actual_Torch_executed", "runtime_qualified")),
             "no source proof transfers compiled or numerical qualification")
        for path, fact in proof["inputs"].items():
            capture(path, fact)
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "all complete two-parent source inputs remain unchanged")
    return dict(schema="heptatorch.nested-options-int32-public-ad-direct-layout-compare.source-controls.v1",
        status="PASS_COMPLETE2465_DIRECT_LAYOUT_COMPARE_SOURCE_CONTROLS",
        functions=FUNCTIONS, parent_functions=PARENT_FUNCTIONS,
        comparison_functions=COMPARISON_FUNCTIONS, common_functions=COMMON_FUNCTIONS,
        complete_original2461_source_controls=left,
        complete_original2444_source_controls=right,
        complete_common_acquire2440_source_controls=base,
        changed_parent_functions=list(CHANGED), added_functions=list(ADDED),
        changed_common_functions=list(PARENT_CHANGED + CHANGED),
        added_common_functions=list(PARENT_ADDED + ADDED),
        disjoint_nine_plus_one_changes_and_twenty_one_plus_four_additions=True,
        both_original_strict2440_patch_contracts_unmodified=True,
        complete_both_parent_and_common_source_inverses_still_required=True,
        whole_original_I64_comparison_and_Bool_layout_bodies_preserved=True,
        direct_only_noncontiguous_raw16_leaf_scope_preserved=True,
        new_public_noncontiguous_view_domain_not_enabled=True,
        complete_original_Owner_clone_and_all_resource_limits_preserved=True,
        every_original_unaffected_population_and_explicit_four_case_domain_migration_required=True,
        all_comparison_2566_15396_24MiB_and_new_Int32_populations_required=True,
        inputs=inputs, source_only=True, native_built=False, native_executed=False,
        actual_Torch_executed=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)

def compose(parent, parent_admission, comparison_parent, comparison_admission):
    paths = {name: Path(value).resolve(strict=True)
             for name, value in zip(ARGUMENTS,
                 (parent, parent_admission, comparison_parent, comparison_admission))}
    inputs, capture = capturing()
    left_producer, right_producer, common_producer, left_patch, right_patch = layers(capture)
    left_raw, right_raw = capture(paths["parent"]), capture(paths["comparison_parent"])
    left = json.loads(capture(paths["parent_admission"]))
    right = json.loads(capture(paths["comparison_admission"]))
    need(left["schema"] == "heptatorch.nested-options-int32-public-ad-direct-layout.source.v1"
         and left["status"] == "PASS_COMPLETE2461_DIRECT_LAYOUT_SOURCE_INVERSES"
         and left["functions"] == PARENT_FUNCTIONS and left["prefix"] == PARENT_PREFIX
         and left["parent_functions"] == COMMON_FUNCTIONS
         and left["source"] == identity(left_raw) and left["source_sha256"] == identity(left_raw)["sha256"]
         and left["parent"]["sha256"] == COMMON_SHA
         and left["complete_parent_inverse"] and left["complete_parent_inverse_identity"] == left["parent"]
         and left["changed_parent_functions"] == list(PARENT_CHANGED)
         and left["added_functions"] == list(PARENT_ADDED)
         and left["unchanged_parent_functions"] == 2431
         and left["complete_original2440_and_every_ancestor_constructor_reexecuted"]
         and left["complete_original2440_admission_equal_without_omitting_fields"]
         and left["new_noncontiguous_direct_leaf_source_present"]
         and left["new_noncontiguous_public_user_view_source_present"] is False,
         "complete left2461 source and explicit direct-only domain")
    need(right["schema"] == "heptatorch.nested-options-int32-compare.source.v1"
         and right["status"] == "PASS_COMPLETE2444_INT32_COMPARE_SOURCE_INVERSES"
         and right["functions"] == COMPARISON_FUNCTIONS and right["prefix"] == COMPARISON_PREFIX
         and right["parent_functions"] == COMMON_FUNCTIONS
         and right["source"] == identity(right_raw) and right["source_sha256"] == identity(right_raw)["sha256"]
         and right["parent"]["sha256"] == COMMON_SHA and right["parent"] == left["parent"]
         and right["complete_parent_inverse"] and right["complete_parent_inverse_identity"] == right["parent"]
         and right["changed_parent_functions"] == list(CHANGED)
         and right["added_functions"] == list(ADDED) and right["unchanged_parent_functions"] == 2439
         and right["complete_original2440_and_every_ancestor_constructor_reexecuted"]
         and right["complete_original2440_admission_equal_without_omitting_fields"]
         and right["original_I64_comparison_math_and_Bool_layout_bodies_unchanged"]
         and right["original_comparison_resource_limit_bytes"] == 24 << 20,
         "complete right2444 source and strict original comparison/math/resource scope")
    for proof in (left, right):
        need(proof["source_only"] and not any(proof[name] for name in
             ("native_built", "native_executed", "actual_Torch_executed",
              "old_image_evidence_transferred", "runtime_qualified")),
             "both source admissions retain their original unexecuted numerical status")
        for path, fact in proof["inputs"].items():
            capture(path, fact)
    repeated_left, repeated_left_proof = left_producer.compose(
        *(Path(left["arguments"][name]) for name in left_producer.ARGUMENTS))
    repeated_right, repeated_right_proof = right_producer.compose(
        *(Path(right["arguments"][name]) for name in right_producer.ARGUMENTS))
    need(repeated_left == left_raw and canonical(repeated_left_proof) == canonical(left)
         and repeated_right == right_raw and canonical(repeated_right_proof) == canonical(right),
         "both whole original source constructors and every complete admission field independently reexecuted")
    common = left["complete_original_acquire2440_source_admission"]
    need(canonical(common) == canonical(right["complete_original_acquire2440_source_admission"])
         and common["schema"] == "heptatorch.nested-options-int32-public-ad-acquire.source.v1"
         and common["status"] == "PASS_COMPLETE2440_PUBLIC_ACQUIRE_SOURCE_INVERSES"
         and common["functions"] == COMMON_FUNCTIONS and common["prefix"] == COMMON_PREFIX
         and common["source"]["sha256"] == COMMON_SHA
         and common["source"] == left["parent"] == right["parent"],
         "one exact common acquire2440 source and the whole identical common admission, including all input paths")
    common_raw, repeated_common = common_producer.compose(
        *(Path(common["arguments"][name]) for name in common_producer.ARGUMENTS))
    need(identity(common_raw) == common["source"] and identity(common_raw)["sha256"] == COMMON_SHA
         and canonical(repeated_common) == canonical(common),
         "complete fixed c335 common source and every ancestor reproduced independently")
    for path, fact in common["inputs"].items():
        capture(path, fact)
    applied_left, applied_left_proof = left_patch.apply(common_raw, identity(common_raw))
    applied_right, applied_right_proof = right_patch.apply(common_raw, identity(common_raw))
    need(applied_left == left_raw
         and canonical(applied_left_proof) == canonical(left["complete_direct_layout_source_admission"])
         and applied_right == right_raw
         and canonical(applied_right_proof) == canonical(right["complete_int32_comparison_source_admission"]),
         "apply both unmodified strict2440 patches only to the complete actual common source")
    for proof, key in ((applied_left_proof, "complete_inputs"), (applied_right_proof, "inputs")):
        for path, fact in proof[key].items():
            capture(path, fact)
    *_, primitives, ssa, calls = common_producer.modules(capture)
    base, left_functions, right_functions = (primitives.functions(raw)
        for raw in (common_raw, left_raw, right_raw))
    need(len(base) == COMMON_FUNCTIONS and len(left_functions) == PARENT_FUNCTIONS
         and len(right_functions) == COMPARISON_FUNCTIONS
         and HEADER + b"".join(base.values()) == common_raw
         and HEADER + b"".join(left_functions.values()) == left_raw
         and HEADER + b"".join(right_functions.values()) == right_raw
         and list(left_functions) == list(base) + list(PARENT_ADDED)
         and list(right_functions) == list(base) + list(ADDED)
         and set(left_functions) - set(base) == set(PARENT_ADDED)
         and set(right_functions) - set(base) == set(ADDED)
         and not set(PARENT_ADDED).intersection(right_functions)
         and not set(ADDED).intersection(left_functions)
         and {name for name in base if base[name] != left_functions[name]} == set(PARENT_CHANGED)
         and {name for name in base if base[name] != right_functions[name]} == set(CHANGED),
         "all complete ordered original functions and exactly disjoint9+1 whole-body deltas and21+4 additions")
    for name in PARENT_CHANGED + CHANGED:
        need(name in base and primitives.abi(base[name]) == primitives.abi(left_functions[name]) ==
             primitives.abi(right_functions[name]), "unchanged complete original callable ABI: " + name)
    after = {name: right_functions[name] if name in CHANGED else body
             for name, body in left_functions.items()}
    after.update({name: right_functions[name] for name in ADDED})
    candidate = HEADER + b"".join(after.values())
    need(len(after) == FUNCTIONS and primitives.functions(candidate) == after
         and list(after) == list(base) + list(PARENT_ADDED) + list(ADDED)
         and {name for name in base if base[name] != after[name]} == set(PARENT_CHANGED + CHANGED)
         and all(after[name] == base[name] for name in base if name not in PARENT_CHANGED + CHANGED)
         and all(after[name] == left_functions[name] for name in PARENT_CHANGED + PARENT_ADDED)
         and all(after[name] == right_functions[name] for name in CHANGED + ADDED),
         "one complete2465 image, all2430 other common bodies and every whole original side delta unchanged")
    left_inverse = dict(after)
    for name in CHANGED:
        left_inverse[name] = left_functions[name]
    for name in ADDED:
        del left_inverse[name]
    left_inverse_raw = HEADER + b"".join(left_inverse.values())
    need(left_inverse_raw == left_raw and primitives.functions(left_inverse_raw) == left_functions,
         "every original2461 source byte restored in order")
    right_inverse = dict(after)
    for name in PARENT_CHANGED:
        right_inverse[name] = right_functions[name]
    for name in PARENT_ADDED:
        del right_inverse[name]
    right_inverse_raw = HEADER + b"".join(right_inverse.values())
    need(right_inverse_raw == right_raw and primitives.functions(right_inverse_raw) == right_functions,
         "every original2444 source byte restored in order")
    common_inverse = dict(after)
    for name in PARENT_CHANGED + CHANGED:
        common_inverse[name] = base[name]
    for name in PARENT_ADDED + ADDED:
        del common_inverse[name]
    common_inverse_raw = HEADER + b"".join(common_inverse.values())
    need(common_inverse_raw == common_raw and identity(common_inverse_raw)["sha256"] == COMMON_SHA,
         "the entire fixed common2440 source restored through the actual combined source")
    for restored_side, source, changed, added in (
        (left_inverse, common_raw, PARENT_CHANGED, PARENT_ADDED),
        (right_inverse, common_raw, CHANGED, ADDED),
    ):
        restored_common = dict(restored_side)
        for name in changed:
            restored_common[name] = base[name]
        for name in added:
            del restored_common[name]
        need(HEADER + b"".join(restored_common.values()) == source,
             "both complete parent inverses independently recover the same exact common source")
    left_ledger = json.loads(capture(CURRENT / "typed_triangle60011_direct_layout_v1/source-edits.json"))
    right_ledger = json.loads(capture(CURRENT / "rankn_int32_compare_v1/source-edits.json"))
    left_source_proof = left["complete_direct_layout_source_admission"]
    right_source_proof = right["complete_int32_comparison_source_admission"]
    need(left_source_proof["complete_function_inverses"] == applied_left_proof["complete_function_inverses"]
         and left_source_proof["complete_parent_clones"] == applied_left_proof["complete_parent_clones"]
         and right_source_proof["whole_original_function_inverses"] ==
             right_ledger["whole_original_derivations"]
         and left_source_proof["native_contract"] == left_ledger["contract"],
         "all actual original native derivation ledgers remain complete")
    retained, explicitly_merged = {}, {}
    for label, side, side_functions, allowed in (
        ("common2440", common, base, set(PARENT_CHANGED + CHANGED)),
        ("direct2461", left, left_functions, set(CHANGED)),
        ("compare2444", right, right_functions, set(PARENT_CHANGED)),
    ):
        kept, adapted = {}, {}
        for name, fact in side["retained_complete_native_roots"].items():
            need(identity(side_functions[name]) == fact, "every side's complete recorded root identity")
            if name in allowed:
                adapted[name] = dict(original=fact, current=identity(after[name]),
                                     preserved_by_complete_other_parent_inverse=True)
            else:
                need(after[name] == side_functions[name], "whole retained root from " + label + ": " + name)
                kept[name] = identity(after[name])
                retained[name] = identity(after[name])
        explicitly_merged[label] = dict(unchanged=kept, changed_through_exact_other_delta=adapted)
    for name, fact in left_source_proof["retained_complete_native_policies"].items():
        need(name not in CHANGED and after[name] == base[name] and identity(after[name]) == fact,
             "all89 exact direct-layer admission/numerical/lifetime policies preserved")
        retained[name] = fact
    comparison_fixed = {}
    for table_name in ("original_fixed_helper_identities", "complete_existing_raw_layout_and_constructor_bodies"):
        for name, fact in right_source_proof[table_name].items():
            expected = {key: fact[key] for key in ("bytes", "sha256")}
            need(name not in PARENT_CHANGED and after[name] == base[name] and identity(after[name]) == expected,
                 "whole original comparison dependency retained: " + name)
            comparison_fixed[name] = identity(after[name])
    original_i64 = {}
    for name, fact in right_source_proof["complete_original_I64_compare"].items():
        expected = {key: fact[key] for key in ("bytes", "sha256")}
        need(identity(base[name]) == expected, "complete original I64 comparison body")
        if name in CHANGED:
            need(name == "rankn_i64_compare_command" and after[name] == right_functions[name],
                 "only the original one-callee comparison dispatcher extension")
            continue
        need(after[name] == base[name], "whole original I64 mathematical/layout/response body retained")
        original_i64[name] = expected
    need(len(original_i64) == 11, "all eleven unchanged I64 comparison bodies and the separately inverted dispatcher")

    imported = {}
    for name, fact in common["complete_Owner_import_body_identities"].items():
        need(after[name] == base[name] and identity(after[name]) == fact
             and left["complete_Owner_import_body_identities"][name] == fact
             and right["complete_Owner_import_body_identities"][name] == fact,
             "every full actual Owner import body and its current ABI are shared by all three sources")
        imported[name] = fact
    need(len(imported) == 19 and primitives.external(after) == primitives.external(base)
         and primitives.external(left_functions) == primitives.external(base)
         and primitives.external(right_functions) == primitives.external(base),
         "all nineteen Owner aggregate imports and the unchanged complete external dependency set")
    owners_raw = capture(CURRENT / "integrated_is_set_to1317_v1/owners.hepta",
                         dict(sha256="eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"))
    owner_proof = left_patch.owner_support(base, after, owners_raw, primitives)
    need(len(owner_proof["definitions"]) == 10
         and owner_proof["aggregate_imports"] == imported
         and owner_proof["whole_transaction_unit_unchanged"]
         and canonical(owner_proof) == canonical(left_source_proof["complete_Owner_support"]),
         "whole original transaction unit, ten complete definitions, nineteen aggregate imports and exact source framing")
    for name, body in after.items():
        ssa.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "all2465 complete callable ABI and SSA checks")
    rng = capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta",
                  dict(sha256="7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"))
    audit = calls.audit(after, calls.functions(rng))
    current_closures = {name: closure(after, (name,), primitives)
                        for name in PARENT_CHANGED + PARENT_ADDED + CHANGED + ADDED}
    outer = closure(after, ("command",), primitives)
    need(set(PARENT_CHANGED + PARENT_ADDED + CHANGED + ADDED) <= set(outer["functions"]),
         "all ten merged roots and all25 private functions reachable from the complete actual outer command")
    dependency_proof = {}
    for label, side_functions, roots, permitted in (
        ("direct2461", left_functions, PARENT_CHANGED + PARENT_ADDED, set(CHANGED)),
        ("compare2444", right_functions, CHANGED + ADDED, set(PARENT_CHANGED)),
    ):
        old = closure(side_functions, roots, primitives)
        current = closure(after, roots, primitives)
        changed_dependencies, unchanged_dependencies = {}, {}
        for name in old["functions"]:
            need(name in after and primitives.abi(side_functions[name]) == primitives.abi(after[name]),
                 "every complete actual original side dependency retains its callable ABI")
            if after[name] != side_functions[name]:
                need(name in permitted, "only the complete explicitly merged other-side delta changes a dependency")
                changed_dependencies[name] = dict(
                    original=identity(side_functions[name]), current=identity(after[name]),
                    abi=primitives.abi(after[name]), entire_original_body_recovered_by_other_parent_inverse=True)
            else:
                unchanged_dependencies[name] = identity(after[name])
        dependency_proof[label] = dict(original_closure=old, current_closure=current,
            unchanged_complete_dependencies=unchanged_dependencies,
            explicit_other_parent_complete_body_changes=changed_dependencies)
    family = {name: sorted(set(primitives.direct(body)) & {"ua_family", "tosgd_family"})
              for name, body in after.items()
              if set(primitives.direct(body)) & {"ua_family", "tosgd_family"}}
    selectors = [name for name, body in after.items()
                 if re.search(rb'const\(\) \{"value":4088\}', body)]
    need(not family and not selectors, "no global session-family selector is reintroduced")
    static = check_sources()
    need(canonical(left_source_proof["complete_frozen_HIA_source_framing"]) ==
             canonical(left["complete_frozen_HIA_source_framing"]) ==
             canonical(static["complete_original2461_source_controls"]["complete_frozen_HIA_source_framing"])
         and owner_proof["complete_source_framing"] ==
             left_source_proof["complete_frozen_HIA_source_framing"]["sources"]["integrated_is_set_to1317_v1/owners.hepta"],
         "complete fixed framing and original strict parser agree across all producer paths")
    for path, fact in static["inputs"].items():
        capture(path, fact)
    historical_key = "atomic_unsupported_noncontiguous_direct_leaf_refusal"
    need(common["required_same_image_tests"][historical_key] is True
         and right["required_same_image_tests"][historical_key] is True
         and historical_key not in left["required_same_image_tests"]
         and left["explicit_current_domain_migration"]["historical_requirement"] == historical_key
         and left["explicit_current_domain_migration"]["historical_value"] is True
         and left["explicit_current_domain_migration"]["original_frozen_refusal_source_and_actual_history_must_remain_unchanged"]
         and left["explicit_current_domain_migration"]["original_four_legal_nonC_direct_leaf_refusals_require_fresh_current_domain_successes"]
         and left["explicit_current_domain_migration"]["current_domain_test_executed"] is False,
         "the one old unsupported-domain requirement is migrated only through the complete explicit2461 policy")
    required = dict(left["required_same_image_tests"])
    for name, value in right["required_same_image_tests"].items():
        if name == historical_key:
            continue
        need(name not in required or canonical(required[name]) == canonical(value),
             "every other full original comparison, lifetime, resource and current-layout obligation retained")
        required[name] = value
    required.update(
        complete_direct2461_and_compare2444_populations_on_one2465_image_required=True,
        complete_common_acquire2440_and_every_ancestor_qualification_not_transferred=True,
        original_3104_unaffected_populations_plus_explicit_current_domain_migration_required=True,
        actual_noncontiguous_direct_only_reference_distinct_from_original192_with_public_views_required=True,
        actual_same_Owner_direct_layout_AD_and_Int32_comparison_both_orders_required=True,
        full_old_I64_2566_and_15396_and_new_Int32_population_required=True,
        original24MiB_comparison_six_allocation_refusals_and_six_same_child_recoveries_required=True,
        all_original20MiB_and128MiB_limits_and_complete_Owner_rollback_required=True,
        no_numerical_qualification_from_either_sibling_transferred=True)
    need(left["original_resource_limits_bytes"] == right["original_resource_limits_bytes"] ==
             [20 << 20, 128 << 20]
         and right["original_comparison_resource_limit_bytes"] == 24 << 20
         and left["no_gradient_Version_reset_or_synthetic_Tensor_identity"]
         and left["original_optimizer_noncontiguous_parameter_domain_not_extended"]
         and left["new_noncontiguous_public_user_view_source_present"] is False,
         "all actual resource limits and the precise direct-only domain remain unchanged")
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every complete original and combined source input remains unchanged")
    return candidate, dict(
        schema="heptatorch.nested-options-int32-public-ad-direct-layout-compare.source.v1",
        status="PASS_COMPLETE2465_DIRECT_LAYOUT_COMPARE_SOURCE_INVERSES",
        functions=FUNCTIONS, prefix=PREFIX, source=identity(candidate),
        source_sha256=identity(candidate)["sha256"],
        arguments={name: str(path) for name, path in paths.items()},
        parent_functions=PARENT_FUNCTIONS, parent=identity(left_raw),
        comparison_functions=COMPARISON_FUNCTIONS, comparison_parent=identity(right_raw),
        common_functions=COMMON_FUNCTIONS, common_parent=identity(common_raw),
        complete_original_direct2461_source_admission=left,
        complete_original_compare2444_source_admission=right,
        complete_original_acquire2440_source_admission=common,
        complete_direct_layout_source_admission=left_source_proof,
        complete_int32_comparison_source_admission=right_source_proof,
        complete_original_both_parents_and_every_ancestor_constructor_reexecuted=True,
        complete_original_admissions_equal_without_omitting_fields=True,
        both_original_strict2440_patch_contracts_unmodified=True,
        complete_parent_inverse=True, complete_parent_inverse_identity=identity(left_inverse_raw),
        complete_comparison_parent_inverse=True, complete_comparison_parent_inverse_identity=identity(right_inverse_raw),
        complete_common_parent_inverse=True, complete_common_parent_inverse_identity=identity(common_inverse_raw),
        complete_common_inverse_through_each_parent=True,
        changed_parent_functions=list(CHANGED), added_functions=list(ADDED),
        unchanged_parent_functions=PARENT_FUNCTIONS - len(CHANGED),
        changed_comparison_parent_functions=list(PARENT_CHANGED),
        added_comparison_parent_functions=list(PARENT_ADDED),
        unchanged_comparison_parent_functions=COMPARISON_FUNCTIONS - len(PARENT_CHANGED),
        changed_common_functions=list(PARENT_CHANGED + CHANGED),
        added_common_functions=list(PARENT_ADDED + ADDED),
        unchanged_common_functions=COMMON_FUNCTIONS - len(PARENT_CHANGED + CHANGED),
        disjoint_nine_plus_one_changes_and_twenty_one_plus_four_additions=True,
        complete_direct_layout_function_inverses=left_source_proof["complete_function_inverses"],
        complete_direct_layout_parent_clones=left_source_proof["complete_parent_clones"],
        complete_comparison_function_inverses=right_source_proof["whole_original_function_inverses"],
        complete_original_backward_regions=left_source_proof["complete_original_backward_regions"],
        complete_frozen_HIA_source_framing=left_source_proof["complete_frozen_HIA_source_framing"],
        retained_complete_native_roots=retained,
        complete_original_recorded_root_disposition=explicitly_merged,
        complete_original_I64_comparison_math_and_layout=original_i64,
        complete_original_comparison_fixed_helpers_and_raw_layout= comparison_fixed,
        complete_Owner_support=owner_proof,
        complete_Owner_import_body_identities=imported,
        complete_native_call_audit=audit, complete_static_preflight=static,
        complete_current_call_closures=current_closures,
        complete_actual_outer_dispatch_closure=outer,
        complete_both_parent_dependency_comparison=dependency_proof,
        complete_original_clone_planner_and_Owner10_19_preserved=True,
        complete_original_user_view_constructor_scatter_and_IEEE_regions_preserved=True,
        original_I64_comparison_math_and_Bool_layout_bodies_unchanged=True,
        original24MiB_comparison_resource_boundary_and_full_population_preserved=True,
        complete_original_F32_Int32_I64_and_explicit_acquire_domains_preserved=True,
        new_noncontiguous_direct_leaf_source_present=True,
        new_noncontiguous_public_user_view_source_present=False,
        original_optimizer_noncontiguous_parameter_domain_not_extended=True,
        no_gradient_Version_reset_or_synthetic_Tensor_identity=True,
        current_first_gradient_Version_depends_on_actual_leaf_layout=True,
        original_resource_limits_bytes=[20 << 20, 128 << 20],
        original_comparison_resource_limit_bytes=24 << 20,
        complete_historical_common_requirements=common["required_same_image_tests"],
        complete_historical_comparison_requirements=right["required_same_image_tests"],
        explicit_current_domain_migration=left["explicit_current_domain_migration"],
        native_contract=left_source_proof["native_contract"],
        native_comparison_contract=right["native_comparison_contract"],
        actual_private_Torch_probe=left_source_proof["actual_private_Torch_probe"],
        required_same_image_tests=required,
        no_session_family_selector=True,
        selector_census=dict(functions=FUNCTIONS, family_callees=family, selector_offset_functions=selectors),
        inputs=inputs, source_only=True, native_built=False, native_executed=False,
        actual_Torch_executed=False, old_image_evidence_transferred=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)


def main():
    need(__debug__, "all complete source assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-sources", action="store_true")
    for name in (*ARGUMENTS, "output"):
        parser.add_argument("--" + name.replace("_", "-"), type=Path)
    args = parser.parse_args()
    if args.check_sources:
        need(all(getattr(args, name) is None for name in (*ARGUMENTS, "output")),
             "static preflight has no native artifact input")
        proof = check_sources()
        print(json.dumps({key: proof[key] for key in
            ("status", "functions", "parent_functions", "comparison_functions", "common_functions")},
            sort_keys=True))
        return
    need(all(getattr(args, name) is not None for name in (*ARGUMENTS, "output")),
         "both complete sibling sources, complete admissions and fresh output required")
    source, proof = compose(*(getattr(args, name) for name in ARGUMENTS))
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(
        json.dumps(proof, sort_keys=True, indent=2, allow_nan=False) + "\n")
    need(read(args.output / "aggregate.hepta") == source,
         "every complete merged native source byte read back")
    print(json.dumps({key: proof[key] for key in ("status", "functions", "source")}, sort_keys=True))


if __name__ == "__main__":
    main()
