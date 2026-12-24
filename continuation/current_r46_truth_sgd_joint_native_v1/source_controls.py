#!/usr/bin/env python3
"""Exercise the complete unchanged ProcessTree on real SOURCE-only child sessions."""
import argparse
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

COMMON = {"path":"continuation/public_tensor_truth_value_v1/common.py","blob_sha":"f90eac5292c19f5be6318f1fb29ec9d5893877a3","bytes":9157,"sha256":"0eef6631d4ca36c9504bf3ef4a1b2c5b8db229288b8caf7e459fc305a4328670"}


def bootstrap():
    root = Path(__file__).resolve(strict=True).parents[2]
    path = root / COMMON["path"]
    raw = path.read_bytes()
    actual = {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
              "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
    if actual != {k: COMMON[k] for k in actual}:
        raise ValueError("whole shared physical reader")
    C = types.ModuleType("r46_joint_source_support")
    C.__file__ = str(path)
    sys.modules[C.__name__] = C
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), C.__dict__)
    C.physical(path, COMMON)
    return C


def absent_original_incarnation(S, pid, start):
    try:
        row = S.process_row(pid)
    except (FileNotFoundError, ProcessLookupError):
        return {"pid": pid, "start_ticks": start, "old_incarnation_stopped": True,
                "current_state": "absent"}
    return {"pid": pid, "start_ticks": start,
            "old_incarnation_stopped": row["start_ticks"] != start or row["state"] in ("Z", "X"),
            "current_state": row}


def verify_case(C, S, root, case, command, result, expected_context, mode):
    runner = case / "runner"
    stored_raw, stored_fact = C.physical(runner / "runner.json", track=False)
    stored = C.decode(stored_raw)
    C.need(stored == result, "complete saved original supervisor result")
    streams = {}
    for name in ("stdout", "stderr"):
        raw, fact = C.physical(runner / ("runner." + name), track=False)
        C.need(fact["identity"]["bytes"] == result[name + "_bytes"]
               and fact["identity"]["sha256"] == result[name + "_sha256"],
               "every complete original stopped stream")
        streams[name] = {"fact": fact, "raw": raw.decode("utf-8", "strict")}
    C.need(result["started"] is True and result["argv"] == command
           and result["stdout_EOF"] is True and result["stderr_EOF"] is True
           and result["stderr_bytes"] == 0 and result["stderr_mirrored"] is False
           and not result.get("execution_error") and result["cleanup_errors"] == []
           and result["running_descendants_after_cleanup"] == []
           and result["termination_method"] == "exact-PID-starttime-and-pidfd-signals",
           "original complete supervision and two EOFs")
    values, facts = {}, {}
    for name in ("parent.json", "leaf.json", "child-launch.json"):
        data, fact = C.physical(case / "fixture" / name, track=False)
        values[name] = C.decode(data)
        facts[name] = fact
    parent, leaf, launch = values["parent.json"], values["leaf.json"], values["child-launch.json"]
    C.need(parent["environment"] == expected_context
           and leaf["environment"] == {k: expected_context[k] for k in ("PATH", "LANG", "LC_ALL")},
           "actual outer public environment and isolated inner BASE3")
    C.need(parent["argv"] == command[4:] and parent["process"]["pid"] == result["pid"]
           and parent["program"] == command[4] and parent["interpreter"] == command[0]
           and parent["cwd"] == str(root) and leaf["cwd"] == str(root)
           and leaf["argv"] == launch["argv"][4:]
           and leaf["program"] == command[4] and leaf["interpreter"] == command[0],
           "complete actual parent/leaf interpreter and argv")
    pp, lp = parent["process"], leaf["process"]
    C.need(pp["ppid"] == os.getpid() and pp["session"] == pp["process_group"] == pp["pid"]
           and lp["pid"] == launch["pid"] and lp["ppid"] == pp["pid"] == launch["parent_pid"]
           and lp["session"] == lp["process_group"] == lp["pid"] != pp["session"],
           "two real independent sessions with exact ancestry")
    known = {row["pid"]: row for row in result["tracked_processes"]}
    for process in (pp, lp):
        C.need(process["pid"] in known
               and all(known[process["pid"]][k] == process[k]
                       for k in ("ppid", "process_group", "session", "start_ticks")),
               "original ProcessTree really discovered both exact incarnations")
    stopped = [absent_original_incarnation(S, row["pid"], row["start_ticks"]) for row in (pp, lp)]
    C.need(all(row["old_incarnation_stopped"] is True for row in stopped),
           "both original source incarnations independently stopped")
    markers = [C.decode(line.encode()) for line in streams["stdout"]["raw"].splitlines()]
    C.need(len(markers) == 2
           and {row["event"] for row in markers} == {"parent-ready", "leaf-ready"},
           "both complete actual process markers retained")
    if mode == "normal":
        C.need(result["exit_code"] == 0 and result.get("timed_out", False) is False
               and result["forced_cleanup"] is False and result["terminated_process_groups"] == [],
               "ordinary complete process return")
        data, fact = C.physical(case / "fixture/parent-finish.json", track=False)
        C.need(C.decode(data) == {"leaf_exit_code": 0, "complete_wait": True},
               "parent completed its original child wait")
        facts["parent-finish.json"] = fact
    else:
        expected_groups = [lp["process_group"]] if mode == "orphan" else sorted([pp["process_group"], lp["process_group"]])
        C.need(result.get("timed_out") is True and result["forced_cleanup"] is True
               and result["exit_code"] == (0 if mode == "orphan" else -9)
               and result["terminated_process_groups"] == expected_groups,
               "whole cross-session termination after the actual deadline")
    return {"mode": mode, "status": "PASS_ACTUAL_PROCESS_TREE_SOURCE_CONTROL",
            "command": command, "complete_original_receipt": result,
            "complete_receipt_fact": stored_fact, "complete_streams": streams,
            "complete_fixture_values": values, "complete_fixture_facts": facts,
            "independent_current_stop_observations": stopped, "native_execution": False}


