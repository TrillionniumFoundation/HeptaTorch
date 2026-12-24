#!/usr/bin/env python3
"""Read both complete stopped finite SOURCE reports and every original physical input."""
import argparse
import copy
import hashlib
import json
from pathlib import Path, PurePosixPath
import os
import stat
import sys
import traceback

FIXED = json.loads(r'''{"finite_input":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/finite-literal-group-interface-v1/source-input.json","blob_sha":"ad0f0251f0a70f0a060f42779bd24d0331cf7108","bytes":371373,"sha256":"1772259a6a4324b0095cbcdc4cb1cd4b35223621475314286621c5f256ba137a"},"finite_source":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/finite-literal-group-interface-v1/source_controls.py","blob_sha":"d1b8f266ba64c4731978b15adb72467b31fb0aa7","bytes":39317,"sha256":"004358b8041295bfd1e6c26c4942dde4a4b41f450e276d8156c002503da71204"},"original_return_boundary":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/finite-return-boundary-v1/original_source_boundary.py","blob_sha":"2ca04096f6767f679b78dabef690013b14102a25","bytes":11864,"sha256":"082a3e3fc02f7961ba50dc946f51f7d6023348ef4a5bf573f81330542d5eb037"},"original_parser":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/public-parser-inputs.json","blob_sha":"23ed5d2353b80f80351b9ffed846397bbdd5a1a3","bytes":40262,"sha256":"2e933610aa5da1ed90d6b5a35e4cbf31cc89b87081c1ce9e90d7be2c87ad12c0"},"physical":{"path":"tests/public_tensor_training_main3908_v1/common.py","blob_sha":"e0977580621dbc7eea905ad0e0aabde87f81ce84","bytes":5097,"sha256":"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0"}}''')
SELF_PATH = "continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/finite-literal-group-interface-v1/source_gate.py"
INPUT_PATH = "continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/finite-literal-group-interface-v1/workflow-input.json"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
REPORT_LIMIT = 16 * 1024 * 1024
INPUT_LIMIT = 64 * 1024 * 1024
SCHEMA = "heptatorch.public-logical.finite-return-boundary-stopped-source-gate.v1"


def need(ok, message):
    if not ok:
        raise ValueError("current finite stopped SOURCE: " + message)


def identity(raw):
    need(type(raw) is bytes, "whole bytes")
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def wanted(pin):
    return {key:pin[key] for key in ("blob_sha", "bytes", "sha256")}


def decode(raw):
    def pairs(items):
        value = {}
        for key, item in items:
            need(key not in value, "duplicate JSON key")
            value[key] = item
        return value
    return json.loads(raw, object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def whole(path, limit=INPUT_LIMIT):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and not path.is_symlink(), "canonical whole file")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and 0 <= before.st_size <= limit,
         "bounded regular whole input")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(all(getattr(opened, key) == getattr(before, key) for key in FIELDS), "whole opened identity")
        raw = stream.read(before.st_size + 1)
        after = os.fstat(stream.fileno())
    final = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, key) == getattr(after, key)
         == getattr(final, key) for key in FIELDS), "whole stopped physical custody")
    return raw, dict(path=str(path), identity=identity(raw),
                     physical={key:getattr(final, key) for key in FIELDS})


def original_fact(fact):
    return dict(path=fact["path"],
                identity={key:fact["identity"][key] for key in ("bytes", "sha256")},
                physical=fact["physical"])


def validate_exit(value):
    need(value["schema"] == "heptatorch.public-logical.current-finite-source-exit.v1"
         and value["exit_code"] == value["pin_exit_code"] == 0
         and value["source_invoked"] is True, "finite SOURCE process exited exactly zero")
    need(value["child_seconds"] == 600 and value["kill_after_seconds"] == 30
         and value["source_only"] is value["composition_is_HELD"] is True
         and value["actual_native"] is value["actual_Torch"] is False,
         "original finite SOURCE budget and scope")


