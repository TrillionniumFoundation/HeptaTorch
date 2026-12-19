"""Execute and bind complete current3777 literal admission, frozen63 emission and original check-only."""
import hashlib
import json
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parent
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "96c205a4f429e899aaa443382268402545cab978417b2686e16abcc0a4d70465":
    raise ValueError("whole fixed local common module changed")
common = types.ModuleType("main3777_complete_common")
common.__file__ = str(_common_path)
exec(compile(_common_raw, str(_common_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
if _common_path.read_bytes() != _common_raw:
    raise ValueError("common source changed during import")
need, identity, read, decode, save = common.need, common.identity, common.read, common.decode, common.save

ORIGINAL_COLD = "tools/current_runtime/scoped_main_typed_triangle_cold_v1/cold.py"
SUPERVISOR = "tests/current_runtime_process.py"
SOURCE_FIELDS = ("functions", "blocks", "instructions", "units_planned",
                 "complete_core_bodies_matched", "global_exports", "module_dependencies", "source_sha256")


def originals(inputs, base, contract):
    old = inputs.module(base / ORIGINAL_COLD, "main3777_unchanged_original_cold_checks",
                        contract["base_inputs"][ORIGINAL_COLD])
    supervisor = inputs.module(base / SUPERVISOR, "main3777_unchanged_process_supervisor",
                               contract["base_inputs"][SUPERVISOR])
    return old, supervisor


def fixed_plan(inputs, contract):
    path = contract["source_plan_path"]
    raw = inputs.read(common.relative(common.ROOT, path), contract["repository_inputs"][path])
    plan = decode(raw)
    need(plan["schema"] == "heptatorch.main-ordinary.complete-grouping-emission.v1"
         and plan["source"] == common.SOURCE and plan["complete_function_count"] == 3777
         and plan["units_planned"] == 63 and plan["total_native_defined_functions"] == 3805
         and plan["global_exports"] == 3788 and plan["all_core_bodies_matched"] is True
         and plan["whole_original_support_units_unchanged"] is True
         and plan["unchanged_original_builder_limits"] == contract["source_partition_limits"]
         and plan["unchanged_original_packing_limits"] == contract["source_packing_limits"]
         and plan["complete_import_declarations_checked"] == 5513
         and plan["total_call_sites"] == 42252,
         "fixed complete3777 current63-object source-only plan")
    need(plan["source_call_prediction"]["all_calls"] == 42252
         and plan["source_call_prediction"]["external_calls"] == 38028
         and plan["source_call_prediction"]["original_strict_threshold"] == 32768
         and plan["source_call_prediction"]["original_global_prediction_accepted"] is False
         and plan["source_call_prediction"]["actual_ELF_relocation_rows_received"] is False,
         "all original call occurrences and preserved old global prediction refusal")
    return plan


def check_partition(directory, contract, proof, candidate):
    inputs = common.Inputs()
    plan = fixed_plan(inputs, contract)
    source = inputs.read(candidate, common.SOURCE)
    need(inputs.read(directory / "runtime.hepta", common.SOURCE) == source,
         "complete actual runtime bytes retained in every independent partition")
    manifest_raw = inputs.read(directory / "manifest.json", plan["manifest_identity"])
    need(manifest_raw == plan["manifest_raw"].encode("ascii") and decode(manifest_raw) == plan["manifest"],
         "whole original-format manifest equals complete frozen plan")
    partition_raw = inputs.read(directory / "partition.json")
    partition = decode(partition_raw)
    need(partition["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
         and partition["functions"] == partition["complete_core_bodies_matched"] == 3777
         and partition["units_planned"] == 63 and partition["global_exports"] == 3788
         and partition["source_sha256"] == common.SOURCE["sha256"]
         and partition["module_dependencies"] == plan["module_dependencies"]
         and partition["compiler_executed"] is False and partition["runtime_executed"] is False,
         "whole original body/import/provider/module-DAG acceptance")
    need(partition["frozen_complete_plan"] == contract["repository_inputs"][contract["source_plan_path"]]
         and partition["all_frozen_unit_identities_and_ABIs_reparsed"] is True
         and partition["complete_source_call_sites"] == 42252
         and partition["predicted_external_source_call_sites"] == 38028
         and partition["original_global_prediction_accepted"] is False
         and partition["streamed_linker_native_qualification"] == "HOLD"
         and partition["actual_ELF_relocation_rows_received"] is False,
         "complete original-budget63-unit emission; no inferred native result")
    wanted = proof["complete_partition"]["current"]["complete_original_source_check"]
    need({key: partition[key] for key in SOURCE_FIELDS} == wanted,
         "all admitted complete current3777 source fields")
    need(len(plan["unit_roster"]) == len(plan["manifest"]["units"]) == 63,
         "every original support and every complete core module")
    for row in plan["unit_roster"]:
        raw = inputs.read(common.relative(directory, row["path"]), row["source"])
        original_path = contract["source_namespace"] + "/" + row["path"]
        need(raw == inputs.read(common.relative(common.ROOT, original_path),
                                contract["repository_inputs"][original_path]),
             "whole generated unit equals independently emitted and frozen source: " + row["name"])
    return dict(manifest=identity(manifest_raw), partition=identity(partition_raw), complete_files=inputs.finish())


def complete_report(inputs, directory, name, expected=None):
    path = common.relative(directory, name)
    raw = inputs.read(path, expected)
    raw.decode("utf-8", errors="strict")
    index_raw = inputs.read(path.with_name(path.name + ".parts.json"))
    index = decode(index_raw)
    need(index["schema"] == "heptatorch.main3727-saved6.complete-report-parts.v1"
         and index["whole_path"] == path.name and index["whole"] == identity(raw)
         and index["maximum_part_bytes"] == 900000 and index["full_report_preserved"] is True
         and isinstance(index["parts"], list) and index["parts"],
         "complete fixed report and nonempty ordered lossless UTF8 index")
    pieces, offset = [], 0
    for ordinal, row in enumerate(index["parts"]):
        need(type(row["ordinal"]) is int and row["ordinal"] == ordinal
             and type(row["offset"]) is int and row["offset"] == offset
             and type(row["bytes"]) is int and 0 < row["bytes"] <= 900000
             and row["path"] == path.name + ".part-" + str(ordinal).zfill(3) + ".json",
             "exact contiguous report part range and canonical filename")
        piece = inputs.read(path.with_name(row["path"]),
                            dict(bytes=row["bytes"], sha256=row["sha256"]))
        piece.decode("utf-8", errors="strict")
        need(raw[offset:offset + len(piece)] == piece, "part equals its entire original byte range")
        pieces.append(piece)
        offset += len(piece)
    need(offset == len(raw) and b"".join(pieces) == raw, "all original report bytes recovered once")
    return raw, decode(raw), dict(index=identity(index_raw), complete_index=index)


def ancestor_fixed_plan(inputs, contract):
    path = contract["source_plan_path"]
    raw = inputs.read(common.relative(common.ROOT, path), contract["repository_inputs"][path])
    plan = decode(raw)
    need(plan["schema"] == "heptatorch.main-ordinary.complete-grouping-emission.v1"
         and plan["source"] == contract["candidate"] and plan["complete_function_count"] == 3777
         and plan["units_planned"] == 63 and plan["total_native_defined_functions"] == 3805
         and plan["global_exports"] == 3788 and plan["all_core_bodies_matched"] is True
         and plan["whole_original_support_units_unchanged"] is True
         and plan["unchanged_original_builder_limits"] == contract["source_partition_limits"]
         and plan["unchanged_original_packing_limits"] == contract["source_packing_limits"]
         and plan["complete_import_declarations_checked"] == 5513
         and plan["total_call_sites"] == 42250,
         "fixed complete3777 current63-object source-only plan")
    need(plan["source_call_prediction"]["all_calls"] == 42250
         and plan["source_call_prediction"]["external_calls"] == 38026
         and plan["source_call_prediction"]["original_strict_threshold"] == 32768
         and plan["source_call_prediction"]["original_global_prediction_accepted"] is False
         and plan["source_call_prediction"]["actual_ELF_relocation_rows_received"] is False,
         "all original call occurrences and preserved old global prediction refusal")
    return plan


def ancestor_composition_binding(inputs, admission, contract, plan, literal):
    path = contract["core_composition_lock_path"]
    lock = decode(inputs.read(common.relative(common.ROOT, path),
                              contract["repository_inputs"][path]))
    facts_path = contract["facts_path"]
    facts = decode(inputs.read(common.relative(common.ROOT, facts_path),
                               contract["repository_inputs"][facts_path]))
    need(lock["candidate"] == contract["candidate"] and lock["Owner"] == contract["Owner_source"]
         and lock["main"]["source"] == contract["composition_parents"]["main"]
         and lock["donor"]["source"] == contract["composition_parents"]["donor"]
         and lock["functions"] == 3777 and lock["expected_changed"] == 8
         and lock["expected_added"] == 50 and len(lock["main_added_names"]) == 348,
         "complete exact composition lock and both fixed parent identities")
    raw, report, parts = complete_report(inputs, admission / "literal/ancestor", "composition.json",
                                         literal["complete_composition_report"])
    need(literal["complete_composition_report_path"] == "composition.json"
         and literal["complete_composition_parts"] == parts["complete_index"]
         and literal["actual_two_parent_composition_executed"] is True
         and literal["all348_main_added_bodies_unchanged"] is True
         and literal["all3727_main_ABIs_unchanged"] is True
         and literal["complete_plan"] == contract["repository_inputs"][contract["source_plan_path"]]
         and literal["complete_preparation_lock"] ==
             contract["repository_inputs"][contract["source_preparation_lock_path"]],
         "complete real two-parent admission links to all original report bytes and fixed preparation")
    need(report["schema"] == "heptatorch.main3727-saved6.python-source-composition.v1"
         and report["status"] == "PASS_EXACT_LITERAL_HIA_SOURCE_COMPOSITION_ONLY"
         and report["main_source"] == lock["main"]["source"] and report["donor_source"] == lock["donor"]["source"]
         and report["source"] == contract["candidate"] and report["Owner_source"] == contract["Owner_source"]
         and report["rng_source"] == contract["RNG_source"]
         and report["functions"] == 3777 and report["original_functions"] == 3727
         and all(report[key] is True for key in ("whole_global_forward", "whole_global_inverse",
             "whole_coordinate_inverse", "all348_main_added_bodies_unchanged", "all3727_main_ABIs_unchanged"))
         and all(report[key] is False for key in
                 ("runtime_qualified", "native_executed", "HIA_VM_executed", "Torch_executed"))
         and report["qualification"] == "HOLD",
         "whole actual source composition, independent full inverses and unchanged source-only scope")
    need(report["added"] == [row["name"] for row in lock["added"]]
         and report["changed"] == [row["name"] for row in lock["complete_replacement_ledger"]]
         and report["complete63_scope_mapping"] == lock["complete_original63_mapping"]
         and report["complete60_missing_resolution"] == lock["complete_missing60_resolution"]
         and report["complete24_existing_original_aliases"] == lock["complete24_original_body_aliases"]
         and report["hosted_complete_composition_report"] == lock["complete_composition_report"]
         and report["hosted_full_ABI_CFG_call_review"] == lock["complete_source_review"],
         "all fifty complete additions, eight dispatch edits and exact old-domain resolution records")
    current = {row["name"]: row["body"] for row in facts["core"]}
    changes = {row["name"]: row for row in lock["complete_replacement_ledger"]}
    need(len(current) == len(facts["core"]) == 3777
         and len(changes) == 8 and len(report["complete_body_checks"]) == 3727
         and [row["name"] for row in report["complete_body_checks"]] ==
             [row["name"] for row in facts["core"][:3727]],
         "every old main body once in its unchanged source order")
    by_name = {}
    for row in report["complete_body_checks"]:
        name = row["name"]
        need(name not in by_name and row["candidate"] == current[name]
             and row["unchanged"] is (name not in changes), "complete current body and exact decision")
        if name in changes:
            need(row["original"] == identity(changes[name]["old_body"].encode("ascii"))
                 and row["candidate"] == identity(changes[name]["new_body"].encode("ascii")),
                 "whole explicitly changed dispatch body in both directions")
        else:
            need(row["original"] == row["candidate"], "all other original main bodies unchanged")
        by_name[name] = row
    need(all(by_name[name]["unchanged"] is True for name in lock["main_added_names"])
         and len(set(report["added"])) == 50
         and set(report["added"]) == set(current) - set(by_name)
         and len(plan["unit_roster"]) == 63,
         "all348 main-added features preserved and exact added-function population")
    for row in lock["added"]:
        need(current[row["name"]] == row["derived"], "whole independently emitted added provider")
    return dict(complete_report=identity(raw), complete_result=report, complete_report_parts=parts)


def ancestor_binding(inputs, admission, current_contract):
    path = current_contract["ancestor_native_contract_path"]
    contract = decode(inputs.read(common.relative(common.ROOT, path), current_contract["repository_inputs"][path]))
    need(contract["candidate"] == current_contract["parent_source"], "entire immutable ancestor native contract")
    plan = ancestor_fixed_plan(inputs, contract)
    inputs.read(admission / "literal/ancestor/aggregate.hepta", contract["candidate"])
    literal_raw, literal, literal_parts = complete_report(inputs, admission / "literal/ancestor", "source-admission.json")
    composition = ancestor_composition_binding(inputs, admission, contract, plan, literal)
    need(literal["schema"] == "heptatorch.main3777.complete-literal-source-admission.v1"
         and literal["status"] == "PASS_COMPLETE_MAIN3777_LITERAL_SOURCE_ADMISSION_ONLY"
         and literal["source"] == contract["candidate"] and literal["functions"] == 3777
         and literal["blocks"] == 40065 and literal["instructions"] == 171456
         and literal["published_literal_parts_equal"] is True
         and literal["complete_original_body_facts_equal"] is True
         and literal["complete_original_facts"] == contract["repository_inputs"][contract["facts_path"]]
         and literal["complete_rebuilt_facts"] == plan["complete_grouping"]["complete_facts_identity"],
         "complete current literal source and independently rebuilt body/ABI/call facts")
    need(literal["original_block_checker_executed"] is True
         and literal["original_ssa_slot_checker_executed"] is True
         and literal["original_ssa_slot_limit"] == 2047
         and literal["original_call_DAG_and_arity_checked"] is True
         and literal["exact_external_interfaces"] == contract["exact_external_interfaces"],
         "all original block, SSA and whole call/arity gates")
    core_names = plan["whole_original_topological_function_order"]
    need(set(literal["complete_core_highest_ssa_slots"]) == set(core_names)
         and len(core_names) == 3777
         and all(isinstance(value, int) and 0 <= value <= 2047
                 for value in literal["complete_core_highest_ssa_slots"].values()),
         "every core function independently checked at original SSA capacity")
    supports = {row["name"]: row for row in plan["unit_roster"] if row["name"] in ("rng03", "owners")}
    for name, row in supports.items():
        need(set(literal["complete_support_highest_ssa_slots"][name]) ==
             set(row["complete_defined_function_order"])
             and all(isinstance(value, int) and 0 <= value <= 2047
                     for value in literal["complete_support_highest_ssa_slots"][name].values())
             and literal["complete_support_import_ABIs"][name] == row["imports"],
             "whole original support structure, SSA and exact imports: " + name)
    need(set(supports) == set(literal["complete_support_highest_ssa_slots"]) ==
         set(literal["complete_support_import_ABIs"]) == {"rng03", "owners"}
         and literal["Owner_source"] == contract["Owner_source"]
         and literal["RNG_source"] == contract["RNG_source"]
         and len(literal["complete_support_import_ABIs"]["owners"]) == 21
         and {"retainedfreed57_v1_prepare", "saved6prefix_v1_prepare"}.issubset(
             literal["complete_support_import_ABIs"]["owners"])
         and literal["independent_support_definitions"] == 28
         and literal["unique_global_exports"] == 3788
         and literal["old_global_prediction_accepted"] is False
         and literal["Python_executed"] is True and literal["all_inputs_unchanged"] is True
         and all(literal[key] is False for key in
                 ("HIA_VM_executed", "native_executed", "Torch_executed", "runtime_qualified")),
         "exact current26483 Owner and all source-only outcome boundaries")
    return dict(admission=identity(literal_raw), complete_admission=literal,
                complete_admission_parts=literal_parts, composition=composition)


def composition_binding(inputs, admission, contract, plan, literal):
    ancestor = ancestor_binding(inputs, admission, contract)
    cfg_path = contract["source_composition_contract_path"]
    cfg = decode(inputs.read(common.relative(common.ROOT, cfg_path), contract["repository_inputs"][cfg_path]))
    facts = decode(inputs.read(common.relative(common.ROOT, contract["facts_path"]),
                               contract["repository_inputs"][contract["facts_path"]]))
    need(cfg["source"] == common.SOURCE and cfg["parent_source"] == contract["parent_source"]
         and cfg["functions"] == 3777 and cfg["units"] == 63 and cfg["unchanged_functions"] == 3775
         and cfg["changed_functions"] == ["owned_adam_element", "owned_amsgrad_element4"]
         and cfg["Owner_source"] == contract["Owner_source"]
         and cfg["current_unit_group38"] == plan["unit_roster"][39],
         "whole fixed two-body source contract and unchanged complete Owner")
    raw, report, parts = complete_report(inputs, admission / "literal/source", "composition.json",
                                         literal["complete_composition_report"])
    hosted_raw = inputs.read(common.relative(common.ROOT, cfg["complete_composition_report"]["path"]),
                             {key: cfg["complete_composition_report"][key] for key in ("bytes", "sha256")})
    hosted = decode(hosted_raw)
    patch_raw = inputs.read(admission / "literal/focused-patch.json", literal["complete_focused_patch_report"])
    patch = decode(patch_raw)
    need(literal["complete_composition_parts"] == parts["complete_index"]
         and literal["complete_hosted_composition_report"] == identity(hosted_raw)
         and literal["complete_ancestor_admission"] == ancestor["admission"]
         and literal["complete_ancestor_composition"] == ancestor["composition"]["complete_report"],
         "all complete actual successor, ancestor, focused and hosted reports are linked")
    need(report["schema"] == "heptatorch.main3777-adam-order.python-composition.v1"
         and report["status"] == "PASS_EXACT_TWO_BODY_CPYTHON_COMPOSITION_ONLY"
         and report["source"] == common.SOURCE and report["parent_source"] == contract["parent_source"]
         and report["functions"] == 3777 and report["unchanged_functions"] == 3775
         and report["changed_functions"] == cfg["changed_functions"]
         and all(report[key] is True for key in
                 ("whole_runtime_global_inverse", "whole_runtime_coordinate_inverse",
                  "whole_unit_global_inverse", "whole_unit_coordinate_inverse",
                  "complete_original_ABIs_unchanged", "complete_original_order_unchanged",
                  "complete_original_topological_order_unchanged", "Python_executed"))
         and report["native_executed"] is False and report["Torch_executed"] is False
         and report["qualification"] == "HOLD",
         "whole executed source and unit inverses retain the source-only boundary")
    parent_plan_path = contract["ancestor_plan_path"]
    parent_plan = decode(inputs.read(common.relative(common.ROOT, parent_plan_path),
                                     contract["repository_inputs"][parent_plan_path]))
    need(parent_plan["source"] == contract["parent_source"]
         and len(plan["unit_roster"]) == len(parent_plan["unit_roster"]) == 63
         and cfg["changed_unit"] == cfg["original_unit_group38"]["name"] ==
             cfg["current_unit_group38"]["name"] == "main_saved6_3777_v1_38"
         and cfg["original_unit_group38"] == parent_plan["unit_roster"][39]
         and [ordinal for ordinal, (previous, current) in enumerate(
             zip(parent_plan["unit_roster"], plan["unit_roster"])) if previous != current] == [39],
         "complete fixed parent/current63 ABI records differ only at original ordinal39")
    expected_units = [dict(name=row["name"], path=row["path"], source=row["source"], changed=ordinal == 39)
                      for ordinal, row in enumerate(plan["unit_roster"])]
    need(report["complete_body_checks"] == hosted["complete_body_checks"]
         and report["complete_unit_roster"] == hosted["complete_unit_roster"] == expected_units
         and report["complete_topological_function_order"] == plan["whole_original_topological_function_order"]
         and report["complete_hosted_composition_report"] == identity(hosted_raw)
         and hosted["source"] == common.SOURCE and hosted["parent"] == contract["parent_source"]
         and hosted["whole_runtime_inverse"] is True and hosted["whole_unit_inverse"] is True,
         "every complete source and unit row agrees with the independently published whole composition")
    by_name = {row["name"]: row for row in report["complete_body_checks"]}
    current = {row["name"]: row["body"] for row in facts["core"]}
    need(len(by_name) == len(report["complete_body_checks"]) == len(current) == len(facts["core"]) == 3777
         and list(by_name) == list(current), "all3777 current bodies in exact original order")
    for ordinal, (name, row) in enumerate(by_name.items()):
        changed = name in cfg["changed_functions"]
        need(row["ordinal"] == ordinal and row["candidate"] == current[name]
             and row["changed"] is changed and row["complete_equal"] is (not changed),
             "whole current body and exact two-body change decision: " + name)
        if changed:
            old = inputs.read(common.relative(common.ROOT, contract["patch_namespace"] + "/original/" + name + ".hepta"))
            new = inputs.read(common.relative(common.ROOT, contract["patch_namespace"] + "/changed/" + name + ".hepta"))
            need(row["original"] == identity(old) and row["candidate"] == identity(new),
                 "entire original and changed scalar body: " + name)
        else:
            need(row["original"] == row["candidate"], "all3775 other bodies unchanged: " + name)
    patch_contract = decode(inputs.read(common.relative(common.ROOT, contract["patch_namespace"] + "/contract.json")))
    need(patch["schema"] == "heptatorch.adam-addcdiv-order3700.patch-source.v1"
         and patch["status"] == "PASS_FOCUSED_REVERSIBLE_PATCH_ONLY"
         and patch["parent"] == patch_contract["parent"] and patch["functions"] == 3700
         and patch["changed_functions"] == cfg["changed_functions"] and patch["added_functions"] == []
         and patch["source_inputs"] == {
             row["path"].split("/patch/", 1)[1]: {key: row[key] for key in ("bytes", "sha256")}
             for row in cfg["original_patch_inputs"]}
         and patch["all_inputs_unchanged"] is True
         and len(patch["negative_controls"]) == 4
         and [row["name"] for row in patch["negative_controls"]] ==
             [name + "/" + label for name in cfg["changed_functions"]
              for label in ("restored_old_tail", "changed_denominator")]
         and all(row["status"] == "REJECTED" and isinstance(row["error"], str) and row["error"]
                 for row in patch["negative_controls"]),
         "all original nine patch inputs and all four actual original negative controls")
    need(patch["complete_common3700_source_producer_executed"] is False
         and patch["complete_common3700_inverse_required"] is True
         and patch["original_all17_ancestor_gates_required"] is True
         and patch["original_global_patch_capacity"] == 32768
         and patch["expected_external_call_delta"] == 2
         and patch["original_powuf_moment_denominator_bodies_preserved_by_complete_inverse"] is True
         and all(patch[key] is False for key in ("Torch_executed", "native_compilation_executed",
                                                "numerical_qualification_granted", "full_PyTorch_rewrite_complete")),
         "original historical patch scope and all numerical qualification boundaries preserved")
    return dict(complete_report=identity(raw), complete_result=report, complete_report_parts=parts,
                complete_ancestor=ancestor, complete_focused_patch=patch,
                complete_hosted_report=identity(hosted_raw))


def bind(admission, base, contract):
    inputs = common.bind_inputs(base, contract)
    plan = fixed_plan(inputs, contract)
    source = inputs.read(admission / "complete-source/composed.hepta", common.SOURCE)
    literal_root = admission / "literal/source"
    need(inputs.read(literal_root / "aggregate.hepta", common.SOURCE) == source,
         "whole current source composition is the actual native candidate")
    literal_raw, literal, literal_parts = complete_report(inputs, literal_root, "source-admission.json")
    composition = composition_binding(inputs, admission, contract, plan, literal)
    frozen_facts_raw = inputs.read(common.relative(common.ROOT, contract["facts_path"]),
                                  contract["repository_inputs"][contract["facts_path"]])
    rebuilt_facts_raw = (json.dumps(decode(frozen_facts_raw), indent=2, sort_keys=True,
                                   allow_nan=False) + "\n").encode()
    need(literal["schema"] == "heptatorch.main3777-adam-order.complete-source-admission.v1"
         and literal["status"] == "PASS_COMPLETE_MAIN3777_ADAM_ORDER_SOURCE_ADMISSION_ONLY"
         and literal["source"] == common.SOURCE and literal["parent_source"] == contract["parent_source"]
         and (literal["functions"], literal["blocks"], literal["instructions"]) == (3777, 40065, 171458)
         and literal["source_contract"] == contract["repository_inputs"][contract["source_composition_contract_path"]]
         and literal["source_index"] == contract["repository_inputs"][contract["source_index_path"]]
         and literal["complete_original_plan"] == contract["repository_inputs"][contract["ancestor_plan_path"]]
         and literal["complete_frozen_facts"] == contract["repository_inputs"][contract["facts_path"]]
         and literal["complete_frozen_facts"] == plan["complete_grouping"]["complete_facts_identity"]
         and literal["complete_rebuilt_facts"] == identity(rebuilt_facts_raw),
         "complete current literal admission and every original body/ABI/call fact")
    need(all(literal[key] is True for key in
             ("original_ancestor_prepare_executed", "original_patch_checker_executed",
              "all3775_unmodified_bodies_equal", "all3777_ABIs_unchanged", "published_literal_parts_equal",
              "complete_original_body_facts_equal", "original_block_checker_executed",
              "original_ssa_slot_checker_executed", "original_call_DAG_and_arity_checked",
              "all63_original_source_checks_executed", "all_inputs_unchanged", "Python_executed"))
         and literal["actual_original_patch_controls"] == 4
         and literal["unchanged_complete_unit_count"] == 62
         and literal["original_ssa_slot_limit"] == 2047
         and literal["exact_external_interfaces"] == contract["exact_external_interfaces"]
         and literal["original_builder_limits"] == contract["source_partition_limits"]
         and literal["original_packing_limits"] == contract["source_packing_limits"],
         "all original ancestor, focused source, exact63-unit and SSA gates")
    core_names = plan["whole_original_topological_function_order"]
    need(set(literal["complete_core_highest_ssa_slots"]) == set(core_names) and len(core_names) == 3777
         and all(type(value) is int and 0 <= value <= 2047
                 for value in literal["complete_core_highest_ssa_slots"].values()),
         "each full current core body independently checked at original SSA capacity")
    supports = {row["name"]: row for row in plan["unit_roster"] if row["name"] in ("rng03", "owners")}
    for name, row in supports.items():
        need(set(literal["complete_support_highest_ssa_slots"][name]) ==
             set(row["complete_defined_function_order"])
             and all(type(value) is int and 0 <= value <= 2047
                     for value in literal["complete_support_highest_ssa_slots"][name].values())
             and literal["complete_support_import_ABIs"][name] == row["imports"],
             "every complete original support body and ABI: " + name)
    need(set(supports) == set(literal["complete_support_highest_ssa_slots"]) ==
         set(literal["complete_support_import_ABIs"]) == {"rng03", "owners"}
         and literal["Owner_source"] == contract["Owner_source"] and literal["RNG_source"] == contract["RNG_source"]
         and len(literal["complete_support_import_ABIs"]["owners"]) == 21
         and {"retainedfreed57_v1_prepare", "saved6prefix_v1_prepare"}.issubset(
             literal["complete_support_import_ABIs"]["owners"])
         and literal["independent_support_definitions"] == 28 and literal["unique_global_exports"] == 3788
         and literal["complete_source_call_sites"] == 42252
         and literal["predicted_external_source_call_sites"] == 38028
         and literal["old_global_prediction_accepted"] is False
         and literal["actual_new_native_image"] is None and literal["qualification"] == "HOLD"
         and all(literal[key] is False for key in
                 ("actual_ELF_relocation_rows_received", "HIA_VM_executed", "compiler_executed",
                  "linker_executed", "native_executed", "Torch_executed", "runtime_qualified")),
         "entire unchanged Owner and distinct new source/runtime qualification")
    literal_manifest = inputs.read(literal_root / "manifest.json", contract["literal_manifest"])
    need(decode(literal_manifest) == plan["manifest"]
         and literal_manifest == inputs.read(common.relative(common.ROOT, contract["literal_manifest_path"]),
                                             contract["literal_manifest"])
         and plan["manifest_raw"].encode("ascii") ==
             (json.dumps(plan["manifest"], sort_keys=True, indent=2, allow_nan=False) + "\n").encode("ascii"),
         "unchanged published literal manifest and explicit original-builder canonical serialization")
    literal_partition_raw, literal_partition, literal_partition_parts = complete_report(
        inputs, literal_root, "partition.json", literal["complete_partition_report"])
    need(literal["complete_partition_parts"] == literal_partition_parts["complete_index"]
         and literal_partition["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
         and literal_partition["complete_unit_roster"] == plan["unit_roster"]
         and literal_partition["all_frozen_unit_identities_and_ABIs_reparsed"] is True
         and literal_partition["unchanged_unit_count"] == 62 and literal_partition["changed_unit_count"] == 1
         and literal_partition["original_fixed_groups_unchanged"] is True
         and literal_partition["complete_source_call_sites"] == 42252
         and literal_partition["predicted_external_source_call_sites"] == 38028
         and literal_partition["actual_native_image"] is None,
         "all exact source-producer unit records preserved before independent partition")
    partition_raw = inputs.read(admission / "frozen63/partition.json")
    partition = decode(partition_raw)
    source_fields = {key: partition[key] for key in SOURCE_FIELDS}
    need({key: literal_partition[key] for key in SOURCE_FIELDS} == source_fields,
         "full original source checks agree between literal producer and independent partition")
    independent_raw = inputs.read(admission / "independent-source/build.json")
    independent = decode(independent_raw)
    need(independent["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
         and independent["limits"] == contract["source_partition_limits"]
         and independent["profile"] == contract["partition_name"]
         and independent["compiler_sha256"] == contract["source_checker_tools"]["compiler_sha256"]
         and independent["linker_sha256"] == contract["source_checker_tools"]["linker_sha256"]
         and independent["processes"] == [] and independent["units"] == []
         and independent["all_inputs_unchanged"] is True
         and independent["result_executable_executed"] is False and independent["torch_executed"] is False
         and {key: independent[key] for key in SOURCE_FIELDS} == source_fields,
         "entire unchanged independent portable check_sources; old tools were not executed")
    proof = dict(source=common.SOURCE, Owner_source=contract["Owner_source"],
        actual_source_result=dict(identity=identity(literal_raw), complete_result=literal),
        complete_actual_composition=composition, complete_literal_report_parts=literal_parts,
        complete_partition=dict(current=dict(complete_original_source_check=source_fields)),
        complete_frozen_plan=partition["frozen_complete_plan"],
        complete_frozen_partition_report=identity(partition_raw),
        complete_literal_partition_report=identity(literal_partition_raw),
        complete_literal_partition_parts=literal_partition_parts,
        complete_independent_report=identity(independent_raw),
        source_call_sites=42252, predicted_external_source_call_sites=38028,
        original_global_prediction_accepted=False, actual_ELF_relocations_received=False)
    packed = check_partition(admission / "frozen63", contract, proof, admission / "complete-source/composed.hepta")
    binding = dict(complete_literal_admission=identity(literal_raw),
        complete_frozen_partition=packed, complete_independent_report=identity(independent_raw),
        complete_source_proof_files=inputs.finish(), fixed_inputs_unchanged=True)
    return proof, binding


def admit(output, base, contract):
    inputs = common.bind_inputs(base, contract)
    old, supervisor = originals(inputs, base, contract)
    literal_root = output / "literal"
    literal_root.mkdir(parents=False, exist_ok=False)
    commands = (
        ("ancestor-source", [sys.executable, "-I", "-S", "-B",
            str(common.relative(common.ROOT, contract["ancestor_preparer_path"])),
            "--producer-root", str(common.ROOT), "--output", str(literal_root / "ancestor")]),
        ("focused-patch", [sys.executable, "-I", "-S", "-B",
            str(common.relative(common.ROOT, contract["patch_namespace"] + "/check_source.py")),
            "--package", str(common.relative(common.ROOT, contract["patch_namespace"])),
            "--output", str(literal_root / "focused-patch.json")]),
        ("literal-compose", [sys.executable, "-I", "-S", "-B", str(HERE / "compose.py"),
            "--base", str(base), "--output", str(literal_root / "source")]),
        ("frozen-partition", [sys.executable, "-I", "-S", "-B",
            str(common.relative(common.ROOT, contract["partitioner_path"])),
            "--runtime", str(output / "complete-source/composed.hepta"),
            "--rng", str(common.relative(common.ROOT, contract["rng_path"])),
            "--owners", str(common.relative(common.ROOT, contract["owners_path"])),
            "--name", contract["partition_name"], "--prefix", contract["partition_prefix"],
            "--output", str(output / "frozen63")]),
        ("independent-source", [sys.executable, "-I", "-S", "-B",
            str(common.relative(common.ROOT, contract["affinity_builder_path"])),
            "--manifest", str(output / "frozen63/manifest.json"),
            "--source-root", str(output / "frozen63"), "--check-only",
            "--output", str(output / "independent-source")]),
    )
    receipts = []
    for phase, argv in commands:
        directory = output / "processes" / phase
        directory.mkdir(parents=True, exist_ok=False)
        receipt = supervisor.execute(argv, directory, contract["outer_phase_timeout_seconds"], cwd=base)
        receipts.append(dict(phase=phase, receipt=receipt))
        save(output / "source-processes.json", receipts)
        old.check_receipt(receipt, directory)
        need(receipt["argv"] == argv and receipt["timeout_seconds"] == 1800,
             "exact ancestor/patch/current partition command and original source process budget")
        if phase == "literal-compose":
            raw = inputs.read(literal_root / "source/aggregate.hepta", common.SOURCE)
            common.write_new(output / "complete-source/composed.hepta", raw)
    proof, binding = bind(output, base, contract)
    return dict(schema="heptatorch.main3777-adam-order.streamed-linker.actual-source-admission.v1",
        status="PASS_MAIN3777_ADAM_ORDER_FROZEN63_SOURCE_ADMISSION_ONLY", source=common.SOURCE,
        functions=3777, units=63, Owner_source=contract["Owner_source"],
        complete_source_proof=proof, complete_source_binding=binding,
        supervised_processes=receipts, complete_fixed_inputs=inputs.finish(),
        all_fixed_inputs_unchanged=True, original_Python_executed=True,
        complete_ancestor_source_executed=True, original_four_patch_controls_executed=True,
        frozen_mapping_emitted_and_reparsed=True, original_global_prediction_accepted=False,
        compiler_executed=False, linker_executed=False, application_executed=False,
        Torch_executed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False, qualification="HOLD")
