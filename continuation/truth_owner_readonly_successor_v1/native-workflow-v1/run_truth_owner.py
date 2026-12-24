#!/usr/bin/env python3
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

SUPPORT = {"path":"continuation/truth_owner_readonly_successor_v1/native-workflow-v1/workflow_support.py","blob_sha":"a63925e27c6fa022302ea50958321b21b3ba41e5","bytes":7426,"sha256":"02fab6c5786b8a075fea23467e397870960cbf271a328960b17f7250ef07a47d"}


def bootstrap(args):
    root = Path(args.repository)
    path = root / SUPPORT["path"]
    raw = path.read_bytes()
    actual = {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
              "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
    if actual != {key: SUPPORT[key] for key in actual}:
        raise ValueError("whole fixed truth workflow support")
    F = types.ModuleType("truth_readonly_workflow_support")
    F.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), F.__dict__)
    C, root = F.bootstrap(args.repository)
    C.physical(path, SUPPORT)
    return C, F, root

import os
import platform
import signal

def stopped_phase(C, S, E, R, O, label, command, timeout):
    directory = O / "supervision" / label
    item = {"role": label, "command": command, "timeout_seconds": timeout,
            "status": "RUNNING", "primary": None}
    try:
        receipt = S.supervise_parent(command, directory, timeout, cwd=R)
        saved, saved_fact = E.read_json(C, directory / "runner.json")
        C.need(saved == receipt and saved["argv"] == command and saved["timeout_seconds"] == timeout,
               "complete original phase supervision")
        item["receipt"] = {"fact": saved_fact, "value": saved}
        streams = {}
        for name in ("stdout", "stderr"):
            raw, fact = C.physical(directory / ("runner." + name), track=False)
            C.need(fact["identity"]["bytes"] == receipt[name + "_bytes"]
                   and fact["identity"]["sha256"] == receipt[name + "_sha256"], "complete original phase stream")
            streams[name] = fact
        item["streams"] = streams
        C.need(receipt["started"] is True and type(receipt["exit_code"]) is int and receipt["exit_code"] == 0
               and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
               and receipt["forced_cleanup"] is False and not receipt.get("timed_out", False)
               and "execution_error" not in receipt and receipt["cleanup_errors"] == []
               and receipt["running_descendants_after_cleanup"] == []
               and receipt["terminated_process_groups"] == [],
               "phase succeeded only after original complete process tree stopped")
        table = S.process_table()
        observations = []
        for row in receipt["tracked_processes"]:
            current = table.get(row["pid"])
            stopped = current is None or current["start_ticks"] != row["start_ticks"] or current["state"] in ("Z", "X")
            C.need(stopped, "all original phase incarnations remain stopped")
            observations.append({"pid": row["pid"], "start_ticks": row["start_ticks"],
                                 "original_incarnation_stopped": stopped,
                                 "current": current})
        C.need(receipt["stderr_bytes"] == 0, "successful complete phase stderr is empty")
        item.update(status="PASS_COMPLETE_CURRENT_PHASE", stopped_incarnations=observations)
    except BaseException as exc:
        item.update(status="FAIL_CURRENT_PHASE_PRESERVED", primary={**C.error(exc), "traceback": traceback.format_exc()})
        for name in ("runner.json", "runner.stdout", "runner.stderr"):
            path = directory / name
            if path.exists():
                try:
                    item.setdefault("complete_failure_files", {})[name] = C.physical(path, track=False)[1]
                except BaseException as extra:
                    item.setdefault("retention", []).append({**C.error(extra), "traceback": traceback.format_exc()})
    C.put(O / "phase-records" / (label + ".json"), item)
    if item["primary"] is not None and item["primary"]["type"] == "KeyboardInterrupt":
        raise KeyboardInterrupt("current joint phase cancellation preserved: " + label)
    return item


def require_phase(C, item):
    C.need(item["status"] == "PASS_COMPLETE_CURRENT_PHASE", "current phase failed: " + item["role"])


