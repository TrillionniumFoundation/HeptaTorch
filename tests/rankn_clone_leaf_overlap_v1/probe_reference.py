#!/usr/bin/env python3
"""Capture literal fixed-Torch overlapping-leaf clone and backward behavior."""
import argparse
import fcntl
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def need(value, message):
    if not value:
        raise ValueError(message)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")


def resources(output):
    value = dict(output_free_bytes=shutil.disk_usage(output).free)
    need(value["output_free_bytes"] >= 512 * (1 << 20), "actual output filesystem 512 MiB reserve")
    return value


def sources(old):
    result = old.inventory()
    for name in ("probe_reference.py", "probe_inputs.py"):
        path = HERE / name
        result[str(path.relative_to(ROOT))] = sha(path.read_bytes())
    return result


def child(output):
    need(sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__, "actual isolated -I -B")
    before_resources = resources(output)
    old = load(ROOT / "tests/rankn_clone_autograd_v1/reference.py", "overlap_complete_original_reference")
    cases = load(HERE / "probe_inputs.py", "overlap_fixed_probe_inputs")
    custody = load(ROOT / "tests/rankn_expand_v1/reference.py", "overlap_complete_original_tensor_capture")
    pin = load(ROOT / "tests/rankn_float_unary_v1/reference_identity.py", "overlap_fixed_actual_Torch")
    pins, rows = sources(old), cases.cases()
    for name, wanted in pins.items():
        raw = (ROOT / name).read_bytes()
        need(sha(raw) == wanted, "whole original producer: " + name)
        target = output / "producer" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    save(output / "recipes.json", rows)
    completed = []
    with (ROOT / "build/strict-oracle.lock").open("a+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        import torch
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        fixed = dict(members={name: dict(bytes=n, sha256=h) for name, (n, h) in pin.MEMBERS.items()})
        loaded_before = pin.loaded_members(torch, fixed)
        (output / "maps-before.txt").write_bytes(Path("/proc/self/maps").read_bytes())
        with (output / "observations.jsonl.gz").open("xb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as stream:
            for row in rows:
                actual = old.observe(torch, custody, cases, row)
                need(all(step["status"] == "success" for step in actual["backward"]), "literal actual backward success")
                stream.write(cases.canonical(actual) + b"\n")
                completed.append(actual)
                resources(output)
        loaded_after = pin.loaded_members(torch, fixed)
        (output / "maps-after.txt").write_bytes(Path("/proc/self/maps").read_bytes())
    need(loaded_before == loaded_after and pins == sources(old), "complete actual loaded members and sources unchanged")
    report = dict(schema="heptatorch.clone-leaf-overlap.probe-reference.v1",
        status="PASS_ACTUAL_PINNED_TORCH_PREIMPLEMENTATION_PROBE", cases=len(rows),
        calls=sum(row["calls"] for row in completed), clone_calls=len(rows), backward_calls=4 * len(rows),
        cases_sha256=cases.digest(rows), observations_sha256=sha((output / "observations.jsonl.gz").read_bytes()),
        source_files=pins, torch_version=str(torch.__version__), torch_git=torch.version.git_version,
        cpu_capability=torch.backends.cpu.get_cpu_capability(), threads=torch.get_num_threads(),
        interop_threads=torch.get_num_interop_threads(), interpreter=str(Path(sys.executable).resolve()),
        loaded_members_before=loaded_before, loaded_members_after=loaded_after,
        before_resources=before_resources, final_resources=resources(output),
        actual_Torch_executed=True, native_executed=False, native_qualification=False,
        full_wheel_and_installation_custody=False, entire_original_observe_function_reused=True)
    save(output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "cases", "calls", "clone_calls", "backward_calls")}), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--python", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--child", action="store_true")
    args = parser.parse_args()
    output = args.output.absolute()
    if args.child:
        need(args.python is None and output.is_dir(), "one supervised actual collector")
        try:
            child(output)
        except BaseException:
            save(output / "failure.json", dict(status="FAIL_ACTUAL_PROBE_ATTEMPT_PRESERVED", traceback=traceback.format_exc()))
            raise
        return
    need(args.python is not None, "explicit existing pinned virtual-environment entrypoint")
    output.mkdir(parents=True, exist_ok=False)
    save(output / "preflight.json", resources(output))
    temporary = output / "tmp"
    temporary.mkdir()
    environment = dict(os.environ, TMPDIR=str(temporary), ATEN_CPU_CAPABILITY="avx2", MKL_CBWR="COMPATIBLE",
                       OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    environment.pop("MKL_ENABLE_INSTRUCTIONS", None)
    argv = [str(args.python.absolute()), "-I", "-B", str(Path(__file__).resolve()), "--child", "--output", str(output)]
    started = time.monotonic()
    timed_out = False
    with (output / "process.stdout").open("xb") as stdout, (output / "process.stderr").open("xb") as stderr:
        try:
            process = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                                     env=environment, check=False, timeout=120)
            code = process.returncode
        except subprocess.TimeoutExpired:
            timed_out, code = True, None
    streams = {name: (output / ("process." + name)).read_bytes() for name in ("stdout", "stderr")}
    record = dict(argv=argv, exit_code=code, timed_out=timed_out, stdout_EOF=not timed_out, stderr_EOF=not timed_out,
                  elapsed_seconds=time.monotonic() - started, collector_sha256=sha(Path(__file__).read_bytes()),
                  environment={name: environment.get(name) for name in ("TMPDIR", "ATEN_CPU_CAPABILITY", "MKL_CBWR",
                      "MKL_ENABLE_INSTRUCTIONS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS")})
    for name, raw in streams.items():
        record.update({name + "_bytes": len(raw), name + "_sha256": sha(raw)})
    save(output / "process.json", record)
    need(code == 0 and not streams["stderr"], "complete probe exit and stderr preserved")
    resources(output)
    need(sum(path.stat().st_size for path in output.rglob("*") if path.is_file()) <= 8 * (1 << 20),
         "small actual reference output remains within eight MiB")
    print(streams["stdout"].decode(), end="")


if __name__ == "__main__":
    main()
