#!/usr/bin/env python3
"""Run eight complete finite families with two independent actual parent processes."""
import argparse
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import traceback
import threading
import types

PREFIX = "continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/"
SELF_PATH = PREFIX + "native-workflow-v1/run_finite.py"
INPUT_PATH = PREFIX + "native-workflow-v1/run-input.json"
FLOW = json.loads(r'''{"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/finite/context_flow.py","blob_sha":"d96e823665a364a2328a0e8ac39d1b0fd0857939","bytes":19583,"sha256":"6bfc4d18f21bfb4a23ae5e77c5688c772437578fbbb6ba2f1d36c8ad09499c8f"}''')
OUTER = json.loads(r'''{"path":"continuation/current_job_supervised_context_v1/outer-supervision-v1/outer_supervision.py","blob_sha":"99399d5dee45eb1ad3a43d809a8276797077c43b","bytes":13003,"sha256":"c8ebafd67335f323c963089ff53aa1805033b3395959ecded339a7cd55724df6"}''')
OUTER_SOURCE = json.loads(r'''{"path":"continuation/current_job_supervised_context_v1/outer-supervision-v1/source_controls.py","blob_sha":"17eefa3738d3b0cb20b7b09eb54a506b1998b5d7","bytes":81021,"sha256":"62b67c8aade846c4cf51e61d9db83facf10ce775732b0883a3be4be1d7306234"}''')
OUTER_SOURCE_INPUT = json.loads(r'''{"path":"continuation/current_job_supervised_context_v1/outer-supervision-v1/source-input.json","blob_sha":"1c91ceb7e1c09b5807d42f5aef7ae029f7594982","bytes":5805,"sha256":"277dc4fa5e6adc2ab84179d239393198fa89054ea7cdae7f10ed30e003a6e52a"}''')
KEYS = tuple(op + "/" + family for op in ("any", "all")
             for family in ("logical147", "public_f64_192", "half264", "public_parser"))
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")


def need(ok, message):
    if not ok:
        raise ValueError("complete eight-family execution: " + message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def decode(raw):
    def pairs(items):
        out = {}
        for key,value in items:
            need(key not in out, "duplicate complete JSON key")
            out[key] = value
        return out
    return json.loads(raw, object_pairs_hook=pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError("non-finite complete JSON")))


def whole(path, pin=None, maximum=67108864):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path and not path.is_symlink(),
         "canonical complete file")
    first = path.lstat()
    facts = {key:getattr(first,key) for key in FIELDS}
    need(stat.S_ISREG(first.st_mode) and first.st_nlink == 1 and 0 <= first.st_size <= maximum,
         "ordinary complete bounded file")
    with path.open("rb") as stream:
        need({key:getattr(os.fstat(stream.fileno()),key) for key in FIELDS} == facts, "same file opened")
        raw = stream.read(first.st_size+1)
        need(len(raw) == first.st_size and stream.read(1) == b""
             and {key:getattr(os.fstat(stream.fileno()),key) for key in FIELDS} == facts,
             "whole complete file through EOF")
    need({key:getattr(path.lstat(),key) for key in FIELDS} == facts, "same complete path after read")
    actual = identity(raw)
    if pin is not None:
        need(actual == {key:pin[key] for key in actual}, "all three complete identities")
    return raw, dict(path=str(path), identity=actual, stat=facts)


def write(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True, allow_nan=False)+"\n").encode()
    need(len(raw) <= 67108864, "bounded whole execution report")
    with Path(path).open("xb") as stream:
        need(stream.write(raw) == len(raw), "whole result written")
    saved,fact = whole(path)
    need(saved == raw and decode(saved) == value, "entire JSON-native result read back")
    return fact


def module(root, pin, name):
    raw,fact = whole(root/pin["path"],pin)
    value = types.ModuleType(name)
    value.__file__ = str(root/pin["path"])
    exec(compile(raw,value.__file__,"exec",dont_inherit=True,optimize=0),value.__dict__)
    return value


