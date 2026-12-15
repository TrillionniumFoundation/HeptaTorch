#!/usr/bin/env python3
"""Execute all original training492 cases and complete Owner gates on indices2313."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def need(ok, message):
    if not ok:
        raise ValueError(message)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application", "parent-application", "ancestor-records", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--repository", type=Path, default=ROOT)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--timeout", type=int, default=1800)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use isolated Python -I -S -B")
    need(1 <= args.workers <= 5 and args.timeout > 0, "bounded independent native workers and timeout")
    lock_path = HERE / "inputs.json"
    lock = json.loads(lock_path.read_text())
    repository = args.repository.resolve(strict=True)
    application = args.application.resolve(strict=True)
    parent_application = args.parent_application.resolve(strict=True)
    ancestor = args.ancestor_records.resolve(strict=True)
    helper_path = repository / "tests/triangle_captured_training_v1/functional_sgd120.py"
    need(hashlib.sha256(helper_path.read_bytes()).hexdigest() ==
         "a01ca18bb54ae2de91ab5cbaac9aca8c86a85b0d380fe0a780d7bdbff892f891", "complete frozen common identity/build helper")
    helper = load(helper_path, "indices2313_original_training_helper")
    identity, dump = helper.identity, helper.dump
    inherited_lock = json.loads(helper_path.with_name("functional-sgd120-inputs.json").read_text())
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    (output / "processes").mkdir()
    pins = {str(path): identity(path) for path in (Path(__file__).resolve(), lock_path)}
    for name, expected in lock["qualification_sources"].items():
        path = repository / name
        need(identity(path) == expected, "complete frozen qualification producer: " + name)
        pins[str(path)] = expected
    report = dict(schema="heptatorch.triangle-indices.original-training492.v1", status="RUNNING",
        original_gate_source_edits=0, original_gate_image_admission_edits=0,
        original_numeric_owner_rollback_exception_predicates_unchanged=True,
        previous2305_pass_transferred=False, actual_torch_executed_this_run=False,
        historical_mode0_gaps_reclassified=False, full_original_ancestor_suite_qualified=False,
        full_pytorch_rewrite_complete=False, processes=[], gates={}, qualification_producers=pins)
    python = [sys.executable, "-I", "-S", "-B"]

    def run(label, argv):
        directory = output / "processes" / label
        directory.mkdir()
        row = dict(stage=label, argv=list(map(str, argv)), timed_out=False)
        began = time.monotonic()
        with subprocess.Popen(row["argv"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, start_new_session=True) as child:
            try:
                stdout, stderr = child.communicate(timeout=args.timeout)
            except subprocess.TimeoutExpired:
                os.killpg(child.pid, signal.SIGKILL)
                stdout, stderr = child.communicate()
                row["timed_out"] = True
            row.update(exit_code=child.returncode, stdout_EOF=True, stderr_EOF=True)
        for name, raw in (("stdout", stdout), ("stderr", stderr)):
            path = directory / (name + ".bin")
            path.write_bytes(raw)
            row[name] = identity(path)
        row["elapsed_seconds"] = time.monotonic() - began
        dump(directory / "process.json", row)
        print(label + ": exit " + str(row["exit_code"]), flush=True)
        return row

    def admitted(row):
        return (row["exit_code"] == 0 and row["timed_out"] is False
                and row["stdout_EOF"] is True and row["stderr_EOF"] is True and row["stderr"]["bytes"] == 0)

    def full_build_recheck(label):
        target = output / (label + ".json")
        row = run(label, [*python, repository / "tools/current_runtime/rankn_triangle_indices_v1/recheck.py",
            "--build-report", application / "report.json", "--output", target])
        report["processes"].append(row)
        need(admitted(row), "complete independent indices build recheck failed")
        value = json.loads(target.read_text())
        need(value["status"] == "PASS_COMPLETE_TRIANGLE_INDICES_BUILD_RECORD_RECHECK"
             and value["source_sha256"] == lock["fixed_source_sha256"]
             and value["native_sha256"] == lock["fixed_native_sha256"]
             and value["source_inverse_regenerated"] is True
             and value["counts"] == dict(native_products=266, native_processes=86, coordinator_processes=4),
             "entire same indices image, source inverse and both actual cold products")
        return value

    try:
        parent_before, _ = helper.bind_application(parent_application, repository, inherited_lock)
        need(parent_before["source"]["sha256"] == lock["fixed_parent_source_sha256"], "exact complete 2305 parent admission")
        report["parent_build"] = parent_before
        before = full_build_recheck("build-before")
        report["build_before"] = identity(output / "build-before.json")
        binary = application / "native-first/heptatorch"
        need(identity(binary)["sha256"] == lock["fixed_native_sha256"], "the exact new native image to execute")
        report["binary"] = identity(binary)
        report["source"] = identity(application / "native-first/runtime.hepta")
        original_inputs, copied_inputs = {}, {}
        for label, gate in lock["gates"].items():
            source = ancestor / gate["ancestor_directory"]
            frozen = output / label / "original-repository"
            for relative, expected in gate["sources"].items():
                path = source / "original-repository" / relative
                need(identity(path) == expected, "complete original gate source: " + label + "/" + relative)
                original_inputs[str(path)] = expected
                target = frozen / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(path.read_bytes())
                need(identity(target) == expected, "exact copied original producer")
                copied_inputs[str(target)] = expected
            if "reference" in gate:
                reference = output / label / "reference"
                reference.mkdir()
                need({p.name for p in (source / gate["reference_directory"]).iterdir()} == set(gate["reference"]),
                     "whole independent actual reference file census")
                for name, expected in gate["reference"].items():
                    path = source / gate["reference_directory"] / name
                    need(identity(path) == expected, "complete original actual reference: " + label + "/" + name)
                    original_inputs[str(path)] = expected
                    target = reference / name
                    target.write_bytes(path.read_bytes())
                    need(identity(target) == expected, "exact copied actual reference bytes")
                    copied_inputs[str(target)] = expected
        report["original_inputs"] = original_inputs
        report["copied_original_inputs"] = copied_inputs
        dump(output / "report.json", report)

        def execute(label, gate):
            frozen = output / label / "original-repository"
            native = output / label / "native"
            argv = [*python, frozen / gate["source"], "--binary", binary,
                    "--repository", frozen, "--output", native]
            if "reference" in gate:
                argv += ["--reference", output / label / "reference"]
            if gate.get("keep_going"):
                argv.append("--keep-going")
            rows = [run(label + "-native", argv)]
            if admitted(rows[0]) and "replay" in gate:
                argv = [*python, frozen / gate["replay"], "--records", native, "--repository", frozen,
                        "--output", output / label / "owner-replay.json"]
                if gate.get("negative_control"):
                    argv += ["--negative-control", output / label / "corruption-control"]
                rows.append(run(label + "-replay", argv))
            return label, rows

        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures = [pool.submit(execute, label, gate) for label, gate in lock["gates"].items()]
            for future in as_completed(futures):
                label, rows = future.result()
                report["processes"].extend(rows)
                report["gates"][label] = dict(processes_completed=len(rows), all_processes_passed=all(map(admitted, rows)))
                dump(output / "report.json", report)
        after = full_build_recheck("build-after")
        report["build_after"] = identity(output / "build-after.json")
        need(before == after, "complete indices source, original build products and every input unchanged")
        need(helper.bind_application(parent_application, repository, inherited_lock)[0] == parent_before,
             "complete original 2305 parent admission unchanged")
        need(all(identity(path) == pin for mapping in (pins, original_inputs, copied_inputs) for path, pin in mapping.items()),
             "every original producer/reference and new qualification producer unchanged")
        need(len(report["processes"]) == 11 and all(map(admitted, report["processes"])),
             "all original gates and complete original replay processes must actually pass")
        total = dict(cases=0, actual_reference_cases=0, owner_observations=0, cumulative_raw_bytes=0, frames=0,
                     exact_owner_refusals=0, parameter_updates=0, none_gradient_steps=0, caught_exceptions=0)
        for label, gate in lock["gates"].items():
            path = output / label / "native/report.json"
            native = json.loads(path.read_text())
            counts = gate["counts"]
            need(native["status"] == gate["native_status"] and native["all_inputs_unchanged"] is True
                 and native["binary"]["sha256"] == report["binary"]["sha256"], "actual unchanged original gate on new image: " + label)
            for key, expected in counts.items():
                actual = (native["owner_storage"]["actual_observations"] if key == "owner_observations" else
                          native["owner_storage"][key] if key == "cumulative_raw_bytes" else native[key])
                need(actual == expected, "complete original case/Owner denominator: " + label + "/" + key)
            row = dict(status=native["status"], native_report=identity(path), counts=counts)
            if "reference" in gate:
                need(native[gate["complete_field"]] is True and native["unexecuted_case_ids"] == []
                     and native["actual_reference_compared"] is True and native["all_selected_cases_reclaimed"] is True
                     and native["actual_torch_executed_this_run"] is False
                     and native["actual_reference"]["population_sha256"] == gate["population_sha256"]
                     and len(native["cases"]) == len(set(native["selected_case_ids"])) == counts["cases_executed"],
                     "complete unchanged independent actual population: " + label)
                replay_path = output / label / "owner-replay.json"
                replay = json.loads(replay_path.read_text())
                need(replay["status"] == "PASS_COMPLETE_RECORDED_OWNER_READBACK"
                     and replay["cases"] == counts["cases_executed"]
                     and replay["owner_observations"] == counts["owner_observations"]
                     and replay["cumulative_raw_bytes"] == counts["cumulative_raw_bytes"]
                     and replay["native_report"] == identity(path)
                     and replay["all_selected_case_snapshots_read"] is True
                     and replay["exact_manifest_and_block_census"] is True, "entire original recorded Owner readback")
                if gate.get("negative_control"):
                    need(replay["negative_control"]["original_untouched"] is True
                         and replay["negative_control"]["corruption_refused"] is True, "original private corruption control")
                row["owner_replay"] = identity(replay_path)
                total["actual_reference_cases"] += counts["cases_executed"]
            else:
                need(native["all_raw_owner_observations_read_back"] == counts["owner_observations"]
                     and len(native["cases"]) == 12
                     and all(c["all_eight_tables_reclaimed"] is True and c["flattened_views"] is True
                             and c["private_root_outlives_optimizer"] is True and c["last_view_reclaims_private_root"] is True
                             for c in native["cases"]), "all original genuine-view lifetime and complete built-in readback assertions")
            report["gates"][label] = row
            total["cases"] += counts["cases_executed"]
            for key in total.keys() - {"cases", "actual_reference_cases"}:
                total[key] += counts.get(key, 0)
        need(total["cases"] == lock["expected_cases"] == 492
             and total["actual_reference_cases"] == lock["expected_actual_reference_cases"] == 480
             and total["owner_observations"] == lock["expected_owner_observations"] == 73072
             and total["cumulative_raw_bytes"] == lock["expected_owner_logical_bytes"] == 51069644544,
             "all complete original training and whole-Owner populations")
        report.update(status="PASS_ORIGINAL_TRAINING492_ON_TRIANGLE_INDICES2313", totals=total,
            actual_native_executed=True, complete_original_training492=True,
            complete_build_inputs_and_original_gate_inputs_unchanged=True,
            all_original_owners_read_back=True, all_original_predicates_preserved=True)
    except BaseException:
        report.update(status="FAIL_ORIGINAL_TRAINING492_ON_TRIANGLE_INDICES2313", failure=traceback.format_exc())
        raise
    finally:
        dump(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "totals", "binary", "source", "actual_torch_executed_this_run")}, sort_keys=True))


if __name__ == "__main__":
    main()
