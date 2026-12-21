#!/usr/bin/env python3
"""Execute the fixed official CPU Torch unary reference and retain all observations."""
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
    spec = importlib.util.spec_from_file_location("unary_reference_identity", path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec"), result.__dict__)
    return result


class Backing(bytearray):
    pass


def snapshot(value, pin):
    raw, width = bytes(value.untyped_storage()), value.element_size()
    shape, strides, offset, count = list(value.shape), list(value.stride()), value.storage_offset(), value.numel()
    logical = bytearray()
    if count:
        for coordinate in itertools.product(*(range(size) for size in shape)):
            at = width * (offset + sum(i * step for i, step in zip(coordinate, strides)))
            pin.need(0 <= at <= len(raw) - width, "every actual input/output physical address")
            logical.extend(raw[at:at + width])
    pin.need(len(logical) == width * count, "whole logical bytes")
    return dict(dtype=str(value.dtype), width=width, shape=shape, strides=strides, offset=offset,
                numel=count, storage_bytes=len(raw), physical_hex=raw.hex(), logical_hex=logical.hex(),
                version=value._version, is_view=value._is_view())


def identity(value):
    storage = value.untyped_storage()
    return dict(tensor_impl=int(value._cdata), storage_impl=int(storage._cdata),
                tensor_data_ptr=value.data_ptr(), storage_data_ptr=storage.data_ptr(),
                version=value._version, requires_grad=value.requires_grad, is_leaf=value.is_leaf,
                is_view=value._is_view(), grad_fn=None if value.grad_fn is None else type(value.grad_fn).__name__,
                device=str(value.device), layout=str(value.layout), is_conj=value.is_conj(), is_neg=value.is_neg())


def collect_case(torch, pin, fixtures, sample):
    values, refs, collected = {}, {}, []
    def watch(name, value):
        refs[name] = weakref.ref(value, lambda unused, name=name: collected.append(name))
    def create(recipe):
        backing = Backing.fromhex(recipe["physical_hex"])
        watch("input_backing", backing)
        dtype = torch.float32 if recipe["dtype"] == 0 else torch.float64
        base = torch.frombuffer(backing, dtype=dtype)
        root = torch.as_strided(base, recipe["shape"], recipe["strides"], recipe["offset"]).detach()
        watch("input", root)
        return root
    values["input"] = create(sample["input"])
    initial = dict(snapshot=snapshot(values["input"], pin), identity=identity(values["input"]))
    pin.need(initial["snapshot"] == fixtures.snapshot(sample["input"]), "literal full input bytes and metadata")
    pin.need(values["input"]._base is None and not values["input"].requires_grad, "detached noAD input")
    calls = []
    for action, operation in fixtures.ACTIONS.items():
        name = "out_" + operation
        values[name] = getattr(torch, operation)(values["input"])
        watch(name, values[name])
        observed, actual = snapshot(values[name], pin), identity(values[name])
        for field, expected in sample["expected"][str(action)].items():
            pin.need(observed[field] == expected, (sample["id"], operation, field, "independent IEEE class expectation"))
        pin.need(actual["version"] == 0 and not actual["requires_grad"] and actual["grad_fn"] is None
                 and actual["is_leaf"] and not actual["is_view"] and values[name]._base is None
                 and actual["device"] == "cpu" and actual["layout"] == "torch.strided"
                 and not actual["is_conj"] and not actual["is_neg"], "fresh noAD root output")
        for field in ("tensor_impl", "storage_impl"):
            pin.need(actual[field] != initial["identity"][field]
                     and all(actual[field] != old["identity"][field] for old in calls), "independent output " + field)
        after = dict(snapshot=snapshot(values["input"], pin), identity=identity(values["input"]))
        pin.need(after == initial, "every input byte, metadata and identity unchanged")
        calls.append(dict(action=action, operation=operation, snapshot=observed, identity=actual,
                          expected_sha256=fixtures.digest(sample["expected"][str(action)]), input_after=after))
    del values["input"]
    gc.collect()
    alive_after_input = {name: ref() is not None for name, ref in refs.items()}
    pin.need(not alive_after_input["input"] and not alive_after_input["input_backing"], "outputs retain no input owner")
    after_release = {}
    for call in calls:
        name = "out_" + call["operation"]
        observed = dict(snapshot=snapshot(values[name], pin), identity=identity(values[name]))
        pin.need(observed == {key: call[key] for key in ("snapshot", "identity")}, "all outputs survive input release")
        after_release[name] = observed
    values.clear()
    gc.collect()
    alive = {name: ref() is not None for name, ref in refs.items()}
    pin.need(not any(alive.values()) and collections.Counter(collected) == collections.Counter(refs.keys()),
             "every weak input/backing/output lifetime ends exactly once")
    return dict(input=sample, input_sha256=fixtures.digest(sample), initial=initial, calls=calls,
                after_input_released=after_release, weak_alive_after_input=alive_after_input,
                final_weak_alive=alive, collected_callbacks=collected,
                complete_lifetime=True, actual_unary_calls=3, inputs_unchanged=True)


def main():
    parser = argparse.ArgumentParser()
    for name in ("output", "wheel", "lock"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    pin = identity_module()
    pin.need(sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize,
             "isolated uncached reference with assertions")
    pin.need(sys.version_info[:2] == (3, 12) and platform.machine() == "x86_64" and sys.platform == "linux",
             "Linux x86-64 CPython 3.12")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    started, completed, lock = time.monotonic(), 0, None
    try:
        lock_path = args.lock.resolve(strict=True)
        pin.need(lock_path == Path(pin.LOCK_PATH).resolve(strict=True), "shared reference lock path")
        lock = lock_path.open("rb")
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        lock_stat = os.fstat(lock.fileno())
        lock_record = dict(path=str(lock_path), device=lock_stat.st_dev, inode=lock_stat.st_ino,
                           flock="LOCK_EX|LOCK_NB", held_before_torch_import=True)
        before_sources = pin.source_identities()
        fixtures, rows = pin.load_cases()
        before_wheel = pin.wheel_members(args.wheel)
        for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
            os.environ[name] = "1"
        os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
        import torch
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        before_package = pin.loaded_members(torch, before_wheel)
        maps_before = Path("/proc/self/maps").read_text()
        (output / "maps-before.txt").write_text(maps_before)
        pin.need(before_package["torch/lib/libtorch_cpu.so"]["path"] in maps_before, "fixed CPU library loaded")
        observations = output / "observations.jsonl.gz"
        with observations.open("xb") as raw_stream, gzip.GzipFile(fileobj=raw_stream, mode="wb", mtime=0) as stream:
            for sample in rows:
                row = collect_case(torch, pin, fixtures, sample)
                stream.write((json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n").encode())
                completed += 1
                if completed % 32 == 0:
                    print(json.dumps(dict(stage="actual-torch-float-unary", completed=completed)), flush=True)
        after_package, after_wheel, after_sources = pin.loaded_members(torch, before_wheel), pin.wheel_members(args.wheel), pin.source_identities()
        pin.need(before_package == after_package and before_wheel == after_wheel and before_sources == after_sources,
                 "reference/package/wheel unchanged across all actual calls")
        maps_after = Path("/proc/self/maps").read_text()
        (output / "maps-after.txt").write_text(maps_after)
        pin.need(before_package["torch/lib/libtorch_cpu.so"]["path"] in maps_after, "fixed CPU library remains loaded")
        report = dict(schema="heptatorch.rankn-float-unary.reference.v1", status="PASS_DIRECT_RANKN_FLOAT_UNARY_PINNED_TORCH_REFERENCE",
                      cases=completed, calls=3 * completed, cases_sha256=fixtures.digest(rows),
                      torch_version=str(torch.__version__), torch_git=torch.version.git_version,
                      cpu_capability=torch.backends.cpu.get_cpu_capability(), threads=torch.get_num_threads(),
                      interop_threads=torch.get_num_interop_threads(), process_id=os.getpid(), lock=lock_record,
                      official_wheel_before=before_wheel, official_wheel_after=after_wheel,
                      loaded_members_before=before_package, loaded_members_after=after_package,
                      source_files_before=before_sources, source_files_after=after_sources,
                      observations_sha256=pin.file_identity(observations)["sha256"],
                      maps_before_sha256=pin.file_identity(output / "maps-before.txt")["sha256"],
                      maps_after_sha256=pin.file_identity(output / "maps-after.txt")["sha256"],
                      native_executed=False, torch_executed=True, full_pytorch_rewrite_complete=False,
                      elapsed_seconds=time.monotonic() - started)
        (output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
        print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException:
        (output / "failure.json").write_text(json.dumps(dict(status="FAIL_FLOAT_UNARY_REFERENCE", completed=completed,
                                                               traceback=traceback.format_exc()), indent=2) + "\n")
        raise
    finally:
        if lock is not None:
            lock.close()


if __name__ == "__main__":
    main()