def validate_reports(report, old, I, old_input, facts, old_fact):
    need(report["schema"] == "heptatorch.public-logical.current-finite-collector-source.v1"
         and report["status"] == "PASS_ACTUAL_CPYTHON_CURRENT_LOGICAL_COLLECTOR_SOURCE_ONLY"
         and report["fixture"] == FIXED["finite_input"]
         and report["actual_CPython"] is report["source_only"] is report["composition_is_HELD"] is True
         and report["primary_present"] is False and report["complete_retention_errors"] == [],
         "complete current actual SOURCE report")
    for key in ("current_native_context_executed", "actual_native", "actual_Torch", "actual_HIA_compiler",
                "Runtime_constructed", "Tensor_constructed", "Owner_constructed",
                "source_predictions_used_as_oracle", "numerical_qualification_claimed",
                "old_ATen_qualification_transferred", "full_domain_qualification"):
        need(report[key] is False, "SOURCE cannot claim native permission: " + key)
    need(report["complete_admitted_composition"] is None
         and report["complete_expected_current_composition"] == I["expected_current_composition"],
         "expected current composition is separate from actual admission")
    need(report["passed_controls"] == len(report["controls"]) == I["control_count"] == 91
         and [row["name"] for row in report["controls"]] == I["control_names"]
         and all(row["status"] == "PASS" for row in report["controls"]),
         "all91 exact original55/current26/return10 controls")
    compiled = [pin for pin in I["files"] if pin["path"].endswith(".py")]
    need(report["complete_file_count"] == I["complete_file_count"] == len(I["files"]) == 1025
         and report["complete_python_count"] == I["complete_python_count"] == len(compiled) == 371
         and report["compiled"] == compiled, "all1025 inputs and371 complete compiled Python bodies")
    paths = {pin["path"] for pin in I["files"]} | {FIXED["finite_input"]["path"]}
    expected = {facts[path]["path"]:original_fact(facts[path]) for path in paths}
    need(len(expected) == 1026 and report["complete_inputs_before"] == expected
         and report["complete_original_inputs_after"] == expected
         and report["all_complete_inputs_unchanged"] is True,
         "all1026 current full physical input receipts unchanged")
    need(old["schema"] == "heptatorch.public-logical.finite-collector-source.v1"
         and old["status"] == "PASS_ACTUAL_CPYTHON_LOGICAL_COLLECTOR_SOURCE_ONLY"
         and old["fixture"] == I["original_source_input"]
         and old["passed_controls"] == len(old["controls"]) == old_input["control_count"] == 55
         and [row["name"] for row in old["controls"]] == old_input["control_names"]
         and all(row["status"] == "PASS" for row in old["controls"])
         and report["controls"][:55] == old["controls"]
         and report["complete_original55_report"] == dict(fact=original_fact(old_fact), value=old),
         "entire separately retained original55 report and all original control details")
    need(old["actual_CPython"] is old["source_only"] is old["composition_is_HELD"] is True
         and old["complete_admitted_composition"] is None and old["primary_present"] is False
         and old["complete_retention_errors"] == []
         and all(old[key] is False for key in ("actual_native", "actual_Torch", "actual_HIA_compiler",
             "Runtime_constructed", "Tensor_constructed", "Owner_constructed",
             "source_predictions_used_as_oracle", "numerical_qualification_claimed",
             "old_ATen_qualification_transferred", "full_domain_qualification")),
         "unchanged original SOURCE permission and error boundaries")
    old_files = old_input["files"]
    old_python = [pin for pin in old_files if pin["path"].endswith(".py")]
    old_paths = {pin["path"] for pin in old_files} | {I["original_source_input"]["path"]}
    old_expected = {facts[path]["path"]:original_fact(facts[path]) for path in old_paths}
    need(old["complete_file_count"] == len(old_files) == 701
         and old["complete_python_count"] == len(old_python) == 276
         and old["compiled"] == old_python and len(old_expected) == 702
         and old["complete_inputs_before"] == old["complete_original_inputs_after"] == old_expected
         and old["all_complete_inputs_unchanged"] is True, "all original701 physical inputs and276 bodies")
    need(report["numeric_fixtures"] == I["numeric_fixtures"]
         and report["complete_original_finite_counts"] ==
             dict(calls=840, reference=1680, cold=840, native=16, torch=8)
         and report["complete_original_plan_sources"] == old_input["original_case_sources"],
         "all eight original finite populations, plans and refusal scope")


