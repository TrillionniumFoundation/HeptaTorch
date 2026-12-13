#!/usr/bin/env python3
"""Capture a fresh portable reference using the frozen division case collector.

The historical binary collector and its lock path remain unchanged. This entry has
its own exact source identity and requires an existing explicit local lock. Its
receipt never claims to resume the historical remote process.
"""
import argparse
import fcntl
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import stat
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
SOURCE_PINS = {'cases.py': '9a1ec07cee202dcdc661e4319471a75aa04bf1fce95fa8b4e6726e29746dc6d0', 'oracle.py': '38456e7ce678472964335a71fb529d2f5e4f8e0cd354e4c249048fcbe29cc988', 'reference.py': '76be804e08a90e5c0eb2d947d130be07e6da64c68b12a0a7f8dd58975a4c0451'}
POPULATION_SHA = "cc956b31d64a70788cfe25d0dd3f859a230439189ceb4e9c3041963c61cc1284"


def own_sources():
    return {name: {"sha256": hashlib.sha256((HERE / name).read_bytes()).hexdigest(),
                   "bytes": (HERE / name).stat().st_size} for name in SOURCE_PINS}


def external_identity():
    path = HERE.parent / "rankn_f64_binary_v1/reference_identity.py"
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != "9ea483e3cc88981aecce3d81c148932b766383308ee8d6c77284e753823a9949":
        raise ValueError("fixed official Torch identity reader changed")
    spec = importlib.util.spec_from_file_location("f64_division_official_identity", path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec"), value.__dict__)
    return value



def module(name):
    path = HERE / name
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE_PINS[name]:
        raise ValueError("frozen source changed: " + name)
    spec = importlib.util.spec_from_file_location("portable_f64_" + path.stem, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec"), value.__dict__)
    return value


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")


def child(args, pin):
    pin.need(sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize,
             "isolated reference without bytecode or optimized assertions")
    pin.need(sys.version_info[:2] == (3, 12) and platform.python_implementation() == "CPython"
             and sys.platform == "linux" and platform.machine() == "x86_64", "pinned Python/OS/architecture")
    args.output.mkdir(parents=True, exist_ok=False)
    completed, progress, started = 0, {}, time.monotonic()
    try:
        lock_stat = args.lock.lstat()
        pin.need(stat.S_ISREG(lock_stat.st_mode), "existing regular local oracle lock")
        with args.lock.open("rb") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            active = os.fstat(lock.fileno())
            pin.need((active.st_dev, active.st_ino) == (lock_stat.st_dev, lock_stat.st_ino), "same locked inode")
            lock_record = dict(path=str(args.lock), device=active.st_dev, inode=active.st_ino,
                               flock="LOCK_EX|LOCK_NB", held_before_torch_import=True)
            before_sources = own_sources()
            own_before = pin.file_identity(__file__)
            inputs = module("cases.py")
            rows = inputs.cases()
            pin.need(len(rows) == 588 and pin.digest(rows) == POPULATION_SHA,
                     "complete immutable source-compiled input population")
            producer = module("reference.py")
            wheel_before = pin.wheel_members(args.wheel)
            for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
                os.environ[key] = "1"
            os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
            import torch
            torch.set_num_threads(1)
            torch.set_num_interop_threads(1)
            package_before = pin.loaded_members(torch, wheel_before)
            maps_before = Path("/proc/self/maps").read_bytes()
            (args.output / "maps-before.txt").write_bytes(maps_before)
            pin.need(package_before["torch/lib/libtorch_cpu.so"]["path"].encode() in maps_before,
                     "actual pinned CPU library mapping")
            observations = args.output / "observations.jsonl.gz"
            with observations.open("xb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as stream:
                for number, sample in enumerate(rows):
                    row = producer.collect_case(torch, pin, inputs, sample, progress)
                    stream.write((json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n").encode())
                    completed = number + 1
                    if completed % 28 == 0:
                        print(json.dumps(dict(stage="actual-torch-f64-division", completed=completed,
                                              calls=completed)), flush=True)
            package_after = pin.loaded_members(torch, wheel_before)
            wheel_after = pin.wheel_members(args.wheel)
            sources_after, own_after = own_sources(), pin.file_identity(__file__)
            pin.need(completed == 588 and package_before == package_after and wheel_before == wheel_after
                     and before_sources == sources_after and own_before == own_after, "complete stable reference")
            maps_after = Path("/proc/self/maps").read_bytes()
            (args.output / "maps-after.txt").write_bytes(maps_after)
            pin.need(package_after["torch/lib/libtorch_cpu.so"]["path"].encode() in maps_after,
                     "pinned CPU library mapping retained")
            report = dict(schema="heptatorch.rankn-f64-division-local-reference.v1",
                          status="PASS_DIRECT_RANKN_F64_DIVISION_PINNED_TORCH_REFERENCE",
                          cases=completed, calls=completed, lifetime_cases=completed,
                          cases_sha256=POPULATION_SHA, observations=pin.file_identity(observations),
                          observations_sha256=pin.file_identity(observations)["sha256"],
                          source_files_before=before_sources, source_files_after=sources_after,
                          collector_source_before=own_before, collector_source_after=own_after,
                          package_files_before=package_before, package_files_after=package_after,
                          wheel_before=wheel_before, wheel_after=wheel_after, lock=lock_record,
                          package_identity_scope="pinned official wheel and three exact loaded members; not all installed dependencies",
                          torch_version=str(torch.__version__), torch_git=torch.version.git_version,
                          python_version=sys.version, executable=sys.executable, process_id=os.getpid(),
                          host=platform.node(), cpu_capability=torch.backends.cpu.get_cpu_capability(),
                          threads=torch.get_num_threads(), interop_threads=torch.get_num_interop_threads(),
                          maps_before_sha256=hashlib.sha256(maps_before).hexdigest(),
                          maps_after_sha256=hashlib.sha256(maps_after).hexdigest(),
                          reference_origin="fresh local process; historical ai395 request not resumed",
                          native_executed=False, full_pytorch_rewrite_complete=False,
                          elapsed_seconds=time.monotonic() - started)
            save(args.output / "report.json", report)
            print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException as error:
        save(args.output / "failure.json", dict(status="FAIL_PORTABLE_F64_REFERENCE", completed_cases=completed,
                                               progress=progress, exception_type=type(error).__name__,
                                               message=str(error), traceback=traceback.format_exc()))
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--python", type=Path)
    for name in ("output", "wheel", "lock"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--child", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    args.output = args.output.absolute()
    args.wheel, args.lock = args.wheel.resolve(strict=True), args.lock.absolute()
    pin = external_identity()
    pin.need(__debug__, "assertions enabled")
    if args.child:
        child(args, pin)
        return
    pin.need(args.python is not None and not args.output.exists(), "Python and fresh reference output required")
    before, own_before = own_sources(), pin.file_identity(__file__)
    command = [str(args.python.absolute()), "-I", "-B", str(Path(__file__).resolve()), "--child",
               "--output", str(args.output), "--wheel", str(args.wheel), "--lock", str(args.lock)]
    started = time.time()
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    stdout, stderr = process.communicate()
    after, own_after = own_sources(), pin.file_identity(__file__)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "process.stdout").write_bytes(stdout)
    (args.output / "process.stderr").write_bytes(stderr)
    record = dict(command=command, host=platform.node(), cwd=str(Path.cwd()), started_epoch=started,
                  ended_epoch=time.time(), exit_code=process.returncode, wrapper_process_id=os.getpid(),
                  child_process_id=process.pid, stdout_bytes=len(stdout), stderr_bytes=len(stderr),
                  stdout_sha256=hashlib.sha256(stdout).hexdigest(), stderr_sha256=hashlib.sha256(stderr).hexdigest(),
                  stdout_EOF=True, stderr_EOF=True, source_files_before=before, source_files_after=after,
                  collector_source_before=own_before, collector_source_after=own_after)
    save(args.output / "process.json", record)
    pin.need(before == after and own_before == own_after, "collector stable during actual child")
    pin.need(process.returncode == 0 and stderr == b"", "reference failed; exact original streams retained")
    report = json.loads((args.output / "report.json").read_bytes())
    pin.need(report["process_id"] == process.pid and report["cases"] == 588 and report["calls"] == 588
             and json.loads(stdout.splitlines()[-1]) == report, "whole child result and process identity")
    print(json.dumps(dict(status="PASS_PORTABLE_F64_REFERENCE_PROCESS_CAPTURE", reference=report, process=record), sort_keys=True))


if __name__ == "__main__":
    main()
