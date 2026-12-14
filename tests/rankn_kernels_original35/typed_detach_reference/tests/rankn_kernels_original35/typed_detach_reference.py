#!/usr/bin/env python3
"""Actual pinned Torch detach on three exact old inputs and shared-Version lifetimes."""
import argparse
import collections
import fcntl
import gc
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import sys
import time
import traceback
import weakref

HERE = Path(__file__).resolve().parent
IDENTITY_SHA = "df7c32d2fd12d515c479ae0d44988b96ea8385e9d5c6e12d20cb0ef6da75577a"
EXTRA = ("typed_detach_cases.py", "typed_detach_reference.py", "typed_detach_collect.py")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def identity_helper():
    path = HERE.parent / "rankn_views/reference_identity.py"
    if hashlib.sha256(path.read_bytes()).hexdigest() != IDENTITY_SHA:
        raise ValueError("unchanged wheel/package identity helper")
    return load(path, "typed_detach_actual_wheel_identity")


def source_identities(pin):
    result = pin.source_identities()
    result.update({"rankn_kernels_original35/" + name: pin.file_identity(HERE / name) for name in EXTRA})
    return result


class Backing(bytearray):
    """Buffer storage with an independently observable Python lifetime."""


def collect_case(torch, pin, case):
    refs, collected, tensors, stages = {}, [], {}, []

    def watch(name, tensor):
        refs[name] = weakref.ref(tensor, lambda ignored, name=name: collected.append(name))

    def root():
        backing = Backing.fromhex(case["physical_hex"])
        watch("backing", backing)
        return torch.frombuffer(backing, dtype=getattr(torch, case["dtype_name"]))

    def observe(tensor):
        storage = tensor.untyped_storage()
        raw = bytes(storage)
        return dict(dtype=str(tensor.dtype), shape=list(tensor.shape), strides=list(tensor.stride()),
                    offset=tensor.storage_offset(), numel=tensor.numel(), width=tensor.element_size(),
                    storage_bytes=len(raw), physical_hex=raw.hex(), logical_hex=raw.hex(),
                    tensor_impl=int(tensor._cdata), python_object_id=id(tensor),
                    storage_impl=int(storage._cdata), storage_data_ptr=storage.data_ptr(),
                    tensor_data_ptr=tensor.data_ptr(), version=tensor._version, device=str(tensor.device),
                    layout=str(tensor.layout), requires_grad=tensor.requires_grad,
                    grad_fn=None if tensor.grad_fn is None else type(tensor.grad_fn).__name__,
                    is_leaf=tensor.is_leaf, is_view=tensor._is_view(), base_is_none=tensor._base is None,
                    is_conj=tensor.is_conj(), is_neg=tensor.is_neg())

    tensors["root"] = root()
    watch("root", tensors["root"])
    initial = observe(tensors["root"])
    pin.need(initial["physical_hex"] == case["physical_hex"] and initial["version"] == 0,
             "exact original dense-two input and initial Version")

    def phase(name, version):
        actual = {label: observe(tensor) for label, tensor in tensors.items()}
        for label, value in actual.items():
            pin.need(value["dtype"] == "torch." + case["dtype_name"]
                     and value["width"] == case["width"] and value["shape"] == [2]
                     and value["strides"] == [1] and value["numel"] == 2 and value["offset"] == 0,
                     "unchanged dtype and exact legacy geometry")
            pin.need(value["device"] == "cpu" and value["layout"] == "torch.strided"
                     and value["requires_grad"] is False and value["grad_fn"] is None
                     and value["is_leaf"] is True and value["is_view"] is False
                     and value["base_is_none"] is True and value["is_conj"] is False and value["is_neg"] is False,
                     "actual detached noAD alias has no retained Tensor base")
            pin.need(value["version"] == version and value["storage_impl"] == initial["storage_impl"]
                     and value["storage_data_ptr"] == initial["storage_data_ptr"]
                     and value["tensor_data_ptr"] == initial["tensor_data_ptr"], "shared actual Storage and Version")
        if len(actual) == 2:
            pin.need(actual["root"]["tensor_impl"] != actual["alias"]["tensor_impl"]
                     and actual["root"]["python_object_id"] != actual["alias"]["python_object_id"]
                     and actual["root"]["physical_hex"] == actual["alias"]["physical_hex"],
                     "fresh Tensor identity and exact shared physical bytes")
        pin.need(refs["backing"]() is not None, "buffer remains owned while alias remains")
        pin.need(all(bytes(refs["backing"]()).hex() == row["physical_hex"] for row in actual.values()),
                 "actual Torch retains and aliases original Python buffer")
        stages.append(dict(name=name, tensors=actual, weak_alive={k: r() is not None for k, r in refs.items()},
                           collected_callbacks=list(collected)))

    phase("root-created", 0)
    before = observe(tensors["root"])
    tensors["alias"] = tensors["root"].detach()
    watch("alias", tensors["alias"])
    pin.need(observe(tensors["root"]) == before, "actual detach leaves root unchanged")
    phase("detached-alias-created", 0)
    pin.need(tensors["alias"].fill_(case["companion_alias_fill"]) is tensors["alias"], "actual alias fill returns self")
    phase("alias-mutated-shared-version", 1)
    pin.need(tensors["root"].fill_(case["companion_root_fill"]) is tensors["root"], "actual root fill returns self")
    phase("root-mutated-shared-version", 2)
    del tensors["root"]
    gc.collect()
    pin.need(refs["root"]() is None, "detached alias does not retain source Tensor")
    phase("root-reference-released-alias-readable", 2)
    del tensors["alias"]
    gc.collect()
    alive = {name: reference() is not None for name, reference in refs.items()}
    pin.need(not any(alive.values()) and collections.Counter(collected) == collections.Counter(refs.keys()),
             "all root/alias/backing weak references collected exactly once")
    stages.append(dict(name="all-references-released", tensors={}, weak_alive=alive, collected_callbacks=list(collected)))
    return dict(case=case, stages=stages, actual_detach_calls=1, actual_fill_calls=2,
                source_unchanged_by_detach=True, detached_alias_has_no_base=True,
                root_collectible_while_alias_survives=True, complete_weak_lifetime=True)


