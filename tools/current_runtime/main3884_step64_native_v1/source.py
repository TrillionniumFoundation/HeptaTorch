"""Execute and bind complete current3884 literal admission, frozen63 emission and original check-only."""
import hashlib
from pathlib import Path
import sys
import types
HERE = Path(__file__).resolve().parent
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "ea71e8ba96d9394b62aa8a16785609a21b78f32950227685be51c6fca30e049f":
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
         and plan["source"] == common.SOURCE and plan["complete_function_count"] == 3884
         and plan["units_planned"] == 63 and plan["total_native_defined_functions"] == 3912
         and plan["global_exports"] == 3895 and plan["all_core_bodies_matched"] is True
         and plan["whole_original_support_units_unchanged"] is True
         and plan["unchanged_original_builder_limits"] == contract["source_partition_limits"]
         and plan["unchanged_original_packing_limits"] == contract["source_packing_limits"]
         and plan["complete_import_declarations_checked"] == 6040
         and plan["total_call_sites"] == 43559,
         "fixed complete3884 current63-object source-only plan")
    need(plan["source_call_prediction"]["all_calls"] == 43559
         and plan["source_call_prediction"]["external_calls"] == 40265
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
         and partition["functions"] == partition["complete_core_bodies_matched"] == 3884
         and partition["units_planned"] == 63 and partition["global_exports"] == 3895
         and partition["source_sha256"] == common.SOURCE["sha256"]
         and partition["module_dependencies"] == plan["module_dependencies"]
         and partition["compiler_executed"] is False and partition["runtime_executed"] is False,
         "whole original body/import/provider/module-DAG acceptance")
    need(partition["frozen_complete_plan"] == contract["repository_inputs"][contract["source_plan_path"]]
         and partition["all_frozen_unit_identities_and_ABIs_reparsed"] is True
         and partition["complete_source_call_sites"] == 43559
         and partition["predicted_external_source_call_sites"] == 40265
         and partition["original_global_prediction_accepted"] is False
         and partition["streamed_linker_native_qualification"] == "HOLD"
         and partition["actual_ELF_relocation_rows_received"] is False,
         "complete original-budget63-unit emission; no inferred native result")
    wanted = proof["complete_partition"]["current"]["complete_original_source_check"]
    need({key: partition[key] for key in SOURCE_FIELDS} == wanted,
         "all admitted complete current3884 source fields")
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
    component_path = contract["core_composition_lock_path"]
    component = decode(inputs.read(common.relative(common.ROOT, component_path),
                                   contract["repository_inputs"][component_path]))
    facts_path = contract["facts_path"]
    facts_raw = inputs.read(common.relative(common.ROOT, facts_path),
                            contract["repository_inputs"][facts_path])
    facts = decode(facts_raw)
    facts_canonical = (common.json.dumps(facts, indent=2, sort_keys=True,
                                        ensure_ascii=True, allow_nan=False) + "\n").encode("ascii")
    need(identity(facts_raw) == contract["current_facts_raw"]
         and identity(facts_canonical) == contract["current_facts_canonical"],
         "complete raw and canonical facts are independently pinned without conflation")
    raw, report, parts = complete_report(inputs, directory, "source-admission.json", prepared["source_report"])
    composition_raw = inputs.read(directory / "composition.json")
    composition = decode(composition_raw)
    need(component["schema"] == "heptatorch.current3884-step64.component.v1"
         and component["parent_functions"] == 3870 and component["functions"] == 3884
         and component["new_protocol"] == "HTOPT067"
         and component["protocol_magic_decimal"] == "3978420459511174216"
         and component["legacy_protocols_unchanged"] == ["HTOPT064", "HTOPT065", "HTOPT066"]
         and set(component["complete_replacements"]) == set(component["complete_old_dispatchers"])
             == {"entry", "frame_valid"}
         and [row["name"] for row in component["complete_dispatch_edits"]] == ["entry", "frame_valid"]
         and len(component["append_order"]) == len(set(component["append_order"])) == 14
         and set(component["append_order"]) == set(component["complete_additions"])
         and [row["name"] for row in component["complete_derivations"]] == component["append_order"],
         "fixed two-dispatcher and fourteen-function HTOPT067 component")
    need(report["schema"] == "heptatorch.main3884-step64.actual-Python-source-admission.v1"
         and report["status"] == "PASS_COMPLETE_3884_STEP64_CPYTHON_SOURCE_ONLY"
         and report["parent"] == component["parent"] == contract["composition_parent"]
         and report["source"] == common.SOURCE and report["functions"] == component["functions"] == 3884
         and report["parent_functions"] == component["parent_functions"] == 3870
         and report["unchanged_parent_functions"] == 3868
         and report["changed_parent_functions"] == ["entry", "frame_valid"]
         and report["added_functions"] == component["append_order"]
         and report["complete_current_facts_recomputed"] is True
         and report["parent_facts_raw"] ==
             contract["repository_inputs"][contract["source_namespace"] + "/parent-facts.json"]
         and report["current_facts_raw"] == identity(facts_raw)
         and report["current_facts_canonical"] == identity(facts_canonical),
         "entire actual step-word composition and separate raw/canonical facts")
    need(report["complete_parent_inverse"] is True and report["all_original_ABIs_preserved"] is True
         and report["original_Python_checkers_executed"] is True
         and report["complete_source_inputs_unchanged"] is True
         and report["all_original_case_objects_unchanged"] is True
         and report["original_Adam16_gate_unchanged"] is True
         and report["original_protocols_64_65_66_unchanged"] is True
         and report["new_protocol"] == "HTOPT067"
         and report["step_domain"] == component["step_domain"] == contract["step_domain"]
         and component["original_48_8_cases_changed"] is False
         and component["original_Adam16_gates_changed"] is False
         and report["previous_four_platform_math_differences_preserved"] ==
             component["prior_four_platform_math_differences_identity"]
         and report["original_native_limits"] == component["original_native_limits"] == contract["source_partition_limits"]
         and report["original_packing_limits"] == component["original_packing_limits"] == contract["source_packing_limits"]
         and report["complete_support"] == dict(owners=contract["Owner_source"],
                rng03=contract["RNG_source"], Owner_imports=21)
         and component["Owner_source"] == contract["Owner_source"]
         and component["RNG_source"] == contract["RNG_source"]
         and report["previous_numerical_qualification_transferred"] is False
         and report["native_image"] is None and report["qualification"] == "HOLD"
         and all(report[key] is False for key in
                 ("compiler_executed", "linker_executed", "HIA_executed", "native_executed", "Torch_executed")),
         "original support, Adam16, wide48/8, three old protocols and four math differences preserved")
    expected_inputs = {path[len(contract["source_namespace"]) + 1:]: pin
                       for path, pin in contract["repository_inputs"].items()
                       if path.startswith(contract["source_namespace"] + "/")}
    need(report["source_inputs"] == prepared["complete_package_inputs"] == expected_inputs,
         "every complete source package input and original preparation inventory")
    need(composition["source"] == common.SOURCE
         and composition["stages"] == report["complete_stage_inverses"]
         and len(composition["stages"]) == 1
         and composition["complete_body_derivations"] == report["complete_original_donor_derivations"]
         and len(composition["complete_body_derivations"]) == 16,
         "one whole stage and all sixteen complete body derivation receipts")
    observed = composition["stages"][0]
    suffix = "".join(component["complete_additions"][name]
                     for name in component["append_order"]).encode("ascii")
    coordinates = observed["coordinates"]
    need(observed["name"] == "scalar67-step-word"
         and observed["before"] == contract["composition_parent"]
         and observed["after"] == common.SOURCE
         and observed["suffix"] == component["append_identity"] == identity(suffix)
         and observed["global_inverse"] is True and observed["coordinate_inverse"] is True
         and len(coordinates) == 2
         and [row["name"] for row in coordinates] == ["entry", "frame_valid"],
         "full source stage, exact suffix and both dispatcher inverses")
    before_end, delta = 0, 0
    for row in coordinates:
        before = component["complete_old_dispatchers"][row["name"]].encode("ascii")
        after = component["complete_replacements"][row["name"]].encode("ascii")
        need(type(row["before_offset"]) is int and row["before_offset"] >= before_end
             and row["before_bytes"] == len(before) and row["after_bytes"] == len(after)
             and row["after_offset"] == row["before_offset"] + delta,
             "each complete disjoint dispatcher coordinate and byte extent")
        before_end = row["before_offset"] + len(before)
        delta += len(after) - len(before)
    need(common.SOURCE["bytes"] == contract["composition_parent"]["bytes"] + delta + len(suffix),
         "complete step-word source byte conservation")
    expected_derivations = []
    for row in component["complete_derivations"] + component["complete_dispatch_edits"]:
        name = row["name"]
        body = (component["complete_additions"].get(name) or component["complete_replacements"][name]).encode("ascii")
        need(body == row["complete_after"].encode("ascii"), "complete frozen body derivation target")
        if "edits" in row:
            events = [dict(ordinal=ordinal, before=edit["before_source"], after=edit["after_source"],
                           occurrences=edit["count"], global_inverse=True, coordinate_inverse=True)
                      for ordinal, edit in enumerate(row["edits"])]
            need(all(edit["ordinal"] == ordinal and edit["global_inverse"] is True
                     and edit["coordinate_inverse"] is True
                     for ordinal, edit in enumerate(row["edits"]))
                 and row["global_inverse"] is True and row["coordinate_inverse"] is True,
                 "all complete original donor edit positions and both inverses")
            value = dict(name=name, whole_body=identity(body), edits=events)
            if "basis" in row:
                value["basis"] = row["basis"]
        else:
            need(row["literal_bytes"] == len(body) and row["whole_literal_equal"] is True,
                 "entire original literal donor body")
            value = dict(name=name, literal_source=row["literal_source"],
                         literal_offset=row["literal_offset"], literal_bytes=row["literal_bytes"],
                         whole_body=identity(body))
        expected_derivations.append(value)
    need(composition["complete_body_derivations"] == expected_derivations,
         "all fourteen donor functions and two dispatcher receipts match their full frozen ledgers")
    need(facts["source"] == common.SOURCE and facts["aggregate"] ==
             dict(functions=3884, blocks=42368, instructions=178708)
         and len(facts["core"]) == 3884 and len(facts["support"]) == 2,
         "fixed complete current3884 cost and ABI facts")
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
    for key in ("complete_replacements", "complete_additions"):
        for name, body in component[key].items():
            need(current[name]["body"] == identity(body.encode("ascii")), "complete final frozen changed or added body")
    expected_rows = {(scope, row["name"]): row for scope, rows in domains.items() for row in rows}
    need(len(expected_rows) == 3912, "all3884 plus18 and10 scoped function records")
    structural = report["complete_original_source_and_SSA_checks"]
    calls = report["complete_scoped_calls"]
    need(len(structural) == len(calls) == 3912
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
    need(sum(row["calls"] for row in calls) == plan["total_call_sites"] == 43559,
         "every original support and core call occurrence")
    need(prepared["source_report_parts"] == parts["complete_index"],
         "complete preparation preserves original ordered report parts")
    return dict(complete_report=identity(raw), complete_result=report,
                complete_report_parts=parts, complete_composition=identity(composition_raw))


def bind(admission, base, contract):
    inputs = common.bind_inputs(base, contract)
    plan = fixed_plan(inputs, contract)
    receipt_reader = inputs.module(HERE / "source_receipt.py", "main3884_bound_actual_source_receipt",
                                   contract["local_inputs"]["source_receipt.py"])
    original_receipt = receipt_reader.verify(inputs, contract)
    root = admission / "wide-source"
    prepared_dir = root / "prepared"
    original_receipt_raw = inputs.read(root / "historical-source-qualification.json")
    need(decode(original_receipt_raw) == original_receipt,
         "entire original source qualification is the same before and after preparation")
    source = inputs.read(admission / "complete-source/composed.hepta", common.SOURCE)
    need(inputs.read(prepared_dir / "source/aggregate.hepta", common.SOURCE) == source,
         "entire actual composed source is exactly the native candidate")
    raw, prepared, parts = complete_report(inputs, prepared_dir, "report.json")
    need(prepared["schema"] == "heptatorch.main3884-step64.complete-CPython-source-preparation.v1"
         and prepared["status"] == "PASS_STEP_WORD3884_CPYTHON_SOURCE_AND63_CHECK_ONLY"
         and prepared["source"] == common.SOURCE and prepared["parent"] == contract["composition_parent"]
         and prepared["functions"] == 3884 and prepared["units_planned"] == 63
         and prepared["Owner_source"] == contract["Owner_source"]
         and prepared["RNG_source"] == contract["RNG_source"]
         and prepared["complete_all63_source_bytes_read_back"] is True
         and prepared["original_Adam16_or_other_case_objects_changed"] is False
         and prepared["source_external_call_prediction"] == 40265
         and prepared["original_global_prediction_accepted"] is False
         and prepared["actual_object_sizes_or_stack_checked"] is False
         and prepared["native_image"] is None and prepared["qualification"] == "HOLD"
         and all(prepared[key] is False for key in
                 ("compiler_executed", "linker_executed", "HIA_VM_executed", "native_executed", "Torch_executed")),
         "entire actual preparation and all unexecuted runtime boundaries")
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
         and after["all_inputs_unchanged"] is True
         and before["actual_native_execution"] is after["actual_native_execution"] is False,
         "all118 complete physical preflight inputs before and after actual preparation")
    for path, pin in manifest["inputs"].items():
        record = before["complete_inputs"][path]
        current_raw, physical = read(common.relative(common.ROOT, path), pin)
        need(record["identity"] == identity(current_raw)
             and record["physical"] == {key: str(physical["stat"][key]) for key in record["physical"]},
             "original physical source custody remains exact: " + path)
    verified_raw = inputs.read(root / "result.json")
    verified = decode(verified_raw)
    need(verified["status"] == "PASS_COMPLETE_MAIN3884_PYTHON_SOURCE_PREFLIGHT_ONLY"
         and verified["source"] == common.SOURCE and verified["Owner_source"] == contract["Owner_source"]
         and verified["functions"] == 3884 and verified["complete_fixed_inputs"] == 118
         and verified["all_inputs_unchanged"] is True
         and verified["actual_step_word_composition_executed"] is True
         and verified["original_check_only_builder_executed"] is True
         and verified["old_global_prediction_accepted"] is False
         and verified["official_context"] == before["official_context"]
         and verified["qualification"] == "HOLD"
         and all(verified[key] is False for key in
                 ("HIA_VM_executed", "native_executed", "Torch_executed", "runtime_qualified")),
         "whole original source verifier result and unchanged scope")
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
        complete_partition=dict(current=dict(complete_original_source_check=source_fields)),
        complete_frozen_plan=partition["frozen_complete_plan"],
        complete_frozen_partition_report=identity(partition_raw),
        complete_independent_report=identity(independent_raw),
        complete_original_source_preflight_verification=dict(identity=identity(verified_raw), complete_result=verified),
        source_call_sites=43559, predicted_external_source_call_sites=40265,
        original_global_prediction_accepted=False, actual_ELF_relocations_received=False)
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
    return dict(schema="heptatorch.main3884.streamed-linker.actual-source-admission.v1",
        status="PASS_MAIN3884_FROZEN63_SOURCE_ADMISSION_ONLY", source=common.SOURCE,
        functions=3884, units=63, Owner_source=contract["Owner_source"],
        complete_source_proof=proof, complete_source_binding=binding,
        supervised_processes=receipts, complete_fixed_inputs=inputs.finish(),
        all_fixed_inputs_unchanged=True, original_Python_executed=True,
        frozen_mapping_emitted_and_reparsed=True,
        original_global_prediction_accepted=False,
        compiler_executed=False, linker_executed=False, application_executed=False,
        Torch_executed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False, qualification="HOLD")
