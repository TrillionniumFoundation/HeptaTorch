#!/usr/bin/env python3
"""Actual pinned Torch gather observations for fixed ordinary valid inputs.

All floating inputs are finite and Bool bytes are canonical. Each result is
observed without conversion or detach. This process never loads the runtime.
"""
import argparse
import fcntl
import gzip
import importlib.util
import itertools
import json
import os
from pathlib import Path
import platform
import sys
import time
import traceback


def identity_module():
    path = Path(__file__).with_name("reference_identity.py")
    spec = importlib.util.spec_from_file_location("rankn_gather_reference_identity", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--wheel", type=Path, required=True)
    parser.add_argument("--lock", type=Path, required=True)
    args = parser.parse_args()
    pin = identity_module()
    pin.need(sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize,
             "reference requires Python -I -B without -O")
    pin.need(sys.version_info[:2] == (3, 12) and platform.python_implementation() == "CPython"
             and platform.machine() == "x86_64" and sys.platform == "linux",
             "reference requires Linux x86-64 CPython 3.12")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    calls = 0
    current_case = None
    completed = 0
    lock = None
    try:
        lock_path = args.lock.resolve(strict=True)
        pin.need(lock_path == Path(pin.LOCK_PATH).resolve(strict=True), "wrong shared oracle lock")
        # Never create a substitute lock or run Torch after contention.
        lock = lock_path.open("rb")
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        lock_stat = os.fstat(lock.fileno())
        lock_record = dict(path=str(lock_path), device=lock_stat.st_dev, inode=lock_stat.st_ino,
                           flock="LOCK_EX|LOCK_NB", held_before_torch_import=True)
        before_sources = pin.source_identities()
        inputs, rows = pin.load_cases()
        before_wheel = pin.wheel_members(args.wheel)
        for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
            os.environ[key] = "1"
        os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
        import torch
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        before_package = pin.loaded_members(torch, before_wheel)
        maps_before = Path("/proc/self/maps").read_text()
        (output / "maps-before.txt").write_text(maps_before)
        pin.need(before_package["torch/lib/libtorch_cpu.so"]["path"] in maps_before,
                 "pinned libtorch_cpu is not in the loaded process maps")

        def snapshot(value):
            physical = bytes(value.untyped_storage())
            width = value.element_size()
            shape, strides = list(value.shape), list(value.stride())
            offset, count = value.storage_offset(), value.numel()
            logical = bytearray()
            if count:
                for coordinates in itertools.product(*(range(size) for size in shape)):
                    at = width * (offset + sum(i * stride for i, stride in zip(coordinates, strides)))
                    pin.need(0 <= at and at + width <= len(physical), "actual result addresses beyond Storage")
                    logical.extend(physical[at:at + width])
            pin.need(len(logical) == count * width, "actual result logical byte count")
            return dict(shape=shape, strides=strides, offset=offset, numel=count,
                        dtype=str(value.dtype), width=width, logical_hex=logical.hex(),
                        storage_bytes=len(physical), physical_hex=physical.hex())

        def tensor_identity(value, input_value):
            storage = value.untyped_storage()
            base = value._base
            base_identity = None
            if base is not None:
                base_storage = base.untyped_storage()
                base_identity = dict(tensor_impl=int(base._cdata), storage_impl=int(base_storage._cdata),
                                     storage_data_ptr=base_storage.data_ptr(), tensor_data_ptr=base.data_ptr(),
                                     version=base._version, shape=list(base.shape), strides=list(base.stride()),
                                     offset=base.storage_offset(), numel=base.numel(), dtype=str(base.dtype),
                                     storage_bytes=len(base_storage), device=str(base.device),
                                     requires_grad=base.requires_grad,
                                     grad_fn=None if base.grad_fn is None else type(base.grad_fn).__name__,
                                     is_leaf=base.is_leaf, is_view=base._is_view(),
                                     base_tensor_impl=None if base._base is None else int(base._base._cdata))
            return dict(tensor_impl=int(value._cdata), storage_impl=int(storage._cdata),
                        storage_data_ptr=storage.data_ptr(), tensor_data_ptr=value.data_ptr(),
                        version=value._version, device=str(value.device), layout=str(value.layout),
                        requires_grad=value.requires_grad,
                        grad_fn=None if value.grad_fn is None else type(value.grad_fn).__name__,
                        is_leaf=value.is_leaf, is_view=value._is_view(),
                        base_tensor_impl=None if base is None else int(base._cdata),
                        base_is_same_input=base is input_value,
                        base_impl_is_same_input=base is not None and int(base._cdata) == int(input_value._cdata),
                        base_identity=base_identity,
                        is_conj=value.is_conj(), is_neg=value.is_neg())

        def check_tensor(value, dtype):
            pin.need(value.dtype == dtype and value.device.type == "cpu" and value.layout == torch.strided,
                     "wrong result dtype/device/layout")
            pin.need(not value.requires_grad and value.grad_fn is None, "unexpected autograd result")

        def make(recipe):
            dtype = getattr(torch, recipe["dtype_name"])
            backing = bytearray.fromhex(recipe["physical_hex"])
            flat = torch.frombuffer(backing, dtype=dtype)
            value = torch.as_strided(flat, recipe["shape"], recipe["strides"], recipe["offset"]).detach()
            check_tensor(value, dtype)
            observed, ids = snapshot(value), tensor_identity(value, value)
            pin.need(observed["physical_hex"] == recipe["physical_hex"], "input physical bytes differ")
            pin.need(all(observed[key] == recipe[key] for key in ("shape", "strides", "offset", "width")),
                     "input construction geometry differs")
            pin.need(observed["storage_bytes"] == recipe["storage_elements"] * recipe["width"],
                     "input storage extent differs")
            pin.need(not ids["is_view"] and ids["base_tensor_impl"] is None and ids["is_leaf"],
                     "input fixture must be a detached CPU nonview")
            return value, backing, observed, ids

        observations = output / "observations.jsonl.gz"
        with observations.open("xb") as raw_stream, gzip.GzipFile(fileobj=raw_stream, mode="wb", mtime=0) as stream:
            for number, row in enumerate(rows):
                current_case = row["id"]
                source, source_backing, source_before, source_id = make(row["source"])
                indices, index_backing, index_before, index_id = make(row["indices"])
                calls += 1
                result = torch.gather(source, row["dim"], indices)
                check_tensor(result, source.dtype)
                observed, result_id = snapshot(result), tensor_identity(result, source)
                result_id["contiguous"] = result.is_contiguous()
                expected = inputs.literal(row)
                compared = ("shape", "strides", "offset", "numel", "width",
                            "storage_bytes", "physical_hex", "logical_hex")
                literal_match = all(observed[key] == expected[key] for key in compared)
                literal_match = literal_match and observed["dtype"] == "torch." + expected["dtype_name"]
                source_after, source_id_after = snapshot(source), tensor_identity(source, source)
                index_after, index_id_after = snapshot(indices), tensor_identity(indices, indices)
                unchanged = source_after == source_before and source_id_after == source_id
                unchanged = unchanged and index_after == index_before and index_id_after == index_id
                unchanged = unchanged and bytes(source_backing).hex() == row["source"]["physical_hex"]
                unchanged = unchanged and bytes(index_backing).hex() == row["indices"]["physical_hex"]
                fresh = result_id["tensor_impl"] not in (source_id["tensor_impl"], index_id["tensor_impl"])
                fresh = fresh and result_id["storage_impl"] not in (source_id["storage_impl"], index_id["storage_impl"])
                item = dict(case=row, status="success", source=source_before, source_identity=source_id,
                            indices=index_before, indices_identity=index_id, result=observed,
                            result_identity=result_id, source_after=source_after, source_identity_after=source_id_after,
                            indices_after=index_after, indices_identity_after=index_id_after,
                            inputs_unchanged=unchanged, output_tensor_and_storage_fresh=fresh,
                            coordinate_expectation_matches=literal_match)
                stream.write((json.dumps(item, sort_keys=True, separators=(",", ":")) + "\n").encode())
                stream.flush()
                pin.need(literal_match, "actual Torch result differs from independent coordinates: " + current_case)
                pin.need(unchanged, "actual gather changed an input or its Version: " + current_case)
                pin.need(fresh and result_id["version"] == 0 and not result_id["is_view"]
                         and result_id["base_tensor_impl"] is None and result_id["contiguous"]
                         and result_id["is_leaf"], "actual gather output ownership or metadata differs: " + current_case)
                completed = number + 1
                if completed % 250 == 0 or completed == len(rows):
                    print(json.dumps(dict(stage="torch-gather", completed=completed, total=len(rows))), flush=True)
                del result, source, indices, source_backing, index_backing
        pin.need(completed == calls == 4710, "incomplete ordinary gather collection")
        after_package = pin.loaded_members(torch, before_wheel)
        after_wheel = pin.wheel_members(args.wheel)
        after_sources = pin.source_identities()
        pin.need(before_package == after_package and before_wheel == after_wheel and before_sources == after_sources,
                 "collector/package/wheel changed during reference calls")
        maps_after = Path("/proc/self/maps").read_text()
        (output / "maps-after.txt").write_text(maps_after)
        pin.need(after_package["torch/lib/libtorch_cpu.so"]["path"] in maps_after,
                 "pinned libtorch_cpu disappeared from process maps")
        report = dict(status="PASS_RANKN_GATHER_PINNED_TORCH_REFERENCE", cases=completed,
                      calls=calls,
                      successes=completed,
                      errors=0, literal_sha256=pin.LITERAL_SHA,
                      cases_sha256=pin.POPULATION_SHA, observations=pin.file_identity(observations),
                      observations_sha256=pin.file_identity(observations)["sha256"], observation_format="gzip-jsonl",
                      source_files_before=before_sources, source_files_after=after_sources,
                      package_files_before=before_package, package_files_after=after_package,
                      wheel_before=before_wheel, wheel_after=after_wheel,
                      package_identity_scope="pinned official wheel and three exact loaded package members; not all installed dependencies",
                      torch_version=str(torch.__version__), torch_git=torch.version.git_version,
                      python_version=sys.version, executable=sys.executable, process_id=os.getpid(),
                      host=platform.node(), cpu_capability=torch.backends.cpu.get_cpu_capability(),
                      threads=torch.get_num_threads(), interop_threads=torch.get_num_interop_threads(),
                      lock=lock_record, native_executed=False, elapsed_seconds=time.monotonic() - started,
                      input_unchanged_checks=2*completed,
                      fresh_output_checks=completed,
                      scope="fixed finite CPU noAD inputs; I64 indices; no NaN-payload qualification",
                      full_pytorch_rewrite_complete=False)
        (output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException as exc:
        failure = dict(status="BLOCKED_SHARED_ORACLE_LOCK" if isinstance(exc, BlockingIOError) else "FAIL_RANKN_GATHER_REFERENCE",
                       completed_cases=completed, calls=calls, current_case=current_case, process_id=os.getpid(),
                       exception_type=type(exc).__name__, message=str(exc), traceback=traceback.format_exc(),
                       elapsed_seconds=time.monotonic() - started)
        (output / "failure.json").write_text(json.dumps(failure, indent=2, sort_keys=True) + "\n")
        raise
    finally:
        if lock is not None:
            lock.close()


if __name__ == "__main__":
    main()
