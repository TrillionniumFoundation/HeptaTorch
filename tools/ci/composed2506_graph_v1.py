#!/usr/bin/env python3
"""Execute one complete original graph population and raw replay on exact2506."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
import traceback

ROOT = Path(__file__).resolve().parents[2]
SOURCE = "e7add973f53e3cf93e7b51efba174c60a0bed41a6d2a50c48e24c9df27e39a14"
NATIVE = "cbb95a8f4bf109bcaf8c361e8f4c206730ef0847500a2df29bc4f7e78f1a44d1"
POPULATIONS = {
    "chain1032": ("rankn_strided_chained_autograd_v1", "STRIDED_CHAINED_AUTOGRAD", 1032,
                  "PASS_NATIVE_ACTUAL_CHAINED_STRIDED_AUTOGRAD1032",
                  "PASS_COMPLETE_CHAINED_STRIDED_AUTOGRAD1032_RAW_REPLAY",
                  dict(cases=1032, view_constructions=2316, backward_success=4128,
                       gradient_clear=1032, prefix_rollbacks=7476, stale_refusals=7476, actual_mismatches=0)),
    "direct2088": ("rankn_strided_autograd_v1", "STRIDED_AUTOGRAD", 2088,
                   "PASS_NATIVE_ACTUAL_STRIDED_AUTOGRAD2088", "PASS_COMPLETE_STRIDED_AUTOGRAD2088_RAW_READBACK",
                   dict(cases=2088, forward_success=2088, backward_success=8352,
                        gradient_clear=2088, prefix_rollbacks=12528, stale_refusals=10440, actual_mismatches=0)),
    "layout112": ("rankn_strided_leaf_layout_v1", "STRIDED_LEAF_LAYOUT", 112,
                  "PASS_NATIVE_ACTUAL_STRIDED2398_TARGETED", "PASS_COMPLETE_STRIDED2398_TARGETED_RAW_READBACK",
                  dict(cases=112, forward_success=112, backward_success=448,
                       gradient_clear=112, prefix_rollbacks=672, stale_refusals=560, actual_mismatches=0)),
    "version60": ("rankn_strided_version_v1", "STRIDED_VERSION", 60,
                  "PASS_NATIVE_ACTUAL_STRIDED2398_TARGETED", "PASS_COMPLETE_STRIDED2398_TARGETED_RAW_READBACK",
                  dict(cases=60, forward_success=60, backward_success=240,
                       gradient_clear=60, prefix_rollbacks=420, stale_refusals=300, actual_mismatches=0)),
}


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(path):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), "complete regular input: " + str(path))
    with path.open("rb") as stream:
        return dict(bytes=path.stat().st_size, sha256=hashlib.file_digest(stream, "sha256").hexdigest())


def save(path, value):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")
    temporary.replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--population", choices=POPULATIONS, required=True)
    for name in ("application", "reference-python", "wheel", "reference-lock", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--timeout", type=int, default=5400)
    parser.add_argument("--plan", action="store_true")
    args = parser.parse_args()
    if not __debug__ or args.timeout <= 0:
        parser.error("original assertions and a positive timeout are required")
    app, wheel, lock = (getattr(args, name).resolve(strict=True) for name in ("application", "wheel", "reference_lock"))
    oracle, output = args.reference_python.absolute(), args.output.resolve()
    need(not output.exists(), "fresh output directory required")
    build = json.loads((app / "build.json").read_bytes())
    need(build["schema"] == "heptatorch.rankn-extensions.build.v4"
         and build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["functions"] == 2506
         and build["units"] == 45 and build["all_bound_inputs_unchanged"] is True,
         "complete actual nine-stage CLI build")
    need(identity(app / "aggregate.hepta") == build["source"] and build["source"]["sha256"] == SOURCE
         and identity(app / "native/heptatorch") == build["native"] and build["native"]["sha256"] == NATIVE,
         "exact complete source and actual45-unit ELF")
    package, reference_label, count, native_status, replay_status, counts = POPULATIONS[args.population]
    reference, native_output, replay_output = (output / name for name in ("reference", "native", "replay"))
    collector, entries = ROOT / "tests" / package / "reference.py", ROOT / "tests/rankn_extensions_autograd_v3"
    host = [sys.executable, "-I", "-S", "-B"]
    common = ["--population", args.population, "--runtime", str(app / "native/heptatorch"),
              "--build-report", str(app / "build.json"), "--reference", str(reference),
              "--source-sha256", SOURCE, "--native-sha256", NATIVE]
    stages = [
        dict(name="reference", argv=[str(oracle), "-I", "-B", str(collector),
             "--output", str(reference), "--wheel", str(wheel), "--lock", str(lock)]),
        dict(name="native", argv=[*host, str(entries / "run.py"), *common, "--output", str(native_output)]),
        dict(name="replay", argv=[*host, str(entries / "replay.py"), *common,
             "--native", str(native_output), "--output", str(replay_output)]),
    ]
    if args.population == "chain1032":
        stages.append(dict(name="separate-protocol-controls", argv=[*host, str(entries / "controls.py"),
            "--runtime", str(app / "native/heptatorch"), "--build-report", str(app / "build.json"),
            "--source-sha256", SOURCE, "--native-sha256", NATIVE, "--output", str(output / "controls")]))
    plan = dict(schema="heptatorch.composed2506.graph-ci-plan.v1", population=args.population,
                source_sha256=SOURCE, native_sha256=NATIVE, stages=stages, numerical_execution_by_plan=False)
    if args.plan:
        print(json.dumps(plan, indent=2, sort_keys=True))
        return
    output.mkdir(parents=True, exist_ok=False)
    (output / "processes").mkdir()
    inputs = [Path(__file__), collector, wheel, app / "build.json", app / "aggregate.hepta",
              app / "native/heptatorch", *(entries / name for name in
              ("admission.py", "adapter.py", "derive.py", "run.py", "replay.py", "controls.py"))]
    before = {str(path): identity(path) for path in inputs}
    report = dict(schema="heptatorch.composed2506.graph-ci-execution.v1", status="RUNNING",
                  population=args.population, source_sha256=SOURCE, native_sha256=NATIVE,
                  plan=plan, inputs=before, processes=[], original_gates_modified=False,
                  ancestor_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    save(output / "report.json", report)
    try:
        for stage in stages:
            directory = output / "processes" / stage["name"]
            directory.mkdir()
            process = dict(stage, cwd=str(ROOT), timeout_seconds=args.timeout)
            report["processes"].append(process)
            save(output / "report.json", report)
            started = time.monotonic()
            with (directory / "stdout.bin").open("xb") as stdout, (directory / "stderr.bin").open("xb") as stderr:
                try:
                    result = subprocess.run(stage["argv"], cwd=ROOT, stdin=subprocess.DEVNULL,
                                            stdout=stdout, stderr=stderr, timeout=args.timeout, check=False)
                    process.update(exit_code=result.returncode, timed_out=False, streams_complete=True)
                except subprocess.TimeoutExpired:
                    process.update(exit_code=None, timed_out=True, streams_complete=False)
            process.update(elapsed_seconds=time.monotonic() - started,
                           stdout=identity(directory / "stdout.bin"), stderr=identity(directory / "stderr.bin"))
            save(directory / "process.json", process)
            save(output / "report.json", report)
            need(process["exit_code"] == 0, "complete original process failed: " + stage["name"])
            print(stage["name"] + ": complete", flush=True)
        records = {}

        def record(name, path, expected):
            value = json.loads(path.read_bytes())
            need(value["status"] == expected, "complete original status: " + name)
            records[name] = dict(path=str(path), **identity(path), status=expected)
            return value

        ref = record("reference", reference / "report.json", "PASS_ACTUAL_PINNED_TORCH_" + reference_label + "_REFERENCE")
        need(ref["cases"] == count and ref["actual_torch_executed"] is True
             and ref["native_executed"] is False and ref["immutable_installed_members"] == 12567
             and ref["counts"] == dict(success=count, error=0, backward_success=counts["backward_success"], backward_error=0),
             "entire original actual Torch population and complete immutable member checks")
        native = record("native", native_output / "report.json", native_status)
        replay = record("replay", replay_output / "report.json", replay_status)
        native_integration = record("native-integration", native_output / "integration.json",
                                    "PASS_INTEGRATED2506_ORIGINAL_GRAPH_POPULATION")
        replay_integration = record("replay-integration", replay_output / "integration.json",
                                    "PASS_INTEGRATED2506_ORIGINAL_GRAPH_RAW_REPLAY")
        bound = native["build"]
        need(bound["source_sha256"] == SOURCE and bound["native_sha256"] == NATIVE
             and bound["functions"] == 2506 and bound["complete_native_artifacts"]["units"] == 45
             and bound == native["post_execution_build"] == replay["build"]
             == native_integration["build"] == replay_integration["build"],
             "one rechecked source, ELF, all45 native units and original paired ancestry")
        need(native["counts"] == replay["counts"] == native_integration["counts"]
             == replay_integration["counts"] == counts
             and native["native_executed"] is True and native["actual_torch_differential"] is True
             and replay["native_executed_by_reader"] is False and replay["torch_executed_by_reader"] is False
             and native_integration["full_original_population_executed"] is True,
             "all original numerical/Owner predicates and complete pure raw replay")
        if args.population == "chain1032":
            controls = record("separate-controls", output / "controls/report.json",
                              "PASS_INTEGRATED2506_UNCHANGED_PROTOCOL_AND_LIFETIME_CONTROLS")
            need(controls["build"] == controls["post_execution_build"] == bound
                 and controls["native_executed"] is True
                 and controls["original_control_function_and_expectations_unchanged"] is True
                 and controls["raw_replay_executed_native"] is False
                 and controls["raw_replay_executed_torch"] is False
                 and controls["counts_merged_into_original_populations"] is False,
                 "separate original protocol controls and complete raw replay")
        need(all(identity(Path(path)) == pin for path, pin in before.items()), "all complete coordinator inputs unchanged")
        report.update(status="PASS_COMPOSED2506_ORIGINAL_GRAPH_POPULATION_AND_COMPLETE_RAW_REPLAY",
                      counts=counts, records=records, all_inputs_unchanged=True, native_executed=True,
                      fresh_actual_torch_reference=True, pure_complete_raw_replay=True,
                      separate_protocol_controls=args.population == "chain1032")
    except BaseException:
        report.update(status="FAIL_COMPOSED2506_GRAPH_CI_POPULATION", traceback=traceback.format_exc())
        raise
    finally:
        save(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "population", "counts", "source_sha256", "native_sha256")}))


if __name__ == "__main__":
    main()