def rejection_controls(report, old, I, old_input, facts, old_fact, exit_value):
    rows = []
    for name, mutation, fragment in (
        ("missing-current-control", lambda v:v["controls"].pop(), "all91"),
        ("false-native-qualification", lambda v:v.update(actual_native=True), "SOURCE cannot claim native"),
        ("missing-current-compiled-body", lambda v:v["compiled"].pop(), "all1025"),
        ("missing-current-physical-input", lambda v:v["complete_inputs_before"].pop(
            next(iter(v["complete_inputs_before"]))), "all1026"),
        ("inflated-admitted-composition", lambda v:v.update(complete_admitted_composition={}), "expected current"),
        ("changed-original55-detail", lambda v:v["complete_original55_report"]["value"].update(
            passed_controls=54), "entire separately retained original55"),
        ("missing-finite-family", lambda v:v["numeric_fixtures"].pop(next(iter(v["numeric_fixtures"]))),
            "all eight original")):
        value = copy.deepcopy(report)
        mutation(value)
        try:
            validate_reports(value, old, I, old_input, facts, old_fact)
        except ValueError as error:
            need(fragment in str(error), "intended postgate rejection " + name)
            rows.append(dict(name=name, status="PASS", complete_error=str(error)))
        else:
            raise ValueError("finite postgate accepted " + name)
    value = dict(exit_value, exit_code=1)
    try:
        validate_exit(value)
    except ValueError as error:
        need("exited exactly zero" in str(error), "intended finite exit rejection")
        rows.append(dict(name="nonzero-finite-SOURCE-exit", status="PASS", complete_error=str(error)))
    else:
        raise ValueError("finite postgate accepted nonzero SOURCE exit")
    need(len(rows) == 8, "all eight complete finite postgate rejections")
    return rows


