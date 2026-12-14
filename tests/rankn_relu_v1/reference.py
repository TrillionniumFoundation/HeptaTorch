#!/usr/bin/env python3
"""Collect exact four-dtype rank-N ReLU outputs from the fixed official CPU Torch."""
import argparse
import fcntl
import gzip
import hashlib
import importlib.util
import json
import itertools
import os
from pathlib import Path
import sys
import stat
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def snapshot(value, pin):
    physical, width = bytes(value.untyped_storage()), value.element_size()
    shape, strides, offset, count = list(value.shape), list(value.stride()), value.storage_offset(), value.numel()
    logical = bytearray()
    for coordinate in (() if count == 0 else itertools.product(*(range(size) for size in shape))):
        at = width * (offset + sum(i * step for i, step in zip(coordinate, strides)))
        pin.need(0 <= at <= len(physical) - width, "ordinary actual Tensor address")
        logical.extend(physical[at:at + width])
    pin.need(len(logical) == width * count, "exact logical byte census")
    return dict(dtype=str(value.dtype), shape=shape, strides=strides, offset=offset, numel=count,
                width=width, storage_bytes=len(physical), physical_hex=physical.hex(),
                logical_hex=logical.hex(), version=value._version, is_view=value._is_view())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--wheel", required=True, type=Path)
    p.add_argument("--lock", type=Path, required=True)
    p.add_argument("--copied-manifest", type=Path, required=True)
    a = p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode
    fixtures = load(HERE / "cases.py", "float_unary_reference_cases")
    pin = load(HERE.parent / "rankn_f64_binary_v1/reference_identity.py", "float_unary_reference_identity")
    helpers = load(HERE.parent / "rankn_f64_binary_v1/reference.py", "float_unary_reference_snapshot")
    rows = fixtures.cases()
    a.output.mkdir(parents=True, exist_ok=False)
    prefix = a.wheel.resolve().parent
    assert Path(sys.executable).resolve() == prefix / "bin/python3.12", "actual private Python interpreter"
    assert Path(sys.prefix).resolve() == prefix, "actual private Python installation prefix"
    assert a.lock.resolve() == prefix / "strict-oracle.lock"
    lock_identity = a.lock.lstat()
    assert stat.S_ISREG(lock_identity.st_mode) and lock_identity.st_nlink == 1
    lock = a.lock.open("r+b")
    environment_path = HERE.parent / "rankn_float_copysign_v1/reference_environment.py"
    assert hashlib.sha256(environment_path.read_bytes()).hexdigest() == "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1"
    environment = load(environment_path, "half_unary_complete_environment")
    completed = 0
    started = time.monotonic()
    copied_manifest_raw = a.copied_manifest.read_bytes()
    (a.output / "copied-environment-manifest.json").write_bytes(copied_manifest_raw)
    sources = {str(path.relative_to(ROOT)): pin.file_identity(path)
        for path in (Path(__file__).resolve(), HERE / "cases.py", fixtures.BASE_PATH,
                     HERE.parent / "rankn_f64_binary_v1/reference_identity.py",
                     HERE.parent / "rankn_f64_binary_v1/reference.py", environment_path)}
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        assert (a.lock.stat().st_dev, a.lock.stat().st_ino) == (lock_identity.st_dev, lock_identity.st_ino)
        environment_before = environment.verify(prefix, a.wheel, a.copied_manifest)
        wheel = pin.wheel_members(a.wheel)
        for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
            os.environ[key] = "1"
        os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
        import torch
        assert Path(torch.__file__).resolve().is_relative_to(prefix), "Torch loaded from the verified private installation"
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        package = pin.loaded_members(torch, wheel)

        def make(recipe):
            dtype = {0: torch.float32, 4: torch.float64, 5: torch.float16, 6: torch.bfloat16}[recipe["dtype"]]
            backing = bytearray.fromhex(recipe["physical_hex"])
            root = torch.frombuffer(backing, dtype=dtype)
            return torch.as_strided(root, recipe["shape"], recipe["strides"], recipe["offset"]).detach()

        observations = a.output / "observations.jsonl.gz"
        with observations.open("xb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as stream:
            for sample in rows:
                source = make(sample["input"])
                operands = [snapshot(source, pin)]
                assert operands == [fixtures.base.snapshot(sample["input"])]
                calls, outputs = {}, []
                for action, name in fixtures.ACTIONS.items():
                    value = getattr(torch, name)(source)
                    observed = snapshot(value, pin)
                    assert all(observed[key] == want for key, want in sample["expected"][str(action)].items()), (sample["id"], name)
                    prediction = fixtures.expected(sample["input"], action, observed["strides"])
                    assert all(observed[key] == want for key, want in prediction.items()), (sample["id"], name, "independent integer unary bits")
                    assert observed["version"] == observed["offset"] == 0 and not observed["is_view"]
                    assert observed["dtype"] == fixtures.base.DTYPES[sample["dtype"]][1] and observed["width"] == fixtures.base.DTYPES[sample["dtype"]][0] and observed["storage_bytes"] == observed["width"] * observed["numel"]
                    assert all(value.untyped_storage()._cdata != old.untyped_storage()._cdata for old in (source, *outputs))
                    assert [snapshot(source, pin)] == operands
                    outputs.append(value)
                    calls[str(action)] = observed
                item = dict(input=sample, input_sha256=fixtures.digest(sample), inputs=operands,
                            outputs=calls, inputs_unchanged=True, output_storages_distinct=True)
                stream.write((json.dumps(item, sort_keys=True, separators=(",", ":")) + "\n").encode())
                completed += 1
                if completed % 100 == 0:
                    print(json.dumps(dict(stage="actual-torch-float-unary", cases=completed)), flush=True)
        assert pin.loaded_members(torch, wheel) == package and pin.wheel_members(a.wheel) == wheel
        assert all(pin.file_identity(ROOT / path) == identity for path, identity in sources.items())
        environment_after = environment.verify(prefix, a.wheel, a.copied_manifest)
        assert environment_before == environment_after
        assert a.copied_manifest.read_bytes() == copied_manifest_raw
        report = dict(schema="heptatorch.rankn-relu.reference.v1", status="PASS_PINNED_TORCH_RANKN_RELU",
            cases=completed, calls=len(fixtures.ACTIONS) * completed, value_results=sum(v["numel"] for row in rows for v in row["expected"].values()),
            population_sha256=fixtures.digest(rows), observations=pin.file_identity(observations), sources=sources,
            wheel=wheel, package=package, torch_version=str(torch.__version__), torch_git=torch.version.git_version,
            cpu_capability=torch.backends.cpu.get_cpu_capability(), threads=torch.get_num_threads(),
            interop_threads=torch.get_num_interop_threads(), pid=os.getpid(), executable=sys.executable,
            private_interpreter_verified=True, interpreter_prefix=str(Path(sys.prefix).resolve()),
            torch_package_path=str(Path(torch.__file__).resolve()),
            oracle="independent exponent/sign integer arithmetic, CPU vector-tail geometry and Cartesian addresses; output layouts are literal Torch observations",
            private_environment_before=environment_before, private_environment_after_identical=True,
            copied_environment_manifest=pin.file_identity(a.output / "copied-environment-manifest.json"),
            exclusive_private_lock_during_full_verification_and_collection=True,
            lock=str(a.lock.resolve()), elapsed_seconds=time.monotonic() - started,
            native_executed=False, full_pytorch_rewrite_complete=False)
        (a.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps({key: report[key] for key in ("status", "cases", "calls", "value_results", "population_sha256")}), flush=True)
    except BaseException:
        (a.output / "failure.json").write_text(json.dumps(dict(cases=completed, traceback=traceback.format_exc()), indent=2) + "\n")
        raise
    finally:
        lock.close()


if __name__ == "__main__":
    main()
