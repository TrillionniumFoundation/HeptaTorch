#!/usr/bin/env python3
"""Build a combined 2748-function runtime and execute both parents' regressions.

The common2711 eight-case Torch/native/pure gates run unchanged first. The new
ELF then executes every recorded frame from that fresh gate and from the fixed
typed2732 normal4 archive, comparing complete responses and live Owner bytes.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TYPED_PACKAGE = ROOT / "artifacts/current_runtime/typed_clone2732_v1"
NORMAL_PACKAGE = ROOT / "reports/native_typed_clone2732_normal4_cloud_complete_v1"
TYPED_SOURCE = "42f5a3e42cab8a614f7d4999bb9ccb9075a7354c76326ee7127014e5803cbfea"
TYPED_NATIVE = "db4350607cae8c26f327fd92186af41de16ede6717f213f7c343e0ff26c743df"


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(path):
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(path.read_bytes() == raw, "complete imported source unchanged")
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use isolated Python -I -S -B with assertions enabled")
    output = args.output.absolute()
    need(not output.exists() and not output.is_relative_to(ROOT), "new output outside repository")
    output.mkdir(parents=True, exist_ok=False)
    previous = load(ROOT / "tools/ci/common2711_clone_overlap_fresh_v1/run.py",
                    "combined2748_complete_original_common2711_ci")
    supervisor = load(ROOT / "tests/current_runtime_process.py", "combined2748_original_process_supervisor")
    lock, before = previous.fixed_inputs()
    new_files = [Path(__file__).resolve(), HERE / "differential.py",
                 ROOT / ".github/workflows/hia-common2748-typed-clone-merge.yml",
                 ROOT / "tools/current_runtime/typed_clone_common2711_v1/compose.py",
                 ROOT / "tools/current_runtime/typed_clone_common2711_v1/build.py"]
    source_inputs = {str(path.relative_to(ROOT)): pin(path) for path in new_files}
    save(output / "original-source-inputs.json", before)
    save(output / "combined-source-inputs.json", source_inputs)
    parent = output / "parent"
    parent.mkdir()
    (ROOT / "build").mkdir(exist_ok=True)
    plan = previous.make_plan(parent, lock, before)
    by_name = {stage["name"]: stage for stage in plan["stages"]}
    names = [*previous.prefix.NAMES, "cold-common2711", "observe-entire-cold2711"]
    need([stage["name"] for stage in plan["stages"][:11]] == names, "exact first eleven parent stages")
    flags = [sys.executable, "-I", "-S", "-B"]
    processes = []

    def execute(name, argv, timeout=1200):
        directory = output / "processes" / name
        directory.mkdir(parents=True, exist_ok=False)
        argv = [str(value) for value in argv]
        save(directory / "request.json", {"name": name, "argv": argv, "timeout_seconds": timeout})
        print(json.dumps({"stage": name, "state": "started"}), flush=True)
        receipt = supervisor.execute(argv, directory, timeout, cwd=ROOT)
        save(directory / "process.json", receipt)
        processes.append({"name": name, "receipt": receipt})
        save(output / "completed-processes.json", processes)
        if receipt.get("exit_code") != 0 or receipt.get("stderr_bytes") or receipt.get("timed_out"):
            print(json.dumps({"failed_stage": name,
                "stdout_tail": (directory / "runner.stdout").read_bytes()[-65536:].decode(errors="replace"),
                "stderr_tail": (directory / "runner.stderr").read_bytes()[-65536:].decode(errors="replace")},
                sort_keys=True), flush=True)
        previous.complete_process(receipt, directory)
        print(json.dumps({"stage": name, "state": "passed", "exit_code": receipt["exit_code"]}), flush=True)

    def original(name):
        stage = dict(by_name[name], argv=list(by_name[name]["argv"]))
        if "bind_actual_native_report_sha256_at_execution" in stage:
            actual = pin(parent / stage["bind_actual_native_report_sha256_at_execution"])
            stage["argv"] += ["--native-report-sha256", actual["sha256"]]
        execute(name, stage["argv"], stage["timeout_seconds"])

    try:
        for name in names:
            original(name)
        bound_before = previous.bind_build(parent)
        save(output / "complete-parent-build-before.json", bound_before)

        # Reuse the newly published 244-file portable donor capsule. Its own CI
        # already cold-builds all 53 units; this run restores its exact inputs,
        # then executes that real parent ELF in the cross-image comparison.
        execute("restore-typed2732-portable", [*flags, TYPED_PACKAGE / "restore.py",
                "--output", output / "typed-capsule"], 300)
        typed = output / "typed-capsule"
        need(pin(typed / "runtime/aggregate.hepta")["sha256"] == TYPED_SOURCE
             and pin(typed / "native/heptatorch")["sha256"] == TYPED_NATIVE,
             "entire fixed typed2732 source and parent executable")

        execute("restore-complete-normal4-and-original-pure", [
            *flags, ROOT / "tools/current_runtime/typed_clone2732_normal4_ci_v1/run.py",
            "--package", NORMAL_PACKAGE, "--output", output / "normal4-originals"], 1200)
        restored = output / "normal4-originals/restored/tree/home/agent/heptatorch_native_gap_r3_restored"
        archived_source = restored / "cloud-candidate2732-v1/paired-v1/composed/aggregate.hepta"
        archived_binary = restored / "cloud-candidate2732-v1/paired-v1/native-first/heptatorch"
        need(archived_source.read_bytes() == (typed / "runtime/aggregate.hepta").read_bytes()
             and archived_binary.read_bytes() == (typed / "native/heptatorch").read_bytes(),
             "whole independently packaged donor source and native agree")

        combined = output / "common2748-build"
        execute("cold-combined2748", [*flags,
            ROOT / "tools/current_runtime/typed_clone_common2711_v1/build.py",
            "--parent", parent / "common2711-build/aggregate.hepta",
            "--typed-candidate", typed / "runtime/aggregate.hepta",
            "--compiler", typed / "native/toolchain/stack-module-compiler",
            "--linker-image16", typed / "native/toolchain/stack-linker-session",
            "--output", combined], 2400)
        build = json.loads((combined / "report.json").read_bytes())
        need(build["status"] == "PASS_COLD_COMMON2711_TYPED_CLONE2748_BUILD_ONLY"
             and build["functions"] == 2748, "actual combined production image")

        execute("typed2732-and2748-normal4-native", [*flags, HERE / "differential.py",
            "--source", restored / "cloud-normal2732-four-v5/native4-v1",
            "--parent-binary", typed / "native/heptatorch",
            "--candidate-binary", combined / "native/heptatorch",
            "--expected-sessions", "4", "--expected-frames", "56", "--expected-witnesses", "64",
            "--output", output / "native-comparison/typed-normal4"], 600)

        (parent / "fresh-oracle/lib64").mkdir(parents=True, exist_ok=False)
        for name in ("create-fresh-oracle", "install-official-fixed-oracle", "capture-fresh-reference8",
                     "probe8-native", "probe8-pure"):
            original(name)
        baseline_report = json.loads((parent / "probe8-native/report.json").read_bytes())
        pure_report = json.loads((parent / "probe8-pure/report.json").read_bytes())
        need(baseline_report["status"] == "PASS_NEW_IMAGE_COMPLETE_EIGHT_OVERLAP_CLONE_DIFFERENTIALS"
             and baseline_report["cases"] == 8 and baseline_report["sessions"] == 16
             and baseline_report["backward_calls"] == 32 and baseline_report["retained_overlap_refusals"] == 8,
             "entire actual fresh original2711 eight-case native gate")
        need(pure_report["status"] == "PASS_COMPLETE_EIGHT_OVERLAP_RAW_REPLAY"
             and pure_report["native_report_sha256"] == pin(parent / "probe8-native/report.json")["sha256"],
             "entire independent original2711 raw replay")

        execute("common2711-and2748-overlap8-native", [*flags, HERE / "differential.py",
            "--source", parent / "probe8-native",
            "--parent-binary", parent / "common2711-build/native/heptatorch",
            "--candidate-binary", combined / "native/heptatorch",
            "--expected-sessions", "16", "--expected-frames", str(baseline_report["frames"]),
            "--expected-witnesses", str(baseline_report["owner_observations"]),
            "--output", output / "native-comparison/f32-overlap8"], 1200)

        typed_result = json.loads((output / "native-comparison/typed-normal4/report.json").read_bytes())
        f32_result = json.loads((output / "native-comparison/f32-overlap8/report.json").read_bytes())
        need(typed_result["status"] == f32_result["status"]
             == "PASS_ALL_ORIGINAL_FRAMES_AND_OWNERS_ON_PARENT_AND_COMBINED_ELFS",
             "both complete actual cross-image native populations")
        need(typed_result["binaries"]["candidate"] == f32_result["binaries"]["candidate"] == build["native"],
             "same actual combined ELF executed both parent populations")
        bound_after = previous.bind_build(parent)
        need(bound_after == bound_before, "complete common2711 build admission unchanged")
        after_lock, after = previous.fixed_inputs()
        need(after_lock == lock and after == before, "all complete original source inputs unchanged")
        need(source_inputs == {str(path.relative_to(ROOT)): pin(path) for path in new_files},
             "all complete new producer sources unchanged")
        save(output / "complete-parent-build-after.json", bound_after)
        report = {
            "status": "PASS_COMBINED2748_COLD_BUILD_AND_BOTH_PARENTS_NATIVE_REGRESSIONS",
            "commit": os.environ.get("GITHUB_SHA"), "run_id": os.environ.get("GITHUB_RUN_ID"),
            "functions": 2748, "source": build["source"], "native": build["native"],
            "actual_cold_builds": [2671, 2678, 2699, 2711, 2748],
            "typed2732_portable_capsule_restored": True,
            "typed2732_and_combined_native_executed": True,
            "common2711_and_combined_native_executed": True,
            "fresh_actual_Torch_cases": 8, "fresh_actual_Torch_calls": 40,
            "typed_reference_source": "complete unchanged normal4 archive with original independent pure replay",
            "typed_normal4": typed_result, "f32_overlap8": f32_result,
            "all_original_response_and_owner_bytes_equal": True,
            "complete_original_numeric_and_owner_predicates_modified": False,
            "all_source_inputs_unchanged": True, "processes": processes,
            "full_pytorch_rewrite_complete": False,
        }
        save(output / "report.json", report)
        print(json.dumps({key: report[key] for key in ("status", "functions", "source", "native",
                                                     "fresh_actual_Torch_cases")}), flush=True)
    except BaseException:
        save(output / "failure.json", {"status": "FAIL_COMBINED2748_ATTEMPT",
            "traceback": traceback.format_exc(), "processes": processes,
            "new_source_inputs": source_inputs})
        raise


if __name__ == "__main__":
    main()
