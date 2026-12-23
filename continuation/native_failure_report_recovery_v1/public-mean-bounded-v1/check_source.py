#!/usr/bin/env python3
"""SOURCE controls for one exact bounded original public mean dual-form failure recovery."""
import argparse
import ast
import copy
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

READER = json.loads(r'''{"path":"continuation/native_failure_report_recovery_v1/public-mean-bounded-v1/read_original_failure.py","blob_sha":"85157b7c3b40d8716b9608793795a510dfff7e76","bytes":35062,"sha256":"76c182778aea7b8700a205acc3170d6132e60a3050c93232c1f098e5a46fc6a8"}''')
INPUT = json.loads(r'''{"path":"continuation/native_failure_report_recovery_v1/public-mean-bounded-v1/input.json","blob_sha":"8fe6f811caf4ad30fcf14761d7d55ac4fe8e865c","bytes":30787,"sha256":"82e4b1efe414d3234250a9a1c30c7d989c97376b8445bdb6e2389ab7d1e3a47a"}''')
DERIVATION = json.loads(r'''{"path":"continuation/native_failure_report_recovery_v1/public-mean-bounded-v1/complete-reader-derivation.json","blob_sha":"b2a4764d4e4596a21a162a966419a43b3861da7a","bytes":82421,"sha256":"a2d5cfe20e7db2fb643d27fe78955006891408bd98a141bad8c2723ca754c15c"}''')
EXPECTED = json.loads(r'''{"repository":"TrillionniumFoundation/HeptaTorch","original_run":51230348492,"original_job":158241887970,"original_head":"0bc78dacd4bbdfdf3d98d4aa300c681b8ebf0db0","original_workflow":".github/workflows/hia-f64-public-mean-ad-native-qualification.yml","original_artifact":17622314694,"original_artifact_name":"f64-public-mean-ad-actual-51230348492-1","original_artifact_bytes":4158859978,"original_artifact_declared_digest":"sha256:5447e6944ebae95282770abdc2f8276da152733734378e3287c24c0ef1665e15"}''')
EXPECTED_SELECTORS = json.loads(r'''[{"role":"tensor-outer-receipt","suffix":"hia-f64-public-mean-ad-51230348492-1/supervision-tensor/outer-receipt.json","json":true,"complete_json":true,"fields":[]},{"role":"tensor-outer-execution-receipt","suffix":"hia-f64-public-mean-ad-51230348492-1/supervision-tensor/execution-receipt.json","json":true,"complete_json":true,"fields":[]},{"role":"tensor-outer-progress","suffix":"hia-f64-public-mean-ad-51230348492-1/supervision-tensor/phase-progress.json","json":true,"complete_json":true,"fields":[]},{"role":"tensor-outer-top-level-error","suffix":"hia-f64-public-mean-ad-51230348492-1/supervision-tensor/outer-top-level-error.json","json":true,"complete_json":true,"fields":[]},{"role":"tensor-outer-stream-seal","suffix":"hia-f64-public-mean-ad-51230348492-1/supervision-tensor/complete-stream-seal.json","json":true,"complete_json":true,"fields":[]},{"role":"tensor-outer-stderr","suffix":"hia-f64-public-mean-ad-51230348492-1/supervision-tensor/collector.stderr","json":false},{"role":"tensor-post-validation-status","suffix":"hia-f64-public-mean-ad-51230348492-1/supervision-tensor/post-validation-status.json","json":true,"complete_json":true,"fields":[]},{"role":"tensor-post-validation-stderr","suffix":"hia-f64-public-mean-ad-51230348492-1/supervision-tensor/post-validation.stderr","json":false},{"role":"functional-outer-receipt","suffix":"hia-f64-public-mean-ad-51230348492-1/supervision-functional/outer-receipt.json","json":true,"complete_json":true,"fields":[]},{"role":"functional-outer-execution-receipt","suffix":"hia-f64-public-mean-ad-51230348492-1/supervision-functional/execution-receipt.json","json":true,"complete_json":true,"fields":[]},{"role":"functional-outer-progress","suffix":"hia-f64-public-mean-ad-51230348492-1/supervision-functional/phase-progress.json","json":true,"complete_json":true,"fields":[]},{"role":"functional-outer-top-level-error","suffix":"hia-f64-public-mean-ad-51230348492-1/supervision-functional/outer-top-level-error.json","json":true,"complete_json":true,"fields":[]},{"role":"functional-outer-stream-seal","suffix":"hia-f64-public-mean-ad-51230348492-1/supervision-functional/complete-stream-seal.json","json":true,"complete_json":true,"fields":[]},{"role":"functional-outer-stderr","suffix":"hia-f64-public-mean-ad-51230348492-1/supervision-functional/collector.stderr","json":false},{"role":"functional-post-validation-status","suffix":"hia-f64-public-mean-ad-51230348492-1/supervision-functional/post-validation-status.json","json":true,"complete_json":true,"fields":[]},{"role":"functional-post-validation-stderr","suffix":"hia-f64-public-mean-ad-51230348492-1/supervision-functional/post-validation.stderr","json":false},{"role":"tensor-torch-terminal","suffix":"hia-f64-public-mean-ad-51230348492-1/qualification-tensor/processes/torch/runner.json","json":true,"complete_json":true,"fields":[]},{"role":"tensor-native-a-terminal","suffix":"hia-f64-public-mean-ad-51230348492-1/qualification-tensor/processes/native-a/runner.json","json":true,"complete_json":true,"fields":[]},{"role":"tensor-native-b-terminal","suffix":"hia-f64-public-mean-ad-51230348492-1/qualification-tensor/processes/native-b/runner.json","json":true,"complete_json":true,"fields":[]},{"role":"functional-torch-terminal","suffix":"hia-f64-public-mean-ad-51230348492-1/qualification-functional/processes/torch/runner.json","json":true,"complete_json":true,"fields":[]},{"role":"functional-native-a-terminal","suffix":"hia-f64-public-mean-ad-51230348492-1/qualification-functional/processes/native-a/runner.json","json":true,"complete_json":true,"fields":[]},{"role":"functional-native-b-terminal","suffix":"hia-f64-public-mean-ad-51230348492-1/qualification-functional/processes/native-b/runner.json","json":true,"complete_json":true,"fields":[]},{"role":"tensor-torch-stderr","suffix":"hia-f64-public-mean-ad-51230348492-1/qualification-tensor/processes/torch/runner.stderr","json":false},{"role":"tensor-native-a-stderr","suffix":"hia-f64-public-mean-ad-51230348492-1/qualification-tensor/processes/native-a/runner.stderr","json":false},{"role":"tensor-native-b-stderr","suffix":"hia-f64-public-mean-ad-51230348492-1/qualification-tensor/processes/native-b/runner.stderr","json":false},{"role":"functional-torch-stderr","suffix":"hia-f64-public-mean-ad-51230348492-1/qualification-functional/processes/torch/runner.stderr","json":false},{"role":"functional-native-a-stderr","suffix":"hia-f64-public-mean-ad-51230348492-1/qualification-functional/processes/native-a/runner.stderr","json":false},{"role":"functional-native-b-stderr","suffix":"hia-f64-public-mean-ad-51230348492-1/qualification-functional/processes/native-b/runner.stderr","json":false},{"role":"tensor-collection-report","suffix":"hia-f64-public-mean-ad-51230348492-1/qualification-tensor/collection-report.json","json":true,"fields":["schema","status","public_call_form","complete_primary","primary_present","complete_retention_errors","complete_comparison_failures","actual_CPython","actual_Torch_in_collector","Tensor_methods_simulated","canonical_installation_modified","Runtime_loading_layer_derived","Tensor_operations_unchanged","old_image_qualification_transferred","candidate_installation_admitted","mean_application_qualified","full_PyTorch_qualification","original_supervisor","per_child_timeout_seconds","actual_Torch_reference_processes","actual_native_Runtime_processes","actual_native_paired_cases","actual_native_only_controls","complete_original_empty_Owner_proofs","actual_cold_paired_observations_equal"]},{"role":"functional-collection-report","suffix":"hia-f64-public-mean-ad-51230348492-1/qualification-functional/collection-report.json","json":true,"fields":["schema","status","public_call_form","complete_primary","primary_present","complete_retention_errors","complete_comparison_failures","actual_CPython","actual_Torch_in_collector","Tensor_methods_simulated","canonical_installation_modified","Runtime_loading_layer_derived","Tensor_operations_unchanged","old_image_qualification_transferred","candidate_installation_admitted","mean_application_qualified","full_PyTorch_qualification","original_supervisor","per_child_timeout_seconds","actual_Torch_reference_processes","actual_native_Runtime_processes","actual_native_paired_cases","actual_native_only_controls","complete_original_empty_Owner_proofs","actual_cold_paired_observations_equal"]},{"role":"tensor-torch-child-report","suffix":"hia-f64-public-mean-ad-51230348492-1/qualification-tensor/children/torch/child-report.json","json":true,"fields":["schema","status","public_call_form","backend","side","complete_primary","primary_present","complete_retention_errors","actual_CPython","actual_Torch","actual_native","native_Runtime_constructor_entered","boundary_begin_returned","boundary_finish_returned","suite_entered","suite_returned","original_Runtime_closed","original_dtype_closed","original_eleven_predicates_recomputed","complete_failed_private_begin_records","isolated_candidate_modules_removed","Tensor_methods_simulated","canonical_installation_modified","Runtime_loading_layer_derived","Tensor_operations_unchanged","old_image_qualification_transferred","candidate_installation_admitted","mean_application_qualified","full_PyTorch_qualification"]},{"role":"tensor-native-a-child-report","suffix":"hia-f64-public-mean-ad-51230348492-1/qualification-tensor/children/native-a/child-report.json","json":true,"fields":["schema","status","public_call_form","backend","side","complete_primary","primary_present","complete_retention_errors","actual_CPython","actual_Torch","actual_native","native_Runtime_constructor_entered","boundary_begin_returned","boundary_finish_returned","suite_entered","suite_returned","original_Runtime_closed","original_dtype_closed","original_eleven_predicates_recomputed","complete_failed_private_begin_records","isolated_candidate_modules_removed","Tensor_methods_simulated","canonical_installation_modified","Runtime_loading_layer_derived","Tensor_operations_unchanged","old_image_qualification_transferred","candidate_installation_admitted","mean_application_qualified","full_PyTorch_qualification"]},{"role":"tensor-native-b-child-report","suffix":"hia-f64-public-mean-ad-51230348492-1/qualification-tensor/children/native-b/child-report.json","json":true,"fields":["schema","status","public_call_form","backend","side","complete_primary","primary_present","complete_retention_errors","actual_CPython","actual_Torch","actual_native","native_Runtime_constructor_entered","boundary_begin_returned","boundary_finish_returned","suite_entered","suite_returned","original_Runtime_closed","original_dtype_closed","original_eleven_predicates_recomputed","complete_failed_private_begin_records","isolated_candidate_modules_removed","Tensor_methods_simulated","canonical_installation_modified","Runtime_loading_layer_derived","Tensor_operations_unchanged","old_image_qualification_transferred","candidate_installation_admitted","mean_application_qualified","full_PyTorch_qualification"]},{"role":"functional-torch-child-report","suffix":"hia-f64-public-mean-ad-51230348492-1/qualification-functional/children/torch/child-report.json","json":true,"fields":["schema","status","public_call_form","backend","side","complete_primary","primary_present","complete_retention_errors","actual_CPython","actual_Torch","actual_native","native_Runtime_constructor_entered","boundary_begin_returned","boundary_finish_returned","suite_entered","suite_returned","original_Runtime_closed","original_dtype_closed","original_eleven_predicates_recomputed","complete_failed_private_begin_records","isolated_candidate_modules_removed","Tensor_methods_simulated","canonical_installation_modified","Runtime_loading_layer_derived","Tensor_operations_unchanged","old_image_qualification_transferred","candidate_installation_admitted","mean_application_qualified","full_PyTorch_qualification"]},{"role":"functional-native-a-child-report","suffix":"hia-f64-public-mean-ad-51230348492-1/qualification-functional/children/native-a/child-report.json","json":true,"fields":["schema","status","public_call_form","backend","side","complete_primary","primary_present","complete_retention_errors","actual_CPython","actual_Torch","actual_native","native_Runtime_constructor_entered","boundary_begin_returned","boundary_finish_returned","suite_entered","suite_returned","original_Runtime_closed","original_dtype_closed","original_eleven_predicates_recomputed","complete_failed_private_begin_records","isolated_candidate_modules_removed","Tensor_methods_simulated","canonical_installation_modified","Runtime_loading_layer_derived","Tensor_operations_unchanged","old_image_qualification_transferred","candidate_installation_admitted","mean_application_qualified","full_PyTorch_qualification"]},{"role":"functional-native-b-child-report","suffix":"hia-f64-public-mean-ad-51230348492-1/qualification-functional/children/native-b/child-report.json","json":true,"fields":["schema","status","public_call_form","backend","side","complete_primary","primary_present","complete_retention_errors","actual_CPython","actual_Torch","actual_native","native_Runtime_constructor_entered","boundary_begin_returned","boundary_finish_returned","suite_entered","suite_returned","original_Runtime_closed","original_dtype_closed","original_eleven_predicates_recomputed","complete_failed_private_begin_records","isolated_candidate_modules_removed","Tensor_methods_simulated","canonical_installation_modified","Runtime_loading_layer_derived","Tensor_operations_unchanged","old_image_qualification_transferred","candidate_installation_admitted","mean_application_qualified","full_PyTorch_qualification"]},{"role":"tensor-torch-suite-progress","suffix":"hia-f64-public-mean-ad-51230348492-1/qualification-tensor/children/torch/suite-progress.json","json":true,"fields":["schema","status","backend","public_call_form","public_paired","public_native_only","errors","progress_errors","complete_original_AD_suite_report","actual_public_Tensor_or_package_calls","simulated_tensor_execution","original_71_case_suite_and_comparator_unchanged","cross_backend_comparison_performed"]},{"role":"tensor-native-a-suite-progress","suffix":"hia-f64-public-mean-ad-51230348492-1/qualification-tensor/children/native-a/native-adapter/suite-progress.json","json":true,"fields":["schema","status","backend","public_call_form","public_paired","public_native_only","errors","progress_errors","complete_original_AD_suite_report","actual_public_Tensor_or_package_calls","simulated_tensor_execution","original_71_case_suite_and_comparator_unchanged","cross_backend_comparison_performed"]},{"role":"tensor-native-b-suite-progress","suffix":"hia-f64-public-mean-ad-51230348492-1/qualification-tensor/children/native-b/native-adapter/suite-progress.json","json":true,"fields":["schema","status","backend","public_call_form","public_paired","public_native_only","errors","progress_errors","complete_original_AD_suite_report","actual_public_Tensor_or_package_calls","simulated_tensor_execution","original_71_case_suite_and_comparator_unchanged","cross_backend_comparison_performed"]},{"role":"functional-torch-suite-progress","suffix":"hia-f64-public-mean-ad-51230348492-1/qualification-functional/children/torch/suite-progress.json","json":true,"fields":["schema","status","backend","public_call_form","public_paired","public_native_only","errors","progress_errors","complete_original_AD_suite_report","actual_public_Tensor_or_package_calls","simulated_tensor_execution","original_71_case_suite_and_comparator_unchanged","cross_backend_comparison_performed"]},{"role":"functional-native-a-suite-progress","suffix":"hia-f64-public-mean-ad-51230348492-1/qualification-functional/children/native-a/native-adapter/suite-progress.json","json":true,"fields":["schema","status","backend","public_call_form","public_paired","public_native_only","errors","progress_errors","complete_original_AD_suite_report","actual_public_Tensor_or_package_calls","simulated_tensor_execution","original_71_case_suite_and_comparator_unchanged","cross_backend_comparison_performed"]},{"role":"functional-native-b-suite-progress","suffix":"hia-f64-public-mean-ad-51230348492-1/qualification-functional/children/native-b/native-adapter/suite-progress.json","json":true,"fields":["schema","status","backend","public_call_form","public_paired","public_native_only","errors","progress_errors","complete_original_AD_suite_report","actual_public_Tensor_or_package_calls","simulated_tensor_execution","original_71_case_suite_and_comparator_unchanged","cross_backend_comparison_performed"]},{"role":"tensor-comparison-a","suffix":"hia-f64-public-mean-ad-51230348492-1/qualification-tensor/comparison-a.json","json":true,"fields":["schema","status","public_call_form","complete_comparisons","original_71_case_comparator_unchanged","tolerance_used","source_predictions_used_as_oracle","NaN_class_only_original_payloads_retained","full_F64_mean_equivalence_claimed"]},{"role":"tensor-comparison-b","suffix":"hia-f64-public-mean-ad-51230348492-1/qualification-tensor/comparison-b.json","json":true,"fields":["schema","status","public_call_form","complete_comparisons","original_71_case_comparator_unchanged","tolerance_used","source_predictions_used_as_oracle","NaN_class_only_original_payloads_retained","full_F64_mean_equivalence_claimed"]},{"role":"functional-comparison-a","suffix":"hia-f64-public-mean-ad-51230348492-1/qualification-functional/comparison-a.json","json":true,"fields":["schema","status","public_call_form","complete_comparisons","original_71_case_comparator_unchanged","tolerance_used","source_predictions_used_as_oracle","NaN_class_only_original_payloads_retained","full_F64_mean_equivalence_claimed"]},{"role":"functional-comparison-b","suffix":"hia-f64-public-mean-ad-51230348492-1/qualification-functional/comparison-b.json","json":true,"fields":["schema","status","public_call_form","complete_comparisons","original_71_case_comparator_unchanged","tolerance_used","source_predictions_used_as_oracle","NaN_class_only_original_payloads_retained","full_F64_mean_equivalence_claimed"]}]''')

