#!/usr/bin/env python3
"""Run the actual reference process and retain its complete stdout/stderr and receipt."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gate_support import HERE, need, supervise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("torch-python", "wheel", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "unoptimized coordinator")
    supervise(args.torch_python, HERE / "reference.py", ["--wheel", args.wheel.absolute()], args.output)
    report = json.loads((args.output / "report.json").read_bytes())
    need(report["status"] == "PASS_ACTUAL_TORCH_ORIGINAL24_AND_LONG5_REFERENCE", "complete actual reference")
    print(json.dumps({key: report[key] for key in ("status", "original_cases", "long_schedules", "long_steps")}, sort_keys=True))


if __name__ == "__main__":
    main()