def run_case(C, S, root, output, actor, label, mode, expected):
    case = output / label
    case.mkdir()
    (case / "fixture").mkdir()
    command = [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B",
               str(root / actor["path"]), "--mode", mode, "--output", str(case / "fixture")]
    if mode == "normal":
        result = S.supervise_parent(command, case / "runner", 600, cwd=root)
    else:
        (case / "runner").mkdir()
        # Exercise the exact production execute body; only this SOURCE test uses three seconds.
        result = S.execute(command, case / "runner", 3, cwd=str(root),
                           mirror_stderr=False, mirror_stdout=False)
    proof = verify_case(C, S, root, case, command, result, expected, mode)
    C.put(case / "complete-control.json", proof)
    return proof


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for key in ("repository", "input", "input-sha256", "output"):
        parser.add_argument("--" + key, required=True)
    args = parser.parse_args()
    C = bootstrap()
    root = Path(args.repository)
    C.need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
           and __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "actual CPython 3.12 -I -S -B SOURCE")
    C.need(root.is_absolute() and root.resolve(strict=True) == root and Path.cwd() == root,
           "actual repository cwd")
    out = C.output_directory(root, args.output)
    report = {"schema": "heptatorch.r46-joint.actual-outer-source.v1",
              "status": "RUNNING", "primary": None, "retention": [],
              "native_execution": False, "full_PyTorch_qualification": False}
    try:
        raw, own = C.physical(Path(args.input))
        C.need(own["identity"]["sha256"] == args.input_sha256, "fixed entire SOURCE input")
        I = C.decode(raw)
        C.need(I["schema"] == "heptatorch.r46-joint.outer-source-input.v1", "fixed SOURCE schema")
        pins = {}
        for pin in I["files"]:
            C.checked_pin(pin)
            C.need(pin["path"] not in pins, "unique complete source path")
            body, _ = C.physical(root / pin["path"], pin)
            if pin["path"].endswith(".py"):
                compile(body, str(root / pin["path"]), "exec", dont_inherit=True, optimize=0)
            pins[pin["path"]] = pin
        for pin in I["programs"].values():
            C.need(pin == pins.get(pin["path"]), "exact source program role")
        C.need(I["programs"]["source"]["path"] == str(Path(__file__).relative_to(root)),
               "actual whole source program")
        D = C.decode(C.physical(root / I["derivation"]["path"], I["derivation"])[0])
        before = C.physical(root / D["before"]["path"], D["before"])[0].decode()
        after = C.physical(root / D["after"]["path"], D["after"])[0].decode()
        text = before
        for edit in D["ordered_literal_edits"]:
            C.need(type(edit["count"]) is int and edit["count"] == 1 and text.count(edit["old"]) == 1,
                   "exact whole outer literal route")
            text = text.replace(edit["old"], edit["new"], 1)
        C.need(text == after, "complete original outer forward")
        for edit in reversed(D["ordered_literal_edits"]):
            C.need(text.count(edit["new"]) == 1, "exact inverse occurrence")
            text = text.replace(edit["new"], edit["old"], 1)
        C.need(text == before, "complete original outer inverse")
        S = C.load_module("r46_joint_outer_source", root / I["programs"]["outer"]["path"],
                          I["programs"]["outer"])
        expected = S.source_parent_environment()
        C.need(set(expected) == set(S.PUBLIC_CONTEXT_FIELDS) | {"PATH", "LANG", "LC_ALL"}
               and len(S.PUBLIC_CONTEXT_FIELDS) == 10, "only real public job fields")
        report["input"] = own
        report["public_child_context"] = expected
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(run_case, C, S, root, out, I["programs"]["actor"],
                                   label, "normal", expected)
                       for label in ("normal-a", "normal-b")]
            cases = [future.result() for future in futures]
        for label, mode in (("deadline", "timeout"), ("early-parent-exit", "orphan")):
            cases.append(run_case(C, S, root, out, I["programs"]["actor"], label, mode, expected))
        report["complete_actual_controls"] = cases
        rejections = []
        command = [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B",
                   str(root / I["programs"]["actor"]["path"]), "--mode", "normal",
                   "--output", str(out)]
        for index, deadline in enumerate((True, False, 600.0, 2040.0, 0, 2041)):
            directory = out / ("rejected-deadline-" + str(index))
            try:
                S.supervise_parent(command, directory, deadline, cwd=root)
            except ValueError as exc:
                rejections.append({"value": deadline, "python_type": type(deadline).__name__,
                                   "error": C.error(exc), "directory_created": directory.exists()})
            else:
                raise ValueError("invalid production deadline accepted")
            C.need(not directory.exists(), "rejection creates no child or output directory")
        C.stable()
        report.update(status="PASS_ACTUAL_R46_JOINT_PROCESS_TREE_SOURCE_ONLY",
                      actual_outer_processes=4, actual_independent_leaf_processes=4,
                      parallel_success_cases=2, complete_cross_session_cleanups=2,
                      deadline_type_refusals=rejections,
                      exact_original_ProcessTree_and_execute=True,
                      complete_bound_sources_after=list(C.WATCH.values()))
    except BaseException as exc:
        report["status"] = "FAIL_R46_JOINT_PROCESS_TREE_SOURCE_PRESERVED"
        report["primary"] = {**C.error(exc), "traceback": traceback.format_exc()}
    finally:
        sys.modules.pop("r46_joint_outer_source", None)
        try:
            C.stable()
        except BaseException as exc:
            report["retention"].append({**C.error(exc), "traceback": traceback.format_exc()})
    if report["retention"]:
        report["status"] = "FAIL_R46_JOINT_PROCESS_TREE_SOURCE_PRESERVED"
    result = C.put(out / "report.json", report)
    print(json.dumps({"status": report["status"], "complete_report": result,
                      "native_execution": False}, sort_keys=True, allow_nan=False))
    return 0 if report["status"] == "PASS_ACTUAL_R46_JOINT_PROCESS_TREE_SOURCE_ONLY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