def stopped_command(argv, cwd, directory, label, seconds, outer, stop_launches):
    need((label, seconds) in (("source", 600), ("collector", 2040)),
         "exact SOURCE and three-child outer bounds")
    need(not stop_launches.is_set(), "no new parent after unresolved owned-process cleanup")
    process_directory = directory / (label + "-process")
    report = dict(schema="heptatorch.public-logical.exact-outer-command.v1", label=label,
        argv=argv, cwd=str(cwd), timeout_seconds=seconds,
        original_child_timeout_seconds=600, original_inner_supervisor_unchanged=True,
        outer_supervisor=OUTER, GNU_timeout_used=False,
        outer_cleanup_method="exact-PID-starttime-and-pidfd-signals",
        parent_environment="BASE3 plus fourteen actual selected public fields",
        complete_parent_environment_retained=False, status="ENTERED", exit_code=None,
        complete_retention_errors=[])
    receipt = primary = None
    try:
        receipt = outer.supervise_parent(argv, process_directory, seconds, cwd=cwd)
    except BaseException as error:
        primary = error
    try:
        raw, fact = whole(process_directory / "runner.json")
        saved = decode(raw)
        if receipt is not None:
            need(json.dumps(saved, sort_keys=True, allow_nan=False) ==
                 json.dumps(receipt, sort_keys=True, allow_nan=False),
                 "entire returned original outer receipt equals its complete saved bytes")
        receipt = saved
        report["complete_outer_supervisor"] = dict(fact=fact, value=saved)
        need(type(saved) is dict and saved["argv"] == argv
             and type(saved["timeout_seconds"]) is int and saved["timeout_seconds"] == seconds
             and saved["started"] is True and type(saved["pid"]) is int and saved["pid"] > 0
             and saved["stderr_mirrored"] is False
             and saved["termination_method"] == "exact-PID-starttime-and-pidfd-signals",
             "entire exact actual outer parent and original ownership supervisor")
        report["actual_outer_pid"] = saved["pid"]
        report["exit_code"] = saved["exit_code"]
        tracked = saved["tracked_processes"]
        need(type(tracked) is list and tracked
             and len({row["pid"] for row in tracked}) == len(tracked)
             and all(type(row[key]) is int for row in tracked
                     for key in ("pid", "ppid", "start_ticks", "process_group", "session")),
             "complete unique original tracked PID incarnations")
        parents = [row for row in tracked if row["pid"] == saved["pid"]]
        need(len(parents) == 1 and parents[0]["ppid"] == os.getpid()
             and parents[0]["process_group"] == parents[0]["session"] == saved["pid"],
             "actual new-session outer parent belongs to this live coordinator")
        current_rows, live = [], []
        for original in tracked:
            try:
                now = outer.process_row(original["pid"])
            except (FileNotFoundError, ProcessLookupError):
                now = None
            current_rows.append(dict(original=original, current=now))
            if now is not None and now["start_ticks"] == original["start_ticks"] and now["state"] not in ("Z", "X"):
                live.append(original["pid"])
        report["complete_stopped_owned_PID_review"] = current_rows
        if live or saved["running_descendants_after_cleanup"] or saved["cleanup_errors"]:
            stop_launches.set()
        need(not live and saved["running_descendants_after_cleanup"] == []
             and saved["cleanup_errors"] == [],
             "every original owned PID incarnation stopped before reading streams or launching another family")
        need(saved["stdout_EOF"] is saved["stderr_EOF"] is True,
             "both original pipes reached EOF after the complete tree stopped")
        for name in ("stdout", "stderr"):
            data, stream_fact = whole(process_directory / ("runner." + name))
            need(type(saved[name + "_bytes"]) is int and saved[name + "_bytes"] == len(data)
                 and saved[name + "_sha256"] == identity(data)["sha256"],
                 "entire stopped outer " + name + " equals its original stream receipt")
            report["complete_" + name] = stream_fact
        need(whole(process_directory / "runner.json") == (raw, fact),
             "whole original supervision record unchanged after stopped stream readback")
        need(type(saved["exit_code"]) is int and saved.get("timed_out", False) is False
             and saved["forced_cleanup"] is False and "execution_error" not in saved,
             "ordinary successful completion without deadline or forced-cleanup substitution")
        report["status"] = "PASS_COMPLETE_OUTER_COMMAND" if saved["exit_code"] == 0 else "FAIL_COMPLETE_OUTER_COMMAND"
    except BaseException as error:
        report["complete_retention_errors"].append(dict(type=type(error).__name__, message=str(error),
            complete_traceback="".join(traceback.format_exception(error))))
        if primary is None:
            primary = error
        else:
            primary.add_note("Complete outer stopped readback: " + type(error).__name__ + ": " + str(error))
        if type(receipt) is not dict or receipt.get("running_descendants_after_cleanup") or receipt.get("cleanup_errors"):
            stop_launches.set()
        report["status"] = "FAIL_COMPLETE_OUTER_COMMAND"
    if primary is not None:
        report["complete_error"] = dict(type=type(primary).__name__, message=str(primary),
            complete_traceback="".join(traceback.format_exception(primary)))
        report["status"] = "FAIL_COMPLETE_OUTER_COMMAND"
    report["primary_present"] = primary is not None
    report["later_parent_launches_stopped"] = stop_launches.is_set()
    fact = write(directory / (label + "-exit.json"), report)
    if primary is not None:
        raise primary
    return report, fact


