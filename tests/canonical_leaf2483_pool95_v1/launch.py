#!/usr/bin/env python3
"""Retain the complete actual full95 worker intent, streams and process receipt."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SUPERVISOR = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"


def need(value, message):
    if not value:
        raise ValueError("original95 actual worker custody: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def module(path, name):
    path = Path(path).resolve(strict=True)
    value = types.ModuleType(name)
    value.__file__ = str(path)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def read_execution(execution, output, inputs):
    execution, output = Path(execution).resolve(strict=True), Path(output).resolve(strict=True)
    intent = json.loads(inputs.bind(execution / "intent.json"))
    receipt = json.loads(inputs.bind(execution / "runner.json"))
    report = json.loads(inputs.bind(output / "report.json"))
    need(set(intent) == {"argv", "cwd", "timeout_seconds", "observer_python", "worker", "supervisor"}
         and intent["cwd"] == str(ROOT) and intent["timeout_seconds"] == 18000,
         "entire actual selected worker intent")
    argv = intent["argv"]
    need(isinstance(argv, list) and argv[:4] == [intent["observer_python"]["path"], "-I", "-S", "-B"]
         and argv[4] == str(HERE / "qualify.py") and argv[-2:] == ["--output", str(output)],
         "actual isolated full95 worker path and output")
    need(len(argv) == 19 and [argv[index] for index in range(5, 19, 2)] ==
         ["--build", "--preparation", "--references", "--alias-reference",
          "--entries", "--entry-qualification", "--output"], "all actual worker arguments and order")
    for key in ("observer_python", "worker", "supervisor"):
        pin = intent[key]
        need(set(pin) == {"path", "sha256", "bytes", "mode"}, "complete selected " + key + " identity")
        inputs.bind(pin["path"], pin["sha256"], pin["bytes"], pin["mode"])
    need(intent["worker"]["path"] == str(HERE / "qualify.py")
         and intent["supervisor"]["path"] == str(ROOT / "tests/current_runtime_process.py")
         and intent["supervisor"]["sha256"] == SUPERVISOR, "actual complete worker and unchanged process supervisor")
    need(receipt["argv"] == argv and receipt["timeout_seconds"] == intent["timeout_seconds"]
         and receipt["started"] is True and receipt["exit_code"] == 0
         and receipt["stdout_EOF"] is receipt["stderr_EOF"] is True
         and receipt["forced_cleanup"] is False and isinstance(receipt["pid"], int) and receipt["pid"] > 0,
         "actual entire worker succeeded with both physical EOFs")
    for flag in ("timed_out", "execution_error", "error", "cleanup_errors",
                 "running_descendants_after_cleanup", "terminated_process_groups"):
        need(not receipt.get(flag), "no worker failure or cleanup: " + flag)
    observer = report["actual_observer"]
    need(observer["python"] == intent["observer_python"] and observer["pid"] == receipt["pid"]
         and observer["proc_executable"] == intent["observer_python"]["path"]
         and observer["actual_python_matches_selected"] is True
         and observer["original_worker_identity_inferred"] is False,
         "actual current worker executable identity, never inferred historical identity")
    actual = [row for row in receipt["tracked_processes"] if row["pid"] == receipt["pid"]]
    need(len(actual) == 1 and actual[0]["start_ticks"] == observer["start_ticks"],
         "same actual worker PID incarnation in supervisor and child")
    raw = inputs.bind(observer["proc_stat_file"])
    need(Path(observer["proc_stat_file"]) == output / "observer.proc.stat"
         and int(raw.split(b" ", 1)[0]) == observer["pid"]
         and int(raw.decode().rsplit(")", 1)[1].split()[19]) == observer["start_ticks"],
         "complete saved actual worker process identity")
    streams = {}
    terminal = []
    for name in ("stdout", "stderr"):
        raw = inputs.bind(execution / ("runner." + name))
        streams[name] = dict(bytes=len(raw), sha256=sha(raw))
        need(streams[name] == dict(bytes=receipt[name + "_bytes"], sha256=receipt[name + "_sha256"])
             and (name != "stderr" or raw == b""), "entire actual worker " + name)
        if name == "stdout":
            for line in raw.splitlines():
                try:
                    value = json.loads(line)
                except (UnicodeDecodeError, json.JSONDecodeError):
                    continue
                if isinstance(value, dict) and value.get("status") == "PASS_CANONICAL2483_ORIGINAL95_CURRENT_POOL_AND_PHYSICAL_REPLAY":
                    terminal.append(value)
    expected = {key: report[key] for key in ("status", "additional_actual_native_children",
        "complete_original_children", "original_numeric_input_values", "frames", "checks")}
    need(report["status"] == "PASS_CANONICAL2483_ORIGINAL95_CURRENT_POOL_AND_PHYSICAL_REPLAY"
         and terminal == [expected], "one complete actual full95 terminal agrees with the retained report")
    return dict(intent_sha256=sha(inputs.bind(execution / "intent.json")),
        receipt_sha256=sha(inputs.bind(execution / "runner.json")), streams=streams,
        observer=observer, argv=argv, actual_report_sha256=sha(inputs.bind(output / "report.json")),
        complete_actual_worker_intent_and_EOF=True, old_outer_execution_receipts_transferred=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "preparation", "references", "alias-reference",
                 "entries", "entry-qualification", "output", "execution"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized isolated actual worker supervisor")
    runner = module(HERE / "qualify.py", "full95_launcher_reader")
    current, inputs, _, _ = runner.dependencies()
    inputs.bind(Path(__file__).resolve())
    supervisor_path = ROOT / "tests/current_runtime_process.py"
    inputs.bind(supervisor_path, SUPERVISOR)
    supervisor = current.module(supervisor_path, inputs, SUPERVISOR, "full95_exact_original_supervisor")
    python = Path(sys.executable).resolve(strict=True)
    inputs.bind(python)
    execution = args.execution.absolute()
    output = args.output.absolute()
    need(not output.exists(), "fresh complete native matrix output")
    execution.mkdir(parents=True, exist_ok=False)
    command = [str(python), "-I", "-S", "-B", str(HERE / "qualify.py")]
    for name in ("build", "preparation", "references", "alias-reference", "entries", "entry-qualification"):
        path = getattr(args, name.replace("-", "_")).resolve(strict=True)
        command.extend(("--" + name, str(path)))
    command.extend(("--output", str(output)))
    worker = HERE / "qualify.py"
    intent = dict(argv=command, cwd=str(ROOT), timeout_seconds=18000,
        observer_python=dict(path=str(python), **inputs.rows[str(python)]),
        worker=dict(path=str(worker), **inputs.rows[str(worker)]),
        supervisor=dict(path=str(supervisor_path), **inputs.rows[str(supervisor_path)]))
    runner.dump(execution / "intent.json", intent)
    inputs.bind(execution / "intent.json")
    report = dict(schema="heptatorch.original95.actual-worker-supervision.v1", status="FAIL", failures=[])
    try:
        supervisor.execute(command, execution, 18000, cwd=ROOT)
        proof = read_execution(execution, output, inputs)
        inputs.recheck()
        report.update(status="PASS_COMPLETE_ORIGINAL95_ACTUAL_WORKER", actual_worker=proof,
                      all_inputs_unchanged=True, inputs=inputs.rows)
    except BaseException as error:
        report["failures"].append(dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
        print(report["failures"][-1]["traceback"], file=sys.stderr, flush=True)
    finally:
        report["inputs"] = inputs.rows
        runner.dump(execution / "qualification.json", report)
    print(json.dumps(dict(status=report["status"], execution=str(execution))), flush=True)
    return 0 if report["status"] == "PASS_COMPLETE_ORIGINAL95_ACTUAL_WORKER" else 1


if __name__ == "__main__":
    raise SystemExit(main())
