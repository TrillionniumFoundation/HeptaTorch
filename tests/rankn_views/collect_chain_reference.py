#!/usr/bin/env python3
"""Preserve the isolated view-chain oracle's actual streams, PID, exit and EOF."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time


def main():
    parser = argparse.ArgumentParser()
    for name in ("python", "output", "wheel", "lock"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    own = Path(__file__).resolve().parent
    spec = importlib.util.spec_from_file_location("captured_view_chain", own / "chain_reference.py")
    chain = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(chain)
    pin = chain.load(own / "reference_identity.py", "captured_chain_pins")
    before = chain.sources(pin)
    output = args.output.resolve()
    if output.exists():
        raise FileExistsError(output)
    command = [str(args.python.absolute()), "-I", "-B", str(own / "chain_reference.py"),
               "--output", str(output), "--wheel", str(args.wheel.resolve(strict=True)),
               "--lock", str(args.lock.resolve(strict=True))]
    started = time.time()
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    stdout, stderr = process.communicate()
    after = chain.sources(pin)
    output.mkdir(parents=True, exist_ok=True)
    (output / "process.stdout").write_bytes(stdout)
    (output / "process.stderr").write_bytes(stderr)
    record = dict(command=command, host=platform.node(), cwd=str(Path.cwd()),
                  started_epoch=started, ended_epoch=time.time(), exit_code=process.returncode,
                  wrapper_process_id=os.getpid(), child_process_id=process.pid,
                  stdout_bytes=len(stdout), stderr_bytes=len(stderr),
                  stdout_sha256=hashlib.sha256(stdout).hexdigest(), stderr_sha256=hashlib.sha256(stderr).hexdigest(),
                  stdout_EOF=True, stderr_EOF=True, source_files_before=before, source_files_after=after)
    (output / "process.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
    pin.need(before == after, "chain sources changed during actual process")
    if process.returncode or stderr:
        sys.stdout.buffer.write(stdout)
        sys.stderr.buffer.write(stderr)
        raise RuntimeError("view-chain reference failed; original streams and exit code preserved")
    report = json.loads((output / "report.json").read_text())
    pin.need(report["status"] == "PASS_RANKN_VIEWS_CHAIN_PINNED_TORCH_REFERENCE"
             and report["cases"] == 208 and report["cases_sha256"] == chain.POPULATION_SHA, "chain reference status/population")
    pin.need(report["process_id"] == process.pid and report["source_files_before"] == before
             and report["source_files_after"] == after, "actual child PID and source identity binding")
    pin.need(json.loads(stdout.splitlines()[-1]) == report, "actual stdout/reference report equality")
    pin.need(pin.file_identity(output / "observations.jsonl.gz") == report["observations"], "complete chain observations identity")
    print(json.dumps(dict(status="PASS_REFERENCE_PROCESS_CAPTURE", reference=report, process=record), sort_keys=True))


if __name__ == "__main__":
    main()
