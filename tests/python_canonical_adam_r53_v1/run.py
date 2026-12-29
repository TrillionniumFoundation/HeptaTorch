#!/usr/bin/env python3
"""Run both complete R53 optimizer clients against the same R51 HIA image."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

REPOSITORY = Path(__file__).resolve().parents[2]
NATIVE = {"bytes": 16723968, "sha256": "05ecd9764ade57fccade230ff378d6a9b9430b09993a2300c5b5bd57a33b7310"}
SUITES = (
    ("adam40", "python_adam_gradient_lifecycle_r53_v1/run.py", 40),
    ("truth26", "python_adam_gradient_lifecycle_r53_v1/truthiness.py", 26),
    ("sgd26", "python_sgd_lifecycle_r52_v1/run.py", 26),
)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--assembly", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists() or sys.flags.optimize:
        raise ValueError("fresh output and enabled assertions required")
    composition = json.loads((args.assembly / "COMPOSITION.json").read_text())
    if (composition.get("schema") != "heptatorch.canonical-adam-client.r53.v1"
            or composition.get("status") != "PASS_SOURCE_ASSEMBLY"
            or composition.get("native_image") != NATIVE):
        raise ValueError("complete R53 optimizer assembly required")
    if identity(args.binary.read_bytes()) != NATIVE:
        raise ValueError("the exact R51 HIA executable is required")
    files = composition["files"]
    if len(files) != 110 or any(identity((args.assembly / p).read_bytes()) != pin
                                 for p, pin in files.items()):
        raise ValueError("complete source and both client identities must match")
    args.output.mkdir(parents=True, exist_ok=False)
    runs = []
    for role in ("canonical-client14", "client14"):
        for name, relative, expected in SUITES:
            label = role + "-" + name
            directory = args.output / label
            command = [sys.executable, "-I", "-S", "-B", str(REPOSITORY / "tests" / relative),
                       "--client", str(args.assembly / role), "--binary", str(args.binary),
                       "--expected-sha256", NATIVE["sha256"], "--output", str(directory),
                       "--label", "r53-final-" + label]
            with (args.output / (label + ".stdout")).open("xb") as out, \
                    (args.output / (label + ".stderr")).open("xb") as err:
                process = subprocess.run(command, stdout=out, stderr=err, timeout=600)
            report = json.loads((directory / "report.json").read_text())
            passed = (process.returncode == 0 and report["status"] == "PASS"
                      and report["passed"] == report["total"] == expected
                      and report["native"] == NATIVE and report["all_inputs_unchanged"])
            runs.append({"name": label, "status": "PASS" if passed else "FAIL",
                         "command": command, "exit_code": process.returncode,
                         "passed": report["passed"], "total": report["total"],
                         "frame_pairs": report["frames"]})
    unchanged = all(identity((args.assembly / p).read_bytes()) == pin for p, pin in files.items())
    result = {"schema": "heptatorch.canonical-adam-qualification.r53.v1",
              "status": "PASS" if unchanged and all(r["status"] == "PASS" for r in runs) else "FAIL",
              "runs": runs, "native": NATIVE, "all110_inputs_unchanged": unchanged,
              "passed": sum(r["passed"] for r in runs), "total": sum(r["total"] for r in runs),
              "frame_pairs": sum(r["frame_pairs"] for r in runs),
              "full_optimizer_contract_qualified": False, "whole_pytorch_rewrite_complete": False}
    (args.output / "QUALIFICATION.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, sort_keys=True))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
