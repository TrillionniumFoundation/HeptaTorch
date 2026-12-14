#!/usr/bin/env python3
"""Pin complete newly observed custody capsules, including their actual outer processes."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("extended_reference_pin_support", HERE / "support.py")
q = importlib.util.module_from_spec(spec)
spec.loader.exec_module(q)
FAMILIES = ("unary", "comparison", "classification", "copysign")
MANIFEST = HERE / "reference-pins.json"


def files(directory):
    directory = Path(directory).resolve(strict=True)
    result = {}
    for parent, directories, names in os.walk(directory, followlinks=False):
        for name in directories:
            q.need(not (Path(parent) / name).is_symlink(), "no linked custody subdirectory")
        for name in names:
            path = Path(parent) / name
            result[str(path.relative_to(directory))] = q.record(path)
    return dict(sorted(result.items()))


def outer_process(directory, family, inputs):
    directory = Path(directory).resolve(strict=True)
    process = q.document(q.read(directory / "process.json"))
    command = inputs["command"]
    q.need(command.count("--copied-manifest") == 1, "one actual copied manifest argument")
    copied = command[command.index("--copied-manifest") + 1]
    expected = [inputs["python"], "-I", "-B", str(HERE / "reference.py"), "--family", family,
                "--prefix", inputs["prefix"], "--copied-manifest", copied,
                "--output", str(Path(command[command.index("--output") + 1]).parent)]
    q.need(process["argv"] == expected and process["pid"] == inputs["producer_pid"]
           and process["exit_code"] == 0 and process["stdout_EOF"] and process["stderr_EOF"]
           and process["stderr_bytes"] == 0 and process["forced_cleanup"] is False
           and process["cleanup_errors"] == [], "actual outer custody process completed without cleanup")
    result = files(directory)
    q.need(set(result) == {"process.json", "runner.json", "inputs.json", "runner.stdout", "runner.stderr"},
           "complete exact outer process set")
    q.need(q.document(q.read(directory / "runner.json")) == process
           and q.document(q.read(directory / "inputs.json")) == dict(command=expected, family=family),
           "same full supervisor report and prior declared command")
    for stream in ("stdout", "stderr"):
        q.need(result["runner." + stream] == dict(bytes=process[stream + "_bytes"], sha256=process[stream + "_sha256"]),
               "entire actual outer process stream")
    return result


def capture(family, directory):
    directory = Path(directory).resolve(strict=True)
    reader = q.load(HERE / "reference.py", "extended_complete_observed_custody")
    report, original = reader.verify_retained(directory, family)
    q.need(report["original_reader_already_executed"] is True, "unchanged original complete reference reader executed")
    reader.original_reader(family, original)
    inputs = q.document(q.read(directory / "inputs.json"))
    outer = directory.parent / "processes" / family
    process_files = outer_process(outer, family, inputs)
    snapshot = files(directory)
    q.need(snapshot["report.json"] == q.record(directory / "report.json"), "same completed custody report")
    return dict(directory=str(directory), files=snapshot, outer_process=dict(directory=str(outer), files=process_files),
                cases=report["cases"], calls=report["calls"], complete_inventory_counts=report["complete_inventory_counts"])


def verify_selected(family, directory):
    value = q.document(q.read(MANIFEST))
    q.need(value["schema"] == "heptatorch.clone-float-extended.observed-reference-pins.v1"
           and value["status"] == "PASS_FOUR_COMPLETE_ACTUAL_REFERENCE_PINS"
           and set(value["families"]) == set(FAMILIES)
           and value["producer"] == q.record(Path(__file__)), "entire explicit observed reference manifest")
    selected = value["families"][family]
    directory = Path(directory).resolve(strict=True)
    q.need(str(directory) == selected["directory"] and files(directory) == selected["files"],
           "all bytes of exactly the pinned actual reference capsule")
    reader = q.load(HERE / "reference.py", "extended_pinned_actual_custody")
    report, original = reader.verify_retained(directory, family)
    inputs = q.document(q.read(directory / "inputs.json"))
    outer = selected["outer_process"]
    q.need(outer_process(Path(outer["directory"]), family, inputs) == outer["files"], "same complete actual outer process")
    q.need(report["cases"] == selected["cases"] and report["calls"] == selected["calls"]
           and report["complete_inventory_counts"] == selected["complete_inventory_counts"], "same complete observed population")
    return report, original


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=MANIFEST)
    args = parser.parse_args()
    q.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "pure source-only saved-evidence pinning with assertions")
    q.need(not args.output.exists(), "exclusive new observed pin manifest")
    references = {family:capture(family, args.reference_root / family) for family in FAMILIES}
    value = dict(schema="heptatorch.clone-float-extended.observed-reference-pins.v1",
                 status="PASS_FOUR_COMPLETE_ACTUAL_REFERENCE_PINS", producer=q.record(Path(__file__)), families=references,
                 source_reference_bytes_changed=False, historical_metadata_fabricated=False,
                 private_environment_scanned_here=False, torch_executed_here=False, native_executed_here=False,
                 runtime_qualified=False, full_pytorch_rewrite_complete=False)
    q.save(args.output, value)
    print(json.dumps(dict(status=value["status"], families={name:dict(cases=row["cases"], calls=row["calls"])
                     for name,row in references.items()}, manifest=q.record(args.output)), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
