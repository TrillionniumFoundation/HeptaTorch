#!/usr/bin/env python3
"""Capture the exact isolated reference process, streams, EOF, and source pins."""
import argparse
import hashlib
import importlib.util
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
    parser.add_argument("--wheel", type=Path, required=True)
    parser.add_argument("--lock", type=Path, required=True)
    args = parser.parse_args()
    own = Path(__file__).resolve().parent
    spec = importlib.util.spec_from_file_location("rankn_views_capture_identity", own / "reference_identity.py")
    pin = importlib.util.module_from_spec(spec)
    exec(compile((own / "reference_identity.py").read_bytes(), str(own / "reference_identity.py"), "exec"), pin.__dict__)
    before = pin.source_identities()
    pin.load_cases()
    output = args.output.resolve()
    if output.exists():
        raise FileExistsError(output)
    command = [str(args.python.absolute()), "-I", "-B", str(own / "reference.py"),
               "--output", str(output), "--wheel", str(args.wheel.resolve(strict=True)),
               "--lock", str(args.lock.resolve(strict=True))]
    started = time.time()
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    stdout, stderr = process.communicate()
    after = pin.source_identities()
    output.mkdir(parents=True, exist_ok=True)
    (output / "process.stdout").write_bytes(stdout)
    (output / "process.stderr").write_bytes(stderr)
    record = dict(command=command, host=platform.node(), cwd=str(Path.cwd()),
                  started_epoch=started, ended_epoch=time.time(), exit_code=process.returncode,
                  wrapper_process_id=__import__("os").getpid(), child_process_id=process.pid,
                  stdout_bytes=len(stdout), stderr_bytes=len(stderr),
                  stdout_sha256=hashlib.sha256(stdout).hexdigest(), stderr_sha256=hashlib.sha256(stderr).hexdigest(),
                  stdout_EOF=True, stderr_EOF=True, source_files_before=before, source_files_after=after)
    (output / "process.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")
    pin.need(before == after, "reference producer changed during captured child")
    if process.returncode or stderr:
        sys.stdout.buffer.write(stdout)
        sys.stderr.buffer.write(stderr)
        raise RuntimeError("reference failed; exact child streams and exit code preserved")
    report = json.loads((output / "report.json").read_text())
    pin.need(report["status"] == "PASS_DIRECT_RANKN_FLOAT_UNARY_PINNED_TORCH_REFERENCE", "reference status")
    pin.need(report["cases"] == 570 and report["calls"] == 1710 and report["cases_sha256"] == pin.POPULATION_SHA,
             "reference population incomplete")
    pin.need(report["process_id"] == process.pid, "report process identity differs from actual child")
    pin.need(report["source_files_before"] == before and report["source_files_after"] == after,
             "child source identities differ from wrapper")
    pin.need(json.loads(stdout.splitlines()[-1]) == report, "child stdout/report mismatch")
    pin.need(pin.file_identity(output / "observations.jsonl.gz")["sha256"] == report["observations_sha256"],
             "observation archive differs from report")
    print(json.dumps(dict(status="PASS_REFERENCE_PROCESS_CAPTURE", reference=report, process=record), sort_keys=True))


if __name__ == "__main__":
    main()
