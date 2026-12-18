"""Run the complete source producer, relations, original FE gate and controls.

Four isolated standard-library Python children, one CPU and 4 GiB each.
This command performs no compiler, native tensor, Torch or cold-build execution.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import time
HERE = Path(__file__).resolve().parent


def identity(path):
    raw, stat = path.read_bytes(), path.stat()
    return dict(path=str(path.resolve()), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                device=stat.st_dev, inode=stat.st_ino, mtime_ns=stat.st_mtime_ns)


def write(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("basis", "canonical", "support", "contract", "tombstone", "original_fe", "output"):
        parser.add_argument("--" + name.replace("_", "-"), type=Path, required=True)
    args = parser.parse_args()
    inputs = {n: getattr(args, n).resolve() for n in ("basis", "canonical", "support", "contract", "tombstone", "original_fe")}
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    producers = sorted(p for p in HERE.iterdir() if p.is_file())
    before = {str(p): identity(p) for p in [*inputs.values(), *producers]}
    cpu = min(os.sched_getaffinity(0))
    output_source = out/"candidate/source.hepta"
    fe_args = ["--source", str(output_source)]
    for name in ("canonical", "support", "contract", "tombstone"):
        fe_args.extend(("--" + name, str(inputs[name])))
    control_args = ["--basis", str(inputs["basis"]), "--candidate", str(output_source)]
    for name in ("canonical", "support", "contract", "tombstone", "original_fe"):
        control_args.extend(("--" + name.replace("_", "-"), str(inputs[name])))
    programs = [
        ("producer", "candidate.py", ["--source", str(inputs["basis"]), "--output", str(out/"candidate")]),
        ("relations", "candidate_relations.py", ["--basis", str(inputs["basis"]), "--candidate", str(output_source), "--output", str(out/"relations/report.json")]),
        ("fe", "fe_domain.py", [*fe_args, "--output", str(out/"fe/report.json")]),
        ("controls", "controls.py", [*control_args, "--output", str(out/"controls/report.json")]),
    ]
    write(out/"request.json", dict(schema="heptatorch.f64-factory3485.source-validation-request.v1",
        python_version=sys.version, complete_inputs_and_producers_before=before,
        child_programs=[dict(name=n, argv=[sys.executable, "-I", "-S", "-B", str(HERE/f), *argv]) for n, f, argv in programs],
        cpu_affinity=[cpu], address_space_bytes=4294967296, cpu_seconds=1200,
        timeout_seconds=1200, cleanup_seconds=15, umask="0022", source_only=True,
        native_execution_performed=False, Torch_executed=False))

    def setup():
        os.umask(0o022)
        os.sched_setaffinity(0, {cpu})
        resource.setrlimit(resource.RLIMIT_AS, (4294967296, 4294967296))
        resource.setrlimit(resource.RLIMIT_CPU, (1200, 1200))

    children = []
    for name, filename, argv in programs:
        folder = out/name
        folder.mkdir(exist_ok=False)
        command = [sys.executable, "-I", "-S", "-B", str(HERE/filename), *argv]
        started, monotonic, timeout = time.time_ns(), time.monotonic(), False
        write(folder/"request.json", dict(argv=command, cwd=str(out), stdin="/dev/null",
            stdout="stdout.txt", stderr="stderr.txt", cpu_affinity=[cpu], address_space_bytes=4294967296,
            cpu_seconds=1200, timeout_seconds=1200, cleanup_seconds=15, umask="0022"))
        with (folder/"stdout.txt").open("xb") as stdout, (folder/"stderr.txt").open("xb") as stderr:
            process = subprocess.Popen(command, cwd=out, stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                                       preexec_fn=setup, start_new_session=True)
            try:
                code = process.wait(timeout=1200)
            except subprocess.TimeoutExpired:
                timeout = True
                os.killpg(process.pid, signal.SIGTERM)
                try:
                    code = process.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    code = process.wait()
        record = dict(name=name, returncode=code, timed_out=timeout, started_unix_ns=started,
            completed_unix_ns=time.time_ns(), duration_seconds=time.monotonic()-monotonic,
            stdout=identity(folder/"stdout.txt"), stderr=identity(folder/"stderr.txt"))
        write(folder/"terminal.json", record)
        children.append(record)
        if code != 0:
            break
    after = {str(p): identity(p) for p in [*inputs.values(), *producers]}
    unchanged = before == after
    complete = len(children) == 4 and all(c["returncode"] == 0 and not c["timed_out"] for c in children)
    results = {}
    if complete:
        for name, path in (("producer", out/"candidate/source.json"),
                           ("relations", out/"relations/report.json"),
                           ("fe", out/"fe/report.json"), ("controls", out/"controls/report.json")):
            results[name] = identity(path)
        fe = json.loads((out/"fe/report.json").read_bytes())
        controls = json.loads((out/"controls/report.json").read_bytes())
        producer_report = json.loads((out/"candidate/source.json").read_bytes())
        gates = producer_report["original_static_gates"]
        complete = (fe["selected_functions"] == 99 and fe["aggregate_functions"] == 97
            and fe["linked_support_functions"] == 2 and len(fe["unchanged_actual_body_sha256"]) == 88
            and len(fe["changed_actual_body_identities"]) == 9
            and fe["actual_FE_domain"]["complete_guard_cases"] == 380
            and fe["actual_FE_domain"]["total_completed_leaves"] == 524
            and fe["actual_FE_domain"]["unfinished_branches"] == 0
            and fe["actual_FE_domain"]["discarded_branches"] == 0
            and controls["positive_controls"] == 2 and controls["negative_controls"] == 27
            and controls["all_negative_controls_rejected"]
            and gates["status"] == "PASS_ALL3485_ORIGINAL_SOURCE_SSA_ARITY_DAG_GATES"
            and gates["functions"] == 3485 and gates["all_function_SSA_checked"]
            and gates["original_call_arity_and_DAG"]
            and gates["original_highest_SSA_limit"] == 2047
            and gates["maximum_highest_SSA_slot"] <= 2047
            and gates["native_block_parameter_limit"] == 16
            and gates["whole_source"]["sha256"] == identity(output_source)["sha256"]
            and not gates["native_or_Torch_executed"]
            and not fe["native_execution_performed"] and not fe["Torch_executed"])
    passed = complete and unchanged
    report = dict(schema="heptatorch.f64-factory3485.source-validation-terminal.v1",
        status="PASS_SOURCE_VALIDATION_CHAIN_ONLY" if passed else "FAIL_SOURCE_VALIDATION_CHAIN",
        children=children, complete_inputs_and_producers_after=after,
        complete_inputs_and_producers_unchanged=unchanged, complete_child_reports=results,
        candidate_source=identity(output_source) if output_source.exists() else None,
        native_execution_performed=False, Torch_executed=False, numerical_qualification_transferred=False,
        new_physical_cold_build_and_original_numeric_predicates_still_required=True)
    write(out/"terminal.json", report)
    print(json.dumps(dict(status=report["status"], children=len(children),
        successful_children=sum(c["returncode"] == 0 for c in children),
        output=str(out), native_execution_performed=False), sort_keys=True))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
