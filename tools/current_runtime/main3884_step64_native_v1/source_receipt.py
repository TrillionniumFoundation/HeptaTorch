"""Bind all thirteen original current3884 source reports before a new native build."""
import hashlib
from pathlib import Path
import types
HERE = Path(__file__).resolve().parent
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != "ea71e8ba96d9394b62aa8a16785609a21b78f32950227685be51c6fca30e049f":
    raise ValueError("whole fixed local common module changed")
common = types.ModuleType("main3884_source_receipt_common")
common.__file__ = str(_common_path)
exec(compile(_common_raw, str(_common_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
if _common_path.read_bytes() != _common_raw:
    raise ValueError("common source changed during import")
need, identity, decode = common.need, common.identity, common.decode


def verify(inputs, contract):
    qualification_raw = inputs.read(HERE / "source-qualification.json",
                                    contract["local_inputs"]["source-qualification.json"])
    qualification = decode(qualification_raw)
    need(qualification == contract["source_preflight_actual_receipt"]
         and qualification["schema"] == "heptatorch.stepword3884.fixed-actual-source-preflight-qualification.v1"
         and qualification["publication"] == "dc7e912fa0b075302f6fc27aed6c943e7485d788"
         and qualification["source"] == common.SOURCE
         and qualification["source_publication"] == contract["source_publication_commit"]
         and qualification["Owner_source"] == contract["Owner_source"]
         and qualification["RNG_source"] == contract["RNG_source"]
         and qualification["actual_CPython_source_report_qualification"] is True
         and qualification["old_image_qualification_transferred"] is False
         and qualification["current_native_image"] is None,
         "exact independent source-only qualification; no runtime identity transferred")
    evidence, evidence_pins = {}, {}
    for row in qualification["complete_evidence"]:
        need(row["role"] not in evidence, "unique complete evidence role")
        wanted = dict(bytes=row["bytes"], sha256=row["sha256"])
        need(contract["repository_inputs"][row["path"]] == wanted, "whole evidence input pin")
        raw = inputs.read(common.relative(common.ROOT, row["path"]), wanted)
        evidence_pins[row["role"]] = identity(raw)
        evidence[row["role"]] = raw if row["role"] == "official/whole_log" else decode(raw)
    need(set(evidence) == {"official/run", "official/jobs", "official/artifacts", "official/whole_log",
                          "review/transport", "review/semantic", "review/report_roster"},
         "all original official, transport, semantic and inventory inputs")
    run, jobs, artifacts = (evidence["official/run"], evidence["official/jobs"], evidence["official/artifacts"])
    need(run["id"] == qualification["run_id"] == 50495080374
         and run["head_sha"] == qualification["head_sha"] == "6c9506951a174155f13de471ee8fb4a9abf98000"
         and run["workflow_id"] == qualification["workflow_id"] == 460410161
         and run["run_attempt"] == qualification["attempt"] == 1
         and run["path"] == qualification["workflow_path"] ==
             ".github/workflows/hia-main3884-step64-source-preflight.yml"
         and run["head_branch"] == "hia/continuation-20261215"
         and run["repository"]["full_name"] == "TrillionniumFoundation/HeptaTorch"
         and run["event"] == "push" and run["status"] == "completed" and run["conclusion"] == "success",
         "exact successful source producing run and original publication")
    need(jobs["total_count"] == len(jobs["jobs"]) == 1, "one entire original source job")
    job = jobs["jobs"][0]
    need(job["id"] == qualification["job_id"] == 155805965089
         and job["run_id"] == run["id"] and job["head_sha"] == run["head_sha"]
         and job["run_attempt"] == 1 and job["name"] == "source_preflight"
         and job["status"] == "completed" and job["conclusion"] == "success"
         and [dict(name=row["name"], number=row["number"]) for row in job["steps"]] ==
             qualification["original_required_job_steps"]
         and all(row["status"] == "completed" and row["conclusion"] == "success" for row in job["steps"]),
         "all complete original required source job steps")
    need(artifacts["total_count"] == len(artifacts["artifacts"]) == 1
         and artifacts["artifacts"][0] == qualification["artifact_metadata"]
         and artifacts["artifacts"][0]["workflow_run"]["id"] == run["id"]
         and artifacts["artifacts"][0]["workflow_run"]["head_sha"] == run["head_sha"],
         "complete original artifact metadata; ZIP bytes are not claimed received")
    roster = evidence["review/report_roster"]
    need(roster["complete_original_files"] == qualification["complete_original_reports"]
         and len(roster["complete_original_files"]) == 13
         and roster["original_bytes"] == 3503615
         and roster["original_report_content_changed"] is False,
         "whole original thirteen-file inventory")
    reports, report_pins, total, streams = {}, {}, 0, 0
    for row in roster["complete_original_files"]:
        name = row["path"]
        need(name not in reports and isinstance(row["complete_parts"], list) and row["complete_parts"],
             "unique original report with complete nonempty storage ranges")
        pieces, offset = [], 0
        for ordinal, part in enumerate(row["complete_parts"]):
            storage = part["storage"]
            wanted = dict(bytes=storage["bytes"], sha256=storage["sha256"])
            need(type(part["index"]) is int and part["index"] == ordinal
                 and type(part["start"]) is int and part["start"] == offset
                 and type(part["end"]) is int and part["end"] - part["start"] == wanted["bytes"]
                 and 0 < wanted["bytes"] <= 900000
                 and part["identity"] == wanted
                 and contract["repository_inputs"][storage["path"]] == wanted,
                 "complete original contiguous UTF8 range and fixed repository input")
            raw = inputs.read(common.relative(common.ROOT, storage["path"]), wanted)
            raw.decode("utf-8", errors="strict")
            pieces.append(raw)
            offset += len(raw)
            streams += 1
        whole = b"".join(pieces)
        need(offset == row["identity"]["bytes"] and identity(whole) == row["identity"],
             "entire original report reconstructed once with exact whole identity")
        reports[name], report_pins[name] = decode(whole), identity(whole)
        total += len(whole)
    need(total == 3503615 and streams == 16, "all original report bytes and storage streams")
    transport, semantic = evidence["review/transport"], evidence["review/semantic"]
    need(transport["status"] == "PASS_COMPLETE_13_ORIGINAL_SOURCE_REPORT_BYTES"
         and transport["check_count"] == 373
         and transport["complete_report_bytes"] == total
         and transport["complete_streams"] == streams and transport["complete_chunks"] == 55
         and transport["complete_original_export"]["missing"] ==
             qualification["original_missing_reports"] == ["prepared/failure.json"]
         and transport["complete_export_EOF"] == qualification["original_export_EOF"]
         and transport["complete_export_EOF"]["value"]["all_exported_bytes_unchanged"] is True
         and transport["complete_export_EOF"]["value"]["files"] == 13
         and transport["full_artifact_ZIP_received"] is False
         and transport["source_semantic_replay_pending"] ==
             qualification["original_transport_source_semantic_replay_pending"] is True
         and semantic["complete_original_transport_identity"] == evidence_pins["review/transport"],
         "original complete byte transport and separately completed semantic stage")
    need(semantic["status"] == qualification["status"] == "PASS_COMPLETE_ACTUAL_CPYTHON_SOURCE_REPORTS_ONLY"
         and semantic["predicate_count"] == 37136
         and semantic["source"] == common.SOURCE
         and semantic["source_publication"] == run["head_sha"]
         and semantic["original_run"] == run["id"] and semantic["original_job"] == job["id"]
         and semantic["complete_inputs"] == 118 and semantic["complete_input_bytes"] == 50795640
         and semantic["core_functions"] == 3884 and semantic["scoped_functions"] == 3912
         and semantic["source_calls"] == 43559 and semantic["units"] == 63
         and semantic["global_exports"] == 3895 and semantic["external_source_call_prediction"] == 40265
         and semantic["old_global_prediction_accepted"] is False
         and semantic["all_body_and_stage_inverses_retained"] is True
         and semantic["actual_original_CPython_source_execution"] is True
         and semantic["source_reports_received_entirely"] is True
         and semantic["whole_native_build_performed"] is False
         and semantic["original_ELF_or_stack_received"] is False
         and semantic["native_qualified"] is False,
         "complete independently reviewed source semantics without native qualification")
    before, after, result = (reports["input-custody-before.json"],
                             reports["input-custody-after.json"], reports["result.json"])
    context = reports["workflow-context.json"]
    need(before["phase"] == "before" and after["phase"] == "after"
         and before["official_context"] == after["official_context"] == result["official_context"]
             == context["official_context"]
         and result["official_context"]["GITHUB_RUN_ID"] == str(run["id"])
         and result["official_context"]["GITHUB_RUN_ATTEMPT"] == "1"
         and result["official_context"]["GITHUB_SHA"] == run["head_sha"]
         and before["complete_inputs"] == after["complete_inputs"]
         and len(before["complete_inputs"]) == 118 and after["all_inputs_unchanged"] is True
         and result["source_publication"] == run["head_sha"],
         "complete original physical input custody and exact producing context")
    manifest = decode(inputs.read(common.relative(common.ROOT, contract["source_preflight_manifest_path"]),
                                  contract["repository_inputs"][contract["source_preflight_manifest_path"]]))
    need(before["manifest"] == after["manifest"] ==
             contract["repository_inputs"][contract["source_preflight_manifest_path"]]
         and set(before["complete_inputs"]) == set(manifest["inputs"])
         and all(before["complete_inputs"][name]["identity"] == wanted
                 for name, wanted in manifest["inputs"].items()),
         "every actual original input identity equals the full published118-input manifest")
    need(result["status"] == "PASS_COMPLETE_MAIN3884_PYTHON_SOURCE_PREFLIGHT_ONLY"
         and result["source"] == common.SOURCE and result["Owner_source"] == contract["Owner_source"]
         and result["functions"] == 3884 and result["complete_fixed_inputs"] == 118
         and result["all_inputs_unchanged"] is True
         and result["actual_step_word_composition_executed"] is True
         and result["original_check_only_builder_executed"] is True
         and result["old_global_prediction_accepted"] is False and result["qualification"] == "HOLD"
         and all(result[key] is False for key in
                 ("HIA_VM_executed", "native_executed", "Torch_executed", "runtime_qualified"))
         and all(report_pins[name] == wanted for name, wanted in result["complete_reports"].items()),
         "all complete actual source result report identities and original unexecuted runtime boundaries")
    prepared = reports["prepared/report.json"]
    admission = reports["prepared/source/source-admission.json"]
    composition = reports["prepared/source/composition.json"]
    partition = reports["prepared/partition/partition.json"]
    independent = reports["prepared/independent-check-only/build.json"]
    need(prepared["status"] == "PASS_STEP_WORD3884_CPYTHON_SOURCE_AND63_CHECK_ONLY"
         and prepared["source"] == admission["source"] == common.SOURCE
         and prepared["Owner_source"] == contract["Owner_source"]
         and prepared["source_report"] == report_pins["prepared/source/source-admission.json"]
         and prepared["complete_original_partition_report"] == partition
         and prepared["complete_original_build_report"] == independent
         and admission["status"] == "PASS_COMPLETE_3884_STEP64_CPYTHON_SOURCE_ONLY"
         and admission["functions"] == 3884 and admission["parent_functions"] == 3870
         and admission["unchanged_parent_functions"] == 3868
         and admission["changed_parent_functions"] == ["entry", "frame_valid"]
         and len(admission["added_functions"]) == 14
         and admission["current_facts_raw"] == contract["current_facts_raw"]
         and admission["current_facts_canonical"] == contract["current_facts_canonical"]
         and composition["stages"] == admission["complete_stage_inverses"]
         and len(composition["stages"]) == 1
         and composition["complete_body_derivations"] == admission["complete_original_donor_derivations"]
         and len(composition["complete_body_derivations"]) == 16
         and admission["complete_parent_inverse"] is True
         and admission["all_original_ABIs_preserved"] is True
         and admission["original_protocols_64_65_66_unchanged"] is True
         and admission["new_protocol"] == "HTOPT067"
         and admission["step_domain"] == contract["step_domain"],
         "complete actual two-plus-fourteen source composition and exact floating step-word domain")
    fields = ("functions", "blocks", "instructions", "units_planned", "complete_core_bodies_matched",
              "global_exports", "module_dependencies", "source_sha256")
    need({key: partition[key] for key in fields} == {key: independent[key] for key in fields}
         and partition["functions"] == 3884 and partition["units_planned"] == 63
         and partition["complete_source_call_sites"] == 43559
         and partition["predicted_external_source_call_sites"] == 40265
         and partition["original_global_prediction_accepted"] is False
         and independent["limits"] == contract["source_partition_limits"]
         and independent["processes"] == [] and independent["units"] == []
         and reports["prepared/partition/manifest.json"] ==
             reports["prepared/independent-check-only/manifest.json"],
         "complete original63-unit check-only and every unchanged source/native limit")
    return dict(schema="heptatorch.main3884.bound-complete-actual-source-receipt.v1",
                status="PASS_BOUND_COMPLETE_ACTUAL_MAIN3884_SOURCE_RECEIPT_ONLY",
                qualification=identity(qualification_raw), publication=qualification["publication"],
                original_run=run["id"], original_job=job["id"], original_head=run["head_sha"],
                source=common.SOURCE, Owner_source=contract["Owner_source"],
                complete_original_reports=report_pins, complete_evidence=evidence_pins,
                original_counts=qualification["original_counts"],
                original_missing_reports=qualification["original_missing_reports"],
                original_global_prediction_accepted=False, source_only=True,
                ZIP_bytes_received=False, native_image=None, native_executed=False,
                Torch_executed=False, previous_runtime_qualification_transferred=False)