def need(value, message):
    if not value:
        raise ValueError("public mean dual-form original recovery SOURCE: " + message)

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def wanted(pin):
    return {key:pin[key] for key in ("blob_sha", "bytes", "sha256")}

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")

def decode(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))

def source_read(root, pin):
    part = Path(pin["path"])
    need(not part.is_absolute() and ".." not in part.parts, "fixed relative source path")
    path = root / part
    need(path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(),
         "canonical complete fixed source")
    raw = path.read_bytes()
    need(identity(raw) == wanted(pin) and path.read_bytes() == raw,
         "complete fixed source identity: " + pin["path"])
    return raw

def function_span(raw, name):
    parsed = ast.parse(raw, mode="exec")
    nodes = [node for node in parsed.body if isinstance(node, ast.FunctionDef) and node.name == name]
    need(len(nodes) == 1, "one exact top-level function " + name)
    node = nodes[0]
    lines = raw.decode("utf-8").splitlines(keepends=True)
    start = len("".join(lines[:node.lineno - 1]).encode("utf-8"))
    end = len("".join(lines[:node.end_lineno]).encode("utf-8"))
    return start, raw[start:end]

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and not sys.flags.optimize and sys.implementation.name == "cpython"
         and sys.version_info[:2] == (3, 12) and sys.flags.isolated
         and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated unoptimized actual CPython3.12")
    root, output = args.repository.absolute(), args.output.absolute()
    need(root.resolve(strict=True) == root and output.resolve() == output and not output.exists(),
         "canonical repository and fresh SOURCE output")
    output.mkdir(parents=True)
    report = dict(schema="heptatorch.public_mean.original-recovery.source-controls.v1",
        status="ENTERED", actual_CPython=True, actual_HTTP=False, actual_native=False,
        actual_Torch=False, original_native_reexecuted=False, original_Torch_reexecuted=False,
        original_failed_workflow_reclassified=False, qualification_granted=False,
        complete_controls=[], error=None)
    reader = None
    primary = None
    try:
        input_path = args.input.absolute()
        need(input_path == root / INPUT["path"] and input_path.resolve(strict=True) == input_path,
             "one complete fixed input path")
        raw = source_read(root, INPUT)
        need(hashlib.sha256(raw).hexdigest() == args.input_sha256 == INPUT["sha256"],
             "caller and SOURCE bind the same complete input")
        config = decode(raw)
        report["input_identity"] = identity(raw)
        need(config["schema"] == "heptatorch.original-allocation-failure-range-input.v1"
             and config["program_identity"] == wanted(READER),
             "unchanged original input schema and exact executing reader")
        reader_raw = source_read(root, READER)
        own_path = Path(__file__).absolute()
        need(own_path.resolve(strict=True) == own_path and not own_path.is_symlink(),
             "canonical executing SOURCE checker")
        own_raw = own_path.read_bytes()
        compile(own_raw, str(own_path), "exec", dont_inherit=True, optimize=0)
        compile(reader_raw, str(root / READER["path"]), "exec", dont_inherit=True, optimize=0)
        report["executing_source_identity"] = identity(own_raw)
        report["complete_controls"].append(dict(name="compile-both-generated-Python-programs", status="PASS"))
        derivation = decode(source_read(root, DERIVATION))
        parent_raw = source_read(root, derivation["before"]["pin"])
        need(derivation["before"]["source"].encode("utf-8") == parent_raw
             and derivation["after"]["source"].encode("utf-8") == reader_raw
             and derivation["after"]["pin"] == READER
             and derivation["input"] == INPUT
             and config["parent_reader"] == derivation["before"]["pin"],
             "complete derivation endpoints and fixed input")
        need(len(derivation["edits"]) == 1, "only one complete function edit")
        edit = derivation["edits"][0]
        at, before, after = edit["offset_bytes"], edit["before"].encode("utf-8"), edit["after"].encode("utf-8")
        need(function_span(parent_raw, "admit_original") == (at, before)
             and function_span(reader_raw, "admit_original") == (at, after),
             "the one edit is exactly the complete admit_original function")
        forward = parent_raw[:at] + after + parent_raw[at + len(before):]
        inverse = reader_raw[:at] + before + reader_raw[at + len(after):]
        need(parent_raw[at:at + len(before)] == before
             and reader_raw[at:at + len(after)] == after
             and forward == reader_raw and inverse == parent_raw,
             "whole reader forward and inverse, all other code byte-identical")
        report["complete_controls"].append(dict(name="one-function-whole-reader-forward-inverse",
                                                status="PASS", original=derivation["before"]["pin"],
                                                current=READER))
        parent_input = decode(source_read(root, config["parent_input"]))
        need(config["limits"] == parent_input["limits"] == derivation["original_limits"]
             == derivation["new_limits"], "all original range/member/request/cache limits unchanged")
        report["complete_controls"].append(dict(name="all-original-resource-limits-unchanged", status="PASS"))
        need(config["selectors"] == EXPECTED_SELECTORS and len(config["selectors"]) == 46
             and len({row["role"] for row in config["selectors"]}) == 46
             and len({row["suffix"] for row in config["selectors"]}) == 46
             and config["required_roles"] == ["tensor-outer-progress", "functional-outer-progress"],
             "closed exact46 source-derived selectors and both mandatory original progress files")
        scope = "hia-f64-public-mean-ad-" + str(EXPECTED["original_run"]) + "-1"
        need(config["original_scope_directory"] == scope
             and all(row["suffix"].startswith(scope + "/") for row in config["selectors"]),
             "only the one original run's fixed output scope")
        report["complete_controls"].append(dict(name="exact-source-derived-selector-population",
                                                status="PASS", count=46))
        intent = decode(source_read(root, config["original_failure_intent"]))
        capture = decode(source_read(root, config["original_failure_capture"]))
        need(intent["schema"] == "heptatorch.exact-run.single-terminal-log-intent.v1"
             and intent["run_id"] == EXPECTED["original_run"]
             and intent["job_id"] == EXPECTED["original_job"]
             and intent["head"] == EXPECTED["original_head"]
             and intent["workflow"] == EXPECTED["original_workflow"]
             and intent["run_attempt"] == 1
             and intent["run_conclusion"] == intent["job_conclusion"] == "failure",
             "complete root-captured exact failed run and job metadata")
        run, job = intent["complete_terminal_run"], intent["complete_terminal_job"]
        need(run["id"] == EXPECTED["original_run"] and run["head_sha"] == EXPECTED["original_head"]
             and run["path"] == EXPECTED["original_workflow"] and run["run_attempt"] == 1
             and run["status"] == "completed" and run["conclusion"] == "failure"
             and job["id"] == EXPECTED["original_job"] and job["run_id"] == EXPECTED["original_run"]
             and job["head_sha"] == EXPECTED["original_head"] and job["run_attempt"] == 1
             and job["status"] == "completed" and job["conclusion"] == "failure",
             "complete original API run and job fields, without another log GET")
        failed_steps = {
            47: "Execute public tensor mean with75 paired cases and24 controls per cold",
            48: "Execute public functional mean with75 paired cases and24 controls per cold",
            49: "Independently re-read both actual public forms and all300 strict comparisons",
        }
        for number, name in failed_steps.items():
            failed = [step for step in job["steps"] if step["number"] == number]
            need(len(failed) == 1 and failed[0]["status"] == "completed"
                 and failed[0]["conclusion"] == "failure" and failed[0]["name"] == name,
                 "both original collectors and the join failed; their precise causes remain pending original members")
        recorded = capture["source"]
        need(capture["schema"] == "heptatorch.exact-run.single-terminal-log-capture.v1"
             and capture["intent"] == config["original_failure_intent"]
             and capture["capture_attempts"] == capture["maximum_attempts"] == 1
             and capture["tool_returned"] is True and capture["automatic_retry_allowed"] is False
             and capture["experiment_status_inferred_from_transport"] is False
             and recorded["run_id"] == EXPECTED["original_run"]
             and recorded["job_id"] == EXPECTED["original_job"]
             and recorded["head"] == EXPECTED["original_head"]
             and recorded["workflow"] == EXPECTED["original_workflow"]
             and capture["complete_terminal"]["complete_identity"] == config["original_terminal_identity"],
             "one complete root-captured original terminal identity, never refetched here")
        metadata = decode(source_read(root, config["original_artifact_metadata"]))
        artifacts = [row for row in metadata["artifacts"] if row["id"] == EXPECTED["original_artifact"]]
        need(metadata["total_count"] == len(metadata["artifacts"]) == len(artifacts) == 1,
             "complete original metadata response for one exact artifact")
        artifact = artifacts[0]
        need(artifact["name"] == EXPECTED["original_artifact_name"]
             and artifact["size_in_bytes"] == EXPECTED["original_artifact_bytes"]
             and artifact["digest"] == EXPECTED["original_artifact_declared_digest"]
             and artifact["expired"] is False
             and artifact["workflow_run"]["id"] == EXPECTED["original_run"]
             and artifact["workflow_run"]["head_sha"] == EXPECTED["original_head"],
             "complete original artifact tuple; runtime reader must check live metadata again")
        report["complete_controls"].append(dict(name="original-failed-run-and-artifact-binding", status="PASS"))
        sources = {role:source_read(root, pin) for role, pin in config["original_sources"].items()}
        fixture = decode(sources["original_fixture"])
        outer_input = decode(sources["original_wrapper_input"])
        public_plan = decode(sources["original_public_plan"])
        selected = [row for row in outer_input["collectors"] if row["key"] == "f64_public_mean"]
        need(len(selected) == len(outer_input["collectors"]) == 1
             and selected[0]["driver"] == config["original_sources"]["original_driver"]
             and selected[0]["fixture"] == config["original_sources"]["original_fixture"]
             and selected[0]["fixture_argument"] == "--fixture-sha256"
             and selected[0]["fixture_path_argument"] is None
             and fixture["schema"] == "heptatorch.f64.mean-ad.public-fixture-input.v1"
             and fixture["status"] == "PENDING_ACTUAL_SOURCE_AND_NATIVE"
             and fixture["programs"]["driver"] == config["original_sources"]["original_driver"]
             and fixture["programs"]["suite"] == config["original_sources"]["original_suite"]
             and fixture["programs"]["public_suite"] == config["original_sources"]["original_public_suite"]
             and fixture["original_roles"]["process"] == config["original_sources"]["original_process"]
             and fixture["dependencies"]["supervisor"] == config["original_sources"]["original_process"]
             and fixture["public_plan"] == config["original_sources"]["original_public_plan"]
             and fixture["paired_cases"] == 75 and fixture["native_only_controls"] == 24
             and fixture["full_comparisons_planned"] == 150
             and fixture["empty_owner_proofs_per_cold_execution"] == 1
             and fixture["actual_reference_processes_planned"] == 1
             and fixture["actual_native_Runtime_processes_planned"] == 2
             and fixture["per_child_timeout_seconds"] == 600
             and fixture["call_forms"] == ["tensor", "functional"]
             and fixture["complete_public_comparisons_planned"] == 300
             and fixture["complete_public_native_controls_planned"] == 96
             and fixture["complete_public_empty_Owner_proofs_planned"] == 4
             and fixture["original_supervisor_unchanged"] is True
             and fixture["original_private_helper_unchanged"] is True
             and outer_input["wrapper"] == config["original_sources"]["original_wrapper"]
             and outer_input["original_process"] == config["original_sources"]["original_process"]
             and outer_input["limits"] == dict(execution_seconds=3600, cleanup_seconds=30, seal_seconds=60)
             and outer_input["claim_boundary"]["original_child_timeouts_seconds"] == [600, 600, 600],
             "both original public call forms, exact75/24 populations, three original children and unchanged limits")
        need(public_plan["schema"] == "heptatorch.f64.mean-ad.public-entry-plan.v1"
             and public_plan["original_AD_suite"] == config["original_sources"]["original_suite"]
             and public_plan["original_AD_plan"] == fixture["plan"]
             and public_plan["programs"]["public_suite"] == config["original_sources"]["original_public_suite"]
             and public_plan["call_forms"] == fixture["call_forms"]
             and len(public_plan["public_paired"]) == 4 and len(public_plan["public_native_only"]) == 10
             and public_plan["invocation"]["original_AD_paired"] == 71
             and public_plan["invocation"]["total_paired"] == 75
             and public_plan["invocation"]["original_native_only"] == 14
             and public_plan["invocation"]["total_native_only"] == 24,
             "public routing and unchanged original AD suite remain bound to the actual source-owned plans")
        registry = {pin["path"]:pin for pin in fixture["files"]}
        need(len(registry) == len(fixture["files"]) == 172
             and all(registry[pin["path"]] == pin for pin in fixture["programs"].values())
             and all(registry[pin["path"]] == pin for pin in fixture["original_roles"].values())
             and registry[fixture["public_plan"]["path"]] == fixture["public_plan"],
             "complete original fixture roles remain pinned to its physical source population")
        workflow = sources["original_workflow"].decode("utf-8")
        for literal in (
            'export F64_MEAN_SCOPE="$RUNNER_TEMP/hia-f64-public-mean-ad-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"',
            '--output "$F64_MEAN_SCOPE/supervision-tensor"',
            '--output "$F64_MEAN_SCOPE/supervision-functional"',
            '--output "$F64_MEAN_SCOPE/qualification-tensor"',
            '--output "$F64_MEAN_SCOPE/qualification-functional"',
            'driver.py collect --call-form tensor',
            'driver.py collect --call-form functional',
            'name: f64-public-mean-ad-actual-${{ github.run_id }}-${{ github.run_attempt }}'):
            need(literal in workflow, "original workflow output binding: " + literal)
        driver = sources["original_driver"].decode("utf-8")
        for literal in (
            'for name,backend,side in (("torch","torch",None),("native-a","native","a"),("native-b","native","b")):',
            'directory=out/"processes"/name',
            'child_out=out/"children"/name',
            'retain("final-child-report",lambda:base.write(out/"child-report.json",report))',
            'path=out/("suite-progress.json" if reference else "native-adapter/suite-progress.json")',
            'comparison_fact=base.write(out/("comparison-"+side+".json"),compared)',
            'fact=base.write_bytes(out/"collection-report.json",raw)',
            'compared=public_suite.compare_paired(actual_returns["native-"+side],actual_returns["torch"],public_plan,plan,suite)'):
            need(literal in driver, "unchanged original collector report/comparator binding: " + literal)
        wrapper = sources["original_wrapper"].decode("utf-8")
        for name in ("phase-progress.json", "execution-receipt.json", "outer-receipt.json",
                     "outer-top-level-error.json", "complete-stream-seal.json", "collector.stderr"):
            need(name in wrapper, "original outer output binding: " + name)
        public_suite = sources["original_public_suite"].decode("utf-8")
        need('self._outer["complete_original_AD_suite_report"] = report' in public_suite
             and 'report["complete_original_AD_suite_report"] = original' in public_suite
             and 'original = S.compare_paired(native_report["complete_original_AD_suite_report"],' in public_suite,
             "original nested AD progress and original comparator remain preserved, without recovery execution")
        report["complete_original_sources"] = config["original_sources"]
        report["complete_controls"].append(dict(name="original-source-fixture-and-output-paths", status="PASS"))
        reader = types.ModuleType("public_mean_original_failure_reader_source_controls")
        reader.__file__ = str(root / READER["path"])
        exec(compile(reader_raw, reader.__file__, "exec", dont_inherit=True, optimize=0), reader.__dict__)
        need(source_read(root, READER) == reader_raw, "whole loaded reader remains unchanged")
        reader.admit_original(config)
        report["complete_controls"].append(dict(name="accept-exact-original-public-mean-dual-form-tuple", status="PASS"))
        for key in EXPECTED:
            changed = copy.deepcopy(config)
            changed[key] = True if type(config[key]) is int else config[key] + "-changed"
            try:
                reader.admit_original(changed)
            except ValueError:
                report["complete_controls"].append(dict(name="reject-changed-" + key, status="REJECTED"))
            else:
                raise AssertionError("changed original tuple accepted: " + key)
        try:
            reader.admit_original(parent_input)
        except ValueError:
            report["complete_controls"].append(dict(name="reject-parent-typed-failure-tuple", status="REJECTED"))
        else:
            raise AssertionError("parent typed failure tuple accepted")
        report["complete_original_range_controls"] = reader.selftest(config["limits"])
        need(report["complete_original_range_controls"]["status"] == "PASS"
             and report["complete_original_range_controls"]["actual_HTTP"] is False
             and report["complete_original_range_controls"]["actual_native"] is False,
             "unchanged original range controls execute without HTTP or native")
        report["original_range_control_count"] = len(report["complete_original_range_controls"]["checks"])
        need(own_path.read_bytes() == own_raw and source_read(root, INPUT) == raw
             and source_read(root, READER) == reader_raw, "complete SOURCE inputs unchanged")
        report["status"] = "PASS_EXACT_PUBLIC_MEAN_RECOVERY_SOURCE_CONTROLS_ONLY"
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_EXACT_PUBLIC_MEAN_RECOVERY_SOURCE_CONTROLS"
        report["error"] = traceback.format_exc()
    finally:
        body = encode(report)
        path = output / "source-controls.json"
        with path.open("xb") as stream:
            stream.write(body)
        need(path.read_bytes() == body, "complete SOURCE report retained")
        if reader is not None and len(body) <= 1048576:
            reader.emit_file(path)
        else:
            print(json.dumps(dict(status=report["status"], complete_report=identity(body),
                                  path=path.name, console_is_index_only=True), sort_keys=True), flush=True)
    if primary is not None:
        raise primary

if __name__ == "__main__":
    main()
