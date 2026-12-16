#!/usr/bin/env python3
"""Reconstruct whole2461, keep real raw16 operand geometry, then remove two proven dead blocks."""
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
FUNCTIONS = 2462
PARENT_FUNCTIONS = 2461
PARENT_SOURCE = dict(bytes=7613085, sha256="78e70d3f0b61012d60907f804f0eb89edf9e35b926eebc6f83dd085bf947399f")
PREFIX = "hianestedint32publicaddirectieee"
PARENT_PREFIX = "hianestedint32publicaddirectlayout"
ARGUMENTS = ("parent", "parent_admission")
MATH_CHANGED = ("tdl60011_prepare_direct", "tt60011_backward")
CFG_CHANGED = ("tdl60011_contains", "tdl60011_descriptor_valid")
CHANGED = MATH_CHANGED + CFG_CHANGED
ADDED = ("tdl60011_layout_accumulation_pass",)
MODULES = {
    "nested_options_int32_public_ad_direct_layout_v1/compose.py": {
        "bytes": 27109,
        "sha256": "ce87cd2d5a4ff8c9f9687cd9a40ee346a0262fa6a2e1f367af75b05b282c29d3"
    },
    "typed_triangle60011_direct_cfg_v1/changes.hepta": {
        "bytes": 2140,
        "sha256": "11bec758c241f16c995ba522f79d9c038410b56b891fdb7a3ed198d55234b71b"
    },
    "typed_triangle60011_direct_cfg_v1/source-edits.json": {
        "bytes": 7653,
        "sha256": "550b7508a6091dca8e479421a4c90a9679b0244e8f2225504f8e3db7b159bb92"
    },
    "typed_triangle60011_direct_cfg_v1/patch.py": {
        "bytes": 15950,
        "sha256": "6748297a0e540bd8cd8d00141213d4ae674a0e1d8412fe800be5628fc65a3a21"
    },
    "typed_triangle60011_direct_cfg_v1/README.md": {
        "bytes": 3536,
        "sha256": "4ffa427e66dd9bcbd83ffc14dbc56a827e199f4b1997fd8b55c59019a6437bbe"
    },
    "typed_triangle60011_direct_ieee_v1/patch.py": {
        "bytes": 19445,
        "sha256": "c62b49c5c0166c87e908fc9eb01de5279251f3f38ccc9867307a7c4c4d6b5fe5"
    },
    "typed_triangle60011_direct_ieee_v1/kernels.hepta": {
        "bytes": 4262,
        "sha256": "4e3a675ee76def44940a63a93b6d6a392a0d9e04d731487c4839240ee78a680e"
    },
    "typed_triangle60011_direct_ieee_v1/changes.hepta": {
        "bytes": 10847,
        "sha256": "7bb16e8dfa322eb4ec5f48ae182a63d784b3b5db89f0cb6544157771a5b5e9f0"
    },
    "typed_triangle60011_direct_ieee_v1/source-edits.json": {
        "bytes": 12570,
        "sha256": "1fd73488a8680f7f8b070f9251ef5cbb70433ae9dc10ef435788ca1e1917a174"
    },
    "typed_triangle60011_direct_ieee_v1/README.md": {
        "bytes": 4020,
        "sha256": "a4d82520a361df36af955969ef973028e96b4b00652c7d703ee0fdbba62b0de4"
    }
}


