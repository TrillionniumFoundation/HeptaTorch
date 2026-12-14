#!/usr/bin/env python3
"""Bind complete fresh 48-case reference files, process streams and staged sources."""
import json
from pathlib import Path
import support


def bind(directory):
    directory = Path(directory).resolve(strict=True)
    report = json.loads((directory / "report.json").read_bytes())
    support.need(report["schema"] == "heptatorch.rankn-adview-common.reference-custody.v1"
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
    stages = ("installation-before", "private-interpreter", "original48", "installation-after")
    support.need([row["stage"] for row in report["processes"]] == list(stages),
                 "exact complete reference process sequence")
    prefix = Path(report["private_prefix"])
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
        for channel in ("stdout", "stderr"):
            support.need(support.identity(root / ("runner." + channel))
                         == dict(bytes=receipt[channel + "_bytes"], sha256=receipt[channel + "_sha256"]),
                         "whole original process stream: " + stage + "/" + channel)
            files.add("processes/" + stage + "/runner." + channel)
        files.add("processes/" + stage + "/runner.json")
    reference = json.loads((directory / "reference/report.json").read_bytes())
    support.need(reference == report["reference"]
                 and reference["status"] == "PASS_ALL48_ORIGINAL_SEMANTIC_OBSERVATIONS"
                 and reference["counts"]["cases"] == 48
                 and reference["full_original_case_denominator"] == 48
                 and reference["torch_version"] == "2.15.0+cpu"
                 and reference["original_inputs"] == inventory, "all 48 complete original semantic observations")
    observed = directory / "reference/observations.jsonl"
    support.need(support.identity(observed) == reference["observations"]
                 and observed.read_bytes() == (support.HERE / "original/reference/observations.jsonl").read_bytes(),
                 "all 48 complete fresh observation lines equal the fixed original")
    actual = set()
    for path in directory.rglob("*"):
        support.need(not path.is_symlink(), "ordinary complete reference evidence")
        if path.is_file():
            actual.add(str(path.relative_to(directory)))
        else:
            support.need(path.is_dir(), "ordinary reference directory")
    support.need(actual == files, "complete reference evidence population with no unexplained files")
    return dict(report=support.identity(directory / "report.json"), counts=reference["counts"],
                original_cases=48, selected_AD_view_cases=[36, 37, 38, 39],
                wheel_members=12567, original_inputs_manifest_sha256=support.MANIFEST_SHA,
                files={name: support.identity(directory / name) for name in sorted(files)},
                complete_original_observations_equal=True, complete_fresh_reference_custody=True)