def arguments(root, execution_pin, execution, source_input, common, dtype, key, directory):
    operation,family = key.split("/")
    fixture = execution["numeric_fixtures"][key]
    driver = str(root/execution["numeric_driver"]["path"])
    source = ["/usr/bin/python3.12","-I","-S","-B",driver,"source","--repository",str(root),
        "--fixture-sha256",source_input["sha256"],"--output",str(directory/"source-preflight")]
    collect = ["/usr/bin/python3.12","-I","-S","-B",driver,"collect","--repository",str(root),
        "--native-execution-input-sha256",execution_pin["sha256"],
        "--native-repository",common["native_root"],"--build",common["build_root"],
        "--source",common["source"],"--base-source",common["base_source"],
        "--original-native",common["original_native"],"--active-native-sha256",common["active_native_sha256"],
        "--fixture-sha256",fixture["sha256"],"--operation",operation,"--family",family,
        "--output",str(directory/"qualification"),"--python",dtype["reference_python"],
        "--source-report",str(directory/"source-preflight/source-report.json"),
        "--source-input-sha256",source_input["sha256"],"--admission-source-report",common["canonical_report"],
        "--dtype-a",dtype["cold"][0],"--dtype-b",dtype["cold"][1],"--dtype-package",dtype["legacy_root"],
        "--installation",dtype["installation"],"--qualification",dtype["qualification"]]
    return source,collect


