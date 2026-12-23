#!/usr/bin/env python3
"""SOURCE controls for one exact bounded original Mean151 failure recovery."""
import argparse
import ast
import copy
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

READER = json.loads(r'''{"path":"continuation/native_failure_report_recovery_v1/mean151-bounded-v1/read_original_failure.py","blob_sha":"0a127384b10e241863bb4aa9c992905908a3feb0","bytes":35067,"sha256":"0c420f86e2a9234caa54f446ae803e2e1746b282e675df7bd59ae4e63edd67e9"}''')
INPUT = json.loads(r'''{"path":"continuation/native_failure_report_recovery_v1/mean151-bounded-v1/input.json","blob_sha":"cdbf92ee59b2ab2cb12fb308a4d6c645033887ca","bytes":13651,"sha256":"9e85e1c0e3bf98a1327f00ed34316115a13fe0cd17627a926ff0d30c4912d20d"}''')
DERIVATION = json.loads(r'''{"path":"continuation/native_failure_report_recovery_v1/mean151-bounded-v1/complete-reader-derivation.json","blob_sha":"bf5fba70fda601d60c33e3e7d2d6fb053855c569","bytes":83373,"sha256":"9e04ac4a77c97685dac86a314f714116a1ecb82429c62d5b55ccee3764d4d367"}''')
EXPECTED = json.loads(r'''{"repository":"TrillionniumFoundation/HeptaTorch","original_run":51225591490,"original_job":158228798002,"original_head":"e6f2fba1e155cd41fe66168cc9cd3898a65a2ec2","original_workflow":".github/workflows/hia-public-tensor-f32-multi-axis-mean-native.yml","original_artifact":17622811380,"original_artifact_name":"public-f32-multi-axis-mean-actual-51225591490-1","original_artifact_bytes":6697679387,"original_artifact_declared_digest":"sha256:ccb69ab0c7275aaf67534edd72af6236d680c8bb9a32950c42ae487d503476c3"}''')
EXPECTED_SELECTORS = json.loads(r'''[{"role":"outer-receipt","suffix":"hia-public-f32-multi-axis-mean-51225591490-1/collector-supervision/outer-receipt.json","json":true,"complete_json":true,"fields":[]},{"role":"outer-execution-receipt","suffix":"hia-public-f32-multi-axis-mean-51225591490-1/collector-supervision/execution-receipt.json","json":true,"complete_json":true,"fields":[]},{"role":"outer-progress","suffix":"hia-public-f32-multi-axis-mean-51225591490-1/collector-supervision/phase-progress.json","json":true,"complete_json":true,"fields":[]},{"role":"outer-top-level-error","suffix":"hia-public-f32-multi-axis-mean-51225591490-1/collector-supervision/outer-top-level-error.json","json":true,"complete_json":true,"fields":[]},{"role":"outer-stream-seal","suffix":"hia-public-f32-multi-axis-mean-51225591490-1/collector-supervision/complete-stream-seal.json","json":true,"complete_json":true,"fields":[]},{"role":"outer-stderr","suffix":"hia-public-f32-multi-axis-mean-51225591490-1/collector-supervision/collector.stderr","json":false},{"role":"post-validation-status","suffix":"hia-public-f32-multi-axis-mean-51225591490-1/collector-supervision/post-validation-status.json","json":true,"complete_json":true,"fields":[]},{"role":"post-validation-stderr","suffix":"hia-public-f32-multi-axis-mean-51225591490-1/collector-supervision/post-validation.stderr","json":false},{"role":"torch-terminal","suffix":"hia-public-f32-multi-axis-mean-51225591490-1/qualification/processes/torch/runner.json","json":true,"complete_json":true,"fields":[]},{"role":"native-a-terminal","suffix":"hia-public-f32-multi-axis-mean-51225591490-1/qualification/processes/native-a/runner.json","json":true,"complete_json":true,"fields":[]},{"role":"native-b-terminal","suffix":"hia-public-f32-multi-axis-mean-51225591490-1/qualification/processes/native-b/runner.json","json":true,"complete_json":true,"fields":[]},{"role":"torch-stderr","suffix":"hia-public-f32-multi-axis-mean-51225591490-1/qualification/processes/torch/runner.stderr","json":false},{"role":"native-a-stderr","suffix":"hia-public-f32-multi-axis-mean-51225591490-1/qualification/processes/native-a/runner.stderr","json":false},{"role":"native-b-stderr","suffix":"hia-public-f32-multi-axis-mean-51225591490-1/qualification/processes/native-b/runner.stderr","json":false},{"role":"collection-report","suffix":"hia-public-f32-multi-axis-mean-51225591490-1/qualification/collection-report.json","json":true,"fields":["schema","status","complete_primary","primary_present","complete_retention_errors","actual_CPython","actual_Torch_in_collector","original_supervisor","per_child_timeout_seconds","Tensor_methods_simulated","canonical_installation_modified","candidate_installation_admitted","full_PyTorch_qualification","actual_Torch_reference_processes","actual_native_Runtime_processes","native_only_controls_passed","complete_original_empty_Owner_proofs"]},{"role":"torch-child-report","suffix":"hia-public-f32-multi-axis-mean-51225591490-1/qualification/children/torch/child-report.json","json":true,"fields":["schema","status","backend","side","complete_primary","primary_present","complete_retention_errors","actual_CPython","actual_Torch","actual_native","native_Runtime_constructor_entered","boundary_begin_returned","boundary_finish_returned","suite_entered","suite_returned","original_Runtime_closed","original_dtype_closed","Tensor_methods_simulated","canonical_installation_modified","candidate_installation_admitted","full_PyTorch_qualification"]},{"role":"native-a-child-report","suffix":"hia-public-f32-multi-axis-mean-51225591490-1/qualification/children/native-a/child-report.json","json":true,"fields":["schema","status","backend","side","complete_primary","primary_present","complete_retention_errors","actual_CPython","actual_Torch","actual_native","native_Runtime_constructor_entered","boundary_begin_returned","boundary_finish_returned","suite_entered","suite_returned","original_Runtime_closed","original_dtype_closed","Tensor_methods_simulated","canonical_installation_modified","candidate_installation_admitted","full_PyTorch_qualification"]},{"role":"native-b-child-report","suffix":"hia-public-f32-multi-axis-mean-51225591490-1/qualification/children/native-b/child-report.json","json":true,"fields":["schema","status","backend","side","complete_primary","primary_present","complete_retention_errors","actual_CPython","actual_Torch","actual_native","native_Runtime_constructor_entered","boundary_begin_returned","boundary_finish_returned","suite_entered","suite_returned","original_Runtime_closed","original_dtype_closed","Tensor_methods_simulated","canonical_installation_modified","candidate_installation_admitted","full_PyTorch_qualification"]},{"role":"torch-suite-report","suffix":"hia-public-f32-multi-axis-mean-51225591490-1/qualification/children/torch/suite-report.json","json":true,"fields":["schema","status","backend","error","diagnostics","Tensor_methods_simulated","full_PyTorch_qualification"]},{"role":"native-a-suite-report","suffix":"hia-public-f32-multi-axis-mean-51225591490-1/qualification/children/native-a/suite-report.json","json":true,"fields":["schema","status","backend","error","diagnostics","Tensor_methods_simulated","full_PyTorch_qualification"]},{"role":"native-b-suite-report","suffix":"hia-public-f32-multi-axis-mean-51225591490-1/qualification/children/native-b/suite-report.json","json":true,"fields":["schema","status","backend","error","diagnostics","Tensor_methods_simulated","full_PyTorch_qualification"]}]''')

