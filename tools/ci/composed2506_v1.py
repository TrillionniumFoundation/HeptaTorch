#!/usr/bin/env python3
"""Run fresh original references and fixed2506 gates with complete process records."""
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
PARENTS = {
    "layout": "3930f8d2a08965187edef78577bb2fe2ca81b458db8a6a618ac321d006d1f1a6",
    "copy": "b2b8a09c6c7bc492788425907b16a2a6b908717d3882a39351f68b256103ad3e",
    "logical": "c30f09ad43576e5e899a2000c10a7767b627586c7f08576e11520fc663ca4f69",
    "original": "140cd0bc26e87a1a740aa3d4707cfd4c018ecd0a90ed821a2114cbedf7307dc7",
}
PRE_COPY = "5936df74b21a29e85726f6a2dc774e98beca947a655d0da120904d985f77dd09"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def identity(path):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), "regular complete input: " + str(path))
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    return {"bytes": path.stat().st_size, "sha256": digest}


def save(path, value):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")
    temporary.replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--group", choices=("core", "layout"), required=True)
    for name in ("application", "source-admission", "reference-python", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--wheel", type=Path)
    parser.add_argument("--reference-lock", type=Path)
    parser.add_argument("--timeout", type=int, default=3600)
    parser.add_argument("--plan", action="store_true")
    args = parser.parse_args()
    if not __debug__ or args.timeout <= 0:
        parser.error("assertions and a positive timeout are required")
    if args.group == "layout" and not (args.wheel and args.reference_lock):
        parser.error("layout requires the complete original wheel and reference lock")
    application = args.application.resolve(strict=True)
    source_admission = args.source_admission.resolve(strict=True)
    # Retain the virtual-environment entry point rather than its base executable.
    reference_python = args.reference_python.absolute()
    output = args.output.resolve()
    need(not output.exists(), "fresh output directory required")
    build = json.loads((application / "build.json").read_bytes())
    need(build["schema"] == "heptatorch.rankn-extensions.build.v4"
         and build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["functions"] == 2506
         and build["units"] == 45 and build["all_bound_inputs_unchanged"] is True,
         "complete successful nine-stage CLI build")
    need(identity(application / "aggregate.hepta") == build["source"]
         and build["source"]["sha256"] == SOURCE
         and identity(application / "native/heptatorch") == build["native"]
         and build["native"]["sha256"] == NATIVE, "exact complete2506 source and executable")
    admission = json.loads(source_admission.read_bytes())
    need(admission["schema"] == "heptatorch.rankn-clone-composed.source.v1"
         and admission["status"] == "PASS_COMPLETE_SOURCE_INVERSE"
         and admission["source_sha256"] == SOURCE and admission["functions"] == 2506,
         "complete original composed source admission")
    parents = {}
    for name, digest in PARENTS.items():
        paths = [Path(path) for path, pin in admission["inputs"].items() if pin["sha256"] == digest]
        need(len(paths) == 1 and identity(paths[0])["sha256"] == digest,
             "one exact complete " + name + " ancestor")
        parents[name] = paths[0]
    native = application / "native/heptatorch"
    native_report = application / "native/build.json"
    references = output / "references"
    results = output / "native"
    host = [sys.executable, "-I", "-S", "-B"]
    stages = []

    def add(label, script, arguments, interpreter=None):
        command = (host if interpreter is None else [str(interpreter), "-I", "-B"])
        stages.append({"name": label, "argv": [*command, str(ROOT / script), *map(str, arguments)]})

    base = ["--binary", native, "--build-report", native_report]
    if args.group == "core":
        add("reference-arg", "tests/rankn_arg_reduce_v1/reference.py",
            ["--output", references / "arg"], reference_python)
        for suite, package in (("logical", "rankn_logical_reduce_v1"), ("copy", "rankn_to_copy_v1")):
            add("reference-" + suite, "tests/" + package + "/collect_reference.py",
                ["--python", reference_python, "--output", references / suite])
        add("reference-clone", "tests/rankn_clone_autograd_v1/reference.py",
            ["--python", reference_python, "--output", references / "clone"])
        add("reference-clone-mutation", "tests/rankn_clone_autograd_v1/mutation_reference.py",
            ["--python", reference_python, "--output", references / "clone-mutation"])
        for suite in ("arg", "logical", "copy"):
            selected = ["--suite", suite, "--source-admission", source_admission, *base,
                        "--reference", references / suite, "--output", results / suite]
            selected.extend(["--source-sha256" if suite == "copy" else "--expected-source-sha256", SOURCE])
            if suite == "copy":
                selected.extend(["--parent-source", application / "arg_reduce/aggregate.hepta",
                                 "--parent-sha256", PRE_COPY])
            add("native-" + suite, "tests/rankn_extensions_composed_v1/run.py", selected)
        clone = [*base, "--parent-source", parents["layout"], "--original-parent", parents["copy"],
                 "--logical-parent", parents["logical"], "--layout-original-parent", parents["original"],
                 "--reference", references / "clone", "--expected-source-sha256", SOURCE]
        add("native-clone", "tests/rankn_clone_composed_v1/run.py",
            [*clone, "--mutation-reference", references / "clone-mutation", "--output", results / "clone"])
        add("native-clone-cross", "tests/rankn_clone_composed_v1/cross.py",
            [*clone, "--output", results / "clone-cross"])
    else:
        add("reference-layout", "tests/rankn_layout_protocol_v2/collect_reference.py",
            ["--python", reference_python, "--wheel", args.wheel.resolve(strict=True),
             "--lock", args.reference_lock.resolve(strict=True), "--output", references / "layout"])
        layout = ["--source-admission", source_admission, "--runtime", native,
                  "--build-report", native_report, "--source-sha256", SOURCE,
                  "--native-sha256", NATIVE, "--reference", references / "layout"]
        add("native-layout", "tests/rankn_layout_protocol_successor_v1/run.py",
            [*layout, "--output", results / "layout"])
        add("replay-layout", "tests/rankn_layout_protocol_successor_v1/replay.py",
            [*layout, "--native", results / "layout", "--output", output / "replay/layout"])
    plan = {"schema": "heptatorch.composed2506.ci-plan.v1", "group": args.group,
            "source_sha256": SOURCE, "native_sha256": NATIVE, "stages": stages,
            "numerical_execution_by_plan": False}
    if args.plan:
        print(json.dumps(plan, indent=2, sort_keys=True))
        return
    output.mkdir(parents=True, exist_ok=False)
    references.mkdir()
    results.mkdir()
    (output / "processes").mkdir()
    before = {str(path): identity(path) for path in (Path(__file__), source_admission,
              application / "build.json", application / "aggregate.hepta", native)}
    report = {"schema": "heptatorch.composed2506.ci-execution.v1", "status": "RUNNING",
              "group": args.group, "source_sha256": SOURCE, "native_sha256": NATIVE,
              "plan": plan, "inputs": before, "processes": [],
              "original_gates_modified": False, "ancestor_qualification_transferred": False,
              "full_pytorch_rewrite_complete": False}
    save(output / "report.json", report)
    try:
        for stage in stages:
            directory = output / "processes" / stage["name"]
            directory.mkdir()
            started = time.monotonic()
            process = {**stage, "cwd": str(ROOT), "timeout_seconds": args.timeout}
            report["processes"].append(process)
            save(output / "report.json", report)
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
            need(process["exit_code"] == 0, "original process failed; complete retained output: " + stage["name"])
            print(stage["name"] + ": complete", flush=True)
        records = {}

        def record(name, path, expected_status):
            value = json.loads(path.read_bytes())
            need(value["status"] == expected_status, "complete original result: " + name)
            bound = value.get("build", value)
            need(bound["source_sha256"] == SOURCE and bound["native_sha256"] == NATIVE,
                 "same complete source and ELF: " + name)
            records[name] = {"path": str(path), **identity(path), "status": value["status"]}
            return value

        if args.group == "core":
            for suite, status, count in (("arg", "PASS_NATIVE_ACTUAL_TORCH_ARG_REDUCE", 766),
                    ("logical", "PASS_NATIVE_ACTUAL_TORCH_LOGICAL_REDUCE", 959),
                    ("copy", "PASS_NATIVE_TO_COPY", 1738)):
                value = record(suite, results / suite / "report.json", status)
                need(value["cases"] == count and value["native_executed"] is True,
                     "complete original population: " + suite)
                records[suite]["cases"] = count
            value = record("clone", results / "clone/report.json", "PASS_UNCHANGED_CLONE_GATE_ON_COMPOSED2506")
            need(value["cases"] == 260 and value["backward_calls"] == 1040 and value["native_executed"] is True,
                 "complete original clone population")
            value = record("clone-cross", results / "clone-cross/report.json", "PASS_ACTUAL_CLONE_LAYOUT_CROSS_ENTRY")
            need(value["accepted_cases"] == 12 and value["actual_backward_calls"] == 48
                 and value["protocol_refusals"] == 26 and value["native_executed"] is True,
                 "all original cross-entry cases and full rollback controls")
            report["status"] = "PASS_COMPOSED2506_CORE_GATES"
        else:
            native_result = record("layout", results / "layout/report.json", "PASS_NATIVE_ACTUAL_CHAINED_LAYOUT1692")
            replay = record("layout-replay", output / "replay/layout/report.json", "PASS_COMPLETE_CHAINED_LAYOUT1692_RAW_REPLAY")
            expected = {"cases": 1692, "view_constructions": 3816, "backward_success": 6768,
                        "gradient_clear": 1692, "alias_mutations": 822, "prefix_rollbacks": 13098,
                        "stale_refusals": 13098, "actual_mismatches": 0}
            need(native_result["counts"] == replay["counts"] == expected
                 and native_result["full_population_executed"] is replay["full_population_executed"] is True
                 and native_result["native_executed"] is True and replay["native_executed_by_reader"] is False
                 and replay["torch_executed_by_reader"] is False,
                 "complete original1692 execution and pure complete raw replay")
            report["status"] = "PASS_COMPOSED2506_LAYOUT_GATE_AND_RAW_REPLAY"
        need(all(identity(Path(path)) == pin for path, pin in before.items()), "all complete coordinator inputs unchanged")
        report.update(records=records, all_inputs_unchanged=True, native_executed=True,
                      fresh_actual_torch_references=True)
    except BaseException:
        report.update(status="FAIL_COMPOSED2506_CI_GROUP", traceback=traceback.format_exc())
        raise
    finally:
        save(output / "report.json", report)
    print(json.dumps({name: report[name] for name in ("status", "group", "source_sha256", "native_sha256")}))


if __name__ == "__main__":
    main()
