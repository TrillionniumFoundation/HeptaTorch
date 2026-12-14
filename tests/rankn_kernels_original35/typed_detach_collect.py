#!/usr/bin/env python3
"""Capture the actual isolated detach reference's streams, exit, source pins and PID."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import subprocess
import time


def main():
    parser = argparse.ArgumentParser()
    for name in ("python", "output", "wheel", "lock"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    own = Path(__file__).resolve().parent
    spec = importlib.util.spec_from_file_location("typed_detach_capture_reference", own / "typed_detach_reference.py")
    producer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(producer)
    pin = producer.identity_helper()
    before = producer.source_identities(pin)
    output = args.output.resolve()
    if output.exists():
        raise FileExistsError(output)
    command = [str(args.python.absolute()), "-I", "-B", str(own / "typed_detach_reference.py"),
               "--output", str(output), "--wheel", str(args.wheel.resolve(strict=True)),
               "--lock", str(args.lock.resolve(strict=True))]
    started = time.time()
    child = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    stdout, stderr = child.communicate()
    after = producer.source_identities(pin)
    output.mkdir(parents=True, exist_ok=True)
    (output / "process.stdout").write_bytes(stdout)
    (output / "process.stderr").write_bytes(stderr)
    record = dict(command=command, host=platform.node(), cwd=str(Path.cwd()),
                  started_epoch=started, ended_epoch=time.time(), exit_code=child.returncode,
                  wrapper_process_id=os.getpid(), child_process_id=child.pid,
                  stdout_bytes=len(stdout), stderr_bytes=len(stderr),
                  stdout_sha256=hashlib.sha256(stdout).hexdigest(), stderr_sha256=hashlib.sha256(stderr).hexdigest(),
                  stdout_EOF=True, stderr_EOF=True, source_files_before=before, source_files_after=after)
    (output / "process.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
    pin.need(before == after, "producer changed during actual reference process")
    pin.need(child.returncode == 0 and not stderr, "actual reference failed; full streams and exit are preserved")
    report = json.loads((output / "report.json").read_text())
    pin.need(report["status"] == "PASS_TYPED_DETACH_PINNED_TORCH_REFERENCE" and report["cases"] == 3,
             "complete actual old three-label reference")
    pin.need(report["source_files_before"] == before and report["source_files_after"] == after
             and report["process_id"] == child.pid, "actual child/source identity binding")
    pin.need(json.loads(stdout.splitlines()[-1]) == report, "actual last stdout equals report")
    pin.need(pin.file_identity(output / "observations.jsonl.gz") == report["observations"], "all actual observations bound")
    print(json.dumps(dict(status="PASS_TYPED_DETACH_REFERENCE_PROCESS_CAPTURE", reference=report, process=record), sort_keys=True))


if __name__ == "__main__":
    main()