def run_family(root, execution_pin, execution, source_input, common, dtype, scope, key, outer, stop_launches):
    directory = scope/key
    directory.mkdir(parents=True,exist_ok=False)
    source_argv,collect_argv = arguments(root,execution_pin,execution,source_input,common,dtype,key,directory)
    report = dict(schema="heptatorch.public-logical.exact-eight-family-row.v1",key=key,status="ENTERED",
        fixture=execution["numeric_fixtures"][key],source_argv=source_argv,collect_argv=collect_argv,
        fresh_independent_SOURCE=True,copied_SOURCE_allowed=False,
        original_three_child_bounds_seconds=600,complete_retention_errors=[])
    primary = None
    try:
        source,source_fact = stopped_command(source_argv,root,directory,"source",600,outer,stop_launches)
        report["complete_SOURCE_outer"] = dict(fact=source_fact,value=source)
        need(source["exit_code"] == 0 and source["status"] == "PASS_COMPLETE_OUTER_COMMAND","this family's whole actual current SOURCE must pass")
        raw,fact = whole(directory/"source-preflight/source-report.json")
        checked = decode(raw)
        need(checked["status"] == "PASS_ACTUAL_CPYTHON_CURRENT_LOGICAL_COLLECTOR_SOURCE_ONLY"
             and checked["fixture"] == source_input and checked["passed_controls"] == 91
             and checked["primary_present"] is False and checked["complete_retention_errors"] == [],
             "complete original55/current26/return10 family SOURCE before its collector")
        report["complete_family_SOURCE"] = fact
        collector,collector_fact = stopped_command(collect_argv,root,directory,"collector",2040,outer,stop_launches)
        report["complete_collector_outer"] = dict(fact=collector_fact,value=collector)
        need(collector["exit_code"] == 0 and collector["status"] == "PASS_COMPLETE_OUTER_COMMAND","the complete actual three-child collector must pass")
        raw,collection_fact = whole(directory/"qualification/collection-report.json")
        collection = decode(raw)
        context_raw,context_fact = whole(directory/"qualification/collection-context-gate.json")
        context = decode(context_raw)
        need(collection["status"] == "PASS_FINITE_LOGICAL_WITH_ALL_ORIGINAL_CUSTODY"
             and collection["primary_present"] is False and collection["complete_retention_errors"] == []
             and collection["fixture"] == report["fixture"]
             and context["status"] == "PASS_CURRENT_FINITE_COMPLETE_STOPPED_CONTEXT"
             and context["primary_present"] is False and context["original_collector_failure_present"] is False
             and context["complete_original_collection"]["identity"] == collection_fact["identity"]
             and [row["role"] for row in context["complete_children"]] == ["torch","native-a","native-b"],
             "full original finite collection and its distinct actual parent-context postgate")
        report.update(status="PASS_COMPLETE_ACTUAL_FAMILY",
            complete_collection=collection_fact,complete_context_postgate=context_fact,
            actual_native_reference_comparisons=collection["actual_native_reference_comparisons"],
            actual_native_cold_consistency_checks=collection["actual_native_cold_consistency_checks"],
            actual_fixed_Torch_children=collection["actual_fixed_Torch_children"],
            actual_native_children=collection["actual_native_children"])
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_COMPLETE_ACTUAL_FAMILY"
        report["complete_primary"] = dict(type=type(error).__name__,message=str(error),
            complete_traceback="".join(traceback.format_exception(error)))
    report["primary_present"] = primary is not None
    fact = write(directory/"family-result.json",report)
    return dict(fact=fact,value=report)