def run(args, output):
    root,scope = args.repository.absolute(),args.scope.absolute()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.platform == "linux" and os.uname().machine == "x86_64"
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize and __debug__,"actual isolated complete CPython3.12 SOURCE gate")
    need(root == root.resolve(strict=True) == Path.cwd().resolve(strict=True)
         and root == Path(os.environ["GITHUB_WORKSPACE"])/".canonical-source",
         "actual canonical SOURCE checkout")
    run_id,attempt = os.environ["GITHUB_RUN_ID"],os.environ["GITHUB_RUN_ATTEMPT"]
    need(run_id.isdecimal() and attempt.isdecimal() and int(run_id)>0 and int(attempt)>0,
         "actual current SOURCE run and attempt")
    need(scope == Path(os.environ["RUNNER_TEMP"])/("heptatorch-logical-finite-return-source-"+run_id+"-"+attempt)
         and scope.resolve(strict=True) == scope and scope.is_dir() and not scope.is_symlink(),
         "exact independent stopped finite SOURCE scope")
    need(args.input.absolute() == root/INPUT_PATH,"one exact current workflow input")
    wrapper_raw,wrapper_fact = whole(args.input)
    need(identity(wrapper_raw)["sha256"] == args.input_sha256,"complete caller-bound workflow declaration")
    W = decode(wrapper_raw)
    registry = {pin["path"]:pin for pin in W["files"]}
    need(W["schema"] == "heptatorch.public-logical.finite-return-source-workflow-input.v1"
         and len(registry) == len(W["files"]) == W["complete_file_count"]
         and W["source_only"] is True and W["native_execution_enabled"] is False
         and W["finite_source_input"] == FIXED["finite_input"]
         and W["programs"]["source_controls"] == FIXED["finite_source"],
         "complete independent SOURCE-only scope without old canonical result transfer")
    own = registry[SELF_PATH]
    need(W["programs"]["source_gate"] == own and Path(__file__).absolute() == root/SELF_PATH,
         "whole actual stopped finite SOURCE reader")
    facts,bodies = {},{}
    def read(pin):
        need(type(pin) is dict and set(pin) == {"path","blob_sha","bytes","sha256"}
             and registry.get(pin["path"]) == pin,"one complete declared SOURCE input")
        part = PurePosixPath(pin["path"])
        need(not part.is_absolute() and str(part) == pin["path"]
             and ".." not in part.parts and "\\" not in pin["path"],"canonical complete source path")
        raw,fact = whole(root/pin["path"])
        need(identity(raw) == wanted(pin),"whole exact input with all three identities")
        if pin["path"] in facts:
            need(facts[pin["path"]] == fact and bodies[pin["path"]] == raw,
                 "same repeated complete source input")
        facts[pin["path"]],bodies[pin["path"]] = fact,raw
        return raw
    for pin in W["files"]:
        read(pin)
    for pin in FIXED.values():
        need(registry.get(pin["path"]) == pin,"all exact fixed boundary dependencies")
    need(read(own) == Path(__file__).read_bytes(),"whole actual reader bytes")
    I = decode(read(FIXED["finite_input"]))
    old_input = decode(read(I["original_source_input"]))
    need(len(I["files"]) == I["complete_file_count"] == 1025
         and I["complete_python_count"] == 371 and I["control_count"] == 91,
         "all exact current input and control counts")
    source_raw,source_fact = whole(scope/"controls/source-report.json",REPORT_LIMIT)
    old_raw,old_fact = whole(scope/"controls/original-f58/source-report.json",REPORT_LIMIT)
    report,old = decode(source_raw),decode(old_raw)
    exit_raw,exit_fact = whole(scope/"source-exit.json")
    exit_value = decode(exit_raw)
    validate_exit(exit_value)
    validate_reports(report,old,I,old_input,facts,old_fact)
    proof = report["complete_original55_return_json_boundary"]
    parser = decode(read(FIXED["original_parser"]))
    expected = []
    for index in range(13,17):
        for ordinal in (1,11,13,15,16):
            recipe = parser["rows"][ordinal]
            record = old["controls"][index]["detail"]["records"][ordinal]
            need(recipe["kind"] == record["dim_type"] == "tuple"
                 and type(record["dim_value"]) is list
                 and json.dumps(record["dim_value"],allow_nan=False) == json.dumps(recipe["value"],allow_nan=False),
                 "all twenty stored original tuple fields retain literal bool/int values")
            expected.append(dict(path=["controls",index,"detail","records",ordinal,"dim_value"],
                original_type="tuple",stored_type="list",original_items=recipe["value"]))
    need(proof["schema"] == "heptatorch.original-finite-SOURCE.explicit-report-boundary.v1"
         and proof["status"] == "PASS_COMPLETE_ORIGINAL_RETURN_AND_SAVED_JSON_BOUNDARY_ONLY"
         and type(proof["tuple_field_count"]) is int and proof["tuple_field_count"] == 20
         and json.dumps(proof["tuple_fields"],sort_keys=True,allow_nan=False) ==
             json.dumps(expected,sort_keys=True,allow_nan=False)
         and type(proof["complete_original_serialized_bytes"]) is int
         and proof["complete_original_serialized_bytes"] == len(old_raw)
         and type(report["original55_boundary_control_count"]) is int
         and report["original55_boundary_control_count"] == 10
         and report["controls"][81]["detail"] == proof
         and report["controls"][82]["detail"]["old_object_comparison_false"] is True,
         "complete actual original-return boundary report and all ten real SOURCE controls")
    for name in ("complete_original_report_bytes_unchanged","original_returned_python_values_unchanged",
                 "original_report_dim_type_labels_unchanged","only_declared_twenty_tuple_paths_converted",
                 "illegal_types_nonfinite_cycles_and_extra_tuple_paths_refused","original55_SOURCE_controls_unchanged"):
        need(proof[name] is True,"exact original complete report preservation "+name)
    for name in ("native_execution","Torch_execution","native_qualification_granted","numerical_qualification_granted"):
        need(proof[name] is False,"explicit SOURCE-only original return boundary "+name)
    controls = rejection_controls(report,old,I,old_input,facts,old_fact,exit_value)
    streams = {}
    for name in ("source.stdout","source.stderr"):
        stream_raw,stream_fact = whole(scope/name)
        streams[name] = stream_fact
    for pin in W["files"]:
        need(whole(root/pin["path"]) == (bodies[pin["path"]],facts[pin["path"]]),
             "all complete declared source inputs unchanged after independent full readback")
    need(whole(args.input) == (wrapper_raw,wrapper_fact)
         and whole(scope/"controls/source-report.json",REPORT_LIMIT) == (source_raw,source_fact)
         and whole(scope/"controls/original-f58/source-report.json",REPORT_LIMIT) == (old_raw,old_fact),
         "whole current and original reports unchanged after all actual rejection controls")
    output.update(status="PASS_ACTUAL_FINITE_RETURN_BOUNDARY_SOURCE_ONLY",actual_CPython=True,
        complete_current_report=source_fact,complete_original55_report=old_fact,
        complete_source_exit=exit_fact,complete_stdout_stderr=streams,
        actual_source_controls=91,original_source_controls=55,current_original_controls=26,
        original_return_boundary_controls=10,exact_original_tuple_fields=20,
        complete_source_inputs=1025,complete_compiled_Python=371,
        complete_original_report_boundary=proof,finite_postgate_rejection_controls=controls,
        finite_postgate_rejection_control_count=len(controls),
        complete_current_input_readback=facts,
        source_head=os.environ["GITHUB_SHA"],source_run=run_id,source_attempt=attempt,
        old_Z_canonical_FAILURE_reclassified=False,old_Z_native_environment_blocker_fixed=False,
        native_context_executed=False,original_numeric_driver_unchanged=True,
        original_f58_fixture_bytes_retained=True, current_eight_fixtures_complete_derived=True)


