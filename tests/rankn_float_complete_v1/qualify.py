#!/usr/bin/env python3
"""Fresh execution or complete replay of the five frozen float families."""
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
    for name in ("build-report","output"):
        parser.add_argument("--"+name, type=Path, required=True)
    parser.add_argument("--binary", type=Path)
    parser.add_argument("--replay", type=Path)
    args = parser.parse_args()
    a.need(__debug__ and ((args.binary is None) != (args.replay is None)), "choose execution or replay")
    q = a.core(args.profile)
    if args.binary:
        result = q.run(args.family, args.binary.resolve(), args.build_report.resolve(), args.output.resolve())
        result["baseline_excluded_constructor_cases"] = result.pop("open_constructor_boundaries", [])
        result["constructor_boundary_acceptance_in_this_run"] = False
        result["successor_adapter"] = a.scope(args.profile, args.family)
        a.write(args.output/"report.json", result, exclusive=False)
    else:
        result = q.replay(args.family, args.replay.resolve(), args.build_report.resolve())
        result["successor_adapter"] = a.scope(args.profile, args.family)
        a.write(args.output, result)
    print(json.dumps({k:v for k,v in result.items() if k not in ("sessions","owner_cas")}, sort_keys=True))

if __name__ == "__main__":
    main()