def run(args):
    root = args.repository.absolute()
    need(root == Path.cwd().resolve(strict=True) and root.resolve(strict=True) == root
         and root == Path(os.environ["GITHUB_WORKSPACE"])/".canonical-source"
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize and __debug__,"actual same-job isolated canonical SOURCE root")
    raw,input_fact = whole(root/INPUT_PATH)
    need(identity(raw)["sha256"] == args.input_sha256,"caller binds whole final execution input")
    I = decode(raw)
    need(I["schema"] == "heptatorch.public-logical.complete-native-workflow-input.v1"
         and I["status"] == "PENDING_ACTUAL_SAME_JOB_SOURCE_BUILD_AND_EIGHT_FAMILIES"
         and I["prefix"] == PREFIX and I["keys"] == list(KEYS)
         and I["family_parallelism"] == 2 and I["family_SOURCE_seconds"] == 600
         and I["collector_outer_seconds"] == 2040 and I["kill_after_seconds"] == 30
         and I["programs"]["context_flow"] == FLOW and I["programs"]["outer_supervisor"] == OUTER
         and I["programs"]["outer_source"] == OUTER_SOURCE and I["outer_source_input"] == OUTER_SOURCE_INPUT
         and I["programs"]["runner"]["path"] == SELF_PATH
         and whole(root/SELF_PATH,I["programs"]["runner"])[0] == Path(__file__).read_bytes(),
         "entire fixed bounded eight-family execution contract")
    outer_raw, outer_fact = whole(root/OUTER["path"], OUTER)
    outer = module(root,OUTER,"whole_original_owned_process_tree_for_coordinator")
    stop_launches = threading.Event()
    flow = module(root,FLOW,"whole_current_finite_context_flow_for_coordinator")
    B,R = flow.load_boundary(root)
    selected = B.current_selected_environment()
    need(B.selected_actual_environment(os.getpid()) == selected
         and selected["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
         and selected["GITHUB_REF"] == "refs/heads/hia/continuation-20261215"
         and selected["GITHUB_WORKFLOW"] == "Unified4005 F64 MSE scalar view44 native"
         and selected["GITHUB_JOB"] == "native","actual selected same-job coordinator context")
    runner = Path(selected["RUNNER_TEMP"])
    scope = runner/("heptatorch-logical-current-finite-"+selected["GITHUB_RUN_ID"]+"-"+selected["GITHUB_RUN_ATTEMPT"])
    need(not scope.exists() and not scope.is_symlink(),"fresh complete eight-family output")
    scope.mkdir()
    execution_raw,execution_fact = whole(root/I["native_execution_input"]["path"],I["native_execution_input"])
    execution = decode(execution_raw)
    need(list(execution["numeric_fixtures"]) == list(KEYS)
         and execution["numeric_source_input"] == I["finite_source_input"]
         and execution["context_bridge"] == flow.BRIDGE and execution["context_request"] == flow.REQUEST,
         "all eight exact final inputs and fixed current bridge programs")
    native_root = Path(selected["GITHUB_WORKSPACE"])/".native-active"
    baseline,union = Path(selected["MSE4005_SCOPE"]),Path(selected["UNION_SCOPE"])
    common_input_raw,unused = whole(root/execution["common_fixture"]["path"],execution["common_fixture"])
    common_input = decode(common_input_raw)
    active_raw,active_fact = whole(native_root/common_input["base_native"]["path"])
    common = dict(native_root=str(native_root),build_root=str(union/"native"),
        source=str(union/"candidate-source"),base_source=str(baseline/"prepared-source"),
        original_native=str(union/"original-native-contract.json"),active_native_sha256=identity(active_raw)["sha256"],
        canonical_report=str(Path(selected["HIA_CANONICAL_NATIVE_SOURCE_DIR"])/"source-report.json"))
    installation_path = runner/"hia-public-dtype-frontend/installation/installation.json"
    installation_raw,installation_fact = whole(installation_path)
    installed = decode(installation_raw)
    cold = [row["directory"] for row in installed["cold"]]
    need(installed["frontend_root"] == str(root) and installed["original_root"] == selected["GITHUB_WORKSPACE"]
         and len(cold) == len(set(cold)) == 2,"actual original dtype installer under this canonical root")
    dtype = dict(legacy_root=selected["GITHUB_WORKSPACE"],installation=str(installation_path),
        qualification=str(runner/"hia-public-dtype-frontend/qualification.json"),
        reference_python=str(runner/"hia-dtype-properties-runtime/private-reference/bin/python3.12"),cold=cold)
    for path in [*cold,dtype["reference_python"],dtype["qualification"]]:
        need(Path(path).resolve(strict=True) == Path(path) and not Path(path).is_symlink(),
             "canonical actual original dtype and reference outputs")
    report = dict(schema="heptatorch.public-logical.complete-eight-family-execution.v1",status="ENTERED",
        complete_input=input_fact,complete_execution_input=execution_fact,complete_dtype_installation=installation_fact,
        selected_actual_job_fields=selected,family_parallelism=2,family_SOURCE_seconds=600,
        original_child_seconds=600,collector_outer_seconds=2040,phase_shell_kill_after_seconds=30,
        outer_cleanup_method="exact-PID-starttime-and-pidfd-signals",
        complete_outer_supervision_program=outer_fact,keys=list(KEYS),families=[],
        original_environment_mutated=False,unselected_parent_environment_retained=False,full_PyTorch_qualification=False)
    primary = None
    try:
        outer_source = module(root,OUTER_SOURCE,"complete_actual_outer_SOURCE_stopped_reader")
        outer_source_output = Path(selected["HIA_CANONICAL_NATIVE_SOURCE_DIR"])/"outer-supervision-source"
        outer_before = outer_source.read_stopped_source(root,outer_source_output,
            current_context=selected,source_input_pin=OUTER_SOURCE_INPUT)
        need(outer_before["status"] == "PASS_COMPLETE_ACTUAL_OUTER_SOURCE_STOPPED_READBACK_ONLY"
             and outer_before["all_original_incarnations_stopped"] is True
             and outer_before["control_count"] == 13
             and outer_before["actual_outer_parent_processes"] == 11
             and outer_before["actual_original_inner_processes"] == 11
             and outer_before["consumer_started_processes"] is False
             and outer_before["consumer_signals_sent"] is False,
             "complete original thirteen real process controls before any finite family")
        report["complete_outer_SOURCE_before"] = outer_before
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            futures = {key:pool.submit(run_family,root,I["native_execution_input"],execution,I["finite_source_input"],
                                      common,dtype,scope,key,outer,stop_launches) for key in KEYS}
            for key in KEYS:
                try:
                    report["families"].append(futures[key].result())
                except BaseException as error:
                    report["families"].append(dict(value=dict(key=key,status="FAIL_OUTER_RETENTION",
                        complete_error=dict(type=type(error).__name__,message=str(error),
                            complete_traceback="".join(traceback.format_exception(error))))))
        need(len(report["families"]) == 8
             and all(row["value"]["status"] == "PASS_COMPLETE_ACTUAL_FAMILY" for row in report["families"]),
             "all eight independent full SOURCE and complete original numerical populations")
        sums = {key:sum(row["value"][key] for row in report["families"]) for key in (
            "actual_native_reference_comparisons","actual_native_cold_consistency_checks",
            "actual_fixed_Torch_children","actual_native_children")}
        need(sums == dict(actual_native_reference_comparisons=1680,actual_native_cold_consistency_checks=840,
             actual_fixed_Torch_children=8,actual_native_children=16),"all original1680 reference and840 cold comparisons")
        report["complete_counts"] = sums
        need(B.current_selected_environment() == selected and B.selected_actual_environment(os.getpid()) == selected
             and whole(root/INPUT_PATH)[1] == input_fact
             and whole(root/I["native_execution_input"]["path"])[1] == execution_fact
             and whole(installation_path)[1] == installation_fact
             and whole(root/OUTER["path"], OUTER) == (outer_raw, outer_fact),
             "whole final contracts and selected actual job context remain unchanged")
        outer_after = outer_source.read_stopped_source(root,outer_source_output,
            current_context=selected,source_input_pin=OUTER_SOURCE_INPUT)
        need(outer_after["status"] == outer_before["status"]
             and outer_after["original_main_report"] == outer_before["original_main_report"]
             and outer_after["original_gate_summary"] == outer_before["original_gate_summary"]
             and outer_after["source_input"] == outer_before["source_input"]
             and outer_after["complete_source_programs"] == outer_before["complete_source_programs"]
             and outer_after["all_original_incarnations_stopped"] is True,
             "whole original SOURCE records remain unchanged and every owned incarnation remains stopped")
        report["complete_outer_SOURCE_after"] = outer_after
        report["status"] = "PASS_EIGHT_COMPLETE_ACTUAL_FINITE_FAMILIES"
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_EIGHT_COMPLETE_ACTUAL_FINITE_FAMILIES"
        report["complete_primary"] = dict(type=type(error).__name__,message=str(error),
            complete_traceback="".join(traceback.format_exception(error)))
    report["primary_present"] = primary is not None
    write(scope/"execution-report.json",report)
    if primary is not None:
        raise primary
    print(json.dumps(dict(status=report["status"],complete_counts=report["complete_counts"],
                          full_PyTorch_qualification=False),sort_keys=True),flush=True)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--input-sha256",required=True)
    args = parser.parse_args(argv)
    run(args)


if __name__ == "__main__":
    main()