def write_complete(path, value):
    raw = (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("utf-8")
    need(len(raw) <= REPORT_LIMIT, "complete stopped postgate report local bound")
    path = Path(path).absolute()
    need(not path.exists() and not path.is_symlink(), "new complete stopped postgate report")
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    saved, fact = whole(path,REPORT_LIMIT)
    need(saved == raw and decode(saved) == value, "complete JSON-native postgate readback")
    return fact


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--input",type=Path,required=True)
    parser.add_argument("--input-sha256",required=True)
    parser.add_argument("--scope",type=Path,required=True)
    args = parser.parse_args()
    output = dict(schema=SCHEMA,status="FAIL_STOPPED_CURRENT_FINITE_SOURCE",actual_CPython=False,
        source_only=True,actual_native=False,actual_Torch=False,actual_HIA_compiler=False,
        native_qualification_granted=False,full_PyTorch_qualification=False,error=None)
    code = 1
    try:
        run(args,output)
        code = 0
    except BaseException as error:
        output["error"] = dict(type=type(error).__name__,message=str(error),
            complete_traceback="".join(traceback.format_exception(error)))
    fact = write_complete(args.scope.absolute()/"finite-source-postgate.json",output)
    print(json.dumps(dict(schema=SCHEMA+".receipt",status=output["status"],
                          complete_report=fact,actual_native=False),sort_keys=True),flush=True)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
