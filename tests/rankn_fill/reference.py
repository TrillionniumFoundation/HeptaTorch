#!/usr/bin/env python3
"""Actual ordinary Torch fill_ calls with exact raw scalars and view lifetimes."""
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
import struct
import sys
import time
import traceback
import weakref


def identity_module():
    path = Path(__file__).with_name("reference_identity.py")
    spec = importlib.util.spec_from_file_location("fill_reference_custody", path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


class Backing(bytearray):
    """Exact raw buffer with an observable Python lifetime."""


def scalar(dtype, word):
    if dtype == 1:
        return bool(word)
    if dtype == 2:
        return word - (1 << 64) if word >= 1 << 63 else word
    if dtype == 6:
        return struct.unpack("<f", struct.pack("<I", word << 16))[0]
    width, fmt = {0: (4, "<f"), 4: (8, "<d"), 5: (2, "<e")}[dtype]
    return struct.unpack(fmt, word.to_bytes(width, "little"))[0]


def collect_case(torch, pin, fixtures, sample, progress):
    recipe = sample["input"]
    dtype = getattr(torch, fixtures.DTYPES[recipe["dtype"]][0].removeprefix("torch."))
    tensors, refs, collected, records, identities = {}, {}, [], [], {}

    def watch(name, value):
        refs[name] = weakref.ref(value, lambda unused, name=name: collected.append(name))

    def make_root():
        backing = Backing.fromhex(recipe["physical_hex"])
        watch("backing", backing)
        base = torch.frombuffer(backing, dtype=dtype)
        return torch.as_strided(base, recipe["shape"], recipe["strides"], recipe["offset"]).detach()

    def snapshot(value):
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

    tensors["root"] = make_root()
    watch("root", tensors["root"])
    initial_identity = identity(tensors["root"])
    identities["root"] = initial_identity["tensor_impl"]

    def phase(name, expected):
        progress.update(case=recipe["id"], stage=name)
        observed = {}
        for key in sorted(expected):
            value = tensors[key]
            snap, actual = snapshot(value), identity(value)
            base = value._base
            record = dict(snapshot=snap, identity=actual, base_identity=None if base is None else identity(base),
                          base_snapshot=None if base is None else snapshot(base),
                          base_is_original_object=base is not None and base is refs["root"]())
            observed[key] = record
            pin.need(snap == expected[key], (recipe["id"], name, key, "actual Torch differs from independent Cartesian bytes"))
            pin.need(actual["tensor_impl"] == identities[key] and actual["storage_impl"] == initial_identity["storage_impl"]
                     and actual["storage_data_ptr"] == initial_identity["storage_data_ptr"]
                     and actual["device"] == "cpu" and actual["layout"] == "torch.strided"
                     and actual["requires_grad"] is False and actual["grad_fn"] is None and actual["is_leaf"] is True
                     and actual["is_conj"] is False and actual["is_neg"] is False, "same noAD Tensor and Storage identities")
            if key == "root":
                pin.need(base is None and not actual["is_view"], "detached nonview root")
            else:
                pin.need(base is not None and actual["is_view"] and record["base_is_original_object"]
                         and int(base._cdata) == identities["root"] and base._version == snap["version"],
                         "view retains original root and shared Version")
                wanted = fixtures.snapshot(recipe, bytes.fromhex(snap["physical_hex"]), snap["version"], view=False)
                pin.need(record["base_snapshot"] == wanted, "entire retained root snapshot")
            pin.need(bytes(refs["backing"]()).hex() == snap["physical_hex"], "original backing aliases actual writes")
        record = dict(name=name, tensors=observed, weak_alive={key: ref() is not None for key, ref in refs.items()},
                      collected_callbacks=list(collected))
        records.append(record)
        progress["latest_phase"] = record

    def mutate(target, word):
        value = tensors[target]
        before = identity(value)
        returned = value.fill_(scalar(recipe["dtype"], word))
        pin.need(returned is value and int(returned._cdata) == before["tensor_impl"], "actual fill_ returns its original object")
        pin.need(returned._version == before["version"] + 1, "one Version increment, including empty tensors")
        return dict(target=target, scalar_word=word, returned_self=True, before_identity=before, after_identity=identity(value))

    phase("initial", sample["stages"][0]["tensors"])
    mutations = []
    for index, target in enumerate(("root", "a", "b", "b")):
        progress.update(case=recipe["id"], stage=f"fill-{index + 1}")
        mutations.append(mutate(target, sample["scalar_words"][index]))
        phase(f"fill-{index + 1}", sample["stages"][index + 1]["tensors"])
        if index == 0:
            for child, parent, operation in (("a", "root", sample["operation_a"]), ("b", "a", sample["operation_b"])):
                if operation["opcode"] == 160:
                    tensors[child] = tensors[parent].narrow(*operation["dims"])
                elif operation["opcode"] == 161:
                    tensors[child] = tensors[parent].unsqueeze(*operation["dims"])
                else:
                    pin.need(operation["opcode"] == 159, "ordinary transpose request")
                    tensors[child] = tensors[parent].transpose(*operation["dims"])
                watch(child, tensors[child])
                identities[child] = int(tensors[child]._cdata)
                pin.need(len(set(identities.values())) == len(identities), "fresh actual view Tensor identities")
                phase("view-" + child, {child: sample["view_snapshots"][child]})
        if index == 1:
            del tensors["root"], tensors["a"]
            gc.collect()
            pin.need(refs["root"]() is not None and refs["a"]() is None and refs["backing"]() is not None,
                     "descendant retains real root and backing but releases intermediate view")
            phase("parents-released", {"b": sample["stages"][2]["tensors"]["b"]})
    del tensors["b"]
    gc.collect()
    alive = {key: reference() is not None for key, reference in refs.items()}
    pin.need(not any(alive.values()) and collections.Counter(collected) == collections.Counter(refs.keys()),
             "all four actual weak references collected exactly once")
    records.append(dict(name="reclaimed", tensors={}, weak_alive=alive, collected_callbacks=list(collected)))
    return dict(input=recipe, input_sha256=fixtures.digest(sample), scalar_words=sample["scalar_words"],
                operation_a=sample["operation_a"], operation_b=sample["operation_b"], initial_identity=initial_identity,
                phases=records, mutations=mutations, complete_lifetime=True, actual_fill_calls=4, actual_view_calls=2)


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
                    print(json.dumps(dict(stage="actual-torch-fill", completed=completed, calls=4 * completed)), flush=True)
        pin.need(completed == 168, "entire fixed ordinary fill population")
        after_package = pin.loaded_members(torch, before_wheel)
        after_wheel = pin.wheel_members(args.wheel)
        after_sources = pin.source_identities()
        pin.need(before_package == after_package and before_wheel == after_wheel and before_sources == after_sources,
                 "collector/package/wheel changed during reference calls")
        maps_after = Path("/proc/self/maps").read_text()
        (output / "maps-after.txt").write_text(maps_after)
        pin.need(after_package["torch/lib/libtorch_cpu.so"]["path"] in maps_after,
                 "pinned libtorch_cpu disappeared from process maps")
        report = dict(status="PASS_DIRECT_RANKN_FILL_PINNED_TORCH_REFERENCE", cases=completed, calls=4 * completed,
                      view_calls=2 * completed, lifetime_cases=completed, cases_sha256=pin.POPULATION_SHA,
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
        failure = dict(status="BLOCKED_SHARED_ORACLE_LOCK" if isinstance(exc, BlockingIOError) else "FAIL_DIRECT_RANKN_FILL_REFERENCE",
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
