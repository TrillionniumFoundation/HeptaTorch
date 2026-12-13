#!/usr/bin/env python3
"""Retain the actual private-Torch process argv, exit and both full streams."""
import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gather_view_collector_common", HERE / "common.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    c.need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode, "isolated source-only supervisor")
    before = c.inventory()
    args.output.mkdir(parents=True, exist_ok=False)
    argv = [str(c.PYTHON), "-I", "-B", str(HERE / "reference.py"), "--output", str(args.output / "reference")]
    start = time.time_ns()
    with (args.output / "process.stdout").open("xb") as stdout, (args.output / "process.stderr").open("xb") as stderr:
        child = subprocess.Popen(argv, cwd=c.ROOT, stdout=stdout, stderr=stderr, stdin=subprocess.DEVNULL)
        code = child.wait()
    process = dict(argv=argv, cwd=str(c.ROOT), pid=child.pid, exit_code=code, start_unix_ns=start,
                   end_unix_ns=time.time_ns(), stdin="DEVNULL", stdout_eof=True, stderr_eof=True,
                   stdout=c.file_identity(args.output / "process.stdout"),
                   stderr=c.file_identity(args.output / "process.stderr"), sources=before)
    c.save(args.output / "process.json", process)
    c.need(before == c.inventory(), "unchanged complete collector source")
    c.need(code == 0 and process["stderr"]["bytes"] == 0, ("actual Torch child exit", code))
    report = json.loads(c.read(args.output / "reference/report.json"))
    c.need(report["process_id"] == child.pid and report["argv"] == argv[3:]
           and report["executable"] == argv[0] and report["cases"] == 1312
           and report["status"] == "PASS_GENUINE_VIEW_GATHER_FIXED_TORCH", "exact actual child report binding")
    print(json.dumps(dict(status="PASS_GENUINE_VIEW_GATHER_REFERENCE_PROCESS", pid=child.pid,
               report_sha256=c.sha(c.read(args.output / "reference/report.json")))), flush=True)


if __name__ == "__main__":
    main()
