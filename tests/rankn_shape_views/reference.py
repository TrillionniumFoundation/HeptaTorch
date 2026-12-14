#!/usr/bin/env python3
"""Actual pinned Torch unsqueeze/squeeze calls, raw bytes, and alias observations.

This process never loads the native runtime. Expected view geometry comes only
from each actual Torch result. Raw storage reads preserve Bool and NaN payloads.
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
    spec = importlib.util.spec_from_file_location("rankn_views_reference_identity", path)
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
    counts = {key: dict(calls=0, successes=0, errors=0) for key in (1, 2, 3, 4)}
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

        observations = output / "observations.jsonl.gz"
        with observations.open("xb") as raw_stream, gzip.GzipFile(fileobj=raw_stream, mode="wb", mtime=0) as stream:
            for number, row in enumerate(rows):
                recipe = row["input"]
                dtype = getattr(torch, inputs.DTYPES[recipe["dtype"]][0])
                backing = bytearray.fromhex(recipe["physical_hex"])
                base = torch.frombuffer(backing, dtype=dtype) if backing else torch.empty(0, dtype=dtype)
                source = torch.as_strided(base, recipe["shape"], recipe["strides"], recipe["offset"]).detach()
                check_tensor(source, dtype)
                source_before = snapshot(source)
                source_identity = tensor_identity(source, source)
                pin.need(source_before["physical_hex"] == recipe["physical_hex"], "input physical bytes differ")
                pin.need(all(source_before[key] == recipe[key] for key in ("shape", "strides", "offset", "width")),
                         "input construction geometry differs")
                source_digest, identity_digest = pin.digest(source_before), pin.digest(source_identity)
                results = []
                for operation in row["operations"]:
                    action, dims = operation["action"], operation["dims"]
                    record = dict(action=action, dims=dims, name={1: "unsqueeze", 2: "squeeze", 3: "squeeze.dim", 4: "squeeze.dims"}[action])
                    counts[action]["calls"] += 1
                    try:
                        if action == 1:
                            result = source.unsqueeze(*dims)
                        elif action == 2:
                            pin.need(dims == [], "squeeze all has no dimensions")
                            result = source.squeeze()
                        elif action == 3:
                            result = source.squeeze(*dims)
                        else:
                            pin.need(action == 4, "unknown frozen operation")
                            result = source.squeeze(dim=tuple(dims))
                    except (RuntimeError, IndexError, ValueError, TypeError, OverflowError) as exc:
                        record.update(status="error", exception_type=type(exc).__name__,
                                      exception_module=type(exc).__module__, message=str(exc),
                                      exception_repr=repr(exc), traceback=traceback.format_exc())
                        counts[action]["errors"] += 1
                    else:
                        check_tensor(result, dtype)
                        observed, result_identity = snapshot(result), tensor_identity(result, source)
                        alias = dict(same_storage=result_identity["storage_impl"] == source_identity["storage_impl"],
                                     same_storage_data_ptr=result_identity["storage_data_ptr"] == source_identity["storage_data_ptr"],
                                     same_tensor_data_ptr=result_identity["tensor_data_ptr"] == source_identity["tensor_data_ptr"],
                                     same_version=result_identity["version"] == source_identity["version"],
                                     same_offset=observed["offset"] == source_before["offset"],
                                     same_physical_bytes=observed["physical_hex"] == source_before["physical_hex"])
                        pin.need(all(alias[key] for key in ("same_storage", "same_storage_data_ptr", "same_version", "same_physical_bytes")),
                                 "singleton-axis result did not preserve its Storage alias")
                        pin.need(result_identity["is_view"] and result_identity["base_is_same_input"]
                                 and result_identity["base_impl_is_same_input"], "actual singleton-axis result retains the exact original base")
                        record.update(status="success", result=observed, result_identity=result_identity, alias=alias)
                        counts[action]["successes"] += 1
                        del result
                    after_source, after_identity = snapshot(source), tensor_identity(source, source)
                    pin.need(after_source == source_before and after_identity == source_identity,
                             "operation changed its input or Version")
                    pin.need(bytes(backing).hex() == recipe["physical_hex"], "operation mutated external input backing")
                    record["input_after"] = dict(snapshot_sha256=pin.digest(after_source),
                                                  identity_sha256=pin.digest(after_identity),
                                                  version=after_identity["version"],
                                                  storage_impl=after_identity["storage_impl"])
                    results.append(record)
                item = dict(input=recipe, operations=row["operations"], source=source_before,
                            source_identity=source_identity, source_sha256=source_digest,
                            source_identity_sha256=identity_digest, results=results)
                stream.write((json.dumps(item, sort_keys=True, separators=(",", ":")) + "\n").encode())
                completed = number + 1
                if completed % 100 == 0 or completed == len(rows):
                    print(json.dumps(dict(stage="torch-shape-views", completed=completed, total=len(rows),
                                          calls=sum(row["calls"] for row in counts.values()))), flush=True)
        pin.need(completed == 1642 and {key: row["calls"] for key, row in counts.items()} == {1: 58838, 2: 1642, 3: 59400, 4: 39718},
                 "incomplete view collection")
        after_package = pin.loaded_members(torch, before_wheel)
        after_wheel = pin.wheel_members(args.wheel)
        after_sources = pin.source_identities()
        pin.need(before_package == after_package and before_wheel == after_wheel and before_sources == after_sources,
                 "collector/package/wheel changed during reference calls")
        maps_after = Path("/proc/self/maps").read_text()
        (output / "maps-after.txt").write_text(maps_after)
        pin.need(after_package["torch/lib/libtorch_cpu.so"]["path"] in maps_after,
                 "pinned libtorch_cpu disappeared from process maps")
        report = dict(status="PASS_RANKN_SHAPE_VIEWS_PINNED_TORCH_REFERENCE", cases=completed,
                      calls=sum(row["calls"] for row in counts.values()),
                      successes=sum(row["successes"] for row in counts.values()),
                      errors=sum(row["errors"] for row in counts.values()), action_counts=counts,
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
                      input_unchanged_checks=sum(row["calls"] for row in counts.values()),
                      alias_checks=sum(row["successes"] for row in counts.values()))
        (output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException as exc:
        failure = dict(status="BLOCKED_SHARED_ORACLE_LOCK" if isinstance(exc, BlockingIOError) else "FAIL_RANKN_SHAPE_VIEWS_REFERENCE",
                       completed_cases=completed, action_counts=counts, process_id=os.getpid(),
                       exception_type=type(exc).__name__, message=str(exc), traceback=traceback.format_exc(),
                       elapsed_seconds=time.monotonic() - started)
        (output / "failure.json").write_text(json.dumps(failure, indent=2, sort_keys=True) + "\n")
        raise
    finally:
        if lock is not None:
            lock.close()


if __name__ == "__main__":
    main()
