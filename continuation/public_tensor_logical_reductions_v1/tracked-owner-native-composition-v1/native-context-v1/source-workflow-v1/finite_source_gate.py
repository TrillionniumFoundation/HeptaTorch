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

FIXED = json.loads(r'''{"finite_input":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/finite/source-input.json","blob_sha":"47e1fbdd1f13e4ba09667aa88ba399a105cb0ee4","bytes":381748,"sha256":"8dfd4262d41b13002d862c1046c81aaeec0841f193c36c5cfbbab7d418ff4e5e"},"finite_source":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/finite/source_controls.py","blob_sha":"47b1156d51ba9f40e89c1a48da127a603e706184","bytes":41933,"sha256":"37a68097f250548cbf79a210b5511e4a24383e10da4c8249c3eb63bfea760fd2"},"canonical_source":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/source_controls.py","blob_sha":"a8da9f3ac0239cf6a4089006dca80ddb73f02645","bytes":96503,"sha256":"6edef86e0d37548f60348f952e6b8834919860e0853ea5aefbc9672dd77ab517"},"canonical_fixture":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/fixture-input.json","blob_sha":"7ce12e4cf259bc23a61ef57810f9630eaf7e7239","bytes":528705,"sha256":"a4439f98ce6d52d2ecb2344bcf496b6530c2f6cc16861132ee15ce2815313eb8"},"canonical_gate":{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/source-workflow-v1/source_gate.py","blob_sha":"696cb4503eb99db19be4cde6ae27be90fdd3f241","bytes":38383,"sha256":"01e87cb309db93495e2864f867e6f3913d355a454c26f5d5b27c4d3b5372e582"},"physical":{"path":"tests/public_tensor_training_main3908_v1/common.py","blob_sha":"e0977580621dbc7eea905ad0e0aabde87f81ce84","bytes":5097,"sha256":"ccb6250952a74529adfa2b7683ccbd32d40509f4b017a2d14f36a5969f800ba0"},"original_parser":{"path":"continuation/public_tensor_logical_reductions_v1/native-qualification-v1/public-parser-inputs.json","blob_sha":"23ed5d2353b80f80351b9ffed846397bbdd5a1a3","bytes":40262,"sha256":"2e933610aa5da1ed90d6b5a35e4cbf31cc89b87081c1ce9e90d7be2c87ad12c0"}}''')
SELF_PATH = "continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/source-workflow-v1/finite_source_gate.py"
INPUT_PATH = "continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/source-workflow-v1/workflow-input.json"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
REPORT_LIMIT = 16 * 1024 * 1024
INPUT_LIMIT = 64 * 1024 * 1024
SCHEMA = "heptatorch.public-logical.current-finite-stopped-source-gate.v1"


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
    need(report["complete_file_count"] == I["complete_file_count"] == len(I["files"]) == 1059
         and report["complete_python_count"] == I["complete_python_count"] == len(compiled) == 390
         and report["compiled"] == compiled, "all1059 inputs and390 complete compiled Python bodies")
    paths = {pin["path"] for pin in I["files"]} | {FIXED["finite_input"]["path"]}
    expected = {facts[path]["path"]:original_fact(facts[path]) for path in paths}
    need(len(expected) == 1060 and report["complete_inputs_before"] == expected
         and report["complete_original_inputs_after"] == expected
         and report["all_complete_inputs_unchanged"] is True,
         "all1060 current full physical input receipts unchanged")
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
        ("missing-current-compiled-body", lambda v:v["compiled"].pop(), "all1059"),
        ("missing-current-physical-input", lambda v:v["complete_inputs_before"].pop(
            next(iter(v["complete_inputs_before"]))), "all1060"),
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
    root, scope = args.repository.absolute(), args.scope.absolute()
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.platform == "linux" and os.uname().machine == "x86_64"
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize and __debug__, "isolated complete CPython3.12 SOURCE gate")
    need(root.resolve(strict=True) == root == Path.cwd().resolve(strict=True)
         and root == Path(os.environ["GITHUB_WORKSPACE"]).absolute()/".canonical-source",
         "exact canonical same-commit checkout cwd")
    run_id, attempt = os.environ["GITHUB_RUN_ID"], os.environ["GITHUB_RUN_ATTEMPT"]
    need(run_id.isdecimal() and attempt.isdecimal() and int(run_id)>0 and int(attempt)>0,
         "actual positive run and attempt")
    need(scope == Path(os.environ["RUNNER_TEMP"]).absolute()/
         ("heptatorch-logical-canonical-native-source-"+run_id+"-"+attempt)
         and scope.resolve(strict=True) == scope and not scope.is_symlink(),
         "one exact stopped canonical and finite SOURCE directory")
    need(args.input.absolute() == root/INPUT_PATH, "one exact complete wrapper input")
    wrapper_raw, wrapper_fact = whole(args.input, 1024*1024)
    need(identity(wrapper_raw)["sha256"] == args.input_sha256, "caller-bound whole wrapper")
    W = decode(wrapper_raw)
    registry = {pin["path"]:pin for pin in W["files"]}
    need(len(registry) == len(W["files"]) == 1064 and W["source_only"] is True
         and W["native_execution_enabled"] is False and W["finite_source_input"] == FIXED["finite_input"]
         and W["programs"]["finite_source_controls"] == FIXED["finite_source"]
         and W["programs"]["source_gate"] == FIXED["canonical_gate"],
         "one exact closed SOURCE wrapper")
    for pin in FIXED.values():
        need(registry.get(pin["path"]) == pin, "all exact independently bound current dependencies")
    own = registry[SELF_PATH]
    need(W["programs"]["finite_source_gate"] == own
         and Path(__file__).absolute().resolve(strict=True) == root/SELF_PATH,
         "one exact complete stopped finite gate program")
    facts, bodies = {}, {}
    def read(pin):
        need(type(pin) is dict and set(pin) == {"path","blob_sha","bytes","sha256"}
             and registry.get(pin["path"]) == pin, "one complete declared input")
        part = PurePosixPath(pin["path"])
        need(not part.is_absolute() and str(part) == pin["path"]
             and ".." not in part.parts and "\\" not in pin["path"], "canonical input path")
        raw, fact = whole(root/pin["path"])
        need(identity(raw) == wanted(pin), "complete input with all three identities")
        if pin["path"] in facts:
            need(facts[pin["path"]] == fact, "input stable within stopped gate")
        facts[pin["path"]], bodies[pin["path"]] = fact, raw
        return raw
    I = decode(read(FIXED["finite_input"]))
    old_input = decode(read(I["original_source_input"]))
    need(I["complete_file_count"] == 1059 and I["complete_python_count"] == 390
         and I["control_count"] == 91 and I["original_source_program"] in I["files"]
         and I["canonical_fixture"] == FIXED["canonical_fixture"],
         "current final preflight and whole original55 input")
    for pin in W["files"]:
        read(pin)
    stopped = {}
    def stopped_read(name, limit=REPORT_LIMIT):
        raw, fact = whole(scope/name, limit)
        stopped[name] = (raw, fact)
        return decode(raw), fact
    report, report_fact = stopped_read("finite-preflight/source-report.json")
    old, old_fact = stopped_read("finite-preflight/original-f58/source-report.json")
    exit_value, exit_fact = stopped_read("finite-source-exit.json", 1024*1024)
    validate_exit(exit_value)
    validate_reports(report, old, I, old_input, facts, old_fact)
    current_gate, current_gate_fact = stopped_read("finite-preflight/source-gate.json")
    original_gate, original_gate_fact = stopped_read("finite-preflight/original-f58/source-gate.json")
    for gate, value, pin, fact, schema, count in (
        (current_gate, report, FIXED["finite_input"], report_fact,
         "heptatorch.public-logical.current-finite-source-gate.v1",91),
        (original_gate, old, I["original_source_input"], old_fact,
         "heptatorch.public-logical.finite-collector-source-gate.v1",55)):
        need(gate["schema"] == schema and gate["status"] == value["status"]
             and gate["source_input"] == pin and gate["complete_report"] == original_fact(fact)
             and gate["passed_controls"] == count
             and gate["control_names"] == [row["name"] for row in value["controls"]]
             and gate["complete_file_count"] == value["complete_file_count"]
             and gate["complete_python_count"] == value["complete_python_count"]
             and gate["source_only"] is gate["composition_is_HELD"] is True
             and gate["primary_present"] is False and gate["complete_retention_errors"] == []
             and all(gate[key] is False for key in ("actual_native","actual_Torch","actual_HIA_compiler",
                                                  "old_ATen_qualification_transferred","full_domain_qualification")),
             "complete actual small finite gate binds its entire original report")
    canonical, canonical_fact = stopped_read("source-report.json")
    canonical_gate, canonical_gate_fact = stopped_read("source-gate.json")
    canonical_exit, canonical_exit_fact = stopped_read("gate-exit.json",1024*1024)
    need(canonical_exit["schema"] == "heptatorch.public-logical.canonical-admission-source-gate-exit.v1"
         and canonical_exit["exit_code"] == canonical_exit["pin_exit_code"] == 0
         and canonical_exit["child_seconds"] == 120 and canonical_exit["kill_after_seconds"] == 30,
         "prior complete canonical stopped postgate actually succeeded")
    need(canonical_gate["status"] == "PASS_ACTUAL_COMPLETE_CANONICAL_ADMISSION_SOURCE_WORKFLOW"
         and canonical_gate["fixture"] == FIXED["canonical_fixture"]
         and canonical_gate["source_program"] == FIXED["canonical_source"]
         and canonical_gate["current_source_gate"] == FIXED["canonical_gate"]
         and canonical_gate["complete_original_report"] == canonical_fact
         and canonical_gate["gate_rejection_control_count"] == 13
         and canonical_gate["current_native_context_guards"] == 12
         and canonical_gate["actual_native"] is False
         and canonical_gate["native_admission_granted"] is False,
         "complete final canonical guard SOURCE remains separately bounded")
    F = decode(read(FIXED["canonical_fixture"]))
    need(len(F["files"]) == 998 and canonical["fixture"] == FIXED["canonical_fixture"],
         "exact current canonical998 input set")
    for pin in F["files"]:
        need(canonical["complete_inputs_before"][str(root/pin["path"])] ==
             canonical["complete_inputs_after"][str(root/pin["path"])] ==
             dict(pin=pin, fact=facts[pin["path"]]), "canonical source custody remains after finite preflight")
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
         and proof["complete_original_serialized_bytes"] == len(stopped["finite-preflight/original-f58/source-report.json"][0])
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
    controls = rejection_controls(report, old, I, old_input, facts, old_fact, exit_value)
    logs = {}
    for name in ("finite-preflight.stdout","finite-preflight.stderr","source.stdout","source.stderr",
                 "gate.stdout","gate.stderr"):
        raw, fact = whole(scope/name, INPUT_LIMIT)
        stopped[name] = (raw,fact)
        logs[name] = fact
    for name, (raw,fact) in stopped.items():
        need(whole(scope/name, INPUT_LIMIT) == (raw,fact), "all complete stopped reports and streams unchanged")
    for path, fact in facts.items():
        need(whole(root/path) == (bodies[path],fact), "all wrapper physical input bytes unchanged")
    need(whole(args.input,1024*1024) == (wrapper_raw,wrapper_fact), "wrapper input remains whole")
    output.update(status="PASS_ACTUAL_STOPPED_CURRENT_AND_ORIGINAL_FINITE_SOURCE",
        actual_CPython=True, source_only=True, composition_is_HELD=True,
        current_native_context_executed=False, fixture=FIXED["finite_input"],
        wrapper_input=dict(path=INPUT_PATH, **identity(wrapper_raw)), current_gate=own,
        complete_current_report=report_fact, complete_original55_report=old_fact,
        complete_current_gate=current_gate_fact, complete_original_gate=original_gate_fact,
        complete_finite_source_exit=exit_fact, complete_canonical_SOURCE_report=canonical_fact,
        complete_canonical_SOURCE_postgate=canonical_gate_fact, complete_canonical_exit=canonical_exit_fact,
        complete_stdout_stderr=logs, actual_source_control_count=91, original_control_count=55,
        current_control_count=36, original_current_control_count=26, original_return_boundary_controls=10,
        complete_original_report_boundary=proof, exact_original_tuple_fields=20,
        finite_postgate_rejection_controls=controls,
        complete_current_inputs=1059, complete_current_Python_bodies=390,
        complete_current_input_and_fixture_physical_receipts=1060, complete_wrapper_inputs=1064,
        complete_original_inputs=701, complete_original_Python_bodies=276,
        complete_original_finite_counts=report["complete_original_finite_counts"],
        expected_current_composition=I["expected_current_composition"], actual_admitted_composition=None,
        actual_native=False, actual_Torch=False, actual_HIA_compiler=False,
        native_qualification_granted=False, full_PyTorch_qualification=False,
        source_child_seconds=600, kill_after_seconds=30, console_limit_bytes=2097152,
        source_head=os.environ["GITHUB_SHA"], source_run=run_id, source_attempt=attempt,
        all_full_input_custody_and_reports_rechecked=True)
    return output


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
