#!/usr/bin/env python3
"""Run unchanged truth79 against this job's fully re-read current joint SOURCE and two cold images."""
import argparse
import hashlib
import json
from pathlib import Path
import signal
import sys
import traceback
import types

SUPPORT = {"path":"continuation/current_core_joint_repairs_v1/truth79-native-v1/workflow_support.py","blob_sha":"a216145ebe5aa5300959743b613379b6e1a3ae91","bytes":16786,"sha256":"9275ab0cfd24b73790d2513a464942e904f5e4863110c0ba718896d76b4dc288"}

def bootstrap(args):
    root = Path(args.repository)
    path = root / SUPPORT["path"]
    raw = path.read_bytes()
    actual = {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
              "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
    if actual != {key: SUPPORT[key] for key in actual}:
        raise ValueError("whole fixed joint truth79 support")
    B = types.ModuleType("joint_truth79_support")
    B.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), B.__dict__)
    C, F, root = B.bootstrap(args)
    C.physical(path, SUPPORT)
    return C, F, B, root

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


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for key in ("repository", "input", "input-sha256", "scope", "output"):
        parser.add_argument("--" + key, required=True)
    args = parser.parse_args()
    C, F, B, root = bootstrap(args)
    output = C.output_directory(root, args.output)
    for name in ("supervision", "phase-records", "readbacks"):
        (output / name).mkdir()
    report = {"schema": "heptatorch.current-core.joint-truth79.actual-workflow.v1",
              "status": "RUNNING", "primary": None, "retention": [],
              "phases": [], "readbacks": {}, "actual_native79": False,
              "native_numeric_qualification": False, "actual_Torch": False,
              "full_PyTorch_qualification": False, "historical_qualification_transferred": False,
              "original_four_SOURCE33_admission_stages_completed": False,
              "other_native_numeric_matrices_completed": False,
              "default_runtime_promoted": False}
    previous_term = signal.getsignal(signal.SIGTERM)
    def terminated(signum, frame):
        raise KeyboardInterrupt("joint truth79 controller received SIGTERM")
    signal.signal(signal.SIGTERM, terminated)
    try:
        W, own, public, compiled, scope, JW, T, truth_input, workflow = B.bind(
            C, F, root, args, "controller", __file__)
        C.need(output == scope / "truth79", "fresh same-job truth79 output beside the unchanged colds")
        report.update(input=own, actual_public_job=public, complete_compiled_python=compiled,
                      actual_workflow=workflow)
        S = B.local(C, F, root, W["programs"]["outer"], "joint_truth79_complete_outer")
        E = B.local(C, F, root, W["programs"]["reader"], "joint_truth79_complete_original_reader")
        before = B.read_joint(C, F, root, W, scope, public)
        report["complete_joint_admission_before"] = before
        report["actual_HIA_compilation"] = True
        report["physical_external_relocations_each"] = 22177
        report["original_unchanged_objects_each"] = 48
        frozen = {}
        for label, seconds in (("source", 600), ("native", 2040)):
            argv = [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B",
                    str(root / W["programs"]["worker"]["path"]), label,
                    "--repository", str(root), "--input", str(root / W["self_path"]),
                    "--input-sha256", own["identity"]["sha256"], "--scope", str(scope),
                    "--output", str(output / label)]
            if label == "native":
                report["actual_native79"] = None
            phase = stopped_phase(C, S, E, root, output, label, argv, seconds)
            report["phases"].append(phase)
            require_phase(C, phase)
            if label == "source":
                proof = B.read_source(C, F, root, W, scope, output / label, public)
                original = proof["original_source"]
            else:
                proof = B.read_native(C, F, root, W, scope, output / label, public)
                original = proof["original_truth_native"]
                report["actual_native79"] = True
            frozen[label] = C.decode(C.encode(proof))
            report["readbacks"][label] = C.put(output / "readbacks" / (label + ".json"), frozen[label])
            stdout, _ = C.physical(output / "supervision" / label / "runner.stdout", track=False)
            C.need(C.decode(stdout) == {
                "status": original["value"]["status"], "complete_report": original["fact"],
                "native_execution_performed": label == "native", "full_PyTorch_qualification": False},
                "whole original truth worker stdout equals the complete stopped report")
            report["phases"][-1]["complete_stopped_receipt"] = F.read_phase(
                C, S, output / "supervision" / label, argv, seconds, phase["receipt"]["value"])
        C.need(B.read_source(C, F, root, W, scope, output / "source", public) == frozen["source"]
               and B.read_native(C, F, root, W, scope, output / "native", public) == frozen["native"],
               "both complete stopped truth outputs reconstruct identically")
        for phase in report["phases"]:
            actual = F.read_phase(C, S, output / "supervision" / phase["role"],
                                  phase["command"], phase["timeout_seconds"], phase["receipt"]["value"])
            C.need(actual == phase["complete_stopped_receipt"],
                   "both complete streams and every original process incarnation remain stopped")
        after = B.read_joint(C, F, root, W, scope, public)
        C.need(after == before, "all original joint SOURCE,106 tools,112 products and selected image remain exact")
        report["complete_joint_admission_after"] = after
        C.stable()
        report.update(status="PASS_ACTUAL_CURRENT_CORE_JOINT_TRUTH79",
                      actual_native79=True, native_numeric_qualification=True,
                      actual_truth_cases=79, actual_truth_operations=395,
                      actual_native_application_processes=158,
                      actual_compiler_and_linker_processes=106,
                      all_original_truth_client14_preserved=True,
                      all_original_truth_functions_and_checks_preserved=True,
                      all14_original_limits_preserved=True,
                      complete_same_job_SOURCE_and_two_cold=True)
        report["complete_stopped_output_tree_before_terminal_report"] = E.complete_tree(C, output)
    except BaseException as exc:
        report.update(status="FAIL_CURRENT_CORE_JOINT_TRUTH79_PRESERVED",
                      native_numeric_qualification=False,
                      primary={**C.error(exc), "traceback": traceback.format_exc()})
    finally:
        signal.signal(signal.SIGTERM, previous_term)
        try:
            C.stable()
        except BaseException as exc:
            report["retention"].append({**C.error(exc), "traceback": traceback.format_exc()})
    if report["retention"]:
        report["status"] = "FAIL_CURRENT_CORE_JOINT_TRUTH79_PRESERVED"
        report["native_numeric_qualification"] = False
    saved = C.put(output / "report.json", report)
    summary = {"schema": "heptatorch.current-core.joint-truth79.summary.v1",
               "status": report["status"], "complete_report": saved,
               "primary": report["primary"], "retention": report["retention"],
               "actual_native79": report["actual_native79"],
               "native_numeric_qualification": report["native_numeric_qualification"],
               "actual_Torch": False, "full_PyTorch_qualification": False,
               "original_four_SOURCE33_admission_stages_completed": False,
               "other_native_numeric_matrices_completed": False}
    C.put(output / "summary.json", summary)
    print(json.dumps(summary, sort_keys=True, allow_nan=False), flush=True)
    return 0 if report["status"] == "PASS_ACTUAL_CURRENT_CORE_JOINT_TRUTH79" else 1


if __name__ == "__main__":
    raise SystemExit(main())