def need(ok, reason):
    if not ok:
        raise ValueError("complete2462 direct IEEE and CFG successor: " + reason)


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
    for relative, fact in MODULES.items():
        capture(CURRENT / relative, fact)
    parent = load(CURRENT / "nested_options_int32_public_ad_direct_layout_v1/compose.py",
                  "direct_ieee2462_entire_frozen_direct2461")
    mathematical = load(CURRENT / "typed_triangle60011_direct_ieee_v1/patch.py",
                        "direct_ieee2462_complete_actual_operand_patch")
    structural = load(CURRENT / "typed_triangle60011_direct_cfg_v1/patch.py",
                      "direct_ieee2462_exact_two_proven_dead_blocks")
    need(parent.FUNCTIONS == PARENT_FUNCTIONS and parent.PREFIX == PARENT_PREFIX
         and parent.ARGUMENTS == ARGUMENTS and parent.HEADER == HEADER
         and mathematical.FUNCTIONS == FUNCTIONS
         and mathematical.PARENT_FUNCTIONS == PARENT_FUNCTIONS
         and mathematical.HEADER == HEADER and tuple(mathematical.CHANGED) == MATH_CHANGED
         and tuple(mathematical.ADDED) == ADDED
         and structural.HEADER == HEADER and tuple(structural.CHANGED) == CFG_CHANGED
         and FUNCTIONS in structural.PARENT_FUNCTIONS and structural.ORIGINAL2461 == PARENT_SOURCE
         and not set(MATH_CHANGED).intersection(CFG_CHANGED),
         "complete frozen parent and two disjoint exact whole-source successor interfaces")
    return parent, mathematical, structural


def modules(capture):
    previous, _, _ = layers(capture)
    return previous.modules(capture)


def check_sources():
    inputs, capture = capturing()
    previous, mathematical, structural = layers(capture)
    original = previous.check_sources()
    mapped = mathematical.check_sources()
    cfg = structural.check_sources()
    need(original["schema"] == "heptatorch.nested-options-int32-public-ad-direct-layout.source-controls.v1"
         and original["status"] == "PASS_COMPLETE2461_DIRECT_LAYOUT_SOURCE_CONTROLS"
         and original["functions"] == PARENT_FUNCTIONS and original["parent_functions"] == 2440
         and original["new_noncontiguous_direct_leaf_source_present"]
         and not original["new_noncontiguous_public_user_view_source_present"]
         and original["all_original_resource_limits_and_unaffected_numerical_populations_required"]
         and original["source_only"] and not original["native_built"]
         and not original["native_executed"] and not original["actual_Torch_executed"]
         and not original["runtime_qualified"],
         "the entire frozen direct2461 source admission remains a historical complete predecessor")
    need(mapped["schema"] == "heptatorch.typed-triangle60011-direct-ieee.source-preflight.v1"
         and mapped["status"] == "PASS_COMPLETE2462_DIRECT_IEEE_SOURCE_INVERSES"
         and mapped["functions"] == FUNCTIONS and mapped["parent_functions"] == PARENT_FUNCTIONS
         and mapped["changed_functions"] == list(MATH_CHANGED)
         and mapped["added_functions"] == list(ADDED)
         and len(mapped["complete_function_inverses"]) == 2
         and len(mapped["complete_original_backward_regions"]) == 3
         and mapped["source_only"] and not mapped["whole_parent_and_call_audit_executed"]
         and not mapped["native_built"] and not mapped["native_executed"]
         and not mapped["runtime_qualified"],
         "two complete mathematical caller inverses and one complete inherited mapped-pass inverse")
    need(cfg["status"] == "PASS_COMPLETE_DIRECT_CFG_SOURCE_AND_ORIGINAL30_INVERSES"
         and cfg["changed_functions"] == list(CFG_CHANGED) and cfg["added_functions"] == []
         and set(cfg["complete_function_inverses"]) == set(CFG_CHANGED)
         and all(row["full_original_inverse"] and row["full_reachable_bytes_unchanged"]
                 for row in cfg["complete_function_inverses"].values())
         and len(cfg["original30_CFG"]) == len(cfg["current30_CFG"]) == 30
         and all(not row["unreachable"] for row in cfg["current30_CFG"].values())
         and cfg["source_only"] and not cfg["native_compiler_executed"]
         and not cfg["runtime_qualified"],
         "the independent structural repair keeps all reachable bytes and the original failed source")
    framing = original["complete_frozen_HIA_source_framing"]
    need(canonical(framing) == canonical(mapped["complete_original2461_source_framing"]) ==
         canonical(cfg["original_source_framing"]),
         "all three independent complete frozen input framing checks agree")
    for proof, key in ((original, "inputs"), (mapped, "complete_inputs"), (cfg, "complete_inputs")):
        for path, fact in proof[key].items():
            capture(path, fact)
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every complete predecessor/current source unchanged")
    return dict(schema="heptatorch.nested-options-int32-public-ad-direct-ieee.source-controls.v1",
        status="PASS_COMPLETE2462_DIRECT_IEEE_SOURCE_CONTROLS",
        functions=FUNCTIONS, parent_functions=PARENT_FUNCTIONS,
        complete_original_direct2461_source_controls=original,
        complete_mapped_operand_source_controls=mapped, complete_CFG_source_controls=cfg,
        complete_frozen_HIA_source_framing=framing,
        changed_parent_functions=list(CHANGED), added_functions=list(ADDED),
        mathematical_changed_functions=list(MATH_CHANGED), structural_changed_functions=list(CFG_CHANGED),
        complete_frozen2461_constructor_and_every_ancestor_still_required=True,
        full_intermediate_mapped2462_and_independent_CFG_inverses_required=True,
        original_complete_first_binding_copy_layout_Version_and_public_domain_preserved=True,
        original_shared_IEEE_pass_body_preserved=True,
        actual_existing_bound_operand_geometry_preserved=True,
        current_full_source_CFG_entry_reachability_still_required=True,
        complete_original_Owner10_19_and_native_resource_limits_preserved=True,
        all_original3104_and_current104_and_resource12_same_image_gates_required=True,
        original16_expected_gradient_rows_require_exact_current_mathematical_migration=True,
        inputs=inputs, source_only=True, native_built=False, native_executed=False,
        actual_Torch_executed=False, runtime_qualified=False,
        old_failed_build_or_numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)


