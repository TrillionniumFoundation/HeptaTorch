#!/usr/bin/env python3
"""Actual SOURCE process fixture. No HIA, Torch, network or native qualification."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time

PUBLIC = ("GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_REF", "GITHUB_WORKFLOW", "GITHUB_JOB",
          "GITHUB_SHA", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT", "GITHUB_WORKSPACE", "RUNNER_TEMP")
BASE = {"PATH": os.defpath, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}


def process():
    fields = Path("/proc/self/stat").read_text().rsplit(")", 1)[1].split()
    return {"pid": os.getpid(), "ppid": int(fields[1]), "process_group": int(fields[2]),
            "session": int(fields[3]), "start_ticks": int(fields[19])}


def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with path.open("xb") as stream:
        assert stream.write(raw) == len(raw)
        stream.flush()
        os.fsync(stream.fileno())
    assert path.read_bytes() == raw


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--mode", choices=("normal", "timeout", "orphan", "leaf"), required=True)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--leaf-exit", choices=("yes", "no"), default="no")
    args = parser.parse_args()
    assert sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    out = args.output
    assert out.is_absolute() and out.resolve(strict=True) == out and out.is_dir()
    if args.mode == "leaf":
        assert set(os.environ) == set(BASE) and all(os.environ[k] == v for k, v in BASE.items())
        value = {"schema": "heptatorch.r46-joint.source-leaf.v1", "process": process(),
                 "program": str(Path(__file__).resolve(strict=True)),
                 "interpreter": str(Path(sys.executable).resolve(strict=True)),
                 "argv": sys.argv, "cwd": str(Path.cwd()), "environment": BASE,
                 "native_execution": False}
        save(out / "leaf.json", value)
        print(json.dumps({"event": "leaf-ready", "pid": os.getpid()}, sort_keys=True), flush=True)
        if args.leaf_exit == "yes":
            time.sleep(1.5)
            return 0
        while True:
            time.sleep(60)
    assert set(os.environ) == set(BASE) | set(PUBLIC)
    assert all(os.environ[k] == v for k, v in BASE.items())
    public = {k: os.environ[k] for k in PUBLIC}
    assert all(type(v) is str and v and "\0" not in v for v in public.values())
    value = {"schema": "heptatorch.r46-joint.source-parent.v1", "process": process(),
             "program": str(Path(__file__).resolve(strict=True)),
             "interpreter": str(Path(sys.executable).resolve(strict=True)),
             "argv": sys.argv, "cwd": str(Path.cwd()),
             "environment": {**BASE, **public}, "native_execution": False}
    save(out / "parent.json", value)
    command = [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B",
               str(Path(__file__).resolve(strict=True)), "--mode", "leaf",
               "--output", str(out), "--leaf-exit", "yes" if args.mode == "normal" else "no"]
    child = subprocess.Popen(command, stdin=subprocess.DEVNULL, env=BASE, start_new_session=True)
    save(out / "child-launch.json", {"argv": command, "pid": child.pid,
         "parent_pid": os.getpid(), "separate_session_requested": True})
    print(json.dumps({"event": "parent-ready", "pid": os.getpid(), "leaf_pid": child.pid},
                     sort_keys=True), flush=True)
    if args.mode == "normal":
        code = child.wait(timeout=10)
        save(out / "parent-finish.json", {"leaf_exit_code": code, "complete_wait": True})
        assert code == 0
        return 0
    if args.mode == "orphan":
        time.sleep(1.5)
        return 0
    while True:
        time.sleep(60)


if __name__ == "__main__":
    raise SystemExit(main())
