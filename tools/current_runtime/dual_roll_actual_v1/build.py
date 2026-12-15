#!/usr/bin/env python3
"""Reconstruct the dual engine and cold-build both complete corrected applications."""
import argparse
import contextlib
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CURRENT = ROOT / "tools/current_runtime"
sys.path.insert(0, str(HERE))
from compose import FUNCTIONS, PREFIX, PINS, identity, load, need, read

TOOLS = {
    "compiler": "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
    "linker_image16": "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68",
}
SOURCES = {
    "source2019": (2019, "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"),
    "source2077": (2077, "faa0fb25d0625c6fd839c2a434516bc1d6817e942b6d0a8a3e6eb138340d98c8"),
    "source2071": (2071, "0056e0583ec9ab91bf9eed9d016abb2fbeee5d3df357bbf34bc4668655f4015f"),
    "repeat2096": (2096, "b73ee91d5ca1c5a4ad96b64f0967b2ac86eed3659998c2ba7d67b76c7b44ce54"),
    "unfold2102": (2102, PINS["common"]),
    "dual2154": (2154, PINS["dual"]),
    "roll2122": (2122, PINS["roll"]),
    "parent2174": (2174, PINS["parent"]),
}
SUPERVISOR = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"


def dump(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("compiler", "linker-image16", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--source2019", type=Path)
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--source2077", type=Path)
    choice.add_argument("--original1572", type=Path)
    parser.add_argument("--ca-bundle", type=Path)
    parser.add_argument("--node", type=Path, help="Explicit Node executable for the frozen2077 source generator.")
    parser.add_argument("--timeout", type=int, default=1800)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "run with python3 -I -S -B and assertions enabled")
    need(args.timeout > 0, "positive process timeout")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    (output / "processes").mkdir()
    started = time.monotonic()
    report = dict(
        schema="heptatorch.dual-roll-actual.cold-build.v1", status="BUILDING",
        functions=FUNCTIONS, prefix=PREFIX, inputs={}, child_reports={}, sources={},
        processes={}, native_application_built=False, native_application_executed=False,
        native_toolchain_rebuilt_by_this_command=False, tests_executed=False,
        source2019_mode="provided_exact_source" if args.source2019 else "reconstructed",
        source2077_mode="provided_exact_source" if args.source2077 else "reconstructed",
        all_transitive_constructor_inputs_discovered=False,
        old_native_qualification_transferred=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)

    def save():
        dump(output / "candidate.json", report)

    def capture(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path, expected)
        fact = identity(raw)
        need(str(path) not in report["inputs"] or report["inputs"][str(path)] == fact,
             "consistent complete build input")
        report["inputs"][str(path)] = fact
        return path

    def child_report(label, path, expected=None):
        raw = read(path)
        value = json.loads(raw)
        if expected is not None:
            need(value["status"] == expected, "completed source stage: " + label)
        report["child_reports"][label] = dict(path=str(path.resolve()), **identity(raw))
        for field in ("inputs", "input_files"):
            records = value.get(field)
            if not isinstance(records, dict):
                continue
            for name, fact in records.items():
                # Some historical maps use symbolic/relative keys. Their own
                # unchanged readers retain authority; bind every actual absolute
                # input explicitly reported as a complete byte identity here.
                if Path(name).is_absolute() and isinstance(fact, dict) and "sha256" in fact:
                    actual = capture(name, fact["sha256"])
                    if "bytes" in fact:
                        need(identity(read(actual))["bytes"] == fact["bytes"], "whole child input length")
        save()
        return value

    supervisor_path = capture(ROOT / "tests/current_runtime_process.py", SUPERVISOR)
    supervisor = load(supervisor_path, "dual_actual_build_supervisor")

    def run(label, script, arguments):
        script = capture(script)
        directory = output / "processes" / label
        directory.mkdir()
        argv = [sys.executable, "-I", "-S", "-B", str(script), *map(str, arguments)]
        receipt = None
        try:
            with open(os.devnull, "w") as quiet, contextlib.redirect_stdout(quiet), contextlib.redirect_stderr(quiet):
                receipt = supervisor.execute(argv, directory, args.timeout, cwd=ROOT, mirror_stderr=False)
        finally:
            if (directory / "runner.json").is_file():
                report["processes"][label] = json.loads(read(directory / "runner.json"))
                save()
        need(receipt is not None and report["processes"][label] == receipt
             and receipt["started"] and receipt["exit_code"] == 0
             and receipt["stdout_EOF"] and receipt["stderr_EOF"]
             and not receipt.get("timed_out") and not receipt["forced_cleanup"]
             and not receipt["cleanup_errors"] and receipt["stderr_bytes"] == 0,
             "source/build stage failed; all original streams retained: " + label)
        for channel in ("stdout", "stderr"):
            fact = identity(read(directory / ("runner." + channel)))
            need(fact["bytes"] == receipt[channel + "_bytes"]
                 and fact["sha256"] == receipt[channel + "_sha256"], "complete process stream")
        print(label + ": complete", flush=True)

    def source(label, path, count=None):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        found = len(re.findall(rb"^fn ", raw, re.M))
        if label in SOURCES:
            need((found, identity(raw)["sha256"]) == SOURCES[label], "whole fixed source stage: " + label)
        else:
            need(found == count, "complete source function population: " + label)
        report["sources"][label] = dict(path=str(path), functions=found, **identity(raw))
        save()
        return path

    def stage(label, package, arguments, count=None, expected=None):
        folder = output / label
        run(label, CURRENT / package / "compose.py", [*arguments, "--output", folder])
        child_report(label, folder / "source-admission.json", expected)
        return source(label, folder / "aggregate.hepta", count)

    try:
        capture(__file__)
        capture(HERE / "compose.py")
        for name, pin in TOOLS.items():
            capture(getattr(args, name), pin)
        if args.source2019:
            folder = output / "source2019"
            folder.mkdir()
            original = capture(args.source2019, SOURCES["source2019"][1])
            (folder / "aggregate.hepta").write_bytes(read(original))
        else:
            run("source2019", CURRENT / "source2019_v1/build.py",
                ["--output", output / "source2019", "--timeout", args.timeout])
            child_report("source2019", output / "source2019/report.json")
        s2019 = source("source2019", output / "source2019/aggregate.hepta")

        if args.source2077:
            original = capture(args.source2077, SOURCES["source2077"][1])
            s2077 = output / "source2077.hepta"
            s2077.write_bytes(read(original))
            source("source2077", s2077)
        else:
            if args.original1572:
                historical = capture(args.original1572,
                    "50a3589caf4fac22f33144dd6fa6f7f1f62ed78c78aeae7bf6d03250fb2da102")
            else:
                extra = [] if args.ca_bundle is None else ["--ca-bundle", capture(args.ca_bundle)]
                run("historical1572", CURRENT / "typed_chain2077_recovery_v1/recover_input.py",
                    ["--output", output / "historical1572", *extra])
                child_report("historical1572", output / "historical1572/report.json",
                             "PASS_EXACT_HISTORICAL_SOURCE_FETCH_ONLY")
                historical = output / "historical1572/original1572.hepta"
            node = args.node or shutil.which("node")
            need(node is not None, "Node is required by the frozen2077 source generator")
            node = capture(node)
            run("source2077", CURRENT / "typed_chain2077_recovery_v1/build.py",
                ["--parent", s2019, "--original1572", historical, "--source-only",
                 "--node", node, "--output", output / "source2077"])
            recovered = child_report("source2077", output / "source2077/report.json",
                                     "PASS_EXACT_SOURCE2077_AND_FORMAL_PARTITION")
            need(recovered["all_inputs_unchanged"] and recovered["complete_parent_inverse"],
                 "unchanged source2077 constructors and inverse")
            s2077 = source("source2077", Path(recovered["source_path"]))

        run("source2071", CURRENT / "dual_autograd_v1/reconstruct.py",
            ["--source2019", s2019, "--output", output / "source2071"])
        recovered = child_report("source2071", output / "source2071/report.json",
                                 "PASS_EXACT_DONOR_SOURCE_RECONSTRUCTION")
        s2071 = source("source2071", Path(recovered["stages"]["ieee2071"]["path"]))
        run("expand2088", CURRENT / "layout_chain2096_v1/compose.py",
            ["--source2019", s2019, "--chain2077", s2077, "--output", output / "expand2088"])
        child_report("expand2088", output / "expand2088/source-admission.json")
        expand = source("expand2088", output / "expand2088/aggregate.hepta", 2088)
        repeated = stage("repeat2096", "rankn_repeat_v1", ["--parent", expand])
        common = stage("unfold2102", "rankn_unfold_v1", ["--parent", repeated])
        dual = stage("dual2154", "dual_autograd_v1",
                     ["--parent", common, "--source2019", s2019, "--donor", s2071])
        roll = stage("roll2122", "rankn_roll_v1", ["--parent", common])
        parent = stage("parent2174", "dual_roll_v1",
                       ["--parent", dual, "--common", common, "--donor", roll])
        corrected = stage("composed", "dual_roll_actual_v1",
                          ["--parent", parent, "--dual", dual, "--common", common, "--roll", roll],
                          FUNCTIONS, "PASS_COMPLETE_DUAL_AND_CORRECTED_LAYOUT_SOURCE_INVERSES")
        admission_path = output / "composed/source-admission.json"
        report["source_admission"] = identity(read(admission_path))

        partition = CURRENT / "integrated_is_set_to1317_v1"
        portable = CURRENT / "linker_image16_v1/portable.py"
        for name in ("partition_portable.py", "build_portable.py", "rng03.hepta", "owners.hepta"):
            capture(partition / name)
        for path in (portable, portable.with_name("native-lock.json"), ROOT / "tools/stack_budget/inspect_stack.py"):
            capture(path)
        builds = []
        for index, folder in ((1, output), (2, output / "cold2")):
            if index == 2:
                folder.mkdir()
            run("partition" + str(index), partition / "partition_portable.py",
                ["--runtime", corrected, "--rng", partition / "rng03.hepta",
                 "--owners", partition / "owners.hepta", "--name", "dual-roll-actual2182-v1",
                 "--prefix", PREFIX, "--output", folder / "source"])
            child_report("partition" + str(index), folder / "source/partition.json")
            run("native" + str(index), portable,
                ["--manifest", folder / "source/manifest.json", "--source-root", folder / "source",
                 "--compiler", args.compiler.resolve(strict=True),
                 "--linker", args.linker_image16.resolve(strict=True), "--output", folder / "native"])
            build = child_report("native" + str(index), folder / "native/build.json", "PASS_NATIVE_BUILD_ONLY")
            need(build["functions"] == FUNCTIONS and build["source_sha256"] == report["sources"]["composed"]["sha256"]
                 and build["objects_reused"] is False and build["all_inputs_unchanged"] is True
                 and build["compiler_sha256"] == TOOLS["compiler"]
                 and build["linker_sha256"] == TOOLS["linker_image16"]
                 and build["limits"]["image_bytes"] == 16 << 20,
                 "complete fresh source-pinned native application")
            native = identity(read(folder / "native/heptatorch"))
            need(native["sha256"] == build["native_sha256"] and native["bytes"] <= 16 << 20,
                 "whole actual executable within declared image profile")
            builds.append(dict(directory=str((folder / "native").resolve()),
                               build_report=identity(read(folder / "native/build.json")),
                               source_sha256=build["source_sha256"], native=native,
                               units=build["units_planned"], processes=len(build["processes"])))
        need(builds[0]["native"] == builds[1]["native"] and builds[0]["units"] == builds[1]["units"],
             "both independent fresh builds reproduce one complete image")
        for path, fact in report["inputs"].items():
            need(identity(read(path)) == fact, "complete build input changed")
        for fact in report["sources"].values():
            need(identity(read(fact["path"])) == {key: fact[key] for key in ("bytes", "sha256")},
                 "complete source stage changed")
        for fact in report["child_reports"].values():
            need(identity(read(fact["path"])) == {key: fact[key] for key in ("bytes", "sha256")},
                 "complete child report changed")
        report.update(
            status="PASS_DUAL_ROLL_ACTUAL_NATIVE_BUILD_ONLY", native_application_built=True,
            source_sha256=builds[0]["source_sha256"], native_sha256=builds[0]["native"]["sha256"],
            native_bytes=builds[0]["native"]["bytes"], units=builds[0]["units"],
            native_path=builds[0]["directory"] + "/heptatorch", cold_builds=builds,
            all_inputs_unchanged=True, source_constructor_mutation=False)
    except BaseException as error:
        report.update(status="FAIL_DUAL_ROLL_ACTUAL_BUILD", error_type=type(error).__name__, error=str(error))
        raise
    finally:
        report["elapsed_seconds"] = time.monotonic() - started
        save()
    print(json.dumps({key: report[key] for key in
                     ("status", "functions", "units", "source_sha256", "native_sha256",
                      "native_bytes", "native_application_executed")}, sort_keys=True))


if __name__ == "__main__":
    main()