def outer_source_readback(C, S, E, directory, receipt):
    report, fact = E.read_json(C, directory / "report.json")
    C.need(report["status"] == "PASS_ACTUAL_R46_JOINT_PROCESS_TREE_SOURCE_ONLY"
           and report["primary"] is None and report["retention"] == []
           and report["actual_outer_processes"] == report["actual_independent_leaf_processes"] == 4
           and report["parallel_success_cases"] == report["complete_cross_session_cleanups"] == 2
           and report["native_execution"] is False and report["exact_original_ProcessTree_and_execute"] is True,
           "whole actual current ProcessTree SOURCE")
    C.need(report["public_child_context"] == S.source_parent_environment()
           and len(report["deadline_type_refusals"]) == 6
           and all(x["directory_created"] is False for x in report["deadline_type_refusals"]),
           "real current environment and all deadline refusals")
    table = S.process_table()
    names = ["normal-a", "normal-b", "deadline", "early-parent-exit"]
    C.need(len(report["complete_actual_controls"]) == len(names), "four complete actual process cases")
    for label, item in zip(names, report["complete_actual_controls"]):
        case = directory / label
        saved, _ = E.read_json(C, case / "complete-control.json")
        C.need(saved == item and item["status"] == "PASS_ACTUAL_PROCESS_TREE_SOURCE_CONTROL",
               "complete original stopped SOURCE case")
        runner, runner_fact = E.read_json(C, case / "runner/runner.json")
        C.need(runner == item["complete_original_receipt"] and runner_fact == item["complete_receipt_fact"],
               "whole original SOURCE nested receipt")
        for name in ("stdout", "stderr"):
            raw, current = C.physical(case / "runner" / ("runner." + name), track=False)
            C.need(current == item["complete_streams"][name]["fact"]
                   and raw.decode("utf-8", "strict") == item["complete_streams"][name]["raw"],
                   "both complete SOURCE streams re-read")
        for name, expected in item["complete_fixture_facts"].items():
            value, current = E.read_json(C, case / "fixture" / name)
            C.need(current == expected, "complete SOURCE fixture physical fact")
            if name in item["complete_fixture_values"]:
                C.need(value == item["complete_fixture_values"][name], "whole original SOURCE fixture value")
        parent = item["complete_fixture_values"]["parent.json"]["process"]
        leaf = item["complete_fixture_values"]["leaf.json"]["process"]
        C.need(parent["ppid"] == receipt["pid"] and leaf["ppid"] == parent["pid"],
               "current outer SOURCE producer and actual descendants")
        for row in (parent, leaf):
            current = table.get(row["pid"])
            C.need(current is None or current["start_ticks"] != row["start_ticks"] or current["state"] in ("Z", "X"),
                   "old SOURCE incarnation remains stopped")
    return {"fact": fact, "value": report, "complete_tree": E.complete_tree(C, directory)}


