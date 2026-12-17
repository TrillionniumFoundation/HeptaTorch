#!/usr/bin/env python3
"""Select an unchanged arg/logical/copy runner with exact composed2506 admission."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__, add_help=False)
    parser.add_argument("--suite", choices=("arg", "logical", "copy"))
    parser.add_argument("--source-admission", type=Path)
    parser.add_argument("--help", "-h", action="store_true")
    args, remaining = parser.parse_known_args()
    if args.help:
        parser.print_help()
    if args.suite is None:
        if args.help:
            return
        parser.error("--suite is required")
    if args.source_admission is None and not args.help:
        parser.error("--source-admission is required")
    spec = importlib.util.spec_from_file_location("extensions_composed_runner_adapter", HERE / "adapter.py")
    adapter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(adapter)
    native = adapter.runner(args.suite, args.source_admission)
    if args.help:
        sys.argv = [sys.argv[0], "--help"]
        native.main()
        return
    output_parser = argparse.ArgumentParser(add_help=False)
    output_parser.add_argument("--output", type=Path, required=True)
    output, _ = output_parser.parse_known_args(remaining)
    before = {path:path.read_bytes() for path in adapter.source_paths()}
    sys.argv = [sys.argv[0], *remaining]
    native.main()
    adapter.need(all(path.read_bytes() == raw for path, raw in before.items()),
                 "every original and composed producer remains byte-identical through the complete gate")
    report_path = output.output / "report.json"
    raw = report_path.read_bytes()
    report = json.loads(raw)
    expected = {"arg":"PASS_NATIVE_ACTUAL_TORCH_ARG_REDUCE",
                "logical":"PASS_NATIVE_ACTUAL_TORCH_LOGICAL_REDUCE", "copy":"PASS_NATIVE_TO_COPY"}
    adapter.need(report["status"] == expected[args.suite] and report["native_executed"] is True
                 and report["build"]["runner_derivation"] == native.DERIVATION,
                 "successful unchanged original runner and exact reversible binding selection")
    files = {}
    for path, value in before.items():
        name = str(path.relative_to(adapter.ROOT))
        files[name] = dict(bytes=len(value), sha256=adapter.sha(value))
        target = output.output / "composed-producer" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(value)
    receipt = dict(schema="heptatorch.rankn-extensions-composed.native.v1",
        status="PASS_UNCHANGED_" + args.suite.upper() + "_GATE_ON_COMPOSED2506", suite=args.suite,
        native_report=dict(path=str(report_path.resolve()), bytes=len(raw), sha256=adapter.sha(raw)),
        source_sha256=report["build"]["source_sha256"], native_sha256=report["build"]["native_sha256"],
        runner_derivation=native.DERIVATION, source_files=files, native_executed=True,
        original_numerical_owner_resource_predicates_unchanged=True,
        original_files_modified=False, qualification_transferred=False,
        full_pytorch_rewrite_complete=False)
    (output.output / "composed-report.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    print(json.dumps(dict(status=receipt["status"], suite=args.suite)), flush=True)


if __name__ == "__main__":
    main()
