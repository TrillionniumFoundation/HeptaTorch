#!/usr/bin/env python3
"""Bind complete fresh 24-case reference files, process streams and staged sources."""
import json
from pathlib import Path
import support


def bind(directory):
    directory = Path(directory).resolve(strict=True)
    report = json.loads((directory / "report.json").read_bytes())
    support.need(report["schema"] == "heptatorch.typed-view-vjp-common.reference-custody.v1"
                 and report["status"] == "PASS_COMPLETE_PRIVATE_REFERENCE_COLLECTION"
                 and report["wheel_members"] == 12567
                 and report["complete_installation_verified_before_and_after"]
                 and report["fresh_staged_reference_sources_executed"]
                 and report["private_interpreter_executed"], "complete current private reference custody")
    inventory = support.original_inventory()
    expected_sources = {"support.py", "reference.py", "collect.py", "original-manifest.json"}
    expected_sources |= {"original/" + name for name in inventory["files"]}
    support.need(set(report["source_files"]) == expected_sources, "complete original and current producer census")
    files = {"report.json", "installation-before.json", "installation-after.json",
             "reference/report.json", "reference/observations.jsonl"}
    for name, row in report["source_files"].items():
        support.need(support.identity(directory / "producer" / name) == row
                     == support.identity(support.HERE / name), "complete unchanged executed producer: " + name)
        files.add("producer/" + name)
    for name, row in report["coordinator_files"].items():
        support.need(support.identity(Path(name)) == row, "complete original custody coordinator")
    before = json.loads((directory / "installation-before.json").read_bytes())
    after = json.loads((directory / "installation-after.json").read_bytes())
    support.need(before == after and before["status"] == "PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"
                 and before["wheel_members"] == 12567 and report["wheel"] == before["wheel"]
                 and before["installation_files"] == report["installation_files"],
                 "entire before/after installation custody")
    stages = ("installation-before", "private-interpreter", "original24", "installation-after")
    support.need([row["stage"] for row in report["processes"]] == list(stages),
                 "exact complete reference process sequence")
    prefix = Path(report["private_prefix"])
    verifier_paths = [Path(name) for name in report["coordinator_files"]
                      if name.endswith("/tests/rankn_float_copysign_v1/reference_environment.py")]
    support.need(len(verifier_paths) == 1, "one exact original reference installation verifier")
    verifier = verifier_paths[0]
    support.need(report["coordinator_files"][str(verifier)]["sha256"]
                 == "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1",
                 "fixed unchanged complete installation verifier")
    expected_prefix = ["/usr/bin/env", "ATEN_CPU_CAPABILITY=avx2", "OMP_NUM_THREADS=1",
                       "MKL_NUM_THREADS=1", "OPENBLAS_NUM_THREADS=1",
                       str(prefix / "bin/python3.12"), "-I", "-B"]
    for stage, record in zip(stages, report["processes"]):
        root = directory / "processes" / stage
        support.need(Path(record["receipt"]) == root / "runner.json", "exact retained process receipt")
        receipt = json.loads((root / "runner.json").read_bytes())
        support.need(receipt["argv"][:len(expected_prefix)] == expected_prefix
                     and receipt["started"] and receipt["exit_code"] == 0
                     and receipt["stdout_EOF"] and receipt["stderr_EOF"]
                     and not receipt.get("timed_out") and not receipt.get("execution_error")
                     and not receipt["forced_cleanup"] and not receipt["cleanup_errors"]
                     and not receipt["running_descendants_after_cleanup"], "complete clean reference process: " + stage)
        tail = receipt["argv"][len(expected_prefix):]
        if stage.startswith("installation-"):
            support.need(len(tail) == 9 and tail[:5] == [str(verifier), "--prefix", str(prefix),
                         "--wheel", str(prefix / "pytorch-reference-wheel.whl")]
                         and tail[5] == "--copied-manifest"
                         and tail[7:] == ["--output", str(directory / (stage + ".json"))],
                         "exact full verifier request")
            support.need(support.identity(Path(tail[6])) == report["copied_manifest"],
                         "complete actual copied-installation manifest")
            support.need(json.loads((root / "runner.stdout").read_bytes()) == before,
                         "actual verifier stdout equals the complete retained installation receipt")
        elif stage == "original24":
            support.need(tail == [str(directory / "producer/reference.py"), "--output",
                                  str(directory / "reference")], "exact complete original24 producer request")
            support.need(json.loads((root / "runner.stdout").read_bytes())
                         == dict(status="PASS_REFERENCE_CAPTURE_FIXED24",
                                 counts=report["reference"]["counts"]),
                         "actual original24 stdout has the whole observed denominator")
        else:
            code = ("import pathlib,sys; p=pathlib.Path(sys.argv[1]); "
                    "assert pathlib.Path(sys.executable)==p/'bin/python3.12'; "
                    "assert pathlib.Path(sys.prefix)==p and pathlib.Path(sys.base_prefix)==p; "
                    "assert all(not pathlib.Path(x).exists() or pathlib.Path(x).resolve().is_relative_to(p) for x in sys.path); "
                    "print(sys.version)")
            support.need(tail == ["-c", code, str(prefix)], "exact private-interpreter custody request")
        for channel in ("stdout", "stderr"):
            support.need(support.identity(root / ("runner." + channel))
                         == dict(bytes=receipt[channel + "_bytes"], sha256=receipt[channel + "_sha256"]),
                         "whole original process stream: " + stage + "/" + channel)
            files.add("processes/" + stage + "/runner." + channel)
        files.add("processes/" + stage + "/runner.json")
    reference = json.loads((directory / "reference/report.json").read_bytes())
    support.need(reference == report["reference"]
                 and reference["status"] == "PASS_REFERENCE_CAPTURE_FIXED24"
                 and reference["counts"]["cases"] == 24
                 and reference["full_original_case_denominator"] == 24
                 and reference["torch_version"] == "2.15.0+cpu"
                 and reference["original_inputs"] == inventory, "all 24 complete original semantic observations")
    observed = directory / "reference/observations.jsonl"
    framework = support.reference_framework()
    recipes_raw = (support.HERE / "original/frozen-recipes24.jsonl").read_bytes()
    support.need(framework.records.source_identity(observed.read_bytes()) == reference["observations"],
                 "complete24 actual observation bytes")
    validation = framework.records.inspect_reference(observed.read_bytes(), reference, recipes_raw)
    support.need(validation == json.loads((directory / "reference/validation.json").read_bytes())
                 and validation["all12_math_and_export_consistent"]
                 and validation["all_complete_input_images_unchanged"],
                 "all24 full snapshots/releases and all12 exact normalized exports")
    files.add("reference/validation.json")
    actual = set()
    for path in directory.rglob("*"):
        support.need(not path.is_symlink(), "ordinary complete reference evidence")
        if path.is_file():
            actual.add(str(path.relative_to(directory)))
        else:
            support.need(path.is_dir(), "ordinary reference directory")
    support.need(actual == files, "complete reference evidence population with no unexplained files")
    return dict(report=support.identity(directory / "report.json"), counts=reference["counts"],
                original_cases=24, implementation_supported=12, implementation_refusals=12,
                wheel_members=12567, original_inputs_manifest_sha256=support.MANIFEST_SHA,
                files={name: support.identity(directory / name) for name in sorted(files)},
                complete_original_recipes_and_observers=True, complete_fresh_reference_custody=True,
                all12_math_and_export_consistent=True, complete_reference_validation=validation)
