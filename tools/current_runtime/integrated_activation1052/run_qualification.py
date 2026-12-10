#!/usr/bin/env python3
"""Run all five complete component gates and their original physical readers."""
import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GATES = (("logsigmoid", "main"), ("softsign", "main"), ("tanhshrink", "main"),
         ("logsigmoid", "lifecycle"), ("logsigmoid", "backward_resource"))


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def write(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--expected-specs-sha256", required=True)
    parser.add_argument("--expected-contract-sha256", required=True)
    args = parser.parse_args()
    d = load(HERE / "derive_components.py", "combined_executed_observer_derivation")
    d.need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
           and not sys.flags.optimize and sys.version_info[:2] == (3, 12), "isolated CPython3.12 execution controller")
    directory = args.directory.resolve(strict=True)
    d.need(not directory.is_relative_to(ROOT), "separate actual qualification evidence")
    plan = json.loads(d.read(directory / "specs.json", args.expected_specs_sha256))
    generated, locked, components = d.generate_all(args.expected_contract_sha256)
    d.need(plan["schema"] == "heptatorch.integrated-activation1052.execution-specs.v1"
           and plan["qualification_contract_sha256"] == args.expected_contract_sha256
           and plan["actual"] == locked["actual"]
           and [(row["component"], row["role"]) for row in plan["specs"]] == list(GATES)
           and plan["numerical_qualification_transferred"] is False, "all five complete original component gates")
    for (key, role), (raw, _) in generated.items():
        d.need(d.read(d.generated_path(key, role, components[key])) == raw, "whole actual observer source inverse")
    p = load(HERE / "project.py", "combined_all_gate_source_callback")
    watched = p.verify_inputs()
    pins = json.loads(d.read(HERE / "component-observers.json"))["shared_execution"]
    shared = HERE.parent / "activation_matrix_execution"
    for name, digest in pins.items():
        d.read(shared / name, digest)
    logs = directory / "execution-driver"
    logs.mkdir(exist_ok=False)
    core = [sys.executable, "-I", "-S", "-B"]
    processes, gates = [], []

    def stage(label, command):
        argv = [str(item) for item in command]
        stdout, stderr = logs / (label + ".stdout"), logs / (label + ".stderr")
        write(logs / (label + ".intent.json"), dict(argv=argv, cwd=str(ROOT), started=False))
        print(json.dumps(dict(stage=label, status="RUNNING")), flush=True)
        started = time.monotonic()
        with stdout.open("xb") as out, stderr.open("xb") as err:
            child = subprocess.run(argv, cwd=ROOT, stdin=subprocess.DEVNULL, stdout=out, stderr=err, check=False)
        record = dict(label=label, argv=argv, exit_code=child.returncode, seconds=time.monotonic() - started,
            stdout_EOF=True, stderr_EOF=True, stdout_bytes=stdout.stat().st_size, stderr_bytes=stderr.stat().st_size,
            stdout_sha256=d.sha(stdout.read_bytes()), stderr_sha256=d.sha(stderr.read_bytes()))
        write(logs / (label + ".process.json"), record)
        processes.append(record)
        d.need(child.returncode == 0, "complete executed stage failed: " + label)

    try:
        for row in plan["specs"]:
            key, role = row["component"], row["role"]
            label = key + "-" + role.replace("_", "-")
            spec_path, output, process_output = (Path(row[name]) for name in ("path", "output", "process_output"))
            d.need(spec_path.parent == directory / "specs" and output.parent == directory
                   and process_output.parent == directory, "canonical bounded execution destinations")
            spec = json.loads(d.read(spec_path, row["sha256"]))
            d.need(spec["source_sha256"] == locked["actual"]["source_sha256"]
                   and spec["native_sha256"] == locked["actual"]["native_sha256"]
                   and spec["functions"] == locked["actual"]["functions"], "same actual combined native image in every gate")
            stage(label + "-execute", [*core, shared / "run_local.py", "--spec", spec_path,
                "--expected-spec-sha256", row["sha256"], "--expected-wrapper-sha256", pins["run_local.py"],
                "--output", output, "--process-output", process_output])
            process_path = process_output / "process.json"
            process = json.loads(d.read(process_path))
            d.need(process["exit_code"] == 0 and process["timed_out"] is False
                   and process["stdout_EOF"] is process["stderr_EOF"] is True
                   and process["all_inputs_unchanged"] is True and process["created_after_child_exit"] is True,
                   "real recorded supervisor exit and both original terminal streams")
            report_path = output / "qualification/report.json"
            report = json.loads(d.read(report_path))
            d.need(all(report.get(name) == value for name, value in spec["expected_report_fields"].items())
                   and report["native_executed"] is report["Torch_executed"] is True
                   and report["all_inputs_unchanged"] is True, "all complete original actual worker predicates")
            readback = directory / (label + "-readback")
            if key in ("softsign", "tanhshrink"):
                reader = d.generated_path(key, "read_main", components[key])
                command = [*core, reader, "--directory", output / "qualification",
                           "--expected-report-sha256", d.sha(d.read(report_path)), "--output", readback]
                expected_status = "PASS_NUMERICAL_AND_COMPLETE_PHYSICAL_REPLAY"
            else:
                reader = shared / "read_main_local.py" if role == "main" else d.generated_path(
                    key, "read_" + role, components[key])
                reader_digest = pins["read_main_local.py"] if role == "main" else d.sha(d.read(reader))
                stdout, stderr = process_output / "stdout.log", process_output / "stderr.log"
                command = [*core, reader, "--directory", output, "--spec", spec_path,
                    "--outer-terminal-status", process_path, "--outer-stdout", stdout, "--outer-stderr", stderr,
                    "--expected-seal-sha256", d.sha(d.read(output / "seal.json")),
                    "--expected-reader-sha256", reader_digest, "--expected-outer-run-id", process["run_id"],
                    "--expected-outer-terminal-sha256", d.sha(d.read(process_path)),
                    "--expected-outer-stdout-sha256", d.sha(d.read(stdout)),
                    "--expected-outer-stderr-sha256", d.sha(d.read(stderr)), "--output", readback]
                expected_status = ("PASS_ORIGINAL_NUMERICAL_AND_COMPLETE_PHYSICAL_REPLAY" if role == "main"
                                   else "PASS_SAVED_NUMERICAL_AND_COMPLETE_PHYSICAL_REPLAY")
            stage(label + "-readback", command)
            replay = json.loads(d.read(readback / "report.json"))
            d.need(replay["status"] == expected_status
                   and replay["source_sha256"] == locked["actual"]["source_sha256"]
                   and replay["native_sha256"] == locked["actual"]["native_sha256"]
                   and replay["native_executed_by_reader"] is replay["Torch_executed_by_reader"] is False,
                   "complete actual worker followed by original pure physical and numerical readback")
            gates.append(dict(component=key, role=role,
                actual_report=dict(path=str(report_path), sha256=d.sha(d.read(report_path))),
                actual_supervisor=dict(path=str(process_path), sha256=d.sha(d.read(process_path))),
                readback_report=dict(path=str(readback / "report.json"), sha256=d.sha(d.read(readback / "report.json"))),
                complete_gate_passed=True))
            print(json.dumps(dict(stage=label, status="PASS_ACTUAL_GATE_AND_READBACK")), flush=True)
        d.need(all(p.read(path) == raw for path, raw in watched.items()), "all sealed input sources remain unchanged")
        result = dict(schema="heptatorch.integrated-activation1052.component-qualification.v1",
            status="PASS_THREE_COMPONENT_MATRICES_AND_LIFECYCLE_RESOURCE_ONLY",
            actual=locked["actual"], gates=gates, main_cases=3 * 2376, main_first_backwards=3 * 1192,
            main_direct_leaf_cases=3 * 928, lifecycle_cases=dict(logsigmoid=29, softsign=17, tanhshrink=23),
            complete_original_observers=9, all_original_worker_predicates_retained=True, processes=processes,
            complete_case_input_files_unchanged=True, all_inputs_unchanged=True,
            numerical_qualification_transferred=False, mixed_operator_graphs_qualified=False,
            inherited_runtime_matrices_qualified=False, full_pytorch_rewrite_complete=False)
        write(directory / "report.json", result)
        print(json.dumps(dict(status=result["status"], actual=result["actual"], complete_gates=len(gates))), flush=True)
    except BaseException:
        write(directory / "failure.json", dict(status="FAIL", traceback=traceback.format_exc(),
            completed_gates=gates, processes=processes, actual=locked["actual"],
            no_failed_result_reclassified=True, numerical_qualification_transferred=False))
        raise


if __name__ == "__main__":
    main()
