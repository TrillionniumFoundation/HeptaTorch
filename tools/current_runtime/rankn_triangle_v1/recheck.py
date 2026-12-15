#!/usr/bin/env python3
"""Pure-read recheck of all inputs, processes and products from the paired cold build."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--application", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        raise ValueError("use Python -I -S -B with assertions enabled")
    root = args.application.resolve(strict=True)
    report_path = root / "report.json"
    original = report_path.read_bytes()
    report = json.loads(original)
    if report.get("status") != "PASS_TRIANGLE_PAIRED_COLD_BUILD_ONLY":
        raise ValueError("complete paired cold build required")
    builder = HERE / "build.py"
    import hashlib
    expected = report["inputs"][str(builder)]
    raw = builder.read_bytes()
    if len(raw) != expected["bytes"] or hashlib.sha256(raw).hexdigest() != expected["sha256"]:
        raise ValueError("same complete original build checker required")
    spec = importlib.util.spec_from_file_location("triangle_original_build_checker", builder)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need, identity = module.need, module.identity
    need(report["complete_products_identical"] and report["all_inputs_unchanged"]
         and report["complete_parent_inverse"], "all paired source and product predicates")
    for filename, expected in report["inputs"].items():
        need(identity(filename) == expected, "bound input changed: " + filename)
    for label, expected in report["child_reports"].items():
        need(identity(expected["path"]) == {key: expected[key] for key in ("bytes", "sha256")},
             "bound child report changed: " + label)
    for record in report["processes"]:
        directory = root / "processes" / record["stage"]
        need(json.loads(module.read(directory / "process.json")) == record,
             "complete original process record: " + record["stage"])
        for stream in ("stdout", "stderr"):
            need(identity(directory / (stream + ".bin")) == record[stream],
                 "complete original process stream: " + record["stage"] + "/" + stream)
        need(record["exit_code"] == 0 and not record["timed_out"]
             and record["stdout_EOF"] and record["stderr_EOF"] and record["stderr"]["bytes"] == 0,
             "complete successful original source/build process")
    products = {}
    for label in ("native-first", "native-second"):
        row = report["builds"][label]
        directory = Path(row["path"])
        need(directory == root / label, "original selected paired build location")
        products[label] = module.inventory(directory)
        need(products[label] == row["artifacts"], "complete unchanged cold products: " + label)
        build = json.loads(module.read(directory / "build.json"))
        need(build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["all_inputs_unchanged"]
             and not build["objects_reused"] and build["functions"] == report["functions"]
             and build["native_sha256"] == report["native_sha256"]
             and build["source_sha256"] == report["source"]["sha256"]
             and identity(directory / "runtime.hepta") == report["source"]
             and identity(directory / "heptatorch")["sha256"] == report["native_sha256"],
             "same complete executed native image and complete source")
    need(products["native-first"] == products["native-second"], "entire paired artifact identity")
    need(report_path.read_bytes() == original and builder.read_bytes() == raw,
         "unchanged build record and pure reader dependency")
    result = {
        "schema": "heptatorch.rankn-triangle.post-build-recheck.v1",
        "status": "PASS_COMPLETE_COLD_BUILD_RECHECK",
        "build_report": identity(report_path),
        "builder": identity(builder),
        "reader": identity(Path(__file__).resolve()),
        "native_sha256": report["native_sha256"],
        "source_sha256": report["source"]["sha256"],
        "bound_input_files": len(report["inputs"]),
        "bound_child_reports": len(report["child_reports"]),
        "original_stage_processes": len(report["processes"]),
        "paired_artifacts": len(products["native-first"]),
        "complete_original_streams_rechecked": True,
        "complete_source_object_link_request_and_image_rechecked": True,
        "subprocesses_started": 0,
        "native_executed": False, "torch_executed": False,
        "runtime_qualified": False, "full_pytorch_rewrite_complete": False,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
