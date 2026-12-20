"""Bind every complete actual3908 source-preflight report; no official-status-only activation."""
import hashlib
from pathlib import Path
import types
HERE = Path(__file__).resolve().parent
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "255623cf937d030066452c5df1d074cbaa2cbe26d6ef4ec54418b7577863d9d3":
    raise ValueError("whole fixed local common module changed")
common = types.ModuleType("main3884_source_receipt_common")
common.__file__ = str(_common_path)
exec(compile(_common_raw, str(_common_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
if _common_path.read_bytes() != _common_raw:
    raise ValueError("common source changed during import")
need, identity, decode = common.need, common.identity, common.decode


REPORTS = (
    "input-custody-before.json", "prepared/source/composition.json",
    "prepared/source/source-admission.json", "prepared/source/source-admission.json.parts/index.json",
    "prepared/partition/manifest.json", "prepared/partition/partition.json",
    "prepared/independent-check-only/build.json", "prepared/independent-check-only/manifest.json",
    "prepared/report.json", "prepared/report.json.parts/index.json",
    "input-custody-after.json", "result.json", "workflow-context.json",
    "prepared/parent-preparation/report.json",
    "prepared/parent-preparation/source/composition.json",
    "prepared/parent-preparation/source/source-admission.json",
    "prepared/parent-preparation/source/source-admission.json.parts/index.json")


def verify_relocations(moved, model_rows, admission_rows):
    """Keep both original orders; compare the independent facts by unique complete name."""
    fields = {"name", "before_module", "after_module", "complete_body_identity", "body_changed", "ABI"}
    def keyed(rows, label):
        need(type(rows) is list and len(rows) == 19, "all19 relocation rows: " + label)
        result = {}
        for row in rows:
            need(type(row) is dict and set(row) == fields
                 and type(row["name"]) is str and bool(row["name"])
                 and row["name"] not in result
                 and type(row["before_module"]) is str and bool(row["before_module"])
                 and type(row["after_module"]) is str and bool(row["after_module"])
                 and row["before_module"] != row["after_module"]
                 and row["body_changed"] is False,
                 "unique complete unchanged relocation row: " + label)
            body, abi = row["complete_body_identity"], row["ABI"]
            need(type(body) is dict and set(body) == {"bytes", "sha256"}
                 and type(body["bytes"]) is int and body["bytes"] > 0
                 and type(body["sha256"]) is str and len(body["sha256"]) == 64
                 and all(char in "0123456789abcdef" for char in body["sha256"])
                 and type(abi) is list and len(abi) == 3
                 and all(type(part) is list and all(type(item) is str for item in part) for part in abi),
                 "complete relocation body identity and typed ABI: " + label)
            result[row["name"]] = row
        need(len(result) == 19, "nineteen unique relocation names: " + label)
        return result
    actual, modeled, admitted = (keyed(rows, label) for rows, label in
                                ((moved, "facts definition order"), (model_rows, "model plan order"),
                                 (admission_rows, "actual admission plan order")))
    need(model_rows == admission_rows,
         "all19 model/admission complete relocation rows in original plan order")
    need(actual == modeled == admitted,
         "all19 exact definition relocations and whole original ABIs")


def verify(inputs, contract):
    qualification_raw = inputs.read(HERE / "source-qualification.json",
                                    contract["local_inputs"]["source-qualification.json"])
    q = decode(qualification_raw)
    need(q == contract["source_preflight_actual_receipt"]
         and q["schema"] == "heptatorch.main3908.exp.fixed-complete-actual-source-preflight-qualification.v1"
         and q["status"] == "PASS_BOUND_COMPLETE_ACTUAL_MAIN3908_EXP_SOURCE_REPORTS_ONLY"
         and q["source_publication"] == contract["source_publication_commit"]
         and q["source"] == common.SOURCE and q["Owner_source"] == contract["Owner_source"]
         and q["RNG_source"] == contract["RNG_source"]
         and q["actual_CPython_source_report_qualification"] is True
         and q["complete_reports_independently_received"] is True
         and q["old_image_qualification_transferred"] is False
         and q["current_native_image"] is None,
         "only complete independently received actual source qualification enables the new native build")
    evidence, evidence_pins = {}, {}
    for row in q["complete_evidence"]:
        need(row["role"] not in evidence, "unique complete evidence role")
        wanted = dict(bytes=row["bytes"], sha256=row["sha256"])
        need(contract["repository_inputs"][row["path"]] == wanted, "whole fixed evidence input")
        raw = inputs.read(common.relative(common.ROOT, row["path"]), wanted)
        evidence_pins[row["role"]] = identity(raw)
        evidence[row["role"]] = raw if row["role"] == "official/whole_log" else decode(raw)
    need(set(evidence) == {"official/run", "official/jobs", "official/artifacts", "official/whole_log",
                          "review/transport", "review/semantic", "review/report_roster"},
         "all complete original official, byte-reception, semantic and inventory records")
    run, jobs, artifacts = (evidence["official/run"], evidence["official/jobs"], evidence["official/artifacts"])
    need(type(q["run_id"]) is int and type(q["workflow_id"]) is int and type(q["job_id"]) is int
         and q["run_id"] > 0 and q["workflow_id"] > 0 and q["job_id"] > 0
         and run["id"] == q["run_id"] and run["head_sha"] == q["head_sha"] == q["source_publication"]
         and run["workflow_id"] == q["workflow_id"] and run["run_attempt"] == q["attempt"] == 1
         and run["path"] == q["workflow_path"] ==
             ".github/workflows/hia-main3908-exp-source-preflight.yml"
         and run["head_branch"] == "hia/continuation-20261215"
         and run["repository"]["full_name"] == "TrillionniumFoundation/HeptaTorch"
         and run["event"] == "push" and run["status"] == "completed" and run["conclusion"] == "success",
         "exact successful producing run, publication, workflow and attempt")
    need(jobs["total_count"] == len(jobs["jobs"]) == 1, "one complete actual source-preflight job")
    job = jobs["jobs"][0]
    need(job["id"] == q["job_id"] and job["run_id"] == run["id"] and job["head_sha"] == run["head_sha"]
         and job["run_attempt"] == 1 and job["name"] == q["job_name"]
         and job["status"] == "completed" and job["conclusion"] == "success"
         and [dict(name=row["name"], number=row["number"]) for row in job["steps"]] ==
             q["original_required_job_steps"]
         and all(row["status"] == "completed" and row["conclusion"] == "success" for row in job["steps"]),
         "entire original completed source job and every exact required step")
    need(artifacts["total_count"] == len(artifacts["artifacts"]) == len(q["complete_artifact_metadata"])
         and artifacts["artifacts"] == q["complete_artifact_metadata"]
         and len(artifacts["artifacts"]) > 0
         and len({row["id"] for row in artifacts["artifacts"]}) == len(artifacts["artifacts"])
         and all(row["workflow_run"]["id"] == run["id"]
                 and row["workflow_run"]["head_sha"] == run["head_sha"] for row in artifacts["artifacts"]),
         "entire fixed artifact metadata population; no ZIP receipt is inferred")
    roster = evidence["review/report_roster"]
    need(roster["complete_original_files"] == q["complete_original_reports"]
         and len(roster["complete_original_files"]) == 17
         and roster["original_report_content_changed"] is False,
         "entire actual seventeen-file inventory")
    reports, report_pins, total, streams = {}, {}, 0, 0
    for row in roster["complete_original_files"]:
        name = row["path"]
        need(name in REPORTS and name not in reports
             and isinstance(row["complete_parts"], list) and row["complete_parts"],
             "unique exact original report with all nonempty storage ranges")
        pieces, offset = [], 0
        for ordinal, part in enumerate(row["complete_parts"]):
            storage = part["storage"]
            wanted = dict(bytes=storage["bytes"], sha256=storage["sha256"])
            need(type(part["index"]) is int and part["index"] == ordinal
                 and type(part["start"]) is int and part["start"] == offset
                 and type(part["end"]) is int and part["end"] - part["start"] == wanted["bytes"]
                 and 0 < wanted["bytes"] <= 900000 and part["identity"] == wanted
                 and contract["repository_inputs"][storage["path"]] == wanted,
                 "complete original contiguous UTF8 range and fixed complete repository input")
            raw = inputs.read(common.relative(common.ROOT, storage["path"]), wanted)
            raw.decode("utf-8", "strict")
            pieces.append(raw)
            offset += len(raw)
            streams += 1
        whole = b"".join(pieces)
        need(offset == row["identity"]["bytes"] and identity(whole) == row["identity"],
             "whole original report reconstructed without dropped or rewritten bytes")
        reports[name], report_pins[name] = decode(whole), identity(whole)
        total += len(whole)
    need(set(reports) == set(REPORTS) and total == roster["original_bytes"] == q["original_counts"]["raw_bytes"]
         and streams == q["original_counts"]["storage_parts"],
         "all original report paths, bytes and storage ranges")
    transport, semantic = evidence["review/transport"], evidence["review/semantic"]
    need(identity(evidence["official/whole_log"]) == q["complete_original_job_log"]
         and evidence_pins["review/transport"] == q["complete_transport_receipt"]
         and evidence_pins["review/semantic"] == q["complete_semantic_receipt"]
         and q["complete_transport_receipt"]["bytes"] > 0
         and q["complete_semantic_receipt"]["bytes"] > 0
         and transport["status"] == q["exact_transport_status"]
         and semantic["status"] == q["exact_semantic_status"]
         and q["exact_transport_status"].startswith("PASS_")
         and q["exact_semantic_status"].startswith("PASS_")
         and q["original_missing_reports"] == ["prepared/failure.json"]
         and q["original_export_EOF"]["all_exported_bytes_unchanged"] is True
         and q["original_export_EOF"]["files"] == 17,
         "complete fixed byte and semantic receipts are required, separate from official success")
    manifest_path = contract["source_preflight_manifest_path"]
    manifest_raw = inputs.read(common.relative(common.ROOT, manifest_path),
                               contract["repository_inputs"][manifest_path])
    manifest = decode(manifest_raw)
    before, after, result, context = (reports["input-custody-before.json"],
         reports["input-custody-after.json"], reports["result.json"], reports["workflow-context.json"])
    need(before["phase"] == "before" and after["phase"] == "after"
         and before["official_context"] == after["official_context"] == result["official_context"] ==
             context["official_context"] == q["complete_official_context"]
         and result["official_context"]["GITHUB_RUN_ID"] == str(run["id"])
         and result["official_context"]["GITHUB_RUN_ATTEMPT"] == "1"
         and result["official_context"]["GITHUB_SHA"] == run["head_sha"]
         and result["source_publication"] == run["head_sha"]
         and before["complete_inputs"] == after["complete_inputs"]
         and before["manifest"] == after["manifest"] == identity(manifest_raw)
         and set(before["complete_inputs"]) == set(manifest["inputs"])
         and len(before["complete_inputs"]) == 307 and after["all_inputs_unchanged"] is True
         and all(before["complete_inputs"][name]["identity"] == pin for name,pin in manifest["inputs"].items()),
         "whole original input identities and physical custody within the original producing run")
    need(result["status"] == "PASS_COMPLETE_MAIN3908_EXP_PYTHON_SOURCE_PREFLIGHT_ONLY"
         and result["source"] == common.SOURCE and result["parent"] == contract["composition_parent"]
         and result["Owner_source"] == contract["Owner_source"]
         and result["functions"] == 3908 and result["complete_fixed_inputs"] == 307
         and result["all_inputs_unchanged"] is True
         and result["actual_exp_repair_composition_executed"] is True
         and result["original_parent_prepare_executed"] is True
         and result["original_check_only_builder_executed"] is True
         and result["old_global_prediction_accepted"] is True
         and result["candidate_global_prediction_accepted"] is True
         and result["source_all_calls"] == 43561 and result["source_external_calls"] == 32729
         and result["qualification"] == "HOLD"
         and all(result[key] is False for key in
             ("HIA_VM_executed", "native_executed", "Torch_executed", "runtime_qualified",
              "actual_ELF_relocation_rows_received", "actual_stack_or_performance_checked"))
         and all(report_pins[name] == wanted for name,wanted in result["complete_reports"].items()),
         "all complete actual source-result bindings with no transferred native or numerical qualification")
    prepared = reports["prepared/report.json"]
    admission = reports["prepared/source/source-admission.json"]
    composition = reports["prepared/source/composition.json"]
    partition = reports["prepared/partition/partition.json"]
    build = reports["prepared/independent-check-only/build.json"]
    parent = reports["prepared/parent-preparation/report.json"]
    need(prepared["status"] == "PASS_COMPLETE3908_EXP_CPYTHON_SOURCE_AND64_CHECK_ONLY"
         and prepared["source"] == admission["source"] == composition["source"] == common.SOURCE
         and prepared["parent"] == admission["parent"] == composition["parent"] == contract["composition_parent"]
         and prepared["Owner_source"] == contract["Owner_source"]
         and prepared["RNG_source"] == contract["RNG_source"]
         and prepared["source_report"] == report_pins["prepared/source/source-admission.json"]
         and prepared["parent_report"] == report_pins["prepared/parent-preparation/report.json"]
         and prepared["complete_original_parent_report"] == parent
         and prepared["complete_original_partition_report"] == partition
         and prepared["complete_original_build_report"] == build
         and admission["schema"] == "heptatorch.main3908-exp.actual-CPython-source-admission.v1"
         and admission["status"] == "PASS_COMPLETE3908_EXP_SOURCE_ONLY"
         and admission["functions"] == admission["original_functions"] == admission["original_ABIs_preserved"] == 3908
         and admission["scoped_functions"] == 3936
         and admission["unchanged_original_bodies"] == 3907 and admission["changed_original_bodies"] == 1
         and admission["current_facts_raw"] == contract["current_facts_raw"]
         and admission["current_facts_canonical"] == contract["current_facts_canonical"]
         and composition["complete_body_edits"] == admission["complete_body_edits"]
         and composition["complete_original_units"] == admission["complete_parent_unit_bindings"]
         and composition["complete_candidate_units"] == admission["complete_candidate_unit_bindings"]
         and composition["complete_packing_order_adjustment"] == admission["complete_packing_order_adjustment"]
         and composition["complete_body_relocations"] == admission["complete_body_relocations"]
         and composition["complete_original_exp_callers"] == admission["complete_original_exp_callers"]
         and composition["unchanged_original_bodies"] == 3907
         and composition["global_inverse"] is True and composition["coordinate_inverse"] is True
         and admission["complete_parent_global_inverse"] is True
         and admission["complete_parent_coordinate_inverse"] is True
         and admission["complete_current_facts_recomputed"] is True,
         "entire actual Exp composition and every complete report binding")
    def source_json(name):
        path = contract["source_namespace"] + "/" + name
        raw = inputs.read(common.relative(common.ROOT, path), contract["repository_inputs"][path])
        return raw, decode(raw)
    model_raw, model = source_json("model.json")
    facts_raw, facts = source_json("facts.json")
    parent_facts_raw, parent_facts = source_json("parent-facts.json")
    parent_plan_raw, parent_plan = source_json("parent-plan.json")
    plan_raw, plan = source_json("complete-plan.json")
    packing_raw, packing = source_json("packing-order-correction.json")
    need(model["schema"] == "heptatorch.main3908-exp.complete-model.v1"
         and model["parent_source"] == parent_facts["source"] == parent_plan["source"] == contract["composition_parent"]
         and model["candidate_source"] == facts["source"] == plan["source"] == common.SOURCE
         and model["complete_body_edits"] == admission["complete_body_edits"]
         and model["changed_original_functions"] == 1 and model["unchanged_original_functions"] == 3907
         and model["original_functions"] == model["all_original_ABIs_preserved"] == 3908
         and model["new_core_functions"] == model["new_objects"] ==
             model["private_core_definitions_added"] == model["duplicate_core_definitions_added"] == 0
         and model["existing_getw_forwarders_changed"] is False
         and all(value == contract["composition_parent"] for value in model["whole_inverse_identities"].values())
         and set(model["whole_inverse_identities"]) == {"parent", "coordinate", "literal"},
         "fixed complete single-function repair and all original typed ABIs/inverses")
    old_units = {row["name"]:row for row in parent_plan["unit_roster"]}
    expected_parent = [dict(ordinal=i, name=row["name"], source=row["source"])
                       for i,row in enumerate(parent_plan["unit_roster"])]
    expected_current = [dict(ordinal=i, name=row["name"], source=row["source"],
                        changed=row["source"] != old_units[row["name"]]["source"])
                        for i,row in enumerate(plan["unit_roster"])]
    need(len(old_units) == len(expected_parent) == len(expected_current) == 64
         and sum(row["changed"] for row in expected_current) == 6
         and model["complete_parent_unit_bindings"] == admission["complete_parent_unit_bindings"] == expected_parent
         and model["complete_candidate_unit_bindings"] == admission["complete_candidate_unit_bindings"] == expected_current
         and model["complete_module_order"] == [row["name"] for row in plan["unit_roster"]]
         and model["complete_module_order"] == packing["complete_module_order"]
         and model["complete_packing_order_adjustment"] == packing["complete_group_order_corrections"]
         and len(model["complete_packing_order_adjustment"]) == 3
         and packing["all_body_bytes_preserved"] is True and packing["all_ABIs_preserved"] is True
         and admission["complete_packing_order_adjustment"] == identity(packing_raw),
         "all64 original/new units, exact6 changed and original deterministic DFS corrections")
    edits = model["complete_body_edits"]
    need(len(edits) == 1 and edits[0]["name"] == "expf", "exact single existing function")
    edit = edits[0]
    before_body, after_body = (edit[key].encode("ascii") for key in ("complete_before", "complete_after"))
    need(identity(before_body) == edit["before"] and identity(after_body) == edit["after"]
         and edit["prefix_bytes_retained"] == 870 and before_body[:870] == after_body[:870],
         "whole original guards and literal complete repaired body")
    need(identity(facts_raw) == contract["current_facts_raw"]
         and identity((common.json.dumps(facts, indent=2, sort_keys=True,
                          ensure_ascii=True, allow_nan=False) + "\n").encode("ascii")) ==
             contract["current_facts_canonical"]
         and facts["aggregate"] == dict(functions=3908, blocks=42390, instructions=178691)
         and len(facts["core"]) == len(parent_facts["core"]) == 3908
         and facts["support"] == parent_facts["support"] and len(facts["support"]) == 2,
         "entire original/candidate core facts and unchanged18+10 support")
    old = {row["name"]:row for row in parent_facts["core"]}
    current = {row["name"]:row for row in facts["core"]}
    need(len(old) == len(current) == 3908 and list(old) == list(current),
         "all original definition order and unique functions")
    for name, fact in current.items():
        need(fact["ABI"] == old[name]["ABI"]
             and (fact == old[name] if name != "expf" else
                  fact["body"] == edit["after"] and old[name]["body"] == edit["before"]),
             "complete original typed ABI and whole function facts: " + name)
    aliases = [name for name in current if name.startswith("main3884calls_getw_")]
    need(aliases == contract["complete_forwarder_names"] and len(aliases) == 24
         and all(current[name] == old[name] for name in aliases + ["dptr", "getw"]),
         "all original24 forwarders and complete dptr/getw")
    old_provider, new_provider = {}, {}
    for roster, providers in ((parent_plan["unit_roster"], old_provider), (plan["unit_roster"], new_provider)):
        for row in roster:
            if row["name"] not in ("owners", "rng03"):
                for name in row["complete_defined_function_order"]:
                    need(name not in providers, "unique complete core module provider")
                    providers[name] = row["name"]
    moved = []
    for name, fact in current.items():
        if old_provider[name] != new_provider[name]:
            need(fact == old[name], "relocated function whole body unchanged")
            moved.append(dict(name=name, before_module=old_provider[name], after_module=new_provider[name],
                              complete_body_identity=fact["body"], body_changed=False, ABI=fact["ABI"]))
    verify_relocations(moved, model["complete_body_relocations"], admission["complete_body_relocations"])
    callers = [dict(name=name, original_module=old_provider[name], current_module=new_provider[name],
                    multiplicity=dict(fact["calls"])["expf"], body=fact["body"],
                    complete_body_unchanged=fact == old[name])
               for name,fact in current.items() if "expf" in dict(fact["calls"])]
    need(callers == model["complete_original_exp_callers"] == admission["complete_original_exp_callers"]
         and len(callers) == 16 and sum(row["multiplicity"] for row in callers) == 17
         and all(row["complete_body_unchanged"] for row in callers),
         "every original17 expf callsite and complete unchanged caller")
    domains = {"aggregate":facts["core"]}
    providers = {name:"aggregate" for name in current}
    for support in facts["support"]:
        scope = support["name"]
        need(scope in ("rng03","owners") and scope not in domains, "unique original support scope")
        domains[scope] = support["definitions"]
        wanted = contract["Owner_source" if scope == "owners" else "RNG_source"]
        need(support["source"] == wanted, "whole unchanged original support")
        for name in support["exports"]:
            need(name not in providers, "unique original support export")
            providers[name] = scope
    local = {scope:{row["name"] for row in rows} for scope,rows in domains.items()}
    expected_rows = {(scope,row["name"]):row for scope,rows in domains.items() for row in rows}
    structural, calls = admission["complete_original_source_and_SSA_checks"], admission["complete_scoped_calls"]
    need(len(expected_rows) == len(structural) == len(calls) == 3936
         and [(row["scope"],row["function"]) for row in structural] == list(expected_rows)
         and [(row["scope"],row["function"]) for row in calls] == list(expected_rows),
         "all3936 scoped SOURCE and call records in original order")
    for structure, call in zip(structural, calls, strict=True):
        scope,name = structure["scope"],structure["function"]
        fact = expected_rows[(scope,name)]
        need(structure["whole_body"] == call["whole_body"] == fact["body"]
             and structure["original_structural_checker"] is True
             and type(structure["highest_ssa_slot"]) is int and 0 <= structure["highest_ssa_slot"] <= 2047
             and call["calls"] == fact["call_sites"],
             "every complete function, original checker and exact call multiplicity")
        targets = []
        for target, count in fact["calls"]:
            need(type(count) is int and count > 0, "positive exact call population")
            target_scope = scope if target in local[scope] else providers[target]
            targets.append(target_scope + "::" + target)
        need(call["callees"] == sorted(set(targets)), "whole scoped call graph")
    source_inputs = {path[len(contract["source_namespace"])+1:]:pin
                     for path,pin in contract["repository_inputs"].items()
                     if path.startswith(contract["source_namespace"]+"/")}
    need(len(source_inputs) == 100
         and admission["source_inputs"] == prepared["complete_package_inputs"] == source_inputs
         and sum(row["calls"] for row in calls) == 43561
         and admission["candidate_all_source_calls"] == 43561
         and admission["candidate_external_source_calls"] == 32729 < 32768
         and admission["original_hard_limits"] == contract["source_partition_limits"]
         and admission["original_packing_limits"] == contract["source_packing_limits"]
         and admission["every_affected_caller_actual_regression_required"] is True
         and admission["numerical_evidence_is_bounded_SOURCE_only"] is True
         and admission["full_binary32_domain_proved"] is False
         and admission["native_image"] is None and admission["qualification"] == "HOLD"
         and all(admission[key] is False for key in
             ("compiler_executed","linker_executed","HIA_executed","native_executed","Torch_executed",
              "actual_ELF_relocation_rows_received")),
         "whole307-input source qualification remains separate from native and caller-regression qualification")
    need(parent["status"] == "PASS_COMPLETE3908_CPYTHON_SOURCE_AND64_CHECK_ONLY"
         and parent["source"] == contract["composition_parent"] and parent["functions"] == 3908
         and parent["units_planned"] == 64 and parent["complete_all64_source_bytes_read_back"] is True
         and parent["source_all_calls"] == 43583 and parent["source_external_calls"] == 32732
         and parent["strict_global_prediction_accepted"] is True
         and parent["qualification"] == "HOLD",
         "entire original3908 parent is distinct from the new actual candidate")
    historical = parent["complete_original_parent_report"]
    need(historical["status"] == "PASS_STEP_WORD3884_CPYTHON_SOURCE_AND63_CHECK_ONLY"
         and historical["source"] == contract["historical3884_source"]
         and historical["source_external_call_prediction"] == 40265
         and historical["original_global_prediction_accepted"] is False
         and historical["native_executed"] is False and historical["qualification"] == "HOLD",
         "complete historical3884 source refusal remains unchanged")
    fields = ("functions", "blocks", "instructions", "units_planned", "complete_core_bodies_matched",
              "global_exports", "module_dependencies", "source_sha256")
    plan = decode(inputs.read(common.relative(common.ROOT, contract["source_plan_path"]),
                               contract["repository_inputs"][contract["source_plan_path"]]))
    need({key:partition[key] for key in fields} == {key:build[key] for key in fields}
         and partition["functions"] == partition["complete_core_bodies_matched"] == 3908
         and partition["units_planned"] == 64 and partition["global_exports"] == 3919
         and partition["complete_source_call_sites"] == 43561
         and partition["predicted_external_source_call_sites"] == 32729 < 32768
         and partition["original_global_prediction_accepted"] is True
         and partition["actual_ELF_relocation_rows_received"] is False
         and build["limits"] == contract["source_partition_limits"]
         and build["processes"] == [] and build["units"] == []
         and reports["prepared/partition/manifest.json"] ==
             reports["prepared/independent-check-only/manifest.json"] == plan["manifest"]
         and result["units"] == [dict(name=row["name"], source=row["source"], complete_three_way_equal=True)
                                for row in plan["unit_roster"]],
         "all64 original-limit source units and complete original independent check-only report")
    for name in ("prepared/report.json", "prepared/source/source-admission.json",
                 "prepared/parent-preparation/source/source-admission.json"):
        index = reports[name + ".parts/index.json"]
        need(index["whole"] == report_pins[name] and index["maximum_part_bytes"] == 900000
             and index["complete_original_report_retained"] is True
             and index["all_part_payloads_read_back"] is True and index["whole_reconstruction_exact"] is True,
             "complete original report sidecar identities")
    return dict(schema="heptatorch.main3908.exp.bound-complete-actual-source-receipt.v1",
                status="PASS_BOUND_COMPLETE_ACTUAL_MAIN3908_EXP_SOURCE_RECEIPT_ONLY",
                qualification=identity(qualification_raw), publication=q["publication"],
                original_run=run["id"], original_job=job["id"], original_head=run["head_sha"],
                source=common.SOURCE, Owner_source=contract["Owner_source"],
                complete_original_reports=report_pins, complete_evidence=evidence_pins,
                original_counts=q["original_counts"], original_missing_reports=q["original_missing_reports"],
                candidate_global_prediction_accepted=True, parent_global_prediction_accepted=True,
                historical3884_global_prediction_accepted=False,
                source_only=True, ZIP_bytes_received=False, native_image=None, native_executed=False,
                Torch_executed=False, previous_runtime_qualification_transferred=False)
