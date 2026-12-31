#!/usr/bin/env python3
"""Bound the complete additional 244 logical_not calls without sampling."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MIB = 1 << 20
CAP = 12 * MIB
FLOOR = 384 * MIB
MEMORY_FLOOR = 2 << 30


def file_identity(path):
    raw = Path(path).read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def inputs():
    lock = json.loads((HERE / "inputs-lock.json").read_text())
    paths = set(HERE.glob("*.py")) | {HERE / "inputs-lock.json", HERE / "producer-derivations.json"}
    paths.update(ROOT / name for name in lock["inherited_sources"])
    return {str(path): file_identity(path) for path in sorted(paths)}


def resource(output, process):
    allocated, size, files = 0, 0, 0
    for root in (output, process):
        if root.exists():
            for parent, _, names in os.walk(root):
                for name in names:
                    item = Path(parent) / name
                    info = item.lstat()
                    if not item.is_file() or item.is_symlink():
                        raise ValueError("only regular task output files")
                    allocated += info.st_blocks * 512
                    size += info.st_size
                    files += 1
    memory = next(int(line.split()[1]) * 1024 for line in Path("/proc/meminfo").read_text().splitlines()
                  if line.startswith("MemAvailable:"))
    return dict(files=files, bytes=size, allocated_bytes=allocated,
                free_bytes=shutil.disk_usage(output.parent).free,
                memory_available_bytes=memory)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--python", type=Path, required=True)
    parser.add_argument("--wheel", type=Path, required=True)
    parser.add_argument("--pip-install", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--process-output", type=Path, required=True)
    parser.add_argument("--timeout", type=int, default=600)
    args = parser.parse_args()
    output, process_root = args.output.absolute(), args.process_output.absolute()
    if output.exists() or process_root.exists() or output.parent != process_root.parent or args.timeout <= 0:
        parser.error("two fresh sibling output directories and a positive timeout are required")
    declared = json.loads((HERE / "REFERENCE_ENVIRONMENT.json").read_bytes())
    if (str(args.python.absolute()), str(args.wheel.absolute()), str(args.pip_install.absolute())) != tuple(declared[k]["path"] for k in ("python", "wheel", "pip_install")):
        raise ValueError("all three explicit fixed environment launch paths")
    process_root.mkdir(parents=True, exist_ok=False)
    source_inputs = inputs()
    preflight = resource(output, process_root)
    preflight.update(cap_bytes=CAP, free_floor_bytes=FLOOR, startup_free_required_bytes=FLOOR+CAP,
                     memory_floor_bytes=MEMORY_FLOOR, source_inputs=source_inputs,
                     reference_calls=244, reference_cases=244, sampling=False)
    (process_root / "preflight.json").write_text(json.dumps(preflight, sort_keys=True, indent=2) + "\n")
    if preflight["free_bytes"] < FLOOR+CAP or preflight["memory_available_bytes"] < MEMORY_FLOOR:
        raise RuntimeError("actual output filesystem or memory guard refused before starting Torch")
    argv = [sys.executable, "-I", "-S", "-B", str(HERE / "collect_reference.py"),
            "--python", str(args.python.absolute()), "--output", str(output),
            "--timeout", str(args.timeout)]
    (process_root / "supervisor.py").write_bytes(Path(__file__).read_bytes())
    started, violations = time.monotonic(), []
    with (process_root / "stdout").open("xb") as stdout, (process_root / "stderr").open("xb") as stderr:
        child = subprocess.Popen(argv, stdout=stdout, stderr=stderr, start_new_session=True)
        with (process_root / "resources.jsonl").open("x") as observations:
            while True:
                state = resource(output, process_root)
                state["elapsed_seconds"] = time.monotonic() - started
                observations.write(json.dumps(state, sort_keys=True) + "\n")
                observations.flush()
                if state["allocated_bytes"] > CAP:
                    violations.append("task output exceeded 12 MiB")
                if state["free_bytes"] < FLOOR:
                    violations.append("actual output filesystem below 384 MiB reserve")
                if state["memory_available_bytes"] < MEMORY_FLOOR:
                    violations.append("MemAvailable below 2 GiB")
                if state["elapsed_seconds"] > args.timeout + 10:
                    violations.append("outer timeout")
                if violations:
                    os.killpg(child.pid, signal.SIGTERM)
                    try:
                        child.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        os.killpg(child.pid, signal.SIGKILL)
                        child.wait()
                    break
                if child.poll() is not None:
                    break
                time.sleep(0.5)
    after_inputs = inputs()
    if after_inputs != source_inputs:
        violations.append("complete source input changed")
    final = resource(output, process_root)
    record = dict(status="PASS_BOUNDED_ACTUAL_REFERENCE" if child.returncode == 0 and not violations else "FAIL_BOUNDED_ACTUAL_REFERENCE",
                  argv=argv, exit_code=child.returncode, violations=violations,
                  elapsed_seconds=time.monotonic()-started, complete_sources_unchanged=after_inputs == source_inputs,
                  stdout=file_identity(process_root / "stdout"), stderr=file_identity(process_root / "stderr"),
                  stdout_EOF=not violations, stderr_EOF=not violations, final=final,
                  cap_bytes=CAP, free_floor_bytes=FLOOR, memory_floor_bytes=MEMORY_FLOOR,
                  cases=244, calls=244, native_executed=False)
    (process_root / "process.json").write_text(json.dumps(record, sort_keys=True, indent=2) + "\n")
    print(json.dumps(record, sort_keys=True))
    if record["status"] != "PASS_BOUNDED_ACTUAL_REFERENCE":
        raise RuntimeError("full reference attempt failed; every stream and partial capture retained")


if __name__ == "__main__":
    main()
