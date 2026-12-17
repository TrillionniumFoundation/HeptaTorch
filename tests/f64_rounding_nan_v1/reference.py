#!/usr/bin/env python3
"""Collect actual pinned CPU Torch legacy F64 rounding/frac observations."""
import argparse
import fcntl
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not (sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__):
        parser.error("use isolated Python with -I -B and assertions enabled")
    args.output.mkdir(parents=True, exist_ok=False)
    pin = module(HERE.parent / "rankn_float_unary_v1/reference_identity.py", "legacy_f64_identity")
    helper = module(HERE.parent / "rankn_float_unary_v1/reference.py", "legacy_f64_snapshot")
    collector = module(HERE.parent / "rankn_rounding_v1/reference.py", "legacy_f64_collector")
    cases = module(HERE / "cases.py", "legacy_f64_inputs")
    fixed = json.loads((HERE / "inputs-lock.json").read_text())
    rows = cases.cases()
    pin.need(file_hash(HERE / "cases.py") == fixed["cases_source_sha256"]
             and cases.digest(rows) == fixed["cases_sha256"], "entire fixed input population")
    for relative, expected in fixed["inherited_sources"].items():
        pin.need(file_hash(ROOT / relative) == expected, "exact inherited helper: " + relative)
    sources = [HERE / name for name in ("cases.py", "reference.py", "inputs-lock.json")]
    sources += [ROOT / relative for relative in fixed["inherited_sources"]]
    source_ids = {str(path.relative_to(ROOT)): file_hash(path) for path in sources}
    completed, lock, started = 0, None, time.monotonic()
    try:
        lock_path = ROOT / "build/strict-oracle.lock"
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        lock = lock_path.open("a+b")
        fcntl.flock(lock, fcntl.LOCK_EX)
        for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
            os.environ[key] = "1"
        os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
        import torch
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        members = dict(members={name: dict(bytes=extent, sha256=digest)
                               for name, (extent, digest) in pin.MEMBERS.items()})
        before = pin.loaded_members(torch, members)
        observations = args.output / "observations.jsonl.gz"
        with observations.open("xb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as stream:
            for sample in rows:
                observation = collector.collect(torch, pin, helper, cases, sample)
                stream.write((json.dumps(observation, sort_keys=True, separators=(",", ":")) + "\n").encode())
                completed += 1
                if completed % 24 == 0:
                    print(json.dumps(dict(stage="actual-torch-legacy-f64", completed=completed)), flush=True)
        after = pin.loaded_members(torch, members)
        pin.need(before == after and source_ids == {str(path.relative_to(ROOT)): file_hash(path) for path in sources},
                 "loaded official members and every reference source unchanged")
        report = dict(schema="heptatorch.f64-rounding-nan.reference.v1",
            status="PASS_ACTUAL_PINNED_TORCH_REFERENCE", cases=len(rows), calls=len(rows) * 4,
            cases_sha256=cases.digest(rows), observations_sha256=file_hash(observations),
            source_files=source_ids, torch_version=str(torch.__version__), torch_git=torch.version.git_version,
            cpu_capability=torch.backends.cpu.get_cpu_capability(), threads=torch.get_num_threads(),
            interop_threads=torch.get_num_interop_threads(), loaded_members_before=before, loaded_members_after=after,
            process_id=os.getpid(), python=sys.version, interpreter=str(Path(sys.executable).resolve()),
            full_wheel_and_installation_custody=False,
            custody_scope="Three official SHA-pinned loaded members and exact CPU version/build.",
            native_executed=False, torch_executed=True, full_pytorch_rewrite_complete=False,
            elapsed_seconds=time.monotonic() - started)
        (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
        print(json.dumps({key: report[key] for key in ("status", "cases", "calls", "cpu_capability")}), flush=True)
    except BaseException:
        (args.output / "failure.json").write_text(json.dumps(dict(completed=completed, traceback=traceback.format_exc()), indent=2) + "\n")
        raise
    finally:
        if lock is not None:
            lock.close()


if __name__ == "__main__":
    main()
