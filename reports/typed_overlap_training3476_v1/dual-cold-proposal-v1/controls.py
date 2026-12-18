#!/usr/bin/env python3
"""Source/ordinary Python birth controls only; no HIA compiler, ELF or Torch."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import types


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    here = Path(__file__).resolve().parent
    consumer = load(here / "cold.py", "fresh3478_birth_controls")
    basis = load(here / "basis/repository/tools/current_runtime/typed_overlap_training3476_v1/build.py", "original3478_builder_controls")
    raw = (here / "basis-build.py").read_bytes()
    assert (len(raw), hashlib.sha256(raw).hexdigest()) == consumer.BUILDER
    plan_raw = (here / "plan.json").read_bytes()
    assert (len(plan_raw), hashlib.sha256(plan_raw).hexdigest()) == consumer.PLAN
    plan = json.loads(plan_raw)
    consumer.validate_plan(plan)
    old = json.loads((here / "basis-original-request.json").read_bytes())
    old_payload = json.loads(old["stdin"])
    for slot in plan["slots"].values():
        assert slot["argv"][:-1] == old_payload["argv"][:-1]
        assert slot["argv"][-1] != old_payload["argv"][-1]
        assert all(slot["resource_limits"][key] == old[key] for key in slot["resource_limits"])
    tree = ast.parse(raw)
    run = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "run")
    assert len(run.args.defaults) == 1 and ast.literal_eval(run.args.defaults[0]) == 1200
    calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "run"]
    assert len(calls) == 3 and sorted(len(node.args) for node in calls) == [2, 2, 3]
    assert [ast.literal_eval(node.args[-1]) for node in calls if len(node.args) == 3] == [1800]
    positive = [{"name": "whole_original_builder_and_two_exact_output_only_argv_inverses", "passed": True,
                 "source": consumer.pin(raw), "original_33_inputs": len(plan["complete_fixed_inputs"]),
                 "outer_budget": 900, "inner_budgets": [1200, 1200, 1800]}]
    capture = args.output / "ordinary-python-births"
    capture.mkdir()
    commands = [[sys.executable, "-I", "-S", "-B", "-c", "print('source-birth-control-%d')" % i] for i in range(3)]
    basis.ROOT = args.output
    collector = consumer.Births(capture, commands, args.output)
    basis.subprocess = types.SimpleNamespace(Popen=collector.Popen, TimeoutExpired=subprocess.TimeoutExpired,
                                            DEVNULL=subprocess.DEVNULL, PIPE=subprocess.PIPE)
    original_run_bytes = ast.get_source_segment(raw.decode(), run).encode()
    receipts = [basis.run(command, args.output / ("original-run-%d" % i), 1800 if i == 2 else 1200)
                for i, command in enumerate(commands)]
    assert len(collector.rows) == 3 and len({(row["pid"], row["start_ticks"]) for row in collector.rows}) == 3
    for row, receipt in zip(collector.rows, receipts):
        assert row["pid"] == receipt["pid"] and row["argv"] == receipt["argv"]
        assert receipt["exit_code"] == 0 and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
        assert receipt["stderr"]["bytes"] == 0 and receipt["timed_out"] is False
    positive.append({"name": "three_actual_ordinary_python_children_through_complete_original_run", "passed": True,
                     "original_run_sha256": hashlib.sha256(original_run_bytes).hexdigest(),
                     "complete_births": collector.rows, "original_complete_receipts": receipts})
    target = args.output / "fixed-source-control"
    target.write_bytes(b"fixed whole bytes\n")
    expected = consumer.pin(target.read_bytes())
    _, identity = consumer.read(target, expected)
    positive.append({"name": "complete_regular_input_bytes_and_physical_identity", "passed": True, "identity": identity})
    negative = []
    def reject(name, call):
        try:
            call()
        except (ValueError, FileNotFoundError, AssertionError) as error:
            negative.append({"name": name, "rejected": True, "error_type": type(error).__name__, "error": str(error)})
        else:
            raise AssertionError("negative accepted: " + name)
    def changed_plan(name, transform):
        candidate = json.loads(plan_raw)
        transform(candidate)
        reject(name, lambda: consumer.validate_plan(candidate))
    changed_plan("reuse_old_unknown_output", lambda v: v["slots"]["a"].update(output=v["old_unknown"]["old_output_must_not_be_used"]))
    changed_plan("same_two_output_roots", lambda v: v["slots"].update(b=v["slots"]["a"]))
    changed_plan("extend_outer900", lambda v: v["slots"]["a"]["resource_limits"].update(timeout_seconds=901))
    changed_plan("extend_native1800", lambda v: v["inner_timeouts_seconds"].update({"cold-native": 1801}))
    changed_plan("drop_one_fixed_input", lambda v: v["complete_fixed_inputs"].pop(next(iter(v["complete_fixed_inputs"]))))
    changed_plan("claim_old_current_quiescence", lambda v: v["old_unknown"].update(current_process_quiescence_verified=True))
    changed_plan("transfer_qualification", lambda v: v.update(qualification_transferred=True))
    kwargs = dict(cwd=args.output, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    extra = consumer.Births(capture, [commands[0]], args.output)
    reject("changed_actual_argv_before_Popen", lambda: extra.Popen(commands[1], **kwargs))
    reject("missing_pipe_before_Popen", lambda: extra.Popen(commands[0], **dict(kwargs, stderr=None)))
    reject("changed_start_new_session_before_Popen", lambda: extra.Popen(commands[0], **dict(kwargs, start_new_session=False)))
    reject("extra_Popen_argument_before_launch", lambda: extra.Popen(commands[0], **dict(kwargs, shell=False)))
    reject("extra_unplanned_process_before_Popen", lambda: collector.Popen(commands[0], **kwargs))
    target.write_bytes(b"changed same len!\n")
    reject("changed_whole_input", lambda: consumer.read(target, expected))
    link = args.output / "source-symlink"
    link.symlink_to(target.name)
    reject("source_symlink", lambda: consumer.read(link))
    hard = args.output / "source-hardlink"
    import os
    os.link(target, hard)
    reject("source_hardlink", lambda: consumer.read(target))
    reject("noninteger_birth_pid", lambda: consumer.birth(True))
    assert len(positive) == 3 and len(negative) == 16
    report = {"schema": "heptatorch.training3478.dual-cold-source-controls.v1",
              "status": "PASS_COMPLETE_UNCHANGED_BUILDER_PLAN_AND_ORDINARY_PROCESS_BIRTH_CONTROLS",
              "positive": positive, "rejected": negative, "positive_count": 3, "rejected_count": 16,
              "ordinary_python_child_count": 3, "HIA_compiler_executed": False,
              "HIA_application_executed": False, "Torch_executed": False,
              "actual33_physical_inputs_consumed_here": False, "new_cold_launched": False,
              "double_cold_qualification": False}
    consumer.save(args.output / "report.json", report)
    print(json.dumps({"status": report["status"], "positive": 3, "rejected": 16,
                      "ordinary_python_children": 3, "HIA_or_Torch_executed": False}), flush=True)


if __name__ == "__main__":
    main()
