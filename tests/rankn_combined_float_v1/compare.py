#!/usr/bin/env python3
"""Join complete combined1877 physical replay to the unchanged Torch readers."""
import argparse
import hashlib
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
SUITE_SHA = "2d8af23c61e22d206ad29bead60fd7c2a317c958045130d2ec53319e9ec9b57a"
REFERENCE_SHA = "9c6ee56b59f0be81188ab05ea6c03291012f40e05671c8517909c162808edaa0"
F64_PORTABLE_SHA = "7ee26487bd7df7ae474d615608f2ee2e6ee6382d0f05631c6abc524bd48230b2"
F64_CUSTODY_SHA = "41bc35afd0e8fceeb376944b847008fbcd54d9ccb85645ab36ad9954c95c1598"


def loaded(path, name, digest):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise AssertionError("complete fixed combined float dependency")
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), result.__dict__)
    return result


def verify(args):
    s = loaded(HERE / "suite.py", "combined_float_comparison_adapter", SUITE_SHA)
    custody = loaded(HERE / "reference.py", "combined_float_reference_custody", REFERENCE_SHA)
    portable = None
    if args.family == "f64_binary":
        custody = loaded(HERE / "reference_f64.py", "combined_float_f64_reference_custody", F64_CUSTODY_SHA)
        portable = loaded(HERE / "f64_portable.py", "combined_float_f64_portable_entry", F64_PORTABLE_SHA)
    fixed = s.frozen()
    reader = s.binding(fixed)
    original_execution, inputs, bound = s.retained(args, fixed, reader)
    s.need(original_execution["kind"] == "native" and original_execution["family"] == args.family,
           "one complete original family executed on combined1877")
    reference_receipt, reference = custody.verify_retained(args.reference, args.wheel)
    s.need(reference_receipt["family"] == args.family, "same full fixed private reference family")
    original = s.suite("compare_reference", reader, fixed)
    if portable is not None:
        original_loader = original.module
        def explicit_reference_entry(path, name):
            if Path(path).resolve(strict=True) == s.ROOT / "tests/rankn_f64_binary_v1/read_reference.py":
                return portable.reader()
            return original_loader(path, name)
        original.module = explicit_reference_entry
    result = original.verify(args.family, args.execution / "execution", args.build_report, reference, args.wheel)
    profile = fixed["families"][args.family]
    s.need(result["cases"] == profile["cases"] and result["calls"] == profile["cases"] * profile["operations"]
           and result["frames"] == profile["frames"] and result["owner_observations"] == profile["owners"],
           "entire original input, operation, frame and Owner populations compared")
    s.need(result["native_sha256"] == fixed["native_sha256"] and result["source_sha256"] == fixed["source_sha256"]
           and result["actual_torch_comparison"] is True and result["independent_integer_oracle"] is True
           and result["all_original_native_predicates_preserved"] is True
           and result["all_original_reference_predicates_preserved"] is True,
           "all unchanged numeric, physical, reference and replay gates on the actual combined image")
    s.verify_sources(args.execution, inputs["sources"], fixed)
    s.need(s.frozen() == fixed, "all complete original and adapter source bytes unchanged")
    if portable is not None:
        result = dict(result)
        result["all_original_reference_predicates_preserved"] = False
        result["all_original_reference_semantic_predicates_preserved"] = True
        result["historical_reference_entry_metadata_predicate_replaced"] = True
    return dict(
        schema="heptatorch.rankn-combined-float.native-torch-comparison.v1",
        status="PASS_COMPLETE_COMBINED1877_" + args.family.upper() + "_NATIVE_TORCH_COMPARISON",
        family=args.family, cases=result["cases"], calls=result["calls"], logical_words=result["logical_words"],
        frames=result["frames"], owner_observations=result["owner_observations"], build=bound,
        original_comparison=result, complete_private_custody=reference_receipt,
        reference_custody_report_sha256=s.sha(s.read(args.reference / "report.json")),
        complete_native_output_snapshot_fields=result["complete_output_fields"],
        original_checker_and_input_populations_unchanged=True,
        original_semantic_predicates_reused=True, original_results_inherited=False,
        reference_entry_metadata_adapted=portable is not None,
        legacy_inner_image_label_retained=True, actual_torch_comparison=True,
        independent_integer_oracle=True, complete_private_before_after_inventory_verified=True,
        continuous_outer_exclusive_lock=False, private_collector_lock_scope=reference_receipt["lock_epochs"],
        reader_sources={"suite.py":SUITE_SHA,"reference.py":REFERENCE_SHA,
                        **({"f64_portable.py":F64_PORTABLE_SHA,"reference_f64.py":F64_CUSTODY_SHA} if portable else {}),
                        "compare.py":s.sha(s.read(HERE / "compare.py"))},
        native_executed=False, torch_executed=False, whole_native_image_qualified=False,
        full_pytorch_rewrite_complete=False)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--family", choices=("f32_binary","f64_binary","f32_div","f64_div"), required=True)
    for name in ("execution","build-report","reference","wheel","output"):
        p.add_argument("--"+name, type=Path, required=True)
    args = p.parse_args()
    if not (__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode):
        raise AssertionError("isolated source-only comparison with original assertions")
    for name,value in vars(args).items():
        if isinstance(value,Path):
            setattr(args,name,value.resolve())
    result = verify(args)
    s = loaded(HERE / "suite.py", "combined_float_comparison_writer", SUITE_SHA)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    s.save(args.output,result)
    print(__import__("json").dumps({key:result[key] for key in (
        "status","family","cases","calls","logical_words","frames","owner_observations",
        "actual_torch_comparison","complete_private_before_after_inventory_verified")},sort_keys=True))


if __name__ == "__main__":
    main()

