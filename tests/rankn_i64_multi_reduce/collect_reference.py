#!/usr/bin/env python3
"""Capture a real pinned Torch process, its streams and transfer provenance."""
import argparse
import fcntl
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
import time


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--python", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--lock", type=Path, required=True)
    args = parser.parse_args()
    lock = args.lock.open("a")
    try:
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print(json.dumps(dict(status="ORACLE_LOCK_BUSY", lock=str(args.lock)),sort_keys=True))
        return 75
    output = args.output.resolve()
    if output.exists():
        raise FileExistsError(output)
    here = Path(__file__).resolve().parent
    command = [str(args.python.absolute()), "-I", "-B", str(here/"reference.py"),
               "--output", str(output)]
    started = time.time()
    process = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=600)
    output.mkdir(parents=True, exist_ok=True)
    (output/"process.stdout").write_bytes(process.stdout)
    (output/"process.stderr").write_bytes(process.stderr)
    receipt = dict(command=command, cwd=str(Path.cwd()), started_epoch=started,
                   ended_epoch=time.time(), exit_code=process.returncode,
                   stdout_bytes=len(process.stdout), stderr_bytes=len(process.stderr),
                   collector_sha256=sha(Path(__file__)))
    (output/"process.json").write_text(json.dumps(receipt, indent=2, sort_keys=True)+"\n")
    if process.returncode or process.stderr:
        sys.stderr.buffer.write(process.stderr)
        raise RuntimeError("reference failed; original process streams are preserved")
    report = json.loads((output/"report.json").read_text())
    if (report["status"] != "PASS_RANKN_I64_MULTI_PINNED_TORCH_REFERENCE"
            or json.loads(process.stdout.splitlines()[-1]) != report):
        raise RuntimeError("reference report disagrees with actual process stdout")
    provenance = dict(host=platform.node(), reference_path=str(output),
                      process_sha256=sha(output/"process.json"),
                      observations_sha256=sha(output/"observations.jsonl"),
                      collection="separate actual pinned Python process")
    (output/"provenance.json").write_text(json.dumps(provenance, indent=2, sort_keys=True)+"\n")
    print(json.dumps(dict(status="PASS_REFERENCE_PROCESS_CAPTURE", reference=report,
                         provenance=provenance),sort_keys=True))


if __name__ == "__main__":
    sys.exit(main())
