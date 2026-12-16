#!/usr/bin/env python3
"""Observe actual pinned Torch CPU copy=True conversion bytes for the fixed dtype/layout matrix."""
import argparse
import fcntl
import gzip
import hashlib
import importlib.util
import itertools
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
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def snapshot(value):
    physical, width = bytes(value.untyped_storage()), value.element_size()
    logical = bytearray()
    for coordinates in itertools.product(*(range(size) for size in value.shape)):
        at = width * (value.storage_offset() + sum(i * s for i, s in zip(coordinates, value.stride())))
        logical.extend(physical[at:at + width])
    assert len(logical) == value.numel() * width
    return dict(shape=list(value.shape), strides=list(value.stride()), offset=value.storage_offset(),
                numel=value.numel(), dtype=str(value.dtype), width=width, logical_hex=logical.hex(),
                storage_bytes=len(physical), physical_hex=physical.hex())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not (sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__):
        parser.error("use isolated Python -I -B with assertions enabled")
    args.output.mkdir(parents=True, exist_ok=False)
    cases = module(HERE / "cases.py", "to_copy_cases")
    pin = module(HERE.parent / "rankn_float_unary_v1/reference_identity.py", "to_copy_torch_identity")
    rows = cases.cases()
    lock = json.loads((HERE / "inputs-lock.json").read_text())
    pin.need(file_hash(HERE / "cases.py") == lock["cases_source_sha256"]
             and cases.digest(rows) == lock["cases_sha256"] and len(rows) == lock["cases"],
             "fixed complete conversion inputs")
    paths = [HERE / "cases.py", HERE / "reference.py", HERE / "inputs-lock.json",
             HERE.parent / "rankn_join/cases.py", HERE.parent / "rankn_float_unary_v1/reference_identity.py"]
    before_sources = {str(path.relative_to(ROOT)): file_hash(path) for path in paths}
    for path in paths:
        target = args.output / "producer" / path.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        raw = path.read_bytes()
        pin.need(hashlib.sha256(raw).hexdigest() == before_sources[str(path.relative_to(ROOT))],
                 "unchanged complete reference producer snapshot")
        target.write_bytes(raw)
    started, completed, successes, errors, file_lock = time.monotonic(), 0, 0, 0, None
    try:
        lock_path = ROOT / "build/strict-oracle.lock"
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        file_lock = lock_path.open("a+b")
        fcntl.flock(file_lock, fcntl.LOCK_EX)
        for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
            os.environ[key] = "1"
        os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
        import torch
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        declared = {name: dict(bytes=size, sha256=sha) for name, (size, sha) in pin.MEMBERS.items()}
        before_package = pin.loaded_members(torch, dict(members=declared))
        (args.output / "maps-before.txt").write_text(Path("/proc/self/maps").read_text())

        def create(recipe):
            storage = bytearray.fromhex(recipe["physical_hex"])
            base = torch.frombuffer(storage, dtype=getattr(torch, cases.DTYPES[recipe["dtype"]]))
            return torch.as_strided(base, recipe["shape"], recipe["strides"], recipe["offset"]).detach()

        observations = args.output / "observations.jsonl.gz"
        with observations.open("xb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as stream:
            for row in rows:
                tensors = [create(recipe) for recipe in row["tensors"]]
                before = [snapshot(value) for value in tensors]
                pin.need(before == [cases.snapshot(recipe) for recipe in row["tensors"]],
                         "complete physical input geometry and bytes")
                versions = [value._version for value in tensors]
                try:
                    result = tensors[0].to(dtype=getattr(torch, cases.DTYPES[row["target"]]), copy=True,
                                           memory_format=torch.preserve_format if row["memory_format"] == 0 else torch.contiguous_format)
                except (RuntimeError, IndexError, ValueError) as error:
                    observation = dict(status="error", exception_type=type(error).__name__, message=str(error))
                    errors += 1
                else:
                    observation = dict(status="success", result=snapshot(result))
                    pin.need(not result.requires_grad and result._version == 0 and result._base is None,
                             "independent fresh noAD output")
                    pin.need(all(result.untyped_storage()._cdata != value.untyped_storage()._cdata for value in tensors),
                             "fresh output Storage")
                    successes += 1
                pin.need([snapshot(value) for value in tensors] == before
                         and [value._version for value in tensors] == versions, "every input byte and version unchanged")
                stream.write((json.dumps(dict(input=row, tensors=before, **observation),
                                         sort_keys=True, separators=(",", ":")) + "\n").encode())
                completed += 1
                if completed % 64 == 0:
                    print(json.dumps(dict(stage="actual-torch-to-copy", completed=completed)), flush=True)
        after_package = pin.loaded_members(torch, dict(members=declared))
        pin.need(before_package == after_package
                 and before_sources == {str(path.relative_to(ROOT)): file_hash(path) for path in paths},
                 "pinned loaded files and reference sources unchanged")
        (args.output / "maps-after.txt").write_text(Path("/proc/self/maps").read_text())
        report = dict(schema="heptatorch.rankn-to-copy.reference.v1", status="PASS_ACTUAL_PINNED_TORCH_REFERENCE",
            cases=len(rows), successes=successes, errors=errors, cases_sha256=cases.digest(rows),
            observations_sha256=file_hash(observations), source_files=before_sources,
            torch_version=str(torch.__version__), torch_git=torch.version.git_version,
            cpu_capability=torch.backends.cpu.get_cpu_capability(), threads=torch.get_num_threads(),
            interop_threads=torch.get_num_interop_threads(), process_id=os.getpid(),
            loaded_members_before=before_package, loaded_members_after=after_package,
            full_wheel_and_installation_custody=False,
            custody_scope="Three official SHA-pinned loaded members, exact CPU version/build and source identities.",
            python=sys.version, interpreter=str(Path(sys.executable).resolve()),
            native_executed=False, torch_executed=True, full_pytorch_rewrite_complete=False,
            elapsed_seconds=time.monotonic() - started)
        (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
        print(json.dumps({key: report[key] for key in ("status", "cases", "successes", "errors", "cpu_capability")}), flush=True)
    except BaseException:
        (args.output / "failure.json").write_text(json.dumps(dict(completed=completed, traceback=traceback.format_exc()), indent=2) + "\n")
        raise
    finally:
        if file_lock is not None:
            file_lock.close()


if __name__ == "__main__":
    main()
