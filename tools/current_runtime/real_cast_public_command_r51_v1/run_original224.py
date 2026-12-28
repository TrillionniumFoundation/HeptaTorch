#!/usr/bin/env python3
"""Run the fixed 224-case original reference selection on an actual cold image."""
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

REPO = Path(__file__).resolve().parents[3]
RUNNER = REPO / "tests/frozen_cast_r50.py"
SELECTION = REPO / "tools/current_runtime/real_source_low_cast_r47_v1/ORIGINAL224_SELECTION.json"
PINS = {
    RUNNER: (15099, "395d84c934059d8ec01dac8e214871115c54de7a1f07db2acecccac25814122f"),
    SELECTION: (92327, "87626d10fbdea998d19eba5bc3aa84ecb2c3e322c7a138b4b41158e04d9db197"),
}


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("basis", "assembly", "build", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--client", choices=("matching", "canonical"), required=True)
    args = parser.parse_args()
    inputs = {}
    for path, expected in PINS.items():
        raw = path.read_bytes()
        assert (len(raw), hashlib.sha256(raw).hexdigest()) == expected, str(path)
        inputs[str(path.relative_to(REPO))] = pin(raw)
    selected = json.loads(SELECTION.read_text())["case_ids"]
    assert len(selected) == len(set(selected)) == 224 and selected == sorted(selected)
    output = args.output.resolve()
    control = output.with_name(output.name + "-execution")
    assert not output.exists() and not control.exists(), "fresh result and control paths required"
    control.mkdir(parents=True)
    command = [sys.executable, "-I", "-S", "-B", str(RUNNER)]
    for name in ("basis", "assembly", "build"):
        command += ["--" + name, str(getattr(args, name).resolve())]
    command += ["--population", "all3043", "--client", args.client, "--output", str(output)]
    for case in selected:
        command += ["--case", str(case)]
    request = {"schema": "heptatorch.original224.execution.v1", "command": command,
               "case_ids": selected, "inputs": inputs, "environment": {},
               "wall_limit_seconds": 7200, "address_space_limit_bytes": 4294967296,
               "whole_owner_wire_qualification": False,
               "original_cgroup_qualification": False}
    save(control / "REQUEST.json", request)

    def limits():
        resource.setrlimit(resource.RLIMIT_AS, (4294967296, 4294967296))

    started = time.monotonic()
    timed_out = False
    with (control / "stdout.log").open("xb") as out, (control / "stderr.log").open("xb") as err:
        child = subprocess.Popen(command, cwd=REPO, env={}, stdin=subprocess.DEVNULL,
                                 stdout=out, stderr=err, start_new_session=True, preexec_fn=limits)
        try:
            child.wait(timeout=7200)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(child.pid, signal.SIGKILL)
            child.wait()
    result = {**request, "elapsed_seconds": time.monotonic() - started,
              "exit_code": child.returncode, "timed_out": timed_out}
    for name in ("stdout.log", "stderr.log"):
        result[name] = pin((control / name).read_bytes())
    if (output / "RESULT.json").is_file():
        raw = (output / "RESULT.json").read_bytes()
        observed = json.loads(raw)
        assert observed["case_ids"] == selected, "complete ordered fixed selection required"
        result["result"] = pin(raw)
        result["status"] = observed["status"]
        result["counts"] = observed["counts"]
    save(control / "PROCESS.json", result)
    print(json.dumps({k: result.get(k) for k in ("status", "counts", "elapsed_seconds", "exit_code", "timed_out")}))
    return child.returncode if not timed_out else 124


if __name__ == "__main__":
    raise SystemExit(main())
