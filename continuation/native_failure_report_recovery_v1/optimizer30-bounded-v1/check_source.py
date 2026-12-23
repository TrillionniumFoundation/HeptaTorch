#!/usr/bin/env python3
"""SOURCE controls for one exact bounded original Optimizer30 failure recovery."""
import argparse
import ast
import copy
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

READER = json.loads(r'''{"path":"continuation/native_failure_report_recovery_v1/optimizer30-bounded-v1/read_original_failure.py","blob_sha":"d2361bce05feb1ab92b0685086ea5f17897fcb7f","bytes":35074,"sha256":"7809709eea4e70b22d353ae884cbcf0534f2b4f8919a4aff2e33d943f3110e66"}''')
INPUT = json.loads(r'''{"path":"continuation/native_failure_report_recovery_v1/optimizer30-bounded-v1/input.json","blob_sha":"98b87f0085cc965117c2544b6a39d6f005fb0138","bytes":16398,"sha256":"ecec3dcced9da4cf6dcb550b1de78e45bb7a6c3d81d93419fdcd675016427d06"}''')
DERIVATION = json.loads(r'''{"path":"continuation/native_failure_report_recovery_v1/optimizer30-bounded-v1/complete-reader-derivation.json","blob_sha":"79d531351d630b1c80b1ec640b0a3e534d7d4910","bytes":85370,"sha256":"4a87eafaff296401f02139c3d5993005adaa14db34612e575de3c75c383d0234"}''')
EXPECTED = json.loads(r'''{"repository":"TrillionniumFoundation/HeptaTorch","original_run":51225591400,"original_job":158228798436,"original_head":"e6f2fba1e155cd41fe66168cc9cd3898a65a2ec2","original_workflow":".github/workflows/hia-optimizer-recursive-loading-native.yml","original_artifact":17624035041,"original_artifact_name":"public-optimizer-candidate-actual-51225591400-1","original_artifact_bytes":14540352608,"original_artifact_declared_digest":"sha256:80f793130c5e45e11a4d33c33178986db246fc9c50a50d0282f41a87ed758013"}''')
EXPECTED_SELECTORS = json.loads(r'''[{"role":"outer-receipt","suffix":"hia-public-optimizer-candidate-51225591400-1/collector-supervision/outer-receipt.json","json":true,"complete_json":true,"fields":[]},{"role":"outer-execution-receipt","suffix":"hia-public-optimizer-candidate-51225591400-1/collector-supervision/execution-receipt.json","json":true,"complete_json":true,"fields":[]},{"role":"outer-progress","suffix":"hia-public-optimizer-candidate-51225591400-1/collector-supervision/phase-progress.json","json":true,"complete_json":true,"fields":[]},{"role":"outer-top-level-error","suffix":"hia-public-optimizer-candidate-51225591400-1/collector-supervision/outer-top-level-error.json","json":true,"complete_json":true,"fields":[]},{"role":"outer-stream-seal","suffix":"hia-public-optimizer-candidate-51225591400-1/collector-supervision/complete-stream-seal.json","json":true,"complete_json":true,"fields":[]},{"role":"outer-stderr","suffix":"hia-public-optimizer-candidate-51225591400-1/collector-supervision/collector.stderr","json":false},{"role":"post-validation-status","suffix":"hia-public-optimizer-candidate-51225591400-1/collector-supervision/post-validation-status.json","json":true,"complete_json":true,"fields":[]},{"role":"post-validation-stderr","suffix":"hia-public-optimizer-candidate-51225591400-1/collector-supervision/post-validation.stderr","json":false},{"role":"reference-terminal","suffix":"hia-public-optimizer-candidate-51225591400-1/qualification/processes/reference/runner.json","json":true,"complete_json":true,"fields":[]},{"role":"native-a-terminal","suffix":"hia-public-optimizer-candidate-51225591400-1/qualification/processes/native-a/runner.json","json":true,"complete_json":true,"fields":[]},{"role":"native-b-terminal","suffix":"hia-public-optimizer-candidate-51225591400-1/qualification/processes/native-b/runner.json","json":true,"complete_json":true,"fields":[]},{"role":"reference-stderr","suffix":"hia-public-optimizer-candidate-51225591400-1/qualification/processes/reference/runner.stderr","json":false},{"role":"native-a-stderr","suffix":"hia-public-optimizer-candidate-51225591400-1/qualification/processes/native-a/runner.stderr","json":false},{"role":"native-b-stderr","suffix":"hia-public-optimizer-candidate-51225591400-1/qualification/processes/native-b/runner.stderr","json":false},{"role":"collection-report","suffix":"hia-public-optimizer-candidate-51225591400-1/qualification/report.json","json":true,"fields":["schema","status","population","population_count","complete_primary","primary_present","complete_retention_errors","actual_CPython","actual_native","actual_Torch","execution_flags_from_complete_child_reports","expected_reference_processes","expected_native_processes","actual_completed_reference_processes","actual_completed_native_processes","complete_original_exact_comparisons","actual_original_Tensor_Owners","original_comparator_modified","address_normalization","original_names_guard_modified","original_scenarios_modified","canonical_installation_modified","candidate_installation_admitted","full_Optimizer_qualified"]},{"role":"reference-child-report","suffix":"hia-public-optimizer-candidate-51225591400-1/qualification/children/reference/report.json","json":true,"fields":["schema","status","population","backend","side","complete_primary","primary_present","complete_retention_errors","actual_CPython","actual_native_executed","actual_Torch_executed","reference_only","optimizer_candidate_loaded","native_constructor_entered","native_qualification_granted","old_image_qualification_transferred","original_comparator_modified","address_normalization","source_population","case_outputs","complete_cleanup","complete_private_finish","isolated_candidate_modules_removed","full_Optimizer_qualified"]},{"role":"native-a-child-report","suffix":"hia-public-optimizer-candidate-51225591400-1/qualification/children/native-a/report.json","json":true,"fields":["schema","status","population","backend","side","complete_primary","primary_present","complete_retention_errors","actual_CPython","actual_native_executed","actual_Torch_executed","reference_only","optimizer_candidate_loaded","native_constructor_entered","native_qualification_granted","old_image_qualification_transferred","original_comparator_modified","address_normalization","source_population","case_outputs","complete_cleanup","complete_private_finish","isolated_candidate_modules_removed","full_Optimizer_qualified"]},{"role":"native-b-child-report","suffix":"hia-public-optimizer-candidate-51225591400-1/qualification/children/native-b/report.json","json":true,"fields":["schema","status","population","backend","side","complete_primary","primary_present","complete_retention_errors","actual_CPython","actual_native_executed","actual_Torch_executed","reference_only","optimizer_candidate_loaded","native_constructor_entered","native_qualification_granted","old_image_qualification_transferred","original_comparator_modified","address_normalization","source_population","case_outputs","complete_cleanup","complete_private_finish","isolated_candidate_modules_removed","full_Optimizer_qualified"]},{"role":"native-a-to-reference-original-strict-result","suffix":"hia-public-optimizer-candidate-51225591400-1/qualification/comparisons/native-a-to-reference-original-strict-result.json","json":true,"complete_json":true,"fields":[]},{"role":"native-b-to-reference-original-strict-result","suffix":"hia-public-optimizer-candidate-51225591400-1/qualification/comparisons/native-b-to-reference-original-strict-result.json","json":true,"complete_json":true,"fields":[]},{"role":"native-a-to-native-b-original-strict-result","suffix":"hia-public-optimizer-candidate-51225591400-1/qualification/comparisons/native-a-to-native-b-original-strict-result.json","json":true,"complete_json":true,"fields":[]}]''')

