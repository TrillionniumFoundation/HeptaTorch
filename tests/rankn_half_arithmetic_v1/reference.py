#!/usr/bin/env python3
"""Collect exact F16/BF16 arithmetic outputs from the fixed official CPU Torch."""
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
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path, name, expected=None):
    raw = path.read_bytes()
    assert expected is None or hashlib.sha256(raw).hexdigest() == expected, str(path)
    assert not Path(importlib.util.cache_from_source(str(path))).exists(), "uncached exact source"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


def snapshot(value, pin):
    physical, width = bytes(value.untyped_storage()), value.element_size()
    shape, strides, offset, count = list(value.shape), list(value.stride()), value.storage_offset(), value.numel()
    logical = bytearray()
    linear = count and len(shape) == 1 and strides == [1]
    if linear:
        pin.need(0 <= width * offset <= len(physical) - width * count, "entire contiguous vector interval")
        logical.extend(physical[width * offset:width * (offset + count)])
    for coordinate in (() if count == 0 or linear else itertools.product(*(range(size) for size in shape))):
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
    p.add_argument("--prefix", type=Path, required=True)
    p.add_argument("--copied-manifest", type=Path, required=True)
    a = p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode
    assert sys.version_info[:2] == (3, 12) and sys.platform == "linux"
    fixtures = load(HERE / "cases.py", "float_compare_reference_cases")
    pin = load(HERE.parent / "rankn_f64_binary_v1/reference_identity.py", "float_compare_reference_identity",
        "9ea483e3cc88981aecce3d81c148932b766383308ee8d6c77284e753823a9949")
    identity_path = HERE.parent / "rankn_f64_binary_v1/reference_identity.py"
    assert hashlib.sha256(identity_path.read_bytes()).hexdigest() == "9ea483e3cc88981aecce3d81c148932b766383308ee8d6c77284e753823a9949"
    environment_path = HERE.parent / "rankn_float_copysign_v1/reference_environment.py"
    environment_sha = "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1"
    assert hashlib.sha256(environment_path.read_bytes()).hexdigest() == environment_sha
    environment = load(environment_path, "half_complete_reference_environment", environment_sha)
    inventory_path = HERE / "private_inventory.py"
    inventory_sha = "290d06277f4139a8da883596a1627ea4cc652517f3aba6978aa9dec431da0772"
    inventory = load(inventory_path, "half_complete_private_inventory", inventory_sha)
    rows = fixtures.cases()
    a.output.mkdir(parents=True, exist_ok=False)
    prefix = a.prefix.resolve(strict=True)
    assert Path(sys.executable).resolve(strict=True) == prefix / "bin/python3.12"
    assert Path(sys.prefix).resolve(strict=True) == prefix, "actual private Python installation prefix"
    assert a.wheel.resolve(strict=True) == prefix / "pytorch-reference-wheel.whl"
    assert a.lock.resolve(strict=True) == prefix / "strict-oracle.lock"
    lock = a.lock.open("rb")
    completed = 0
    started = time.monotonic()
    copied_manifest_identity = pin.file_identity(a.copied_manifest)
    copied_manifest_raw = a.copied_manifest.read_bytes()
    assert hashlib.sha256(copied_manifest_raw).hexdigest() == copied_manifest_identity["sha256"]
    (a.output / "copied-environment-manifest.json").write_bytes(copied_manifest_raw)
    sources = {str(path.relative_to(ROOT)): pin.file_identity(path)
        for path in (Path(__file__).resolve(), HERE / "cases.py", fixtures.BASE_PATH,
                     HERE.parent / "rankn_f64_binary_v1/reference_identity.py",
                     environment_path, ROOT / "tests/pinned_reference_custody.py", inventory_path,
                     ROOT / "compatibility/pytorch-official-wheel-members.json")}
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        lock_stat = os.fstat(lock.fileno())
        lock_record = dict(path=str(a.lock.resolve()), device=lock_stat.st_dev, inode=lock_stat.st_ino,
            flock="LOCK_EX|LOCK_NB", held_before_torch_import=True)
        whole_before = environment.verify(prefix, a.wheel, a.copied_manifest)
        inventory_before = inventory.capture(prefix, copied_manifest_raw, whole_before, ROOT)
        (a.output / "private-installation-before.json").write_text(json.dumps(inventory_before, sort_keys=True, indent=2) + "\n")
        wheel = pin.wheel_members(a.wheel)
        for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
            os.environ[key] = "1"
        os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
        import torch
        torch_package_path = Path(torch.__file__).resolve(strict=True)
        assert torch_package_path == prefix / "lib/python3.12/site-packages/torch/__init__.py", "Torch imported from the verified private prefix"
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        package = pin.loaded_members(torch, wheel)

        def make(recipe):
            dtype = {5: torch.float16, 6: torch.bfloat16}[recipe["dtype"]]
            backing = bytearray.fromhex(recipe["physical_hex"])
            root = torch.frombuffer(backing, dtype=dtype)
            return torch.as_strided(root, recipe["shape"], recipe["strides"], recipe["offset"]).detach()

        observations = a.output / "observations.jsonl.gz"
        with observations.open("xb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as stream:
            for sample in rows:
                left = make(sample["left"])
                right = left if sample["same_handle"] else make(sample["right"])
                operands = [snapshot(value, pin) for value in (left, right)]
                assert operands == [fixtures.base.snapshot(sample[side]) for side in ("left", "right")]
                calls, outputs = {}, []
                for action, name in fixtures.ACTIONS.items():
                    value = getattr(torch, name)(left, right)
                    observed = snapshot(value, pin)
                    assert all(observed[key] == want for key, want in sample["expected"][str(action)].items()), (sample["id"], name)
                    assert observed["version"] == observed["offset"] == 0 and not observed["is_view"]
                    assert observed["dtype"] == fixtures.base.DTYPES[sample["dtype"]][1] and observed["storage_bytes"] == 2 * observed["numel"]
                    assert all(value.untyped_storage()._cdata != old.untyped_storage()._cdata for old in (left, right, *outputs))
                    assert [snapshot(old, pin) for old in (left, right)] == operands
                    outputs.append(value)
                    calls[str(action)] = observed
                item = dict(input=sample, input_sha256=fixtures.digest(sample), inputs=operands,
                            outputs=calls, inputs_unchanged=True, output_storages_distinct=True)
                stream.write((json.dumps(item, sort_keys=True, separators=(",", ":")) + "\n").encode())
                completed += 1
                if completed % 100 == 0:
                    print(json.dumps(dict(stage="actual-torch-half-arithmetic", cases=completed)), flush=True)
        assert pin.loaded_members(torch, wheel) == package and pin.wheel_members(a.wheel) == wheel
        whole_after = environment.verify(prefix, a.wheel, a.copied_manifest)
        inventory_after = inventory.capture(prefix, copied_manifest_raw, whole_after, ROOT)
        assert inventory_before == inventory_after, "every original private installed byte/mode/inode unchanged"
        (a.output / "private-installation-after.json").write_text(json.dumps(inventory_after, sort_keys=True, indent=2) + "\n")
        assert pin.file_identity(a.copied_manifest) == copied_manifest_identity
        assert a.copied_manifest.read_bytes() == copied_manifest_raw
        assert whole_before == whole_after, "complete independent environment unchanged"
        assert all(pin.file_identity(ROOT / path) == identity for path, identity in sources.items())
        report = dict(schema="heptatorch.rankn-half-arithmetic.reference.v2", status="PASS_PINNED_TORCH_HALF_ARITHMETIC",
            cases=completed, calls=4 * completed, half_results=sum(v["numel"] for row in rows for v in row["expected"].values()),
            population_sha256=fixtures.digest(rows), observations=pin.file_identity(observations), sources=sources,
            wheel=wheel, package=package, coverage=fixtures.coverage(rows),
            environment_before=whole_before, environment_after=whole_after, complete_environment_unchanged=True,
            copied_manifest=pin.file_identity(a.copied_manifest), environment_verifier_sha256=environment_sha,
            private_inventory_verifier_sha256=inventory_sha,
            private_inventory_files={name: pin.file_identity(a.output / name) for name in
                ("copied-environment-manifest.json", "private-installation-before.json", "private-installation-after.json")},
            torch_version=str(torch.__version__), torch_git=torch.version.git_version,
            cpu_capability=torch.backends.cpu.get_cpu_capability(), threads=torch.get_num_threads(),
            interop_threads=torch.get_num_interop_threads(), pid=os.getpid(), executable=sys.executable,
            private_interpreter_verified=True, interpreter_prefix=str(Path(sys.prefix).resolve(strict=True)),
            torch_package_path=str(torch_package_path),
            oracle="actual fixed official Torch CPU add, sub, mul and true_divide; Cartesian addresses only",
            lock=lock_record, elapsed_seconds=time.monotonic() - started,
            native_executed=False, full_pytorch_rewrite_complete=False)
        (a.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps({key: report[key] for key in ("status", "cases", "calls", "half_results", "population_sha256")}), flush=True)
    except BaseException:
        (a.output / "failure.json").write_text(json.dumps(dict(cases=completed, traceback=traceback.format_exc()), indent=2) + "\n")
        raise
    finally:
        lock.close()


if __name__ == "__main__":
    main()