def entry(C, F, root, retained, args):
    W, own, public, compiled = F.inputs(C, root, args.input, args.input_sha256, "controller", __file__)
    C.need(public["GITHUB_JOB"] == args.mode
           and (args.mode == "source" or platform.machine() == "x86_64"),
           "actual source/native job and native architecture")
    C.need(retained.is_absolute() and retained.resolve(strict=True) == retained
           and retained != root and root not in retained.parents and retained not in root.parents,
           "separate fixed retained checkout")
    C.need(C.physical(retained / ".git/HEAD")[0] == (W["retained_commit"] + "\n").encode(),
           "exact original retained main commit")
    seen = set()
    for pin in W["retained_files"]:
        C.checked_pin(pin)
        C.need(pin["path"] not in seen, "unique whole retained carrier")
        seen.add(pin["path"])
        body, fact = C.physical(retained / pin["path"], pin)
        if pin["path"] in W["retained_standalone_python"]:
            compile(body, str(retained / pin["path"]), "exec", dont_inherit=True, optimize=0)
    C.need(len(seen) == 68, "all68 original retained restore/contract/index/carrier files")
    workflow_raw, workflow_fact = C.physical(root / W["workflow_path"])
    C.need(workflow_raw == W["workflow_template"].replace(
        "@TRUTH_OWNER_INPUT_SHA256@", args.input_sha256).encode(),
        "entire actual independent workflow and exact current input binding")
    return W, own, public, {"complete_compiled_current_python": compiled,
                           "whole_workflow": workflow_fact, "complete_retained_files": len(seen)}


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("mode", choices=("source", "native"))
    for key in ("repository", "retained-root", "input", "input-sha256", "output"):
        parser.add_argument("--" + key, required=True)
    args = parser.parse_args()
    C, F, root = bootstrap(args)
    retained = Path(args.retained_root)
    output = C.output_directory(root, args.output)
    for name in ("supervision", "phase-records", "readbacks"):
        (output / name).mkdir()
    report = {"schema": "heptatorch.truth-owner.current-workflow-result.v1",
              "mode": args.mode, "status": "RUNNING", "primary": None, "retention": [],
              "phases": [], "readbacks": {}, "actual_HIA_compilation": False,
              "actual_native79": False, "actual_Torch": False,
              "native_numeric_qualification": False, "full_PyTorch_qualification": False,
              "default_runtime_promoted": False, "historical_qualification_transferred": False}
    previous_term = signal.getsignal(signal.SIGTERM)
    def terminated(signum, frame):
        raise KeyboardInterrupt("truth Owner workflow controller received SIGTERM")
    signal.signal(signal.SIGTERM, terminated)
    try:
        W, own, public, evidence = entry(C, F, root, retained, args)
        report.update(input=own, actual_public_job=public, complete_entry=evidence)
        S = F.load(C, root, W["programs"]["outer"], "truth_owner_parent_supervisor")
        E = F.load(C, root, W["programs"]["reader"], "truth_owner_complete_outputs")
        recovery_input = F.document(C, root, W["inputs"]["recovery"])
        core_input = F.document(C, root, W["inputs"]["core"])
        def execute(label, program, pin, timeout, extras=(), positional=()):
            argv = F.command(root, program, pin, output / label, extras)
            argv[5:5] = list(positional)
            phase = stopped_phase(C, S, E, root, output, label, argv, timeout)
            report["phases"].append(phase)
            require_phase(C, phase)
            return phase
        def retain(label, proof):
            report["readbacks"][label] = C.put(output / "readbacks" / (label + ".json"), proof)
        original_outer = execute("outer-source", W["programs"]["outer_source"],
                                 W["inputs"]["outer_source"], 600)
        retain("outer-source", outer_source_readback(C, S, E, output / "outer-source",
                                                      original_outer["receipt"]["value"]))
        execute("truth-source", W["programs"]["source"],
                dict(path=W["self_path"], **own["identity"]), 600)
        retain("truth-source", E.read_source(C, F, root, W, output / "truth-source", public))
        execute("recovery", recovery_input["programs"]["recover"], W["inputs"]["recovery"], 2040,
                ("--retained-root", str(retained)))
        retain("recovery", E.read_recovery(C, F, root, W, output / "recovery"))
        execute("repair", core_input["programs"]["apply"], W["inputs"]["core"], 600,
                ("--source", str(output / "recovery/source70"),
                 "--client", str(output / "recovery/hardsigmoid-client14")))
        retain("repair", E.read_repair(C, F, root, W, output / "repair"))
        report["all_same_job_actual_SOURCE_before_HIA"] = True
        if args.mode == "native":
            report["actual_HIA_compilation"] = None
            execute("cold", W["programs"]["cold"], dict(path=W["self_path"], **own["identity"]), 2040,
                    ("--repair", str(output / "repair"),
                     "--compiler", str(output / "recovery/toolchain/stack-module-compiler"),
                     "--linker", str(output / "recovery/toolchain/stack-linker-session")), ("run",))
            first = E.read_cold(C, F, root, W, output / "repair", output / "cold")
            retain("cold-before-native", first)
            report["actual_HIA_compilation"] = True
            report["current_native_image"] = first["image"]
            report["actual_native79"] = None
            execute("truth-native", W["programs"]["native"],
                    dict(path=W["self_path"], **own["identity"]), 2040,
                    ("--repair", str(output / "repair"), "--cold", str(output / "cold"),
                     "--binary", str(output / "cold/cold-a/native/heptatorch")))
            native = E.read_native(C, F, root, W, output / "repair", output / "cold",
                                   output / "truth-native", public)
            retain("truth-native", native)
            after = E.read_cold(C, F, root, W, output / "repair", output / "cold")
            C.need(after == first, "all source/51 unchanged objects/56 products/22176 relocations stable after79")
            retain("cold-after-native", after)
            report.update(status="PASS_ACTUAL_TRUTH79_READONLY_OWNER_AND_TWO_COLD",
                          actual_native79=True, native_numeric_qualification=True,
                          actual_truth_cases=79, actual_truth_operations=395,
                          actual_native_application_processes=158,
                          actual_compiler_and_linker_processes=106,
                          all14_original_limits_preserved=True,
                          all_original_truth_client14_preserved=True)
        else:
            report["status"] = "PASS_ACTUAL_TRUTH79_PARSER_AND_OWNER400_SOURCE_ONLY"
        C.stable()
        report["complete_stopped_output_tree_before_terminal_report"] = E.complete_tree(C, output)
    except BaseException as exc:
        report.update(status="FAIL_TRUTH_OWNER_WORKFLOW_PRESERVED", native_numeric_qualification=False,
                      primary={**C.error(exc), "traceback": traceback.format_exc()})
    finally:
        signal.signal(signal.SIGTERM, previous_term)
        try:
            C.stable()
        except BaseException as exc:
            report["retention"].append({**C.error(exc), "traceback": traceback.format_exc()})
        for name in ("truth_owner_parent_supervisor", "truth_owner_complete_outputs"):
            sys.modules.pop(name, None)
    if report["retention"]:
        report["status"] = "FAIL_TRUTH_OWNER_WORKFLOW_PRESERVED"
        report["native_numeric_qualification"] = False
    saved = C.put(output / "report.json", report)
    print(json.dumps({"status": report["status"], "complete_report": saved,
                      "actual_HIA_compilation": report["actual_HIA_compilation"],
                      "actual_native79": report["actual_native79"],
                      "native_numeric_qualification": report["native_numeric_qualification"],
                      "full_PyTorch_qualification": False}, sort_keys=True, allow_nan=False), flush=True)
    return 0 if report["status"] in ("PASS_ACTUAL_TRUTH79_PARSER_AND_OWNER400_SOURCE_ONLY",
                                     "PASS_ACTUAL_TRUTH79_READONLY_OWNER_AND_TWO_COLD") else 1


if __name__ == "__main__":
    raise SystemExit(main())
