#!/usr/bin/env python3
"""Actual Torch view chains, shared Version and weak lifetimes; no native calls."""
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

CHAIN_CASES_SHA = "f4f9511b8dca07f4b8e6a7cf136579ddc6bd162db8b6a449ff0a645a87ec4c7f"
POPULATION_SHA = "ed1f7aa54217afd52f76c3e1ec2dcef18b3eeec81adcab1f8de9587cf47dbe60"
EXTRA_FILES = ("chain_cases.py", "chain_reference.py", "collect_chain_reference.py")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sources(pin):
    answer = pin.source_identities()
    own = Path(__file__).resolve().parent
    answer.update({"rankn_views/" + name: pin.file_identity(own / name) for name in EXTRA_FILES})
    pin.need(answer["rankn_views/chain_cases.py"]["sha256"] == CHAIN_CASES_SHA, "frozen chain source")
    return answer


class Backing(bytearray):
    """Exact bytearray buffer protocol with an observable Python lifetime."""


def collect_case(torch, pin, case, counts, progress):
    recipe = case["input"]
    dtype = getattr(torch, recipe["dtype_name"])
    collected, refs, tensors, stages, operations = [], {}, {}, [], []

    def watch(label, value):
        pin.need(label not in refs, "unique weak-reference label")
        refs[label] = weakref.ref(value, lambda ignored, label=label: collected.append(label))

    def make_root():
        backing = Backing.fromhex(recipe["physical_hex"])
        pin.need(len(backing) > 0, "observable nonempty backing, even for logical empties")
        watch("backing", backing)
        base = torch.frombuffer(backing, dtype=dtype)
        return torch.as_strided(base, recipe["shape"], recipe["strides"], recipe["offset"]).detach()

    def snapshot(value):
        physical, width = bytes(value.untyped_storage()), value.element_size()
        shape, strides, offset, count = list(value.shape), list(value.stride()), value.storage_offset(), value.numel()
        logical = bytearray()
        if count:
            for coordinates in itertools.product(*(range(size) for size in shape)):
                at = width * (offset + sum(i * stride for i, stride in zip(coordinates, strides)))
                pin.need(0 <= at and at + width <= len(physical), "actual view logical address")
                logical.extend(physical[at:at + width])
        pin.need(len(logical) == count * width, "actual view logical byte count")
        return dict(shape=shape, strides=strides, offset=offset, numel=count, dtype=str(value.dtype),
                    width=width, storage_bytes=len(physical), physical_hex=physical.hex(), logical_hex=logical.hex())

    def identity(value):
        storage = value.untyped_storage()
        return dict(tensor_impl=int(value._cdata), python_object_id=id(value), storage_impl=int(storage._cdata),
                    storage_data_ptr=storage.data_ptr(), tensor_data_ptr=value.data_ptr(), version=value._version,
                    dtype=str(value.dtype), device=str(value.device), layout=str(value.layout),
                    requires_grad=value.requires_grad, grad_fn=None if value.grad_fn is None else type(value.grad_fn).__name__,
                    is_leaf=value.is_leaf, is_view=value._is_view(), is_conj=value.is_conj(), is_neg=value.is_neg())

    def observe(value):
        base = value._base
        return dict(snapshot=snapshot(value), identity=identity(value),
                    base_identity=None if base is None else identity(base),
                    base_snapshot=None if base is None else snapshot(base),
                    base_is_original_python_object=base is not None and base is refs["root"]())

    tensors["root"] = make_root()
    watch("root", tensors["root"])
    root_identity, root_before = identity(tensors["root"]), snapshot(tensors["root"])
    pin.need(root_before["physical_hex"] == recipe["physical_hex"]
             and all(root_before[key] == recipe[key] for key in ("shape", "strides", "offset", "width")), "fixture raw bytes and geometry")
    pin.need(not root_identity["is_view"] and tensors["root"]._base is None, "detached leaf fixture")
    expected_root, expected_version = root_before, root_identity["version"]

    def phase(name):
        progress["stage"] = name
        observed = {label: observe(value) for label, value in tensors.items()}
        for label, value in observed.items():
            actual, state = value["identity"], value["snapshot"]
            pin.need(actual["dtype"] == "torch." + recipe["dtype_name"] and actual["device"] == "cpu"
                     and actual["layout"] == "torch.strided" and actual["requires_grad"] is False
                     and actual["grad_fn"] is None and actual["is_leaf"] is True
                     and actual["is_conj"] is False and actual["is_neg"] is False, "actual CPU noAD state")
            pin.need(actual["storage_impl"] == root_identity["storage_impl"]
                     and actual["storage_data_ptr"] == root_identity["storage_data_ptr"]
                     and actual["tensor_data_ptr"] == root_identity["tensor_data_ptr"]
                     and actual["version"] == expected_version and state["offset"] == expected_root["offset"]
                     and state["physical_hex"] == expected_root["physical_hex"], "one actual shared Storage and Version")
            if label == "root":
                pin.need(state == expected_root and actual["tensor_impl"] == root_identity["tensor_impl"]
                         and not actual["is_view"] and value["base_identity"] is None, "unchanged true root identity")
            else:
                base = value["base_identity"]
                pin.need(actual["is_view"] is True and base is not None
                         and base["tensor_impl"] == root_identity["tensor_impl"]
                         and base["storage_impl"] == root_identity["storage_impl"]
                         and base["version"] == expected_version and base["is_view"] is False
                         and value["base_snapshot"] == expected_root, "every actual view flattens to original root")
                if "root" in tensors:
                    pin.need(value["base_is_original_python_object"] is True, "live root object identity")
                counts["root_base_observations"] += 1
        alive = {label: reference() is not None for label, reference in refs.items()}
        pin.need(alive["backing"], "actual shared buffer survives while views remain")
        pin.need(bytes(refs["backing"]()).hex() == expected_root["physical_hex"], "Torch still aliases original Python buffer")
        stages.append(dict(name=name, tensors=observed, weak_alive=alive, collected_callbacks=list(collected)))
        if "root" not in tensors:
            counts["readable_views_after_parent_release"] += len(tensors)

    def operation(request):
        progress["stage"] = request["name"]
        parent = request["parent"]
        before = observe(tensors[parent])
        if request["action"] == 1:
            tensors[request["name"]] = tensors[parent].transpose(*request["dims"])
        else:
            pin.need(request["action"] == 2, "declared view action")
            tensors[request["name"]] = tensors[parent].permute(tuple(request["dims"]))
        watch(request["name"], tensors[request["name"]])
        after = observe(tensors[parent])
        pin.need(before == after, "actual view operation mutated its parent")
        operations.append(dict(request=request, parent_before=before, parent_after=after, result=observe(tensors[request["name"]])))
        counts["view_calls"] += 1
        counts["transpose_calls" if request["action"] == 1 else "permute_calls"] += 1

    phase("root-created")
    for request in case["operations"][:4]:
        operation(request)
    phase("views-created")
    progress["stage"] = "actual-fill-in-place"
    mutation = case["mutation"]
    returned_self = tensors[mutation["target"]].fill_(mutation["scalar"]) is tensors[mutation["target"]]
    pin.need(returned_self, "actual fill_ returns its target")
    counts["fill_calls"] += 1
    expected_root = snapshot(tensors["root"])
    expected_version += 1
    pin.need(tensors["root"]._version == expected_version, "fill_ increments shared Version once")
    phase("shared-version-incremented")
    for label in case["first_release"]:
        del tensors[label]
    collected_now = gc.collect()
    pin.need(refs["transposed"]() is None, "flattened view does not retain intermediate transpose")
    watch("retained_root", tensors["descendant"]._base)
    phase("root-and-transpose-python-parents-released")
    operation(case["operations"][4])
    phase("new-view-after-parent-release")
    for label in case["second_release"]:
        del tensors[label]
    collected_now += gc.collect()
    pin.need(refs["permuted"]() is None and refs["identity"]() is None, "flattened descendants do not retain intermediate permutes")
    phase("all-intermediate-python-parents-released")
    for label in case["final_release"]:
        del tensors[label]
    pin.need(not tensors, "all explicit Python Tensor references released")
    collected_now += gc.collect()
    alive = {label: reference() is not None for label, reference in refs.items()}
    pin.need(not any(alive.values()), "all Tensor/root/buffer weak references collectible")
    pin.need(collections.Counter(collected) == collections.Counter(refs.keys()), "each registered weak reference collected exactly once")
    counts["collected_weak_references"] += len(refs)
    counts["complete_lifetimes"] += 1
    stages.append(dict(name="all-python-references-released", tensors={}, weak_alive=alive,
                       collected_callbacks=list(collected), gc_collected=collected_now))
    return dict(case=case, original_root_identity=root_identity, original_root_snapshot=root_before,
                operations=operations, stages=stages, mutation_returned_self=returned_self,
                final_root_version=expected_version, registered_weak_references=list(refs))


