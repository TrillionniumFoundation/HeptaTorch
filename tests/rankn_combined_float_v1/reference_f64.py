#!/usr/bin/env python3
"""Full private custody for the explicit portable F64 reference entry.

The existing complete custody engine is unchanged. This separately identified
entry selects f64_portable.py and retains that dependency adaptation explicitly.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
BASE_SHA = "9c6ee56b59f0be81188ab05ea6c03291012f40e05671c8517909c162808edaa0"
PORTABLE_SHA = "7ee26487bd7df7ae474d615608f2ee2e6ee6382d0f05631c6abc524bd48230b2"
raw = (HERE / "reference.py").read_bytes()
if hashlib.sha256(raw).hexdigest() != BASE_SHA:
    raise AssertionError("unchanged entire private custody engine")
base = types.ModuleType("portable_f64_complete_private_custody")
base.__file__ = str(HERE / "reference.py")
exec(compile(raw, base.__file__, "exec"), base.__dict__)
q = base.q
q.read(HERE / "f64_portable.py", PORTABLE_SHA)
original_paths = base.paths
def paths(fixed):
    return sorted(set(original_paths(fixed)) | {HERE / "f64_portable.py", HERE / "reference_f64.py"})
base.paths = paths
base.COLLECTORS = {"f64_binary": "tests/rankn_combined_float_v1/f64_portable.py"}


def adaptation(output):
    return dict(
        schema="heptatorch.rankn-combined-float.f64-custody-entry.v1",
        family="f64_binary", custody_report_sha256=q.sha(q.read(output / "report.json")),
        private_custody_engine_sha256=BASE_SHA, portable_entry_sha256=PORTABLE_SHA,
        private_entry_adapter_sha256=q.sha(q.read(HERE / "reference_f64.py")),
        original_function_bodies_changed=False, original_main_executed=True,
        original_historical_entry_executed=False, original_historical_receipt_reused=False,
        explicit_dependency_override="reference_identity.LOCK_PATH",
        reader_entry_metadata_adapted=True, original_numeric_layout_ownership_lifetime_predicates_unchanged=True)


def verify_retained(output, wheel):
    output = Path(output).resolve(strict=True)
    receipt, original = base.verify_retained(output, wheel)
    q.need(receipt["family"] == "f64_binary", "only the complete F64 binary population")
    retained = q.document(q.read(output / "entry-adaptation.json"))
    q.need(retained == adaptation(output), "complete explicitly retained new F64 entry identity")
    receipt = dict(receipt)
    receipt["reference_entry_adaptation"] = retained
    return receipt, original


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--family", choices=("f64_binary",), default="f64_binary")
    for name in ("prefix", "copied-manifest", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    args = p.parse_args()
    q.need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode,
           "isolated actual private interpreter")
    args.copied_manifest, args.output = args.copied_manifest.resolve(strict=True), args.output.resolve()
    report = base.collect(args)
    q.save(args.output / "entry-adaptation.json", adaptation(args.output))
    print(json.dumps(dict(status="PASS_COMPLETE_PRIVATE_F64_PORTABLE_REFERENCE_CUSTODY",
        cases=report["cases"], calls=report["calls"],
        complete_inventory_counts=report["complete_inventory_counts"],
        original_main_function_body_unchanged=True, historical_entry_executed=False,
        continuous_outer_exclusive_lock=False, torch_executed=True), sort_keys=True))


if __name__ == "__main__":
    main()

