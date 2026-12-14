#!/usr/bin/env python3
"""Run one complete original Half matrix or control entry on the independently bound clone image."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("half_extended_entry_adapter", HERE / "adapters.py")
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
q = a.q


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--family", choices=a.FAMILIES, required=True)
    parser.add_argument("--kind", choices=("matrix", "controls"), required=True)
    parser.add_argument("--mode", choices=("native", "replay"), required=True)
    for name in ("build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    for name in ("binary", "execution"):
        parser.add_argument("--" + name, type=Path)
    args = parser.parse_args()
    q.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "isolated source-only controller with assertions")
    q.need((args.mode == "native") == bool(args.binary) and (args.mode == "replay") == bool(args.execution),
           "exactly one fresh native execution or complete retained physical replay")
    args.build_report = args.build_report.resolve(strict=True)
    binary = args.binary.resolve(strict=True) if args.binary else args.build_report.parent / "heptatorch"
    args.reference = args.reference.resolve(strict=True)
    args.output = args.output.resolve()
    q.need(not args.output.exists(), "fresh output without replacing original evidence")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    sources = a.inventory()
    custody, reference = a.reference_context(args.family, args.reference)
    bound = q.bind(args.build_report, binary)
    controls = args.kind == "controls"
    entry, delegation, derived = a.selected(args.family, args.mode, controls, args.reference)
    if args.mode == "replay":
        args.execution = args.execution.resolve(strict=True)
        previous = q.document(q.read(args.execution / "half1888/receipt.json"))
        q.need(previous["status"] == "PASS_COMPLETE_ORIGINAL_HALF_CONTRACT_ON_CLONE1888"
               and previous["family"] == args.family and previous["kind"] == args.kind and previous["mode"] == "native"
               and previous["sources"] == sources and previous["reference_custody"] == custody and previous["build"] == bound,
               "same complete fixed original native execution, source, reference and image")
        q.need(previous["original_output"] == q.record(args.execution / "report.json")
               and previous["delegation"]["metadata_inverse"] == delegation["metadata_inverse"]
               and q.read(args.execution / "half1888/derived-native.py") == derived.encode(),
               "entire recorded original output and exact closed metadata-only native reader")
        a.retain(args.execution / "half1888", expected=sources)
    command = [entry.__file__, "--build-report", str(args.build_report), "--output", str(args.output)]
    if args.mode == "native":
        command += ["--binary", str(binary)]
    else:
        command += ["--replay" if controls else "--execution", str(args.execution)]
    if not controls:
        command += ["--reference", str(reference)]
    receipt = dict(schema="heptatorch.clone-half-extended.execution.v1", status="PREPARED_NOT_EXECUTED",
                   family=args.family, kind=args.kind, mode=args.mode, sources=sources, reference_custody=custody,
                   build=bound, delegation=delegation, original_argv=command,
                   original_numeric_layout_owner_resource_and_replay_predicates_unchanged=True,
                   historical_reference_or_producer_identities_fabricated=False,
                   parent_native_acceptance_inherited=False, runtime_qualified=False, full_pytorch_rewrite_complete=False)
    previous_argv = sys.argv
    sys.argv = command
    try:
        entry.main()
        path = args.output / "report.json" if args.mode == "native" else args.output
        result = q.document(q.read(path))
        a.check_result(args.family, args.mode, controls, result)
        if args.mode == "native" and not controls:
            q.need(q.document(q.read(args.output / "inputs.json"))["limit"] is None,
                   "no smoke limit and no partial population accepted")
        q.need(a.inventory() == sources and a.reference_context(args.family, args.reference) == (custody, reference),
               "complete original and successor source/reference bytes unchanged")
        q.need(q.bind(args.build_report, binary) == bound, "same complete independently bound native image")
        if args.mode == "native":
            q.need(a.retain(args.output / "half1888") == sources, "all actual producer bytes retained")
            (args.output / "half1888/derived-native.py").open("x").write(derived)
        receipt.update(status="PASS_COMPLETE_ORIGINAL_HALF_CONTRACT_ON_CLONE1888", original_status=result["status"],
                       original_output=q.record(path), native_executed_here=args.mode == "native", torch_executed_here=False)
    except BaseException:
        receipt.update(status="FAIL_COMPLETE_ORIGINAL_HALF_CONTRACT_ON_CLONE1888", traceback=traceback.format_exc())
        raise
    finally:
        sys.argv = previous_argv
        if args.mode == "native":
            destination = args.output / "half1888/receipt.json"
            destination.parent.mkdir(parents=True, exist_ok=True)
        else:
            destination = args.output.with_name(args.output.name + ".half1888.json")
        q.save(destination, receipt)
    print(json.dumps(dict(status=receipt["status"], family=args.family, kind=args.kind, mode=args.mode), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