def restore_function(body, edits):
    for edit in reversed(edits):
        before, after, count = edit["before"].encode(), edit["after"].encode(), edit["count"]
        need(before and after and before != after and type(count) is int and count > 0
             and body.count(after) == count, "whole actual function inverse edit cardinality")
        body = body.replace(after, before)
    return body


def compose(parent, parent_admission):
    paths = {name: Path(value).resolve(strict=True)
             for name, value in zip(ARGUMENTS, (parent, parent_admission))}
    inputs, capture = capturing()
    previous, mathematical, structural = layers(capture)
    original = json.loads(capture(paths["parent_admission"]))
    raw = capture(paths["parent"], PARENT_SOURCE)
    need(original["schema"] == "heptatorch.nested-options-int32-public-ad-direct-layout.source.v1"
         and original["status"] == "PASS_COMPLETE2461_DIRECT_LAYOUT_SOURCE_INVERSES"
         and original["functions"] == PARENT_FUNCTIONS and original["prefix"] == PARENT_PREFIX
         and original["source"] == PARENT_SOURCE
         and original["source_sha256"] == PARENT_SOURCE["sha256"]
         and original["parent_functions"] == 2440
         and original["complete_original2440_and_every_ancestor_constructor_reexecuted"]
         and original["complete_original2440_admission_equal_without_omitting_fields"]
         and original["complete_parent_inverse"]
         and original["complete_parent_inverse_identity"] == original["parent"]
         and original["changed_parent_functions"] == list(previous.CHANGED)
         and original["added_functions"] == list(previous.ADDED)
         and original["unchanged_parent_functions"] == 2431
         and len(original["complete_Owner_import_body_identities"]) == 19
         and original["complete_original_clone_planner_and_Owner10_19_preserved"]
         and original["complete_original_F32_Int32_I64_and_explicit_acquire_domains_preserved"]
         and original["new_noncontiguous_direct_leaf_source_present"]
         and not original["new_noncontiguous_public_user_view_source_present"]
         and original["original_resource_limits_bytes"] == [20 << 20, 128 << 20]
         and original["no_gradient_Version_reset_or_synthetic_Tensor_identity"]
         and original["no_session_family_selector"]
         and original["source_only"] and not original["native_built"]
         and not original["native_executed"] and not original["actual_Torch_executed"]
         and not original["old_image_evidence_transferred"] and not original["runtime_qualified"],
         "one exact complete old2461 source and every historical source, domain and resource obligation")
    reconstructed, repeated = previous.compose(
        *(Path(original["arguments"][name]) for name in previous.ARGUMENTS))
    need(reconstructed == raw and canonical(repeated) == canonical(original),
         "reexecute the complete frozen2461 constructor and all its full ancestors without omitting fields")
    for path, fact in original["inputs"].items():
        capture(path, fact)
    mapped, math_proof = mathematical.apply(reconstructed, identity(reconstructed))
    need(math_proof["schema"] == "heptatorch.typed-triangle60011-direct-ieee.source.v1"
         and math_proof["status"] == "PASS_COMPLETE2462_DIRECT_IEEE_PARENT_AND_FUNCTION_INVERSES"
         and math_proof["functions"] == FUNCTIONS and math_proof["parent_functions"] == PARENT_FUNCTIONS
         and math_proof["source"] == identity(mapped) and math_proof["parent"] == identity(raw)
         and math_proof["source_sha256"] == identity(mapped)["sha256"]
         and math_proof["complete_parent_inverse"]
         and math_proof["complete_parent_inverse_identity"] == identity(raw)
         and math_proof["complete_original2461_reconstructed"]
         and canonical(math_proof["complete_original2461_admission"]) ==
             canonical(original["complete_direct_layout_source_admission"])
         and math_proof["changed_parent_functions"] == list(MATH_CHANGED)
         and math_proof["added_functions"] == list(ADDED)
         and math_proof["unchanged_parent_functions"] == 2459
         and math_proof["source_only"] and not math_proof["native_built"]
         and not math_proof["native_executed"] and not math_proof["actual_Torch_executed"]
         and not math_proof["old_numerical_or_resource_qualification_transferred"]
         and not math_proof["runtime_qualified"],
         "complete intermediate mapped2462 and exact old2461 mathematical/source inverses")
    candidate, cfg_proof = structural.apply(mapped, identity(mapped), FUNCTIONS)
    need(cfg_proof["schema"] == "heptatorch.typed-triangle-direct-CFG.source.v1"
         and cfg_proof["status"] == "PASS_EXACT_TWO_DEAD_BLOCKS_AND_WHOLE_PARENT_INVERSE"
         and cfg_proof["functions"] == cfg_proof["parent_functions"] == FUNCTIONS
         and cfg_proof["source"] == identity(candidate)
         and cfg_proof["source_sha256"] == identity(candidate)["sha256"]
         and cfg_proof["parent"] == identity(mapped)
         and cfg_proof["changed_parent_functions"] == list(CFG_CHANGED)
         and cfg_proof["added_functions"] == cfg_proof["removed_functions"] == []
         and cfg_proof["unchanged_parent_functions"] == 2460
         and cfg_proof["complete_parent_inverse"]
         and cfg_proof["complete_parent_inverse_identity"] == identity(mapped)
         and cfg_proof["every_current_block_reachable"]
         and cfg_proof["all_reachable_instruction_bytes_and_callable_ABIs_unchanged"]
         and cfg_proof["entire_call_graph_unchanged"]
         and not cfg_proof["original_frozen2461_source_modified"]
         and not cfg_proof["original_failed_run_reclassified"]
         and not cfg_proof["numerical_and_lifetime_semantics_changed"]
         and not cfg_proof["original_numerical_and_resource_predicates_changed"]
         and cfg_proof["source_only"] and not cfg_proof["native_built"]
         and not cfg_proof["native_executed"] and not cfg_proof["runtime_qualified"],
         "the independently proven two-block structural repair follows the whole mapped image")
    for proof in (math_proof, cfg_proof):
        for path, fact in proof["complete_inputs"].items():
            capture(path, fact)
    *_, primitives, ssa, calls = previous.modules(capture)
    before, middle, after = (primitives.functions(source) for source in (raw, mapped, candidate))
    need(len(before) == PARENT_FUNCTIONS and len(middle) == len(after) == FUNCTIONS
         and HEADER + b"".join(before.values()) == raw
         and HEADER + b"".join(middle.values()) == mapped
         and HEADER + b"".join(after.values()) == candidate
         and list(after) == list(middle) == list(before) + list(ADDED)
         and {name for name in before if before[name] != middle[name]} == set(MATH_CHANGED)
         and {name for name in middle if middle[name] != after[name]} == set(CFG_CHANGED)
         and {name for name in before if before[name] != after[name]} == set(CHANGED)
         and all(before[name] == after[name] for name in before if name not in CHANGED)
         and all(primitives.abi(before[name]) == primitives.abi(after[name]) for name in CHANGED),
         "all2457 untouched whole functions and all4 existing ABIs, with exactly one appended mapped pass")
    math_ledger = json.loads(capture(CURRENT / "typed_triangle60011_direct_ieee_v1/source-edits.json"))
    cfg_ledger = json.loads(capture(CURRENT / "typed_triangle60011_direct_cfg_v1/source-edits.json"))
    independent = {}
    restored_middle = dict(after)
    for row in cfg_ledger["complete_function_inverses"]:
        name = row["name"]
        need(name in CFG_CHANGED and identity(after[name]) == row["after"]
             and identity(middle[name]) == row["before"], "both complete structural inverse endpoints")
        restored_middle[name] = restore_function(after[name], [row["edit"]])
        need(restored_middle[name] == middle[name], "every original structural parent function byte recovered")
        independent[name] = dict(before=identity(before[name]), after=identity(after[name]),
                                 full_actual_function_inverse=True, arithmetic_changed=False)
    middle_inverse = HEADER + b"".join(restored_middle.values())
    need(middle_inverse == mapped and identity(middle_inverse) == cfg_proof["complete_parent_inverse_identity"],
         "complete intermediate mapped image and original function order restored byte for byte")
    restored_parent = dict(restored_middle)
    for row in math_ledger["complete_function_inverses"]:
        name = row["name"]
        need(name in MATH_CHANGED and identity(middle[name]) == row["after"]
             and identity(before[name]) == row["before"], "both complete mathematical inverse endpoints")
        restored_parent[name] = restore_function(restored_middle[name], row["edits"])
        need(restored_parent[name] == before[name], "each entire mathematical caller recovers its actual parent")
        independent[name] = dict(before=identity(before[name]), after=identity(after[name]),
                                 full_actual_function_inverse=True, declared_mathematical_callee_change=True)
    for name in ADDED:
        del restored_parent[name]
    parent_inverse = HEADER + b"".join(restored_parent.values())
    need(parent_inverse == raw and identity(parent_inverse) == PARENT_SOURCE
         and identity(parent_inverse) == math_proof["complete_parent_inverse_identity"]
         and set(independent) == set(CHANGED),
         "the full actual frozen2461 image including both original dead blocks is recovered")
    clone = math_ledger["complete_inherited_pass_inverse"]
    need(restore_function(after[clone["destination"]], clone["edits"]) == before[clone["original"]]
         and after[clone["original"]] == middle[clone["original"]] == before[clone["original"]],
         "the original full IEEE pass stays unchanged and is recovered from the complete mapped pass")
    retained, changed_roots = {}, {}
    for name, fact in original["retained_complete_native_roots"].items():
        need(identity(before[name]) == fact, "all complete original recorded root identities")
        if name in CHANGED:
            changed_roots[name] = dict(before=fact, after=identity(after[name]),
                                      complete_original_body_recovered=True)
        else:
            need(after[name] == before[name], "complete untouched original native root")
            retained[name] = fact
    imported = {}
    for name, fact in original["complete_Owner_import_body_identities"].items():
        need(after[name] == middle[name] == before[name] and identity(after[name]) == fact,
             "all nineteen complete aggregate Owner import bodies unchanged")
        imported[name] = fact
    need(len(imported) == 19 and original["complete_Owner_support"] == math_proof["complete_Owner_support"]
         == cfg_proof["complete_Owner_support"]
         and imported == math_proof["complete_Owner_support"]["aggregate_imports"]
         and primitives.external(before) == primitives.external(middle) == primitives.external(after),
         "all original Owner10/19 policies, entire transaction unit and external runtime ABI remain exact")
    full_cfg = {}
    for name, body in after.items():
        ssa.check_ssa(name, body)
        need(len(primitives.abi(body)["parameters"]) <= 16, "complete callable arity")
        full_cfg[name] = structural.cfg(body)
        need(not full_cfg[name]["unreachable"], "every block is entry-reachable in the actual final image")
    need(full_cfg == cfg_proof["current_full_source_CFG"],
         "the independent full current2462 CFG agrees without omitted functions")
    rng = capture(CURRENT / "integrated_is_set_to1317_v1/rng03.hepta",
                  dict(sha256="7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"))
    call_audit = calls.audit(after, calls.functions(rng))
    need(canonical(call_audit) == canonical(cfg_proof["complete_native_call_audit"]),
         "all final native calls and external declarations independently agree")
    family = {name: sorted(set(primitives.direct(body)) & {"ua_family", "tosgd_family"})
              for name, body in after.items()
              if set(primitives.direct(body)) & {"ua_family", "tosgd_family"}}
    selectors = [name for name, body in after.items()
                 if re.search(rb'const\(\) \{"value":4088\}', body)]
    need(not family and not selectors, "no session-family selector added")
    static = check_sources()
    need(canonical(static["complete_frozen_HIA_source_framing"]) ==
             canonical(original["complete_frozen_HIA_source_framing"])
         and canonical(static["complete_mapped_operand_source_controls"]["complete_original_backward_regions"]) ==
             canonical(math_proof["complete_original_backward_regions"])
         and canonical(static["complete_CFG_source_controls"]) ==
             canonical(cfg_proof["complete_source_preflight"]),
         "complete independent static, actual-parent, original-region and structural preflights agree")
    for path, fact in static["inputs"].items():
        capture(path, fact)
    historical_required = original["required_same_image_tests"]
    required = dict(historical_required)
    for name, value in math_proof["required_same_image_tests"].items():
        need(name not in required or canonical(required[name]) == canonical(value),
             "all unaffected complete historical same-image obligations remain")
        required[name] = value
    required.update(
        complete_new2462_cold_pair_and_every_source_inverse_required=True,
        complete_original3104_graphs_and24832_backwards_on_this_exact_image_required=True,
        complete_current104_graphs_and832_direct_backwards_and1664_phases_required=True,
        all32_exhaustive_raw16_operand_geometry_IEEE_graphs_required=True,
        all8_explicit_old_direct_forward_migration_graphs_required=True,
        remaining16_old_requests_and480_nonc_public_view_atomic_refusals_required=True,
        all12_original_resource_sessions_at20MiB_and128MiB_required=True,
        all_original_raw_Owner_physical_replays_and_changed_gradient_controls_required=True,
        all_original_private_Torch_custody_and_current_source_execution_predicates_required=True,
        corrected_actual_operand_model_and_fresh_full104_reference_required=True,
        original_failed_build_and_failed_model_history_remain_unchanged=True)
    capture(HERE / "compose.py")
    for path, fact in inputs.items():
        need(identity(read(path)) == fact, "every complete frozen and current input unchanged")
    return candidate, dict(
        schema="heptatorch.nested-options-int32-public-ad-direct-ieee.source.v1",
        status="PASS_COMPLETE2462_DIRECT_IEEE_SOURCE_INVERSES",
        functions=FUNCTIONS, prefix=PREFIX, source=identity(candidate),
        source_sha256=identity(candidate)["sha256"],
        arguments={name: str(path) for name, path in paths.items()},
        parent_functions=PARENT_FUNCTIONS, parent=identity(raw),
        complete_original_direct2461_source_admission=original,
        complete_mapped2462_source_before_CFG=identity(mapped),
        complete_mapped_operand_source_admission=math_proof,
        complete_structural_CFG_source_admission=cfg_proof,
        complete_original2461_and_every_ancestor_constructor_reexecuted=True,
        complete_original2461_admission_equal_without_omitting_fields=True,
        complete_parent_inverse=True, complete_parent_inverse_identity=identity(parent_inverse),
        complete_intermediate_mapped_inverse_identity=identity(middle_inverse),
        changed_parent_functions=list(CHANGED), added_functions=list(ADDED),
        unchanged_parent_functions=2457, mathematical_changed_functions=list(MATH_CHANGED),
        structural_changed_functions=list(CFG_CHANGED),
        complete_function_inverses=independent,
        complete_original_mapped_pass_inverse=math_proof["complete_original_pass_inverse"],
        complete_original_backward_regions=math_proof["complete_original_backward_regions"],
        retained_complete_native_roots=retained, explicitly_changed_parent_roots=changed_roots,
        complete_Owner_support=math_proof["complete_Owner_support"],
        complete_Owner_import_body_identities=imported,
        complete_native_call_audit=call_audit, complete_current_CFG=full_cfg,
        every_current_block_reachable=True, structural_call_graph_and_reachable_bytes_unchanged=True,
        complete_static_preflight=static,
        complete_frozen_HIA_source_framing=original["complete_frozen_HIA_source_framing"],
        complete_original_Owner10_19_transaction_unit_and_clone_planner_preserved=True,
        complete_original_first_binding_copy_layout_and_Version_policy_preserved=True,
        complete_original_user_view_constructor_and_scatter_preserved=True,
        original_shared_IEEE_pass_body_preserved=True,
        same_layout_calls_complete_original_IEEE_pass=True,
        actual_existing_bound_operand_geometry_preserved=True,
        mathematical_two_pass_read_Version_capacity_write_single_bump_cleanup_preserved=True,
        complete_original_F32_Int32_I64_and_explicit_acquire_domains_preserved=True,
        no_gradient_Version_reset_or_synthetic_Tensor_identity=True,
        new_noncontiguous_public_user_view_source_present=False,
        no_new_public_domain_beyond_the_complete_original2461=True,
        original_resource_limits_bytes=[20 << 20, 128 << 20],
        complete_historical_parent_requirements=historical_required,
        explicit_current_domain_migration=original["explicit_current_domain_migration"],
        actual_mathematical_migration=math_ledger["actual_causal_observation"],
        original16_expected_gradient_rows_require_exact_current_mathematical_migration=True,
        old2461_dead_blocks_preserved_only_in_complete_intermediate_and_inverse=True,
        no_session_family_selector=True,
        selector_census=dict(functions=FUNCTIONS, family_callees=family, selector_offset_functions=selectors),
        native_contract=math_proof["native_contract"],
        original_direct_layout_native_contract=original["native_contract"],
        required_same_image_tests=required, inputs=inputs,
        source_only=True, native_built=False, native_executed=False, actual_Torch_executed=False,
        old_failed_build_or_numerical_qualification_transferred=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)


def main():
    need(__debug__, "complete source assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-sources", action="store_true")
    for name in (*ARGUMENTS, "output"):
        parser.add_argument("--" + name.replace("_", "-"), type=Path)
    args = parser.parse_args()
    if args.check_sources:
        need(all(getattr(args, name) is None for name in (*ARGUMENTS, "output")),
             "static preflight has no runtime input")
        proof = check_sources()
        print(json.dumps({key: proof[key] for key in
              ("status", "functions", "parent_functions")}, sort_keys=True))
        return
    need(all(getattr(args, name) is not None for name in (*ARGUMENTS, "output")),
         "complete receiving source, admission and output required")
    source, proof = compose(args.parent, args.parent_admission)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(
        json.dumps(proof, sort_keys=True, indent=2, allow_nan=False) + "\n")
    need(read(args.output / "aggregate.hepta") == source, "every emitted native source byte read back")
    print(json.dumps({key: proof[key] for key in ("status", "functions", "source")}, sort_keys=True))


if __name__ == "__main__":
    main()
