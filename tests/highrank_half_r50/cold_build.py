#!/usr/bin/env python3
"""Run the unchanged cold builder under the existing 600s / 4GiB envelope."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import time

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assembly", type=Path, required=True)
    parser.add_argument("--compiler", type=Path, required=True)
    parser.add_argument("--linker", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    base = args.assembly.resolve(strict=True) / "source82"
    output = args.output.absolute()
    if output.exists():
        raise ValueError("fresh native output required")
    control = Path(str(output) + "-control")
    control.mkdir(parents=True, exist_ok=False)
    command = [sys.executable, "-I", "-S", "-B", str(base / "tools/current_runtime/build.py"),
               "--source-root", str(base / "tools/current_runtime/source"),
               "--manifest", str(base / "tools/current_runtime/source/manifest.json"),
               "--compiler", str(args.compiler.resolve(strict=True)),
               "--linker", str(args.linker.resolve(strict=True)), "--output", str(output)]
    request = {"command": command, "cwd": str(Path.cwd()), "environment": {},
               "wall_limit_seconds": 600, "address_space_limit_bytes": 4294967296,
               "output_fresh": True, "original_cgroup_owner_qualification": False}
    (control / "REQUEST.json").write_text(json.dumps(request, indent=2, sort_keys=True) + "\n")
    started = time.monotonic()
    result = dict(request)
    with (control / "stdout.log").open("wb") as stdout, (control / "stderr.log").open("wb") as stderr:
        process = subprocess.Popen(
            command, cwd=Path.cwd(), env={}, stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
            preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_AS, (4294967296, 4294967296)),
            start_new_session=True)
        try:
            result["exit_code"] = process.wait(timeout=600)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            result.update(exit_code=process.wait(), timed_out=True)
    result.update(elapsed_seconds=time.monotonic() - started,
                  maximum_rss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
    for name in ("stdout.log", "stderr.log"):
        raw = (control / name).read_bytes()
        result[name] = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
    (control / "LOCAL_EXECUTION.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, sort_keys=True), flush=True)
    print((control / "stdout.log").read_text()[-5000:], flush=True)
    print((control / "stderr.log").read_text()[-2000:], flush=True)
    return 0 if result["exit_code"] == 0 else 1

if __name__ == "__main__":
    raise SystemExit(main())