def need(value, message):
    if not value:
        raise ValueError("Mean151 original recovery SOURCE: " + message)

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
    report = dict(schema="heptatorch.mean151.original-recovery.source-controls.v1",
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
        scope = "hia-public-f32-multi-axis-mean-" + str(EXPECTED["original_run"]) + "-1"
        need(config["original_scope_directory"] == scope
             and all(row["suffix"].startswith(scope + "/") for row in config["selectors"]),
             "only the one original run's fixed output scope")
        report["complete_controls"].append(dict(name="exact-source-derived-selector-population",
                                                status="PASS", count=21))
        state = decode(source_read(root, config["original_failure_state"]))
        need(state["run"] == dict(id=EXPECTED["original_run"], job_id=EXPECTED["original_job"],
             head=EXPECTED["original_head"], workflow=EXPECTED["original_workflow"],
             run_conclusion="failure", job_conclusion="failure")
             and state["additional_job_log_get_allowed"] is False
             and state["actual_new_native_or_Torch_run"] is False
             and state["qualification_granted"] is False,
             "complete root-captured original failure state and no additional job log GET")
        artifacts = [row for row in state["artifact_metadata"]["artifacts"]
                     if row["id"] == EXPECTED["original_artifact"]]
        need(len(artifacts) == 1, "one exact root-captured original artifact")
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
        selected = [row for row in outer_input["collectors"] if row["key"] == "mean151"]
        need(len(selected) == 1
             and selected[0]["driver"] == config["original_sources"]["original_driver"]
             and selected[0]["fixture"] == config["original_sources"]["original_fixture"]
             and fixture["programs"]["driver"] == config["original_sources"]["original_driver"]
             and fixture["programs"]["suite"] == config["original_sources"]["original_suite"]
             and outer_input["wrapper"] == config["original_sources"]["original_wrapper"]
             and outer_input["original_process"] == config["original_sources"]["original_process"]
             and outer_input["limits"] == dict(execution_seconds=3600, cleanup_seconds=30, seal_seconds=60),
             "original collector, wrapper, fixture, suite, process and limits")
        workflow = sources["original_workflow"].decode("utf-8")
        for literal in (
            'export MEAN_SCOPE="$RUNNER_TEMP/hia-public-f32-multi-axis-mean-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"',
            '--output "$MEAN_SCOPE/collector-supervision"',
            '--output "$MEAN_SCOPE/qualification"',
            'name: public-f32-multi-axis-mean-actual-${{ github.run_id }}-${{ github.run_attempt }}'):
            need(literal in workflow, "original workflow output binding: " + literal)
        report["complete_original_sources"] = config["original_sources"]
        report["complete_controls"].append(dict(name="original-source-fixture-and-output-paths", status="PASS"))
        reader = types.ModuleType("mean151_original_failure_reader_source_controls")
        reader.__file__ = str(root / READER["path"])
        exec(compile(reader_raw, reader.__file__, "exec", dont_inherit=True, optimize=0), reader.__dict__)
        need(source_read(root, READER) == reader_raw, "whole loaded reader remains unchanged")
        reader.admit_original(config)
        report["complete_controls"].append(dict(name="accept-exact-original-Mean151-tuple", status="PASS"))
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
        report["status"] = "PASS_EXACT_MEAN151_RECOVERY_SOURCE_CONTROLS_ONLY"
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_EXACT_MEAN151_RECOVERY_SOURCE_CONTROLS"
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
