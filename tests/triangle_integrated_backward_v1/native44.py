#!/usr/bin/env python3
"""Run the complete unchanged image16/native44 coordinator and its original replay body."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(path):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), "ordinary whole input file")
    body = path.read_bytes()
    return dict(bytes=len(body), sha256=hashlib.sha256(body).hexdigest())


def dump(path, value):
    Path(path).write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application", "parent-application", "original-repository", "reference-root", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--repository", type=Path, default=ROOT)
    parser.add_argument("--timeout", type=int, default=1800)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use isolated Python -I -S -B")
    repository = args.repository.resolve(strict=True)
    original = args.original_repository.resolve(strict=True)
    references = args.reference_root.resolve(strict=True)
    application = args.application.resolve(strict=True)
    parent = args.parent_application.resolve(strict=True)
    lock_path = HERE / "native44-inputs.json"
    lock = json.loads(lock_path.read_text())
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    pins = {str(p): identity(p) for p in (Path(__file__).resolve(), lock_path, HERE / "native44_replay.py")}
    report = dict(schema="heptatorch.triangle-integrated.original-native44.v1", status="RUNNING",
        actual_native_executed=False, actual_torch_executed_this_run=False,
        original_native_coordinator_edits=0, original_case_and_reference_predicate_edits=0,
        earlier_image_pass_transferred=False, full_original_training_integrator_qualified=False,
        full_pytorch_rewrite_complete=False, processes=[])
    try:
        for relative, expected in lock["qualification_sources"].items():
            path = repository / relative
            need(identity(path) == expected, "complete frozen common-image admission producer")
            pins[str(path)] = expected
        helper = load(repository / "tests/triangle_captured_training_v1/functional_sgd120.py", "native44_helper")
        binding = load(repository / "tests/triangle_integrated_training_v1/binding.py", "native44_binding")
        inherited = json.loads((repository / "tests/triangle_captured_training_v1/functional-sgd120-inputs.json").read_text())
        before, _ = binding.bind_application(application, parent, repository, inherited, helper, output / "build-before.json")
        need(before["source"]["sha256"] == lock["source_sha256"]
             and before["native_sha256"] == lock["native_sha256"], "exact complete common2322 image")
        copied, captured = output / "original-repository", output / "actual-reference30"
        for source_root, target_root, inventory in ((original, copied, lock["original_sources"]),
                (references, captured, lock["actual_reference_files"])):
            for relative, expected in inventory.items():
                path = source_root / relative
                need(identity(path) == expected, "whole original coordinator, fixture or actual reference")
                pins[str(path)] = expected
                target = target_root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(path.read_bytes())
                need(identity(target) == expected, "exact full original input copy")
                pins[str(target)] = expected
        binary = application / "native-first/heptatorch"
        def execute(label, argv):
            stdout, stderr = output / (label + ".stdout.bin"), output / (label + ".stderr.bin")
            with stdout.open("wb") as out, stderr.open("wb") as err:
                child = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                                       timeout=args.timeout, check=False)
            process = dict(stage=label, argv=argv, exit_code=child.returncode, stdout_EOF=True, stderr_EOF=True,
                           stdout=identity(stdout), stderr=identity(stderr))
            dump(output / (label + ".process.json"), process)
            report["processes"].append(process)
            need(child.returncode == 0 and process["stderr"]["bytes"] == 0,
                 "complete original native44 or replay process failed: " + label)
        argv = [sys.executable, "-I", "-S", "-B", str(copied / "tests/typed_training_v1/fresh44.py"),
            "--binary", str(binary), "--reference", str(captured), "--output", str(output / "native"),
            "--expected-source-sha", lock["source_sha256"], "--expected-native-sha", lock["native_sha256"]]
        execute("native", argv)
        report["actual_native_executed"] = True
        native = json.loads((output / "native/report.json").read_text())
        need(native["status"] == "PASS_NEW_NATIVE44_AGAINST_FRESH_TORCH30"
             and native["children"] == len(native["cases"]) == 44
             and native["actual_torch_comparison"] and not native["torch_launched_by_this_coordinator"]
             and native["binding"]["native"] == identity(binary)
             and native["binding"]["source"] == before["source"]
             and all(native[key] == value for key, value in lock["expected_counts"].items()),
             "all unchanged original native44/actual30 predicates on this actual image")
        execute("pure-replay", [sys.executable, "-I", "-S", "-B", str(HERE / "native44_replay.py"),
            "--records", str(output), "--application", str(application),
            "--parent-application", str(parent), "--repository", str(repository),
            "--output", str(output / "pure-replay")])
        replay = json.loads((output / "pure-replay/report.json").read_text())
        need(replay["status"] == "PASS_FULL_RECORD_REPLAY" and replay["counts"]["children"] == 44
             and replay["counts"]["complete_gate_replays"] == 44
             and not replay["native_executed"] and not replay["Torch_executed"]
             and replay["elf"] == identity(binary) and replay["source"] == lock["source_sha256"]
             and all(replay["counts"][key] == native[key] for key in ("frames", "owners", "snapshots")),
             "all original44 mathematical, Owner, rollback and lifetime predicates replayed")
        after, _ = binding.bind_application(application, parent, repository, inherited, helper, output / "build-after.json")
        need(before == after and all(identity(p) == expected for p, expected in pins.items()),
             "complete common build, all original comparison sources and actual references unchanged")
        report.update(status="PASS_ORIGINAL_NATIVE44_ON_TRIANGLE_INTEGRATED2322", functions=2322,
            source=before["source"], binary=identity(binary), complete_original44=True,
            actual_reference_cases=30, native_cases=44, original_native_report=identity(output / "native/report.json"),
            original_image16_admission=identity(output / "native/image16-admission.json"),
            pure_replay=identity(output / "pure-replay/report.json"), replay_counts=replay["counts"],
            complete_build_rechecks_equal=True, all_complete_inputs_unchanged=True, qualification_producers=pins,
            build_before=identity(output / "build-before.json"), build_after=identity(output / "build-after.json"))
    except BaseException as error:
        report.update(status="FAIL_ORIGINAL_NATIVE44_ON_TRIANGLE_INTEGRATED2322",
                      error_type=type(error).__name__, error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        dump(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "native_cases", "actual_reference_cases", "replay_counts")}, sort_keys=True))


if __name__ == "__main__":
    main()