def need(value, message):
    if not value:
        raise ValueError("Optimizer30 original recovery SOURCE: " + message)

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
    report = dict(schema="heptatorch.optimizer30.original-recovery.source-controls.v1",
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
        need(config["selectors"] == EXPECTED_SELECTORS and len(config["selectors"]) == 21
             and len({row["role"] for row in config["selectors"]}) == 21
             and len({row["suffix"] for row in config["selectors"]}) == 21
             and config["required_roles"] == ["outer-progress"],
             "closed exact21 source-derived selectors and mandatory original progress")
        scope = "hia-public-optimizer-candidate-" + str(EXPECTED["original_run"]) + "-1"
        need(config["original_scope_directory"] == scope
             and all(row["suffix"].startswith(scope + "/") for row in config["selectors"]),
             "only the one original run's fixed output scope")
        report["complete_controls"].append(dict(name="exact-source-derived-selector-population",
                                                status="PASS", count=21))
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
        failed = [step for step in job["steps"] if step["number"] == 48]
        need(len(failed) == 1 and failed[0]["status"] == "completed"
             and failed[0]["conclusion"] == "failure"
             and failed[0]["name"] ==
                 "Execute all original optimizer30 cases in two native processes and one fixed Torch process",
             "the original collector step failed; the precise cause remains pending original members")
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
        selected = [row for row in outer_input["collectors"] if row["key"] == "optimizer629f"]
        need(len(selected) == 1
             and selected[0]["driver"] == config["original_sources"]["original_driver"]
             and selected[0]["fixture"] == config["original_sources"]["original_fixture"]
             and selected[0]["fixture_argument"] == "--input-sha256"
             and selected[0]["fixture_path_argument"] == "--input"
             and fixture["program"] == config["original_sources"]["original_driver"]
             and fixture["roles"]["optimizer_cases"] == config["original_sources"]["original_cases"]
             and fixture["roles"]["observer"] == config["original_sources"]["original_observer"]
             and fixture["roles"]["readback"] == config["original_sources"]["original_readback"]
             and fixture["roles"]["process"] == config["original_sources"]["original_process"]
             and fixture["population"] == "optimizer" and fixture["population_count"] == 30
             and len(fixture["expected_case_names"]) == 30
             and len(set(fixture["expected_case_names"])) == 30
             and fixture["reference_processes"] == 1 and fixture["native_processes"] == 2
             and fixture["supervisor_timeout_seconds"] == 600
             and fixture["original_comparator_modified"] is False
             and fixture["original_names_guard_modified"] is False
             and fixture["original_scenarios_modified"] is False
             and fixture["address_normalization"] is False
             and outer_input["wrapper"] == config["original_sources"]["original_wrapper"]
             and outer_input["original_process"] == config["original_sources"]["original_process"]
             and outer_input["limits"] == dict(execution_seconds=3600, cleanup_seconds=30, seal_seconds=60)
             and outer_input["claim_boundary"]["original_child_timeouts_seconds"] == [600, 600, 600],
             "original optimizer30 driver, cases, observer, comparator, process and limits")
        registry = {pin["path"]:pin for pin in fixture["files"]}
        need(len(registry) == len(fixture["files"]) == fixture["source_files"]
             and registry[fixture["program"]["path"]] == fixture["program"]
             and all(registry[pin["path"]] == pin for pin in fixture["roles"].values()),
             "complete original fixture roles remain pinned to its physical source population")
        workflow = sources["original_workflow"].decode("utf-8")
        for literal in (
            'export MEAN_SCOPE="$RUNNER_TEMP/hia-public-optimizer-candidate-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"',
            '--output "$MEAN_SCOPE/collector-supervision"',
            '--output "$MEAN_SCOPE/qualification"',
            'name: public-optimizer-candidate-actual-${{ github.run_id }}-${{ github.run_attempt }}'):
            need(literal in workflow, "original workflow output binding: " + literal)
        driver = sources["original_driver"].decode("utf-8")
        for literal in (
            'jobs = [("reference", "a", interpreter), ("native", "a", native_python),',
            '("native", "b", native_python)]',
            'label = "reference" if backend == "reference" else "native-"+side',
            'process_dir, child_out = out/"processes"/label, out/"children"/label',
            'child_out/"report.json", label)',
            'C.write(out/"report.json", report)',
            'out/"comparisons"/(label+"-original-strict-result.json")',
            'reader.compare_population(C, "optimizer", left, right, context["modules"])'):
            need(literal in driver, "unchanged original collector report/comparator binding: " + literal)
        report["complete_original_sources"] = config["original_sources"]
        report["complete_controls"].append(dict(name="original-source-fixture-and-output-paths", status="PASS"))
        reader = types.ModuleType("optimizer30_original_failure_reader_source_controls")
        reader.__file__ = str(root / READER["path"])
        exec(compile(reader_raw, reader.__file__, "exec", dont_inherit=True, optimize=0), reader.__dict__)
        need(source_read(root, READER) == reader_raw, "whole loaded reader remains unchanged")
        reader.admit_original(config)
        report["complete_controls"].append(dict(name="accept-exact-original-Optimizer30-tuple", status="PASS"))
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
        report["status"] = "PASS_EXACT_OPTIMIZER30_RECOVERY_SOURCE_CONTROLS_ONLY"
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_EXACT_OPTIMIZER30_RECOVERY_SOURCE_CONTROLS"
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
