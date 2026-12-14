#!/usr/bin/env python3
"""Run complete original float contracts on the separately bound clone1888 image."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("extended_selected_controllers", HERE / "adapters.py")
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
q = a.q
FAMILIES = ("unary", "comparison", "classification", "copysign")
CONTROLS = ("core-controls", "comparison-controls", "classification-controls", "copysign-controls")


def base_family(family):
    return "unary" if family == "core-controls" else family.removesuffix("-controls")


def selection(family, mode, reference):
    if family == "unary":
        name = "compare_reference.py" if mode == "compare" else "qualify.py"
        return "core", "tests/rankn_float_complete_v1/" + name, ["--family", "unary"]
    if family == "comparison":
        return "core", "tests/rankn_float_complete_v1/comparison.py", []
    if family == "classification":
        return "classify", "tests/rankn_float_half_regression_v1/classification.py", []
    if family == "copysign":
        return "half", "tests/rankn_float_half_complete_v1/matrix.py", ["--family", "copysign"]
    if family == "core-controls":
        return "core", "tests/rankn_float_complete_v1/controls.py", ["--unary-reference", str(reference)]
    if family == "comparison-controls":
        return "core", "tests/rankn_float_complete_v1/comparison_controls.py", []
    if family == "classification-controls":
        return "classify", "tests/rankn_float_half_regression_v1/controls.py", []
    if family == "copysign-controls":
        return "half", "tests/rankn_float_half_complete_v1/controls.py", ["--family", "copysign"]
    raise AssertionError("one complete original family")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--family", choices=FAMILIES + CONTROLS, required=True)
    parser.add_argument("--mode", choices=("native", "replay", "compare"), required=True)
    for name in ("build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    for name in ("binary", "execution", "wheel"):
        parser.add_argument("--" + name, type=Path)
    args = parser.parse_args()
    q.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "source-only isolated pure controller with assertions")
    q.need((args.mode == "native") == bool(args.binary) and (args.mode != "native") == bool(args.execution),
           "one actual native run or one retained original execution")
    q.need(args.mode != "compare" or args.family == "unary" and args.wheel is not None,
           "explicit separate actual-Torch join only for original unary core")
    args.build_report = args.build_report.resolve(strict=True)
    binary = args.binary.resolve(strict=True) if args.binary else args.build_report.parent / "heptatorch"
    args.reference = args.reference.resolve(strict=True)
    args.output = args.output.resolve()
    q.need(not args.output.exists(), "fresh output without replacing original evidence")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    sources = a.inventory()
    family = base_family(args.family)
    custody, reference = a.reference_context(family, args.reference)
    bound = q.bind(args.build_report, binary)
    kind, relative, extra = selection(args.family, args.mode, reference)
    wrapper, delegation = a.controller(kind, relative, family, args.reference)
    if args.mode != "native":
        args.execution = args.execution.resolve(strict=True)
        previous = q.document(q.read(args.execution / "extended1888/receipt.json"))
        q.need(previous["status"] == "PASS_ORIGINAL_FLOAT_CONTRACT_ON_CLONE1888"
               and previous["mode"] == "native" and previous["family"] == args.family
               and previous["build"] == bound and previous["sources"] == sources
               and previous["reference_custody"] == custody, "exact complete recorded native successor execution")
        q.need(previous["original_output"] == q.record(args.execution / "report.json"), "unchanged original native report")
        a.retain(args.execution / "extended1888", previous=sources)
    argv = [str(q.ROOT / relative), "--profile", q.PROFILE, "--build-report", str(args.build_report), "--output", str(args.output), *extra]
    if args.mode == "compare":
        argv += ["--execution", str(args.execution), "--reference", str(reference), "--wheel", str(args.wheel.resolve(strict=True))]
    else:
        argv += ["--binary", str(binary)] if args.mode == "native" else ["--replay", str(args.execution)]
        if args.family in ("comparison", "classification", "copysign"):
            argv += ["--reference", str(reference)]
    receipt = dict(schema="heptatorch.clone-float-extended.execution.v1", status="PREPARED_NOT_EXECUTED",
        family=args.family, mode=args.mode, build=bound, sources=sources, reference_custody=custody,
        delegation=delegation, original_argv=argv, numeric_owner_resource_predicates_unchanged=True,
        original_source_inverse_complete=True, parent_native_acceptance_inherited=False,
        runtime_qualified=False, full_pytorch_rewrite_complete=False)
    previous_argv = sys.argv
    sys.argv = argv
    try:
        wrapper.main()
        path = args.output / "report.json" if args.mode == "native" else args.output
        result = q.document(q.read(path))
        check = q.original("tests/rankn_half_unary_regression_v1/run.py", "unchanged_original_full_population_check")
        check.check_result(args.family, "reference" if args.mode == "compare" else args.mode, result)
        q.need(a.inventory() == sources and a.reference_context(family, args.reference) == (custody, reference),
               "all original and new source/reference bytes unchanged")
        q.need(q.bind(args.build_report, binary) == bound, "same complete fixed cold build after execution")
        receipt.update(status="PASS_ORIGINAL_FLOAT_CONTRACT_ON_CLONE1888", original_status=result["status"],
                       original_output=q.record(path), native_executed_here=args.mode == "native", torch_executed_here=False)
        if args.mode == "native":
            q.need(a.retain(args.output / "extended1888", previous=None) == sources, "complete original and successor source retention")
    except BaseException:
        receipt.update(status="FAIL_ORIGINAL_FLOAT_CONTRACT_ON_CLONE1888", traceback=traceback.format_exc())
        raise
    finally:
        sys.argv = previous_argv
        if args.mode == "native":
            destination = args.output / "extended1888/receipt.json"
            destination.parent.mkdir(parents=True, exist_ok=True)
        else:
            destination = args.output.with_name(args.output.name + ".extended1888.json")
        q.save(destination, receipt)
    print(json.dumps(dict(status=receipt["status"], family=args.family, mode=args.mode), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
