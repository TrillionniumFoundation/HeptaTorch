#!/usr/bin/env python3
"""Bind a paired cold build to all complete portable FMA source evidence."""
import importlib.util
import json
import sys
from pathlib import Path

def admit(config, proof, source, inputs, read, pin, need):
    root = Path(config["source_repository"])
    source_work = Path(config["portable_source_report"]).parent
    path = Path(config["portable_source_report"])
    raw = read(path)
    need(pin(raw) == config["portable_source_report_pin"], "entire portable FMA admission")
    portable = json.loads(raw)
    need(portable["status"] == "PASS_COMPLETE_CHECKOUT_SOURCE" and portable["functions"] == 3395 and
         portable["source"] == pin(source) and portable["actual_fma_source_admission"] ==
         config["source_report_pin"] and portable["source_inputs"] == 841,
         "complete actual portable FMA source")
    for name in ("source_from_complete_checkout_only", "all_original825_inputs_unchanged",
                 "whole_original_fma_composer_inverse", "original_fma_semantic_checks_preserved",
                 "all3395_function_SSA_checked", "complete_call_arities_and_DAG_checked",
                 "all_inputs_unchanged"):
        need(portable[name] is True, "complete source predicate " + name)
    for name in ("historical_aggregate_input_paths_used", "native_built", "native_executed",
                 "numerical_qualification_transferred", "full_pytorch_rewrite_complete"):
        need(portable[name] is False, "portable source-only scope " + name)
    lock_path = root / "tools/current_runtime/portable_training_f32_tanh_vjp_v1/inputs-lock.json"
    lock_raw = read(lock_path)
    lock = json.loads(lock_raw)
    need(pin(lock_raw) == portable["inputs_lock"] == config["portable_inputs_lock_pin"] and
         len(lock["files"]) == 841, "entire 841-input complete checkout source lock")
    inputs[str(path)] = pin(raw)
    inputs[str(lock_path)] = pin(lock_raw)
    for name, wanted in lock["files"].items():
        relative = Path(name)
        need(not relative.is_absolute() and ".." not in relative.parts, "contained source input")
        local = root / relative
        need(pin(read(local)) == wanted, "entire portable FMA source dependency " + name)
        inputs[str(local)] = wanted
    source_package = root / "tools/current_runtime/portable_training_f32_tanh_vjp_v1"
    parent_path = source_work / "parent3395/aggregate.hepta"
    parent_proof_path = source_work / "parent3395/source/source-admission.json"
    helper_path = source_package / "parent_admission.py"
    spec = importlib.util.spec_from_file_location("portable_fma_cold_actual_parent", helper_path)
    helper = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = helper
    spec.loader.exec_module(helper)
    def capture(path):
        raw = read(path)
        wanted = pin(raw)
        need(inputs.setdefault(str(path), wanted) == wanted, "unchanged complete parent evidence")
        return raw
    custody = helper.admit(parent_path, parent_proof_path, capture(parent_proof_path), capture)
    need(custody == portable["actual_parent_custody"] == proof["portable_parent_admission"],
         "whole actual parent custody independently reread")
    expected = [
        ("complete-checkout3395", root / "tools/current_runtime/portable_training_f32_3395_v1/compose.py",
         ["--output", source_work / "parent3395"], 3000),
        ("complete-tanh-vjp-fma", source_package / "apply.py",
         ["--parent", parent_path, "--parent-proof", parent_proof_path,
          "--output", source_work / "source"], 2400),
    ]
    need([x["phase"] for x in portable["processes"]] == [x[0] for x in expected],
         "both actual successor source phases")
    phases = {}
    for (label, script, arguments, seconds), record in zip(expected, portable["processes"]):
        logs = source_work / "processes" / label
        request_raw = capture(logs / "request.json")
        request = json.loads(request_raw)
        argv = request["argv"]
        need(len(argv) >= 5 and argv[1:5] == ["-I", "-S", "-B", str(script)] and
             argv[5:] == list(map(str, arguments)) and request["cwd"] == str(root) and
             request["timeout_seconds"] == seconds, "whole actual successor phase request")
        terminal_raw = capture(logs / "terminal.json")
        terminal = json.loads(terminal_raw)
        need(terminal == record["terminal"] and terminal["started"] and terminal["exit_code"] == 0 and
             terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr_bytes"] == 0 and
             not any(terminal.get(k) for k in ("timed_out", "execution_error", "forced_cleanup",
                     "cleanup_errors", "terminated_process_groups", "running_descendants_after_cleanup")),
             "actual complete successful successor source process")
        for channel in ("stdout", "stderr"):
            need(pin(capture(logs / ("runner." + channel))) ==
                 dict(bytes=terminal[channel + "_bytes"], sha256=terminal[channel + "_sha256"]),
                 "whole actual successor source stream")
        phases[label] = dict(request=pin(request_raw), terminal=pin(terminal_raw))
    controls = portable["actual_parent_corruption_controls"]
    need([entry["name"] for entry in controls] ==
         ["changed-parent-source", "missing-original-phase", "false-original-exit",
          "false-original-stdout-EOF"] and
         all(entry["status"] == "PASS_EXPECTED_REJECTION" for entry in controls),
         "all four actual parent-evidence corruption controls")
    return dict(portable_source_report=pin(raw), source_lock=pin(lock_raw),
                source_inputs=841, parent_custody=custody, actual_successor_phases=phases,
                all_original825_inputs_checked=True, both_actual_successor_phases_checked=True)