def main():
    parser = argparse.ArgumentParser()
    for name in ("output", "wheel", "lock"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    own = Path(__file__).resolve().parent
    pin = load(own / "reference_identity.py", "view_chain_package_identity")
    pin.need(sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize,
             "chain reference requires Python -I -B without -O")
    pin.need(sys.version_info[:2] == (3, 12) and platform.python_implementation() == "CPython"
             and sys.platform == "linux" and platform.machine() == "x86_64", "pinned interpreter platform")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    lock, completed = None, 0
    progress, counts = {}, collections.Counter()
    try:
        lock_path = args.lock.resolve(strict=True)
        pin.need(lock_path == Path(pin.LOCK_PATH).resolve(strict=True), "canonical shared oracle lock")
        lock = lock_path.open("rb")
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        lock_stat = os.fstat(lock.fileno())
        lock_record = dict(path=str(lock_path), device=lock_stat.st_dev, inode=lock_stat.st_ino,
                           flock="LOCK_EX|LOCK_NB", held_before_torch_import=True)
        before_sources = sources(pin)
        cases = load(own / "chain_cases.py", "view_chain_frozen_requests")
        rows = cases.cases()
        pin.need(len(rows) == 208 and pin.digest(rows) == POPULATION_SHA, "frozen chain population")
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
        pin.need(before_package["torch/lib/libtorch_cpu.so"]["path"] in maps_before, "actual loaded libtorch_cpu mapping")
        observations = output / "observations.jsonl.gz"
        with observations.open("xb") as raw_stream, gzip.GzipFile(fileobj=raw_stream, mode="wb", mtime=0) as stream:
            for index, case in enumerate(rows):
                progress["case"] = case["input"]["id"]
                observed = collect_case(torch, pin, case, counts, progress)
                stream.write((json.dumps(observed, sort_keys=True, separators=(",", ":")) + "\n").encode())
                completed = index + 1
                if completed % 32 == 0 or completed == len(rows):
                    print(json.dumps(dict(stage="torch-view-chain-lifetimes", completed=completed, total=len(rows))), flush=True)
        pin.need(completed == counts["complete_lifetimes"] == 208 and counts["view_calls"] == 1040
                 and counts["fill_calls"] == 208 and counts["collected_weak_references"] == 1664, "complete chain and lifetime census")
        after_sources, after_package, after_wheel = sources(pin), pin.loaded_members(torch, before_wheel), pin.wheel_members(args.wheel)
        pin.need(before_sources == after_sources and before_package == after_package and before_wheel == after_wheel,
                 "supplement producer/package/wheel identity remains exact")
        maps_after = Path("/proc/self/maps").read_text()
        (output / "maps-after.txt").write_text(maps_after)
        pin.need(after_package["torch/lib/libtorch_cpu.so"]["path"] in maps_after, "loaded CPU package remains mapped")
        report = dict(status="PASS_RANKN_VIEWS_CHAIN_PINNED_TORCH_REFERENCE", cases=completed, counts=dict(counts),
                      cases_sha256=POPULATION_SHA, observations=pin.file_identity(observations),
                      source_files_before=before_sources, source_files_after=after_sources,
                      package_files_before=before_package, package_files_after=after_package,
                      wheel_before=before_wheel, wheel_after=after_wheel, lock=lock_record,
                      torch_version=str(torch.__version__), torch_git=torch.version.git_version,
                      python_version=sys.version, executable=sys.executable, process_id=os.getpid(), host=platform.node(),
                      cpu_capability=torch.backends.cpu.get_cpu_capability(), threads=torch.get_num_threads(),
                      interop_threads=torch.get_num_interop_threads(), native_executed=False,
                      package_identity_scope="pinned official wheel and three exact loaded package members; not all installed dependencies",
                      elapsed_seconds=time.monotonic() - started)
        (output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps(report, sort_keys=True), flush=True)
    except BaseException as exc:
        failure = dict(status="BLOCKED_SHARED_ORACLE_LOCK" if isinstance(exc, BlockingIOError) else "FAIL_RANKN_VIEWS_CHAIN_REFERENCE",
                       completed_cases=completed, counts=dict(counts), current=progress,
                       exception_type=type(exc).__name__, message=str(exc), traceback=traceback.format_exc(),
                       process_id=os.getpid(), elapsed_seconds=time.monotonic() - started)
        (output / "failure.json").write_text(json.dumps(failure, indent=2, sort_keys=True) + "\n")
        raise
    finally:
        if lock is not None:
            lock.close()


if __name__ == "__main__":
    main()
