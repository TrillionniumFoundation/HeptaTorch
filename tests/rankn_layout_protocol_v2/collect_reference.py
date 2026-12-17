#!/usr/bin/env python3
"""Capture the unchanged complete-wheel layout collector's real process streams."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "tests/rankn_strided_chained_layout_v1/reference.py"
SOURCE_SHA = "cfa8ef85617d45559f27f341ce5c89b40dedb6471fe9458c165a51c601e9c7bc"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("python", "wheel", "lock", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--timeout", type=int, default=1200)
    args = parser.parse_args()
    if args.timeout <= 0 or args.output.exists():
        parser.error("positive timeout and new output directory required")
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != SOURCE_SHA:
        raise ValueError("entire original actual layout collector")
    output = args.output.absolute()
    argv = [str(args.python.absolute()), "-I", "-B", str(SOURCE), "--output", str(output),
            "--wheel", str(args.wheel.resolve(strict=True)), "--lock", str(args.lock.resolve(strict=True))]
    started, timed_out = time.monotonic(), False
    try:
        process = subprocess.run(argv, stdin=subprocess.DEVNULL, capture_output=True, timeout=args.timeout, check=False)
        stdout, stderr, status = process.stdout, process.stderr, process.returncode
    except subprocess.TimeoutExpired as error:
        stdout, stderr, status = error.stdout or b"", error.stderr or b"", None
        timed_out = True
    output.mkdir(parents=True, exist_ok=True)
    record = dict(argv=argv, exit_code=status, timed_out=timed_out, stdout_EOF=not timed_out,
                  stderr_EOF=not timed_out, elapsed_seconds=time.monotonic() - started,
                  collector_sha256=SOURCE_SHA, capture_wrapper_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    for name, raw in (("stdout", stdout), ("stderr", stderr)):
        (output / ("process." + name)).write_bytes(raw)
        record[name + "_bytes"], record[name + "_sha256"] = len(raw), hashlib.sha256(raw).hexdigest()
    (output / "process.json").write_text(json.dumps(record, sort_keys=True, indent=2) + "\n")
    if status != 0 or stderr or hashlib.sha256(SOURCE.read_bytes()).hexdigest() != SOURCE_SHA:
        sys.stderr.buffer.write(stderr)
        raise RuntimeError("actual layout reference process failed; original streams retained")
    report = json.loads((output / "report.json").read_bytes())
    terminal = json.loads(stdout.splitlines()[-1])
    if report["status"] != "PASS_ACTUAL_PINNED_TORCH_STRIDED_CHAINED_LAYOUT_REFERENCE" or any(
            report[key] != value for key, value in terminal.items()):
        raise ValueError("actual terminal and complete original reference report disagree")
    print(json.dumps(dict(terminal, process_capture="PASS_COMPLETE_PROCESS_CAPTURE"), sort_keys=True))


if __name__ == "__main__":
    main()
