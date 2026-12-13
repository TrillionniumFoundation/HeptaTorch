#!/usr/bin/env python3
"""Run whole frozen indexing populations on one strictly bound complete image."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("indexing_float_thin_adapters", HERE / "adapters.py")
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)


def census(family, report, phase):
    wanted = a.config()["families"][family][phase + "_census"]
    for key, expected in wanted.items():
        a.need(report[key] == expected, ("full original finite census", family, phase, key))
    if "sessions" in report:
        a.need(len(report["sessions"]) == a.config()["families"][family]["children"],
               "entire original native process partition")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("native", "replay"))
    parser.add_argument("--family", choices=("shape", "gather", "fill"), required=True)
    for flag in ("build-report", "reference", "output"):
        parser.add_argument("--" + flag, type=Path, required=True)
    parser.add_argument("--binary", type=Path)
    parser.add_argument("--execution", type=Path)
    args = parser.parse_args()
    a.need(__debug__ and sys.flags.dont_write_bytecode, "assertions and no bytecode output required")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    reference = args.reference.resolve(strict=True)
    before = a.source_inventory()
    reference_before = a.reference_inventory(args.family, reference)
    bound = a.binder().bind_build(args.build_report, args.binary or args.build_report.parent / "heptatorch")
    selected = a.selected(args.family, args.phase)
    if args.phase == "native":
        a.need(args.binary is not None and args.execution is None and not args.output.exists(),
               "fresh native output and explicit binary")
        aux = args.output.parent / (args.output.name + "-adapter")
        aux.mkdir(exist_ok=False)
        a.retain_sources(aux / "producer", before)
        a.save(aux / "inputs.json", dict(family=args.family, profile=a.PROFILE, sources=before,
               reference_files=reference_before, reference=str(reference), build=bound,
               binding_override_only=a.config()["families"][args.family]["original_binder"],
               original_program_bytes_unchanged=True, original_predicates_unchanged=True))
        try:
            reference_audit = a.audit_reference(args.family, reference)
            old_argv = sys.argv
            sys.argv = [str(a.ROOT / a.config()["families"][args.family]["native"]),
                        "--binary", str(args.binary), "--build-report", str(args.build_report),
                        "--output", str(args.output)]
            if args.family == "shape":
                sys.argv += ["--reference", str(reference)]
            try:
                selected.main()
            finally:
                sys.argv = old_argv
            report = json.loads(a.read(args.output / "report.json"))
            census(args.family, report, "native")
            a.need(report["build"] == bound, "original program used complete1646 strict build binding")
            a.need(before == a.source_inventory() and reference_before == a.reference_inventory(args.family, reference),
                   "entire producer and actual reference unchanged during native execution")
            a.verify_retained_sources(aux / "producer", before)
            a.save(aux / "report.json", dict(status="PASS_COMPLETE1646_UNCHANGED_INDEXING_NATIVE",
                   family=args.family, profile=a.PROFILE, build=bound,
                   original_native_report_sha256=a.sha(a.read(args.output / "report.json")),
                   original_input_inventory_sha256=a.sha(a.read(args.output / "inputs.json")),
                   reference_audit=reference_audit, sources=before,
                   original_program_bytes_unchanged=True, original_predicates_unchanged=True,
                   parent_native_qualification_inherited=False, actual_torch_resampled=False,
                   full_pytorch_rewrite_complete=False))
        except BaseException:
            a.save(aux / "failure.json", dict(status="FAIL_COMPLETE1646_INDEXING_NATIVE",
                   family=args.family, traceback=traceback.format_exc()))
            raise

    else:
        a.need(args.execution is not None and args.binary is None and not args.output.exists(),
               "existing complete native execution and fresh replay report")
        aux = args.execution.parent / (args.execution.name + "-adapter")
        admitted = json.loads(a.read(aux / "inputs.json"))
        a.need(admitted["family"] == args.family and admitted["profile"] == a.PROFILE
               and admitted["sources"] == before and admitted["reference_files"] == reference_before
               and admitted["build"] == bound, "same exact producer, reference and full image as native execution")
        a.verify_retained_sources(aux / "producer", before)
        if args.family == "shape":
            result = selected.verify(args.execution, reference, args.build_report)
        else:
            result = selected.verify(args.execution, args.build_report)
        census(args.family, result, "replay")
        a.need(result["source_sha256"] == a.SOURCE_SHA256 and result["native_sha256"] == a.IMAGE_SHA256,
               "all actual traffic and Owners replayed for complete1646")
        reference_audit = a.audit_reference(args.family, reference)
        if args.family == "gather":
            for key in ("physical_output_population_sha256", "population_sha256", "literal_sha256"):
                a.need(result[key] == reference_audit[key], "all actual Torch/native physical outputs equal: " + key)
        if args.family == "fill":
            inputs = json.loads(a.read(args.execution / "inputs.json"))
            a.need(inputs["fixed_inputs_sha256"] == reference_audit["input_population_sha256"],
                   "same whole literal population audited independently against actual Torch")
            a.need(result["cases"] == reference_audit["cases"] == 168
                   and result["fills"] == reference_audit["fill_calls"] == 672
                   and result["views"] == reference_audit["true_view_calls"] == 336,
                   "complete physical/Version/lifetime Cartesian checks on both implementations")
        a.need(before == a.source_inventory() and reference_before == a.reference_inventory(args.family, reference),
               "entire producer and reference unchanged during replay")
        a.save(args.output, result)
        a.save(args.output.with_suffix(".adapter.json"), dict(
               status="PASS_COMPLETE1646_INDEXING_REPLAY_AND_ORIGINAL_TORCH_REFERENCE",
               family=args.family, profile=a.PROFILE, build=bound, sources=before,
               original_replay_sha256=a.sha(a.read(args.output)), reference_audit=reference_audit,
               original_native_report_sha256=a.sha(a.read(args.execution / "report.json")),
               actual_reference_join=("literal physical output population equality" if args.family == "gather"
                   else "direct original actual-reference field checks" if args.family == "shape"
                   else "two complete physical/Version/lifetime checks against the same exact Cartesian recipes"),
               numerical_predicates_changed=False, original_reference_reader_unchanged=True,
               parent_native_qualification_inherited=False, actual_torch_resampled=False,
               native_executed=False, torch_executed=False, full_pytorch_rewrite_complete=False))
        print(json.dumps(dict(stage="complete1646-indexing-replay", family=args.family,
               status=result["status"], report_sha256=a.sha(a.read(args.output))), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
