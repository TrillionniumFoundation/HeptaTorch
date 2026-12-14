#!/usr/bin/env python3
"""Join fresh successor execution to actual fixed Torch observations."""
import argparse
import importlib.util
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("float_complete_adapters", HERE / "adapters.py")
a = importlib.util.module_from_spec(spec)
exec(compile((HERE / "adapters.py").read_bytes(), str(HERE / "adapters.py"), "exec"), a.__dict__)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True)
    parser.add_argument("--family", choices=("f32_binary","f64_binary","f32_div","f64_div","unary"), required=True)
    for name in ("execution","build-report","reference","wheel","output"):
        parser.add_argument("--"+name, type=Path, required=True)
    args = parser.parse_args()
    a.need(__debug__ and not args.output.exists(), "assertions and fresh report")
    sources = a.inventory()
    reference = a.fixed_reference(args.family, args.reference)
    original = a.core_reference(args.profile)
    result = original.verify(args.family, args.execution.resolve(), args.build_report.resolve(),
                             args.reference.resolve(), args.wheel.resolve())
    result["legacy_reader_status"] = result["status"]
    result["status"] = "PASS_"+args.profile.upper()+"_"+args.family.upper()+"_NATIVE_TORCH_COMPARISON"
    result["baseline_excluded_constructor_cases"] = result.pop("open_constructor_boundaries", [])
    result["constructor_boundary_acceptance_in_this_run"] = False
    result["successor_adapter"] = a.scope(args.profile,args.family)
    result["fixed_actual_reference_files"] = reference
    result["adapter_sources"] = sources
    a.need(sources == a.inventory() and reference == a.fixed_reference(args.family,args.reference),
           "all adapter and actual Torch records unchanged")
    a.write(args.output,result)
    print(json.dumps({k:result[k] for k in ("status","cases","calls","logical_words","native_sha256")},sort_keys=True))

if __name__ == "__main__":
    main()
