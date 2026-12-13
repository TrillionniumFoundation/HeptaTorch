#!/usr/bin/env python3
"""Actual ordinary Torch F64 add/sub/mul with independent value expectations."""
import argparse
import collections
import fcntl
import gc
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
import weakref


def identity_module():
    path = Path(__file__).with_name("reference_identity.py")
    spec = importlib.util.spec_from_file_location("f64_reference_custody", path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec"), value.__dict__)
    return value


class Backing(bytearray):
    """Exact raw storage with an independently observable Python lifetime."""


def snapshot(value, pin):
    physical, width = bytes(value.untyped_storage()), value.element_size()
    shape, strides, offset, count = list(value.shape), list(value.stride()), value.storage_offset(), value.numel()
    logical = bytearray()
    for coordinate in itertools.product(*(range(size) for size in shape)):
        at = width * (offset + sum(i * step for i, step in zip(coordinate, strides)))
        pin.need(0 <= at <= len(physical) - width, "ordinary actual Tensor address")
        logical.extend(physical[at:at + width])
    pin.need(len(logical) == width * count, "exact logical byte census")
    return dict(dtype=str(value.dtype), shape=shape, strides=strides, offset=offset, numel=count,
                width=width, storage_bytes=len(physical), physical_hex=physical.hex(),
                logical_hex=logical.hex(), version=value._version, is_view=value._is_view())


def identity(value):
    storage = value.untyped_storage()
    return dict(tensor_impl=int(value._cdata), python_object_id=id(value), storage_impl=int(storage._cdata),
                storage_data_ptr=storage.data_ptr(), tensor_data_ptr=value.data_ptr(), version=value._version,
                dtype=str(value.dtype), device=str(value.device), layout=str(value.layout),
                requires_grad=value.requires_grad, grad_fn=None if value.grad_fn is None else type(value.grad_fn).__name__,
                is_leaf=value.is_leaf, is_view=value._is_view(), is_conj=value.is_conj(), is_neg=value.is_neg())


def collect_case(torch, pin, fixtures, sample, progress):
    tensors, refs, collected = {}, {}, []

    def watch(name, value):
        refs[name] = weakref.ref(value, lambda unused, name=name: collected.append(name))

    def make_root(name, recipe):
        backing = Backing.fromhex(recipe["physical_hex"])
        watch(name + "_backing", backing)
        base = torch.frombuffer(backing, dtype=torch.float64)
        root = torch.as_strided(base, recipe["shape"], recipe["strides"], recipe["offset"]).detach()
        watch(name, root)
        return root

    tensors["left"] = make_root("left", sample["left"])
    tensors["right"] = tensors["left"] if sample["same_handle"] else make_root("right", sample["right"])
    input_names = tuple(refs)
    initial = {}
    for key in ("left", "right"):
        initial[key] = dict(snapshot=snapshot(tensors[key], pin), identity=identity(tensors[key]))
        pin.need(initial[key]["snapshot"] == fixtures.snapshot(sample[key]), "entire actual input matches fixture")
        pin.need(tensors[key]._base is None and not tensors[key].requires_grad, "ordinary detached input")
    pin.need((initial["left"]["identity"]["tensor_impl"] == initial["right"]["identity"]["tensor_impl"])
             is sample["same_handle"], "declared same-handle relation")
    calls = []
    for action, operation in fixtures.ACTIONS.items():
        progress.update(case=sample["id"], stage=operation)
        name = "out_" + operation
        tensors[name] = getattr(torch, operation)(tensors["left"], tensors["right"])
        watch(name, tensors[name])
        observed, actual = snapshot(tensors[name], pin), identity(tensors[name])
        for field, expected in sample["expected"][str(action)].items():
            pin.need(observed[field] == expected, (sample["id"], operation, field, "independent Cartesian F64 value"))
        pin.need(actual["version"] == 0 and actual["requires_grad"] is False and actual["grad_fn"] is None
                 and actual["is_leaf"] and not actual["is_view"] and tensors[name]._base is None
                 and actual["device"] == "cpu" and actual["layout"] == "torch.strided"
                 and not actual["is_conj"] and not actual["is_neg"], "fresh ordinary noAD output")
        for key in ("left", "right"):
            pin.need(actual["storage_impl"] != initial[key]["identity"]["storage_impl"]
                     and actual["tensor_impl"] != initial[key]["identity"]["tensor_impl"], "output owns independent Storage")
            pin.need(dict(snapshot=snapshot(tensors[key], pin), identity=identity(tensors[key])) == initial[key],
                     "entire input physical bytes, geometry, Version and identity unchanged")
        for previous in calls:
            pin.need(actual["storage_impl"] != previous["identity"]["storage_impl"]
                     and actual["tensor_impl"] != previous["identity"]["tensor_impl"], "all three outputs are distinct")
        calls.append(dict(action=action, operation=operation, snapshot=observed, identity=actual,
                          expected_sha256=fixtures.digest(sample["expected"][str(action)]),
                          inputs_after={key: dict(snapshot=snapshot(tensors[key], pin), identity=identity(tensors[key]))
                                        for key in ("left", "right")}))
    del tensors["left"], tensors["right"]
    gc.collect()
    after_inputs = {name: ref() is not None for name, ref in refs.items()}
    pin.need(all(not after_inputs[name] for name in input_names), "fresh outputs retain neither input Tensor nor input backing")
    after_release = {}
    for call in calls:
        name = "out_" + call["operation"]
        observed = dict(snapshot=snapshot(tensors[name], pin), identity=identity(tensors[name]))
        pin.need(observed == {key: call[key] for key in ("snapshot", "identity")}, "complete output survives input release")
        after_release[name] = observed
    tensors.clear()
    gc.collect()
    alive = {name: ref() is not None for name, ref in refs.items()}
    pin.need(not any(alive.values()) and collections.Counter(collected) == collections.Counter(refs.keys()),
             "every actual input, backing and output weak reference collected exactly once")
    return dict(input=sample, input_sha256=fixtures.digest(sample), initial=initial, calls=calls,
                after_inputs_released=after_release, weak_alive_after_inputs=after_inputs,
                final_weak_alive=alive, collected_callbacks=collected, complete_lifetime=True,
                actual_binary_calls=3, inputs_unchanged=True)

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
    progress = {}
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

        observations = output / "observations.jsonl.gz"
        with observations.open("xb") as raw_stream, gzip.GzipFile(fileobj=raw_stream, mode="wb", mtime=0) as stream:
            for number, row in enumerate(rows):
                item = collect_case(torch, pin, inputs, row, progress)
                stream.write((json.dumps(item, sort_keys=True, separators=(",", ":")) + "\n").encode())
                completed = number + 1
                if completed % 28 == 0:
                    print(json.dumps(dict(stage="actual-torch-f64-binary", completed=completed, calls=3 * completed)), flush=True)
        pin.need(completed == 512, "entire fixed ordinary F64 binary population")
        after_package = pin.loaded_members(torch, before_wheel)
        after_wheel = pin.wheel_members(args.wheel)
        after_sources = pin.source_identities()
        pin.need(before_package == after_package and before_wheel == after_wheel and before_sources == after_sources,
                 "collector/package/wheel changed during reference calls")
        maps_after = Path("/proc/self/maps").read_text()
        (output / "maps-after.txt").write_text(maps_after)
        pin.need(after_package["torch/lib/libtorch_cpu.so"]["path"] in maps_after,
                 "pinned libtorch_cpu disappeared from process maps")
        report = dict(status="PASS_DIRECT_RANKN_F64_BINARY_PINNED_TORCH_REFERENCE", cases=completed, calls=3 * completed,
                      lifetime_cases=completed, cases_sha256=pin.POPULATION_SHA,
                      observations=pin.file_identity(observations), observations_sha256=pin.file_identity(observations)["sha256"],
                      source_files_before=before_sources, source_files_after=after_sources,
                      package_files_before=before_package, package_files_after=after_package,
                      wheel_before=before_wheel, wheel_after=after_wheel, lock=lock_record,
                      package_identity_scope="pinned official wheel and three exact loaded members; not all installed dependencies",
                      torch_version=str(torch.__version__), torch_git=torch.version.git_version,
                      python_version=sys.version, executable=sys.executable, process_id=os.getpid(), host=platform.node(),
                      cpu_capability=torch.backends.cpu.get_cpu_capability(), threads=torch.get_num_threads(),
                      interop_threads=torch.get_num_interop_threads(), native_executed=False,
                      full_pytorch_rewrite_complete=False, elapsed_seconds=time.monotonic() - started)
        (output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException as exc:
        failure = dict(status="BLOCKED_SHARED_ORACLE_LOCK" if isinstance(exc, BlockingIOError) else "FAIL_DIRECT_RANKN_F64_BINARY_REFERENCE",
                       completed_cases=completed, progress=progress, process_id=os.getpid(),
                       exception_type=type(exc).__name__, message=str(exc), traceback=traceback.format_exc(),
                       elapsed_seconds=time.monotonic() - started)
        (output / "failure.json").write_text(json.dumps(failure, indent=2, sort_keys=True) + "\n")
        raise
    finally:
        if lock is not None:
            lock.close()


if __name__ == "__main__":
    main()
