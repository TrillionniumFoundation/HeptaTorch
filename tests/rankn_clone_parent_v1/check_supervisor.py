#!/usr/bin/env python3
"""Validate all retained supervisor receipts and streams without running native code."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PINS = {
    "adapter.py": "a27f0fed3d32545a1cc865f78ba9d51ed21bb823a27b30221a5beec1ace4efb4",
    "matrix.py": "ac5f2e062145acdd885b15a4e710ab94d43c36b582da51a29303e15ac413b984",
    "frozen.json": "9c47edd5a47756952be9f70d5fff7af80dde1d19ab6b9e12d9a5f67981a6c449",
}
FAMILIES = ("relu", "half", "f32_binary", "f64_binary", "f32_div", "f64_div")
CONTROLS = ("relu", "half", "float")
NATIVE_JOBS = tuple(f + "-native" for f in FAMILIES) + tuple(f + "-controls" for f in CONTROLS)
VERIFY_JOBS = tuple(f + "-verification" for f in FAMILIES) + tuple(f + "-controls-replay" for f in CONTROLS)


def need(condition, label):
    if not condition:
        raise AssertionError(label)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def document(raw):
    def no_constant(value):
        raise ValueError("nonfinite JSON constant: " + value)
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "no duplicate JSON keys")
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=no_constant)


def verify(execution):
    files = {}
    def read(relative):
        path = execution / relative
        need(path.resolve(strict=True) == path and path.is_file(), "ordinary retained supervisor file")
        raw = path.read_bytes()
        files[relative] = dict(bytes=len(raw), sha256=sha(raw))
        return raw
    for name, digest in PINS.items():
        need(sha((HERE / name).read_bytes()) == digest, "complete fixed parent supervisor source: " + name)
    fixed = document((HERE / "frozen.json").read_bytes())
    matrix = document(read("matrix.json"))
    first = document(read("native-phase.json"))
    need(fixed["target_final"] is True and matrix["target"] == first["target"] == fixed["target"],
         "one separately fixed final clone target")
    need(matrix["schema"] == "heptatorch.rankn-clone-parent.full-matrix.v1"
         and matrix["status"] == "PASS_ALL5082_PARENT_RECIPES_ON_ACTUAL_CLONE_SUCCESSOR"
         and first["schema"] == "heptatorch.rankn-clone-parent.serial-native.v1"
         and first["status"] == "PASS_ALL_PARENT_NATIVE_POPULATIONS_AND_CONTROLS_ON_CLONE_SUCCESSOR",
         "complete original supervisor phases")
    totals = dict(cases=5082, calls=10722, values=2548052, frames=31369, owner_observations=31050)
    controls = dict(frames=777, owner_observations=914)
    need(matrix["totals"] == totals and matrix["controls"] == controls, "entire fixed parent population")
    need(matrix["all_original_numeric_layout_ownership_lifetime_predicates_preserved"] is True
         and matrix["original_parent_image_acceptance_predicates_modified"] is False
         and matrix["original_parent_execution_results_inherited"] is False
         and matrix["complete_provided_reference_records_revalidated"] is True
         and matrix["historical_f64_reference_entry_metadata_exception_explicit"] is True
         and matrix["torch_reference_collected_by_this_entry"] is False
         and matrix["actual_reference_comparison"] is True
         and matrix["native_executed"] is False and matrix["torch_executed"] is False
         and matrix["whole_native_image_qualified"] is False
         and matrix["full_pytorch_rewrite_complete"] is False,
         "actual inherited verification scope and explicit limitations")
    need(set(first["processes"]) == set(NATIVE_JOBS)
         and set(matrix["processes"]) == set(NATIVE_JOBS + VERIFY_JOBS),
         "exact eighteen required serial supervisor children")
    need(first["native_executed"] is True and first["torch_executed"] is False
         and first["original_results_inherited"] is False
         and first["all_jobs_serial"] is True,
         "new native phase with no parent result transfer")
    rows = {}
    previous_end = None
    for index, name in enumerate(NATIVE_JOBS + VERIFY_JOBS):
        record = document(read(name + ".process.json"))
        need(record == matrix["processes"][name], "entire supervisor record in final matrix")
        if name in NATIVE_JOBS:
            need(record == first["processes"][name], "entire supervisor record in native phase")
        need(record["supervisor_sha256"] == PINS["matrix.py"]
             and record["adapter_sha256"] == PINS["adapter.py"], "original supervisor and child sources")
        need(record["exit_code"] == 0 and record["timeout"] is False
             and record["stdout_EOF"] is True and record["stderr_EOF"] is True
             and record["process_wait_completed"] is True and record["serial_execution"] is True,
             "actual original child exit and both EOF observations")
        start, end = record["started_epoch"], record["ended_epoch"]
        need(isinstance(start, (float, int)) and isinstance(end, (float, int))
             and math.isfinite(start) and math.isfinite(end) and start <= end,
             "finite ordered supervisor receipt times")
        need(previous_end is None or start >= previous_end, "eighteen recorded execution intervals do not overlap")
        previous_end = end
        need(isinstance(record["child_pid"], int) and record["child_pid"] > 0
             and isinstance(record["wrapper_pid"], int) and record["wrapper_pid"] > 0,
             "retained actual process identities")
        command = record["command"]
        need(command[1:5] == ["-I", "-S", "-B", str(HERE / "adapter.py")]
             and record["cwd"] == str(ROOT), "original isolated child entry and working directory")
        operation = command[5]
        flag_items = command[6:]
        need(len(flag_items) % 2 == 0, "complete explicit original child options")
        options = dict(zip(flag_items[::2], flag_items[1::2]))
        need(len(options) * 2 == len(flag_items), "no duplicated original child options")
        expected_options = {"--build-report", "--output"}
        if operation in ("native", "controls"):
            expected_options |= {"--family", "--binary"}
            if name in ("relu-native", "half-native", "half-controls"):
                expected_options.add("--reference")
        elif operation == "compare":
            expected_options |= {"--family", "--execution", "--reference", "--wheel"}
        else:
            expected_options.add("--execution")
            if name in ("relu-verification", "half-verification", "half-controls-replay"):
                expected_options.add("--reference")
        need(set(options) == expected_options, "exact complete original option set without sampling limits")
        need(options["--output"] == str(execution / (name if name in NATIVE_JOBS else name + ".json")),
             "exact retained original output location")
        expected_operation = ("controls" if name.endswith("-controls") else "native"
            if name.endswith("-native") else "compare"
            if name.endswith("-verification") and name.split("-")[0] not in ("relu", "half") else "replay")
        need(operation == expected_operation, "exact original recipe or replay entry")
        if operation in ("native", "controls", "compare"):
            need(options["--family"] == name.split("-")[0], "same original suite family")
        if operation in ("replay", "compare"):
            original_name = name.replace("-verification", "-native").replace("-controls-replay", "-controls")
            need(options["--execution"] == str(execution / original_name), "same exact retained native execution")
        stdout = read(name + ".stdout")
        stderr = read(name + ".stderr")
        need(record["streams"] == {
            "stdout": dict(bytes=len(stdout), sha256=sha(stdout)),
            "stderr": dict(bytes=len(stderr), sha256=sha(stderr))},
            "complete raw child stdout and stderr bytes")
        need(stdout and not stderr, "nonempty complete result stream and empty diagnostics")
        output_name = name + "/report.json" if name in NATIVE_JOBS else name + ".json"
        result = document(read(output_name))
        lines = stdout.decode("utf-8", errors="strict").splitlines()
        compact = document(lines[-1])
        for key in ("status", "family", "kind", "census", "cases", "calls", "values",
                    "frames", "owner_observations", "native_executed", "torch_executed"):
            if key in result:
                need(compact[key] == result[key], "terminal child result matches full retained receipt")
        target = fixed["target"]
        bound = result["build"]
        need(bound["functions"] == target["functions"] and bound["objects"] == target["units"]
             and bound["native_sha256"] == target["native_sha256"]
             and bound["source_sha256"] == target["source_sha256"]
             and bound["profile_sha256"] == target["profile_sha256"]
             and bound["complete_common1877_inverse"] is True
             and bound["parent_native_acceptance_inherited"] is False,
             "exact clone successor identity in every actual child result")
        need(options["--build-report"] == bound["report_path"], "same original exact build report")
        if operation in ("native", "controls"):
            need(options["--binary"] == str(Path(bound["report_path"]).parent / "heptatorch"),
                 "same original exact native executable")
        if name.endswith("-verification"):
            family = name.removesuffix("-verification")
            need(matrix["verification_files"][family]["sha256"] == files[output_name]["sha256"],
                 "complete verified original family output")
        rows[name] = dict(index=index, child_pid=record["child_pid"], wrapper_pid=record["wrapper_pid"],
                          duration_seconds=end-start, output_sha256=files[output_name]["sha256"])
    return dict(schema="heptatorch.rankn-clone-parent.supervisor-stream-replay.v1",
        status="PASS_ALL18_RETAINED_SUPERVISOR_RECEIPTS_AND_STREAMS",
        target=fixed["target"], totals=totals, controls=controls, children=rows, files=files,
        sources={**PINS, "check_supervisor.py": sha(Path(__file__).read_bytes())},
        all_retained_supervisor_receipts_consumed=True,
        all_retained_supervisor_stdout_stderr_consumed=True,
        recorded_execution_intervals_do_not_overlap=True,
        original_numeric_or_physical_predicates_modified=False,
        additional_native_or_torch_execution=False,
        torch_reference_collected_by_this_entry=False,
        full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execution", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode, "isolated replay with assertions")
    result = verify(args.execution.resolve(strict=True))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.open("x").write(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: result[key] for key in ("status", "totals", "controls")}, sort_keys=True))


if __name__ == "__main__":
    main()

