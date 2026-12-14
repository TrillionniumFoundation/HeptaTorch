#!/usr/bin/env python3
"""Collect exact F32/F64 comparison outputs from the fixed official CPU Torch."""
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


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--wheel", required=True, type=Path)
    p.add_argument("--lock", type=Path, default=ROOT / "build/strict-oracle.lock")
    a = p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode
    fixtures = load(HERE / "cases.py", "float_compare_reference_cases")
    pin = load(HERE.parent / "rankn_f64_binary_v1/reference_identity.py", "float_compare_reference_identity")
    helpers = load(HERE.parent / "rankn_f64_binary_v1/reference.py", "float_compare_reference_snapshot")
    rows = fixtures.cases()
    a.output.mkdir(parents=True, exist_ok=False)
    a.lock.parent.mkdir(parents=True, exist_ok=True)
    lock = a.lock.open("a+b")
    completed = 0
    started = time.monotonic()
    sources = {str(path.relative_to(ROOT)): pin.file_identity(path)
        for path in (Path(__file__).resolve(), HERE / "cases.py", fixtures.BASE_PATH,
                     HERE.parent / "rankn_f64_binary_v1/reference_identity.py",
                     HERE.parent / "rankn_f64_binary_v1/reference.py")}
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        wheel = pin.wheel_members(a.wheel)
        for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
            os.environ[key] = "1"
        os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
        import torch
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        package = pin.loaded_members(torch, wheel)

        def make(recipe):
            dtype = {0: torch.float32, 4: torch.float64}[recipe["dtype"]]
            backing = bytearray.fromhex(recipe["physical_hex"])
            root = torch.frombuffer(backing, dtype=dtype)
            return torch.as_strided(root, recipe["shape"], recipe["strides"], recipe["offset"]).detach()

        observations = a.output / "observations.jsonl.gz"
        with observations.open("xb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as stream:
            for sample in rows:
                left = make(sample["left"])
                right = left if sample["same_handle"] else make(sample["right"])
                operands = [helpers.snapshot(value, pin) for value in (left, right)]
                assert operands == [fixtures.base.snapshot(sample[side]) for side in ("left", "right")]
                calls, outputs = {}, []
                for action, name in fixtures.ACTIONS.items():
                    value = getattr(torch, name)(left, right)
                    observed = helpers.snapshot(value, pin)
                    assert all(observed[key] == want for key, want in sample["expected"][str(action)].items()), (sample["id"], name)
                    assert observed["version"] == observed["offset"] == 0 and not observed["is_view"]
                    assert observed["dtype"] == "torch.bool" and observed["storage_bytes"] == observed["numel"]
                    assert all(value.untyped_storage()._cdata != old.untyped_storage()._cdata for old in (left, right, *outputs))
                    assert [helpers.snapshot(old, pin) for old in (left, right)] == operands
                    outputs.append(value)
                    calls[str(action)] = observed
                item = dict(input=sample, input_sha256=fixtures.digest(sample), inputs=operands,
                            outputs=calls, inputs_unchanged=True, output_storages_distinct=True)
                stream.write((json.dumps(item, sort_keys=True, separators=(",", ":")) + "\n").encode())
                completed += 1
                if completed % 100 == 0:
                    print(json.dumps(dict(stage="actual-torch-float-comparison", cases=completed)), flush=True)
        assert pin.loaded_members(torch, wheel) == package and pin.wheel_members(a.wheel) == wheel
        assert all(pin.file_identity(ROOT / path) == identity for path, identity in sources.items())
        report = dict(schema="heptatorch.rankn-float-compare.reference.v1", status="PASS_PINNED_TORCH_COMPARISONS",
            cases=completed, calls=6 * completed, bool_results=sum(v["numel"] for row in rows for v in row["expected"].values()),
            population_sha256=fixtures.digest(rows), observations=pin.file_identity(observations), sources=sources,
            wheel=wheel, package=package, torch_version=str(torch.__version__), torch_git=torch.version.git_version,
            cpu_capability=torch.backends.cpu.get_cpu_capability(), threads=torch.get_num_threads(),
            interop_threads=torch.get_num_interop_threads(), pid=os.getpid(), executable=sys.executable,
            oracle="independent decoded IEEE values, Python six comparisons, Cartesian addresses",
            lock=str(a.lock.resolve()), elapsed_seconds=time.monotonic() - started,
            native_executed=False, full_pytorch_rewrite_complete=False)
        (a.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps({key: report[key] for key in ("status", "cases", "calls", "bool_results", "population_sha256")}), flush=True)
    except BaseException:
        (a.output / "failure.json").write_text(json.dumps(dict(cases=completed, traceback=traceback.format_exc()), indent=2) + "\n")
        raise
    finally:
        lock.close()


if __name__ == "__main__":
    main()
