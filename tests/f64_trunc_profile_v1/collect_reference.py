#!/usr/bin/env python3
"""Capture the complete actual profile collector process and untouched outputs."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--python", type=Path, required=True)
    parser.add_argument("--suite", choices=["rounding", "legacy", "join"], required=True)
    parser.add_argument("--profile", choices=["compatible-preserve"], required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--timeout", type=int, default=600)
    args = parser.parse_args()
    if args.timeout <= 0 or args.output.exists():
        parser.error("positive timeout and fresh output directory required")
    output = args.output.absolute()
    source = Path(__file__).with_name("reference.py").resolve()
    argv = [str(args.python.absolute()), "-I", "-B", str(source), "--suite", args.suite,
            "--profile", args.profile, "--output", str(output)]
    started, timed_out = time.monotonic(), False
    try:
        process = subprocess.run(argv, capture_output=True, timeout=args.timeout)
        stdout, stderr, status = process.stdout, process.stderr, process.returncode
    except subprocess.TimeoutExpired as error:
        stdout, stderr, status = error.stdout or b"", error.stderr or b"", None
        timed_out = True
    output.mkdir(parents=True, exist_ok=True)
    (output / "process.stdout").write_bytes(stdout)
    (output / "process.stderr").write_bytes(stderr)
    record = dict(argv=argv, exit_code=status, timed_out=timed_out,
        stdout_EOF=not timed_out, stderr_EOF=not timed_out, stdout_bytes=len(stdout), stderr_bytes=len(stderr),
        stdout_sha256=hashlib.sha256(stdout).hexdigest(), stderr_sha256=hashlib.sha256(stderr).hexdigest(),
        collector_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), elapsed_seconds=time.monotonic()-started)
    (output / "process.json").write_text(json.dumps(record, sort_keys=True, indent=2) + "\n")
    if status != 0 or stderr:
        sys.stderr.buffer.write(stderr)
        raise RuntimeError("profile reference failed; complete process streams retained")
    report = json.loads((output / "report.json").read_bytes())
    profile = json.loads((output / "profile.json").read_bytes())
    terminal = json.loads(stdout.splitlines()[-1])
    if report["status"] != "PASS_ACTUAL_PINNED_TORCH_REFERENCE" or any(report[key] != value for key,value in terminal.items()):
        raise ValueError("unchanged reference terminal differs from its complete report")
    if profile["profile"] != args.profile or profile["suite"] != args.suite or profile["status"] != "PASS_EXPLICIT_PROFILE_REFERENCE":
        raise ValueError("explicit profile evidence mismatch")
    print(json.dumps(dict(terminal, profile=args.profile, suite=args.suite, capture_status="PASS_REFERENCE_PROCESS_CAPTURE"), sort_keys=True))


if __name__ == "__main__":
    main()
