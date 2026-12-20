"""Bind complete3908 forwarding derivation, unchanged parent gates and frozen64 source admission."""
import hashlib
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parent
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "43cdffe1356f72a7f3faeb6422a18dc5ab135a517999f791d157bed1a784e3b8":
    raise ValueError("whole fixed local common module changed")
common = types.ModuleType("main3884_complete_common")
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
    old = inputs.module(base / ORIGINAL_COLD, "main3884_unchanged_original_cold_checks",
                        contract["base_inputs"][ORIGINAL_COLD])
    supervisor = inputs.module(base / SUPERVISOR, "main3884_unchanged_process_supervisor",
                               contract["base_inputs"][SUPERVISOR])
    return old, supervisor


def fixed_plan(inputs, contract):
    path = contract["source_plan_path"]
    raw = inputs.read(common.relative(common.ROOT, path), contract["repository_inputs"][path])
    plan = decode(raw)
    need(plan["schema"] == "heptatorch.main-ordinary.complete-grouping-emission.v1"
         and plan["source"] == common.SOURCE and plan["complete_function_count"] == 3908
         and plan["units_planned"] == 64 and plan["total_native_defined_functions"] == 3936
         and plan["global_exports"] == 3919 and plan["all_core_bodies_matched"] is True
         and plan["whole_original_support_units_unchanged"] is True
         and plan["unchanged_original_builder_limits"] == contract["source_partition_limits"]
         and plan["unchanged_original_packing_limits"] == contract["source_packing_limits"]
         and plan["complete_import_declarations_checked"] == 6070
         and plan["total_call_sites"] == 43583,
         "fixed complete3908 current64-object source-only plan")
    need(plan["source_call_prediction"]["all_calls"] == 43583
         and plan["source_call_prediction"]["external_calls"] == 31671
         and plan["source_call_prediction"]["original_strict_threshold"] == 32768
         and plan["source_call_prediction"]["original_global_prediction_accepted"] is True
         and plan["source_call_prediction"]["actual_ELF_relocation_rows_received"] is False,
         "all original call occurrences and unchanged strict global prediction gate and preserved historical refusal")
    need(plan["predicted_external_call_sites"] == 31671 < 32768,
         "unchanged strictly-less-than32768 global source predicate")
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
         and partition["functions"] == partition["complete_core_bodies_matched"] == 3908
         and partition["units_planned"] == 64 and partition["global_exports"] == 3919
         and partition["source_sha256"] == common.SOURCE["sha256"]
         and partition["module_dependencies"] == plan["module_dependencies"]
         and partition["compiler_executed"] is False and partition["runtime_executed"] is False,
         "whole original body/import/provider/module-DAG acceptance")
    need(partition["frozen_complete_plan"] == contract["repository_inputs"][contract["source_plan_path"]]
         and partition["all_frozen_unit_identities_and_ABIs_reparsed"] is True
         and partition["complete_source_call_sites"] == 43583
         and partition["predicted_external_source_call_sites"] == 31671
         and partition["original_global_prediction_accepted"] is True
         and partition["streamed_linker_native_qualification"] == "HOLD"
         and partition["actual_ELF_relocation_rows_received"] is False,
         "complete original-budget64-unit emission; no inferred native result")
    wanted = proof["complete_partition"]["current"]["complete_original_source_check"]
    need({key: partition[key] for key in SOURCE_FIELDS} == wanted,
         "all admitted complete current3908 source fields")
    need(len(plan["unit_roster"]) == len(plan["manifest"]["units"]) == 64,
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
    index_raw = inputs.read(path.parent / (path.name + ".parts/index.json"))
    index = decode(index_raw)
    need(index["schema"] == "heptatorch.lossless-ordered-utf8-source-report.v1"
         and index["whole_path"] == path.name and index["whole"] == identity(raw)
         and index["maximum_part_bytes"] == 900000
         and index["complete_original_report_retained"] is True
         and index["all_part_payloads_read_back"] is True
         and index["whole_reconstruction_exact"] is True
         and isinstance(index["parts"], list) and index["parts"],
         "complete fixed report and nonempty ordered lossless UTF8 index")
    pieces, offset = [], 0
    for ordinal, row in enumerate(index["parts"]):
        need(type(row["ordinal"]) is int and row["ordinal"] == ordinal
             and type(row["offset"]) is int and row["offset"] == offset
             and type(row["bytes"]) is int and 0 < row["bytes"] <= 900000
             and row["path"] == path.name + ".parts/part-" + str(ordinal).zfill(4) + ".json.txt",
             "exact contiguous report part range and canonical filename")
        piece = inputs.read(common.relative(path.parent, row["path"]),
                            dict(bytes=row["bytes"], sha256=row["sha256"]))
        piece.decode("utf-8", errors="strict")
        need(raw[offset:offset + len(piece)] == piece, "part equals its entire original byte range")
        pieces.append(piece)
        offset += len(piece)
    need(offset == len(raw) and b"".join(pieces) == raw, "all original report bytes recovered once")
    return raw, decode(raw), dict(index=identity(index_raw), complete_index=index)


def composition_binding(inputs, admission, contract, plan, prepared):
    directory = admission / "wide-source/prepared/source"
    def source_json(name):
        path = contract["source_namespace"] + "/" + name
        raw = inputs.read(common.relative(common.ROOT, path), contract["repository_inputs"][path])
        return raw, decode(raw)
    model_raw, model = source_json("model.json")
    facts_raw, facts = source_json("facts.json")
    parent_facts_raw, parent_facts = source_json("parent-facts.json")
    parent_plan_raw, parent_plan = source_json("parent-plan.json")
    packing_raw, packing = source_json("packing-order-correction.json")
    facts_canonical = (common.json.dumps(facts, indent=2, sort_keys=True,
                                        ensure_ascii=True, allow_nan=False) + "\n").encode("ascii")
    need(identity(facts_raw) == contract["current_facts_raw"]
         and identity(facts_canonical) == contract["current_facts_canonical"],
         "separate full raw and canonical facts identities")
    raw, report, parts = complete_report(inputs, directory, "source-admission.json", prepared["source_report"])
    composition_raw = inputs.read(directory / "composition.json")
    composition = decode(composition_raw)
    need(model["schema"] == "heptatorch.main3908.dptr-inline.complete-model.v1"
         and model["parent_source"] == parent_facts["source"] == parent_plan["source"] ==
             contract["composition_parent"]
         and model["candidate_source"] == facts["source"] == plan["source"] == common.SOURCE
         and model["changed_original_functions"] == 642 and model["unchanged_original_functions"] == 3266
         and model["inline_sites"] == 1061 and model["all_original_ABIs_preserved"] == 3908
         and model["new_core_functions"] == model["new_objects"] == 0
         and model["private_core_definitions_added"] == model["duplicate_core_definitions_added"] == 0
         and model["existing_getw_forwarders_changed"] is False
         and all(model["whole_inverse_identities"][name] == contract["composition_parent"]
                 for name in ("parent", "coordinate", "literal")),
         "exact full dptr-inline model and both complete parent inverses")
    need(report["schema"] == "heptatorch.main3908.dptr-inline.actual-CPython-source-admission.v1"
         and report["status"] == "PASS_COMPLETE3908_DPTR_INLINE_SOURCE_ONLY"
         and report["parent"] == contract["composition_parent"] and report["source"] == common.SOURCE
         and report["functions"] == report["original_functions"] == report["original_ABIs_preserved"] == 3908
         and report["scoped_functions"] == 3936
         and report["unchanged_original_bodies"] == 3266 and report["changed_original_bodies"] == 642
         and report["inline_call_sites"] == 1061 and report["existing_forwarders_unchanged"] is True
         and report["complete_current_facts_recomputed"] is True
         and report["current_facts_raw"] == identity(facts_raw)
         and report["current_facts_canonical"] == identity(facts_canonical)
         and report["complete_parent_global_inverse"] is True
         and report["complete_parent_coordinate_inverse"] is True,
         "whole actual inline source construction and all3908 preserved ABIs")
    expected_edits = model["complete_body_edits"]
    expected_parent = [dict(ordinal=i, name=row["name"], source=row["source"])
                       for i, row in enumerate(parent_plan["unit_roster"])]
    expected_current = [dict(ordinal=i, name=row["name"], source=row["source"],
                       changed=row["source"] != parent_plan["unit_roster"][i]["source"])
                       for i, row in enumerate(plan["unit_roster"])]
    need(report["complete_body_edits"] == composition["complete_body_edits"] == expected_edits
         and len(expected_edits) == 642
         and sum(len(row["complete_edits"]) for row in expected_edits) == 1061
         and report["complete_parent_unit_bindings"] == composition["complete_original_units"] == expected_parent
         and report["complete_candidate_unit_bindings"] == composition["complete_candidate_units"] == expected_current
         and len(expected_parent) == len(expected_current) == 64
         and sum(row["changed"] for row in expected_current) == 23,
         "every complete edit and both full64-unit rosters without comparing incompatible projections")
    need(report["complete_packing_order_adjustment"] ==
             composition["complete_packing_order_adjustment"] == identity(packing_raw)
         and model["complete_packing_order_adjustment"]["complete_report"]["bytes"] == len(packing_raw)
         and model["complete_packing_order_adjustment"]["complete_report"]["sha256"] == identity(packing_raw)["sha256"]
         and packing["source"] == common.SOURCE and packing["changed_positions"] == [3, 4]
         and packing["all_body_bytes_preserved"] is True and packing["all_ABIs_preserved"] is True,
         "whole unit26 original-order-predicate adjustment with all bodies preserved")
    need(composition["source"] == common.SOURCE and composition["parent"] == contract["composition_parent"]
         and composition["unchanged_original_bodies"] == 3266
         and composition["global_inverse"] is True and composition["coordinate_inverse"] is True
         and report["original_hard_limits"] == model["unchanged_hard_limits"] == contract["source_partition_limits"]
         and report["original_packing_limits"] == model["unchanged_packing_limits"] == contract["source_packing_limits"]
         and report["complete_support"] == dict(owners=contract["Owner_source"], rng03=contract["RNG_source"], Owner_imports=21)
         and report["all_original_case_objects_unchanged"] is True
         and report["parent_external_calls"] == 32732
         and report["candidate_all_source_calls"] == 43583
         and report["candidate_external_source_calls"] == 31671 < 32768
         and report["strict_global_source_limit"] == 32768
         and report["candidate_strict_global_prediction_accepted"] is True
         and report["native_image"] is None and report["qualification"] == "HOLD"
         and all(report[key] is False for key in
                  ("compiler_executed", "linker_executed", "HIA_executed", "native_executed", "Torch_executed",
                   "actual_ELF_relocation_rows_received")),
         "all original limits and unchanged supports without transferred native qualification")
    need(report["runtime_risks"] == dict(SSA_live_ranges_changed=True,
              stack_usage_requires_actual_original_gate=True, actual_compiler_linker_and_ELF_required=True,
              original48x2_behavior_required=True, performance_unknown=True)
         and report["dynamic_overhead"] == dict(
              original_replaced_path="caller -> dptr -> getw",
              current_replaced_path="caller inline eleven operations -> existing local getw forwarder -> getw",
              extra_source_calls=0, actual_CPU_or_stack_measured=False),
         "actual machine-stack and behavior obligations remain explicit")
    expected_inputs = {path[len(contract["source_namespace"]) + 1:]: pin
                       for path, pin in contract["repository_inputs"].items()
                       if path.startswith(contract["source_namespace"] + "/")}
    need(report["source_inputs"] == prepared["complete_package_inputs"] == expected_inputs
         and len(expected_inputs) == 87, "all87 complete candidate source inputs")
    need(facts["aggregate"] == dict(functions=3908, blocks=42392, instructions=189342)
         and len(facts["core"]) == len(parent_facts["core"]) == 3908 and len(facts["support"]) == 2
         and facts["support"] == parent_facts["support"],
         "complete current and parent facts with unchanged18+10 support functions")
    old_by_name = {row["name"]:row for row in parent_facts["core"]}
    current_by_name = {row["name"]:row for row in facts["core"]}
    need(list(old_by_name) == list(current_by_name) and len(model["whole_body_bindings"]) == 3908,
         "entire original function order and whole-body population")
    changed = {row["name"]:row for row in expected_edits}
    for ordinal, row in enumerate(model["whole_body_bindings"]):
        name = facts["core"][ordinal]["name"]
        old_fact, new_fact = old_by_name[name], current_by_name[name]
        need(row["name"] == name and row["ordinal"] == ordinal
             and row["before"] == old_fact["body"] and row["after"] == new_fact["body"]
             and old_fact["ABI"] == new_fact["ABI"]
             and row["edited"] == (name in changed),
             "whole original/candidate body, order and ABI " + name)
        if name not in changed:
            need(old_fact == new_fact, "entire unchanged original function fact " + name)
        else:
            edit = changed[name]
            need(edit["before"] == old_fact["body"] and edit["after"] == new_fact["body"]
                 and edit["original_ABI"] == new_fact["ABI"]
                 and edit["whole_coordinate_inverse"] is True and edit["whole_literal_inverse"] is True
                 and edit["complete_original_CFG_unchanged"] is True
                 and old_fact["blocks"] == new_fact["blocks"]
                 and new_fact["instructions"] == old_fact["instructions"] + 10*len(edit["complete_edits"]),
                 "complete edited function ledger and exact cost delta " + name)
    aliases = [name for name in current_by_name if name.startswith("main3884calls_getw_")]
    need(len(aliases) == 24 and aliases == report["existing_forwarders"] ==
             composition["existing_forwarder_names"] == contract["complete_forwarder_names"]
         and all(current_by_name[name] == old_by_name[name] for name in aliases + ["dptr", "getw"])
         and identity(model["complete_dptr_source"].encode("ascii")) == current_by_name["dptr"]["body"],
         "entire original475-byte dptr, getw and24 existing forwarders")
    domains = {"aggregate": facts["core"]}
    for support in facts["support"]:
        need(support["name"] in ("rng03", "owners") and support["name"] not in domains,
             "unique unchanged support scope")
        domains[support["name"]] = support["definitions"]
        expected = contract["Owner_source"] if support["name"] == "owners" else contract["RNG_source"]
        need(support["source"] == expected, "entire fixed support source")
        if support["name"] == "owners":
            need(len(support["imports"]) == 21
                 and {"retainedfreed57_v1_prepare", "saved6prefix_v1_prepare"}.issubset(support["imports"]),
                 "complete original21 Owner imports")
    current = {row["name"]: row for row in facts["core"]}
    expected_rows = {(scope, row["name"]): row for scope, rows in domains.items() for row in rows}
    need(len(expected_rows) == 3936, "all3908 plus18 and10 scoped function records")
    structural = report["complete_original_source_and_SSA_checks"]
    calls = report["complete_scoped_calls"]
    need(len(structural) == len(calls) == 3936
         and [(row["scope"], row["function"]) for row in structural] == list(expected_rows)
         and [(row["scope"], row["function"]) for row in calls] == list(expected_rows),
         "complete original scoped function and call order")
    providers = {name: "aggregate" for name in current}
    local = {scope: {row["name"] for row in rows} for scope, rows in domains.items()}
    for support in facts["support"]:
        for name in support["exports"]:
            need(name not in providers, "unique unchanged global provider")
            providers[name] = support["name"]
    for structural_row, call in zip(structural, calls, strict=True):
        key = (structural_row["scope"], structural_row["function"])
        fact = expected_rows[key]
        need(structural_row["whole_body"] == call["whole_body"] == fact["body"]
             and structural_row["original_structural_checker"] is True
             and type(structural_row["highest_ssa_slot"]) is int
             and 0 <= structural_row["highest_ssa_slot"] <= 2047
             and call["calls"] == fact["call_sites"],
             "every entire body, original structure, SSA ceiling and source call occurrence")
        targets = []
        for target, count in fact["calls"]:
            need(type(count) is int and count > 0, "positive original complete call population")
            scope = key[0] if target in local[key[0]] else providers[target]
            targets.append(scope + "::" + target)
        need(call["callees"] == sorted(set(targets)), "entire scoped call dependency set")
    need(sum(row["calls"] for row in calls) == plan["total_call_sites"] == 43583,
         "every original support and core call occurrence")
    need(prepared["source_report_parts"] == parts["complete_index"],
         "complete preparation preserves original ordered report parts")
    return dict(complete_report=identity(raw), complete_result=report,
                complete_report_parts=parts, complete_composition=identity(composition_raw))


def bind(admission, base, contract):
    inputs = common.bind_inputs(base, contract)
    plan = fixed_plan(inputs, contract)
    receipt_reader = inputs.module(HERE / "source_receipt.py", "main3908_bound_actual_source_receipt",
                                   contract["local_inputs"]["source_receipt.py"])
    original_receipt = receipt_reader.verify(inputs, contract)
    root = admission / "wide-source"
    prepared_dir = root / "prepared"
    original_receipt_raw = inputs.read(root / "historical-source-qualification.json")
    need(decode(original_receipt_raw) == original_receipt,
         "entire independent actual source qualification remains unchanged")
    source = inputs.read(admission / "complete-source/composed.hepta", common.SOURCE)
    need(inputs.read(prepared_dir / "source/aggregate.hepta", common.SOURCE) == source,
         "entire actual composed source is exactly the native candidate")
    raw, prepared, parts = complete_report(inputs, prepared_dir, "report.json")
    need(prepared["schema"] == "heptatorch.main3908.dptr-inline.complete-CPython-preparation.v1"
         and prepared["status"] == "PASS_COMPLETE3908_DPTR_INLINE_CPYTHON_SOURCE_AND64_CHECK_ONLY"
         and prepared["source"] == common.SOURCE and prepared["parent"] == contract["composition_parent"]
         and prepared["functions"] == 3908 and prepared["units_planned"] == 64
         and prepared["Owner_source"] == contract["Owner_source"]
         and prepared["RNG_source"] == contract["RNG_source"]
         and prepared["complete_all64_source_bytes_read_back"] is True
         and prepared["original_cases_and_all_numeric_limits_unchanged"] is True
         and prepared["source_all_calls"] == 43583 and prepared["source_external_calls"] == 31671
         and prepared["strict_global_source_limit"] == 32768
         and prepared["strict_global_prediction_accepted"] is True
         and prepared["parent_original_global_prediction_accepted"] is True
         and prepared["native_image"] is None and prepared["qualification"] == "HOLD"
         and all(prepared[key] is False for key in
                 ("compiler_executed", "linker_executed", "HIA_VM_executed", "native_executed", "Torch_executed",
                  "actual_ELF_relocation_rows_received", "actual_stack_path_checked", "actual_performance_compared")),
         "whole actual64-unit preparation with all native obligations still unexecuted")
    parent_dir = prepared_dir / "parent-preparation"
    parent_raw, parent_report, parent_parts = complete_report(inputs, parent_dir, "report.json", prepared["parent_report"])
    need(parent_report == prepared["complete_original_parent_report"]
         and parent_report["source"] == contract["composition_parent"]
         and parent_report["status"] == "PASS_COMPLETE3908_CPYTHON_SOURCE_AND64_CHECK_ONLY"
         and parent_report["functions"] == 3908 and parent_report["units_planned"] == 64
         and parent_report["source_all_calls"] == 43583
         and parent_report["source_external_calls"] == 32732
         and parent_report["strict_global_prediction_accepted"] is True
         and parent_report["complete_all64_source_bytes_read_back"] is True
         and parent_report["Owner_source"] == contract["Owner_source"]
         and parent_report["RNG_source"] == contract["RNG_source"]
         and parent_report["qualification"] == "HOLD" and parent_report["native_image"] is None,
         "whole unchanged3908 parent preparation remains separately bound")
    historical = parent_report["complete_original_parent_report"]
    need(historical["status"] == "PASS_STEP_WORD3884_CPYTHON_SOURCE_AND63_CHECK_ONLY"
         and historical["source"] == contract["historical3884_source"]
         and historical["functions"] == 3884 and historical["units_planned"] == 63
         and historical["source_external_call_prediction"] == 40265
         and historical["original_global_prediction_accepted"] is False
         and historical["native_executed"] is False and historical["qualification"] == "HOLD",
         "entire nested3884 original strict-gate refusal preserved")
    inputs.read(parent_dir / "source/aggregate.hepta", contract["composition_parent"])
    parent_spec_path = contract["source_namespace"] + "/parent-inputs.json"
    parent_spec = decode(inputs.read(common.relative(common.ROOT, parent_spec_path),
                                     contract["repository_inputs"][parent_spec_path]))
    need(len(parent_spec["files"]) == len(prepared["original_parent_inputs"]) == 207,
         "all207 original parent and ancestor source inputs")
    expected_parent_rows = []
    for name, expected in sorted(parent_spec["files"].items()):
        current_raw, physical = read(common.relative(common.ROOT, name), expected)
        expected_parent_rows.append(dict(path=str(common.relative(common.ROOT, name)), identity=identity(current_raw),
            physical={key:str(physical["stat"][key]) for key in
                      ("st_dev", "st_ino", "st_size", "st_mode", "st_nlink", "st_mtime_ns", "st_ctime_ns")}))
    need(prepared["original_parent_inputs"] == expected_parent_rows
         and prepared["parent_invocation"] == dict(
             argv=[str(common.relative(common.ROOT, parent_spec["preparer_path"])),
                   "--producer-root", str(common.ROOT), "--output", str(parent_dir)],
             module=parent_spec["preparer"], same_process=True, sys_argv_restored=True),
         "original207-input physical custody and exact finally-restored parent CLI")
    composition = composition_binding(inputs, admission, contract, plan, prepared)
    manifest_path = contract["source_preflight_manifest_path"]
    manifest = decode(inputs.read(common.relative(common.ROOT, manifest_path),
                                  contract["repository_inputs"][manifest_path]))
    before = decode(inputs.read(root / "input-custody-before.json"))
    after = decode(inputs.read(root / "input-custody-after.json"))
    need(before["phase"] == "before" and after["phase"] == "after"
         and before["manifest"] == after["manifest"] == contract["repository_inputs"][manifest_path]
         and before["official_context"] == after["official_context"]
         and before["complete_inputs"] == after["complete_inputs"]
         and set(before["complete_inputs"]) == set(manifest["inputs"])
         and len(before["complete_inputs"]) == 294
         and after["all_inputs_unchanged"] is True
         and before["actual_native_execution"] is after["actual_native_execution"] is False,
         "all294 complete physical preflight inputs before and after actual preparation")
    for path, pin in manifest["inputs"].items():
        record = before["complete_inputs"][path]
        current_raw, physical = read(common.relative(common.ROOT, path), pin)
        need(record["identity"] == identity(current_raw)
             and record["physical"] == {key: str(physical["stat"][key]) for key in record["physical"]},
             "original physical source custody remains exact: " + path)
    verified_raw = inputs.read(root / "result.json")
    verified = decode(verified_raw)
    need(verified["status"] == "PASS_COMPLETE_MAIN3908_DPTR_INLINE_PYTHON_SOURCE_PREFLIGHT_ONLY"
         and verified["source"] == common.SOURCE and verified["Owner_source"] == contract["Owner_source"]
         and verified["functions"] == 3908 and verified["complete_fixed_inputs"] == 294
         and verified["all_inputs_unchanged"] is True
         and verified["actual_dptr_inline_composition_executed"] is True
         and verified["original_parent_prepare_executed"] is True
         and verified["original_check_only_builder_executed"] is True
         and verified["old_global_prediction_accepted"] is True
         and verified["candidate_global_prediction_accepted"] is True
         and verified["source_all_calls"] == 43583 and verified["source_external_calls"] == 31671
         and verified["official_context"] == before["official_context"]
         and verified["qualification"] == "HOLD"
         and all(verified[key] is False for key in
                 ("HIA_VM_executed", "native_executed", "Torch_executed", "runtime_qualified",
                  "actual_ELF_relocation_rows_received", "actual_stack_or_performance_checked")),
         "whole source verifier result and unchanged source-only scope")
    for name, pin in verified["complete_reports"].items():
        inputs.read(common.relative(root, name), pin)
    need(verified["units"] == [dict(name=row["name"], source=row["source"], complete_three_way_equal=True)
                               for row in plan["unit_roster"]], "every entire independently checked unit")
    partition_raw = inputs.read(prepared_dir / "partition/partition.json", prepared["partition_report"])
    partition = decode(partition_raw)
    independent_raw = inputs.read(prepared_dir / "independent-check-only/build.json", prepared["independent_build_report"])
    independent = decode(independent_raw)
    need(partition == prepared["complete_original_partition_report"]
         and independent == prepared["complete_original_build_report"],
         "both complete original reports are preserved without projection")
    source_fields = {key: partition[key] for key in SOURCE_FIELDS}
    need(independent["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN"
         and independent["limits"] == contract["source_partition_limits"]
         and independent["profile"] == contract["partition_name"]
         and independent["compiler_sha256"] == contract["source_checker_tools"]["compiler_sha256"]
         and independent["linker_sha256"] == contract["source_checker_tools"]["linker_sha256"]
         and independent["processes"] == [] and independent["units"] == []
         and independent["all_inputs_unchanged"] is True
         and independent["result_executable_executed"] is False and independent["torch_executed"] is False
         and {key: independent[key] for key in SOURCE_FIELDS} == source_fields,
         "entire unchanged independent portable check_sources agrees; old tools were not executed")
    expected_partition_argv = [str(common.relative(common.ROOT, contract["partitioner_path"])),
        "--runtime", str(prepared_dir / "source/aggregate.hepta"),
        "--rng", str(common.relative(common.ROOT, contract["rng_path"])),
        "--owners", str(common.relative(common.ROOT, contract["owners_path"])),
        "--name", contract["partition_name"], "--prefix", contract["partition_prefix"],
        "--output", str(prepared_dir / "partition")]
    expected_build_argv = ["--manifest", str(prepared_dir / "partition/manifest.json"),
        "--source-root", str(prepared_dir / "partition"), "--check-only",
        "--output", str(prepared_dir / "independent-check-only")]
    need(prepared["partition_invocation"] == dict(module=contract["repository_inputs"][contract["partitioner_path"]],
                argv=expected_partition_argv, same_process=True, sys_argv_restored=True)
         and prepared["original_build_check_only"] == dict(module=contract["repository_inputs"][contract["affinity_builder_path"]],
                argv=expected_build_argv, same_process=True, native_children=0),
         "exact original same-process CLI calls and finally-restored argv")
    proof = dict(source=common.SOURCE, Owner_source=contract["Owner_source"],
        source_preflight_actual_receipt=identity(original_receipt_raw),
        complete_source_preflight_actual_receipt=original_receipt,
        actual_source_result=dict(identity=identity(raw), complete_result=prepared),
        complete_actual_composition=composition,
        complete_literal_report_parts=parts,
        complete_original_parent_report=dict(identity=identity(parent_raw), complete_report=parent_report,
                                             complete_report_parts=parent_parts),
        complete_partition=dict(current=dict(complete_original_source_check=source_fields)),
        complete_frozen_plan=partition["frozen_complete_plan"],
        complete_frozen_partition_report=identity(partition_raw),
        complete_independent_report=identity(independent_raw),
        complete_original_source_preflight_verification=dict(identity=identity(verified_raw), complete_result=verified),
        source_call_sites=43583, predicted_external_source_call_sites=31671,
        original_global_prediction_accepted=True, parent_original_global_prediction_accepted=True,
        historical3884_original_global_prediction_accepted=False,
        actual_ELF_relocations_received=False)
    packed = check_partition(prepared_dir / "partition", contract, proof, admission / "complete-source/composed.hepta")
    need(inputs.read(prepared_dir / "partition/manifest.json") ==
         inputs.read(prepared_dir / "independent-check-only/manifest.json"), "complete independent manifest bytes")
    for row in plan["unit_roster"]:
        need(inputs.read(prepared_dir / "independent-check-only" / (row["name"] + ".hepta"), row["source"]) ==
             inputs.read(common.relative(prepared_dir / "partition", row["path"]), row["source"]),
             "whole original check-only unit readback: " + row["name"])
    need(inputs.read(prepared_dir / "independent-check-only/runtime.hepta", common.SOURCE) == source,
         "entire independently checked aggregate bytes")
    binding = dict(complete_literal_admission=identity(raw), complete_frozen_partition=packed,
        complete_independent_report=identity(independent_raw), complete_source_verification=identity(verified_raw),
        complete_source_proof_files=inputs.finish(), fixed_inputs_unchanged=True)
    return proof, binding


def admit(output, base, contract):
    inputs = common.bind_inputs(base, contract)
    old, supervisor = originals(inputs, base, contract)
    argv = [sys.executable, "-I", "-S", "-B", str(HERE / "compose.py"),
            "--base", str(base), "--output", str(output / "wide-source")]
    directory = output / "processes" / "wide-source-prepare"
    directory.mkdir(parents=True, exist_ok=False)
    receipt = supervisor.execute(argv, directory, contract["outer_phase_timeout_seconds"], cwd=base)
    receipts = [dict(phase="wide-source-prepare", receipt=receipt)]
    save(output / "source-processes.json", receipts)
    old.check_receipt(receipt, directory)
    need(receipt["argv"] == argv and receipt["timeout_seconds"] == 1800,
         "actual source preparation command and unchanged original supervisor budget")
    raw = inputs.read(output / "wide-source/prepared/source/aggregate.hepta", common.SOURCE)
    common.write_new(output / "complete-source/composed.hepta", raw)
    proof, binding = bind(output, base, contract)
    return dict(schema="heptatorch.main3908.dptr-inline.actual-source-admission.v1",
        status="PASS_MAIN3908_DPTR_INLINE_FROZEN64_SOURCE_ADMISSION_ONLY", source=common.SOURCE,
        functions=3908, units=64, Owner_source=contract["Owner_source"],
        complete_source_proof=proof, complete_source_binding=binding,
        supervised_processes=receipts, complete_fixed_inputs=inputs.finish(),
        all_fixed_inputs_unchanged=True, original_Python_executed=True,
        frozen_mapping_emitted_and_reparsed=True,
        original_global_prediction_accepted=True,
        parent_original_global_prediction_accepted=True,
        historical3884_original_global_prediction_accepted=False,
        compiler_executed=False, linker_executed=False, application_executed=False,
        Torch_executed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False, qualification="HOLD")
