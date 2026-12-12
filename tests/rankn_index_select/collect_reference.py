#!/usr/bin/env python3
"""Run the independent Torch collector with preserved exit, stdout and stderr."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
import time


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--python", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--lock", type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    if output.exists():
        raise FileExistsError(output)
    source = Path(__file__).with_name("reference.py").resolve()
    command = [str(args.python.absolute()), "-I", "-B", str(source), "--output", str(output)]
    if args.lock:
        command += ["--lock", str(args.lock)]
    started = time.time()
    process = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    output.mkdir(parents=True, exist_ok=True)
    (output / "process.stdout").write_bytes(process.stdout)
    (output / "process.stderr").write_bytes(process.stderr)
    record = dict(command=command, host=platform.node(), cwd=str(Path.cwd()), started_epoch=started,
                  ended_epoch=time.time(), exit_code=process.returncode,
                  stdout_bytes=len(process.stdout), stderr_bytes=len(process.stderr),
                  stdout_sha256=hashlib.sha256(process.stdout).hexdigest(),
                  stderr_sha256=hashlib.sha256(process.stderr).hexdigest(),
                  stdout_EOF=True, stderr_EOF=True,
                  collector_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (output / "process.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
    if process.returncode or process.stderr:
        sys.stderr.buffer.write(process.stderr)
        raise RuntimeError("reference failed; original process streams preserved")
    report = json.loads((output / "report.json").read_text())
    assert report["status"] == "PASS_RANKN_INDEX_SELECT_PINNED_TORCH_REFERENCE"
    assert json.loads(process.stdout.splitlines()[-1]) == report
    print(json.dumps(dict(status="PASS_REFERENCE_PROCESS_CAPTURE", reference=report, process=record), sort_keys=True))


if __name__ == "__main__":
    main()
