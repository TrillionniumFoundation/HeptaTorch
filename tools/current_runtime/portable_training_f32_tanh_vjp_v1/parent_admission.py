#!/usr/bin/env python3
"""Admit the complete checkout-produced parent and its four actual process records."""
import hashlib
import json
import stat
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = ROOT / "tools/current_runtime/portable_training_f32_3395_v1"
LOCK = dict(bytes=154211, sha256="f1cf9e7bf866c3bc37d9566d208bce49734629fe908d4be64d51373128211526")
SOURCE = dict(bytes=11117635, sha256="fc490a6d79ef389fb86b2fa4ba7a398589ef7931a8bfe0477a0bd8403ea86795")

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary complete input " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k)
         for k in ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "stable entire input " + str(path))
    return raw

def admit(parent_path, proof_path, proof_raw, reader):
    parent_path, proof_path = Path(parent_path).absolute(), Path(proof_path).absolute()
    output = parent_path.parent
    need(parent_path == output / "aggregate.hepta" and
         proof_path == output / "source/source-admission.json" and
         reader(proof_path) == proof_raw, "actual complete checkout parent locations")
    original = reader(parent_path)
    lock_raw = reader(PARENT / "inputs-lock.json")
    need(pin(lock_raw) == LOCK, "whole original 825-input lock")
    lock = json.loads(lock_raw)
    need(len(lock["files"]) == 825, "all original source inputs")
    for name, wanted in lock["files"].items():
        rel = Path(name)
        need(not rel.is_absolute() and ".." not in rel.parts, "contained original input")
        need(pin(reader(ROOT / rel)) == wanted, "complete original checkout input " + name)
    raw = reader(output / "source-admission.json")
    top = json.loads(raw)
    need(top["status"] == "PASS_COMPLETE_CHECKOUT_SOURCE" and
         top["source"] == pin(original) == SOURCE and top["functions"] == 3395 and
         top["source_inputs"] == 825 and top["inputs_lock"] == LOCK and
         top["actual3395_source_admission"] == pin(proof_raw),
         "actual complete 3395 parent admission")
    for name in ("source_from_complete_checkout_only", "all_original759_inputs_unchanged",
                 "all_original3395_source_checks_preserved", "whole_original_join_inverse",
                 "whole_parent_inverse", "all3395_function_SSA_checked",
                 "complete_call_arities_and_DAG_checked", "all_inputs_unchanged",
                 "training_HIA_deltas_replayed_from_checkout"):
        need(top[name] is True, "complete original source predicate " + name)
    for name in ("historical_aggregate_input_paths_used", "historical_training_producers_rerun",
                 "native_built", "native_executed", "numerical_qualification_transferred",
                 "full_pytorch_rewrite_complete"):
        need(top[name] is False, "original source-only scope " + name)
    need(reader(output / "source/aggregate.hepta") == original, "whole original aggregate copies")
    inner = json.loads(proof_raw)
    need(inner["status"] == "PASS_COMPLETE_TRAINING_JOINT3395_SOURCE_ONLY" and
         inner["source"] == SOURCE and inner["functions"] == 3395 and
         inner["all3395_function_SSA_checked"] and inner["all_complete_inputs_unchanged"] and
         inner["original_native_highest_SSA_slot_limit"] == 2047 and
         inner["actual_source_highest_SSA_slot"] <= 2047,
         "original complete join predicates")
    for name in ("joint_parent_complete_inverse", "training_parent_complete_ordered_projection",
                 "complete_3392_parent_inverse", "complete_3348_math_parent_inverse",
                 "complete_training_source_reproduced"):
        need(inner["graft"][name] is True, "original whole source inverse " + name)
    need(inner["graft"]["conflicts"] == [] and inner["graft"]["added_name_collisions"] == [],
         "original join conflicts and name collisions")
    parent_report_raw = reader(output / "parent3335/source-admission.json")
    need(pin(parent_report_raw) == top["original3335_source_admission"],
         "actual complete 3335 report custody")
    runtime = ROOT / "tools/current_runtime"
    phases = [
        ("complete-checkout3335", runtime / "portable3335_r138_v1/compose.py",
         ["--output", output / "parent3335"]),
        ("original-f32-nonleaf3348", runtime / "rankn_f32_nonleaf3348_v1/compose.py",
         ["--parent", output / "parent3335/aggregate.hepta", "--output", output / "f32-base"]),
        ("original-f32-integer-tanh3351", runtime / "rankn_f32_tanh3351_v1/compose.py",
         ["--parent", output / "f32-base/aggregate.hepta", "--output", output / "math-source"]),
        ("whole-original3395-join", PARENT / "join.py", ["--work", output]),
    ]
    need([x["phase"] for x in top["processes"]] == [x[0] for x in phases],
         "all four actual original source phases, in order")
    records = {}
    for (label, script, arguments), phase in zip(phases, top["processes"]):
        logs = output / "processes" / label
        request_raw = reader(logs / "request.json")
        request = json.loads(request_raw)
        argv = request["argv"]
        need(len(argv) >= 5 and argv[1:5] == ["-I", "-S", "-B", str(script)] and
             argv[5:] == list(map(str, arguments)) and request["cwd"] == str(ROOT) and
             request["timeout_seconds"] == 2400,
             "whole actual original phase request " + label)
        terminal_raw = reader(logs / "terminal.json")
        terminal = json.loads(terminal_raw)
        need(terminal == phase["terminal"] and terminal["started"] and terminal["exit_code"] == 0 and
             terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr_bytes"] == 0 and
             not any(terminal.get(k) for k in ("timed_out", "execution_error", "forced_cleanup",
                     "cleanup_errors", "terminated_process_groups", "running_descendants_after_cleanup")),
             "actual successful complete parent process " + label)
        streams = {}
        for channel in ("stdout", "stderr"):
            identity = pin(reader(logs / ("runner." + channel)))
            need(identity == dict(bytes=terminal[channel + "_bytes"],
                                  sha256=terminal[channel + "_sha256"]),
                 "entire actual phase stream " + label + "/" + channel)
            streams[channel] = identity
        records[label] = dict(request=pin(request_raw), terminal=pin(terminal_raw), streams=streams)
    return dict(schema="heptatorch.portable-f32-tanh-vjp.actual-parent.v1",
                status="PASS_COMPLETE_CHECKOUT_PARENT", source=SOURCE, input_lock=LOCK,
                original_source_inputs=825, actual_top_report=pin(raw),
                actual_join_report=pin(proof_raw), actual3335_report=pin(parent_report_raw),
                all_four_actual_parent_processes=records,
                historical_h_proof_replaced_by_actual_checkout_custody=True,
                native_or_numerical_qualification_transferred=False)