def main():
    parser = argparse.ArgumentParser()
    for name in ("output", "wheel", "lock"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    pin = identity_helper()
    pin.need(sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize,
             "actual reference requires Python -I -B without -O")
    pin.need(sys.version_info[:2] == (3, 12) and platform.python_implementation() == "CPython"
             and sys.platform == "linux" and platform.machine() == "x86_64", "pinned interpreter platform")
    args.output.mkdir(parents=True, exist_ok=False)
    started, lock, completed = time.monotonic(), None, 0
    try:
        path = args.lock.resolve(strict=True)
        pin.need(path == Path(pin.LOCK_PATH).resolve(strict=True), "canonical strict shared oracle lock")
        lock = path.open("rb")
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        st = os.fstat(lock.fileno())
        sources_before = source_identities(pin)
        cases = load(HERE / "typed_detach_cases.py", "typed_detach_literal_old_inputs")
        rows = cases.cases()
        before_wheel = pin.wheel_members(args.wheel)
        for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
            os.environ[key] = "1"
        os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
        import torch
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        before_package = pin.loaded_members(torch, before_wheel)
        maps = Path("/proc/self/maps").read_text()
        pin.need(before_package["torch/lib/libtorch_cpu.so"]["path"] in maps, "actual loaded library mapping")
        (args.output / "maps-before.txt").write_text(maps)
        observations = args.output / "observations.jsonl.gz"
        with observations.open("xb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as output:
            for row in rows:
                result = collect_case(torch, pin, row)
                output.write((json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n").encode())
                completed += 1
        sources_after = source_identities(pin)
        after_package, after_wheel = pin.loaded_members(torch, before_wheel), pin.wheel_members(args.wheel)
        pin.need(sources_before == sources_after and before_package == after_package and before_wheel == after_wheel,
                 "actual producer/package/wheel unchanged")
        maps = Path("/proc/self/maps").read_text()
        pin.need(after_package["torch/lib/libtorch_cpu.so"]["path"] in maps, "library remains mapped")
        (args.output / "maps-after.txt").write_text(maps)
        report = dict(status="PASS_TYPED_DETACH_PINNED_TORCH_REFERENCE", cases=completed,
                      actual_detach_calls=3, actual_fill_calls=6, complete_lifetimes=3,
                      cases_sha256=cases.digest(rows), observations=pin.file_identity(observations),
                      source_files_before=sources_before, source_files_after=sources_after,
                      package_files_before=before_package, package_files_after=after_package,
                      wheel_before=before_wheel, wheel_after=after_wheel,
                      lock=dict(path=str(path), device=st.st_dev, inode=st.st_ino,
                                flock="LOCK_EX|LOCK_NB", held_before_torch_import=True),
                      torch_version=str(torch.__version__), torch_git=torch.version.git_version,
                      executable=sys.executable, python_version=sys.version, process_id=os.getpid(), host=platform.node(),
                      cpu_capability=torch.backends.cpu.get_cpu_capability(), threads=torch.get_num_threads(),
                      interop_threads=torch.get_num_interop_threads(), native_executed=False,
                      scope="only three exact historical noAD dense-two opcode19 requests and their detached alias lifetimes",
                      elapsed_seconds=time.monotonic() - started)
        pin.need(completed == 3, "complete three-label reference")
        (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
        print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException as exc:
        report = dict(status="BLOCKED_SHARED_ORACLE_LOCK" if isinstance(exc, BlockingIOError) else "FAIL_TYPED_DETACH_REFERENCE",
                      cases_completed=completed, exception_type=type(exc).__name__, error=str(exc),
                      traceback=traceback.format_exc(), elapsed_seconds=time.monotonic() - started)
        (args.output / "failure.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
        raise
    finally:
        if lock is not None:
            lock.close()


if __name__ == "__main__":
    main()
