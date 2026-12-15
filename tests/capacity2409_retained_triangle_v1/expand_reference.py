#!/usr/bin/env python3
"""Actual pinned Torch expand225 collector; --emit-cases emits inputs only."""
import argparse
import fcntl
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import platform
import stat
import sys
import time
import traceback
import weakref

VERSION = "2.15.0+cpu"
GIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
WHEEL = dict(bytes=209530490, sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3")
ANCHOR = "0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"
CASE_COUNT = 3836
POPULATION = "95fa70a520ea6dae95a5f1782201ef25d191b5c62924d798d4db7aa10d198b35"
DTYPES = {0: ("float32", 4), 1: ("bool", 1), 2: ("int64", 8),
          4: ("float64", 8), 5: ("float16", 2), 6: ("bfloat16", 2), 7: ("int32", 4)}
BITS = {
    7: (0, 1, 0xffffffff, 0x80000000, 0x7fffffff, 0x01000001, 17, 999),
    0: (0, 0x80000000, 0x3F800000, 0xBF800000, 0x7F800000, 0xFF800000, 0x7FC01234, 0x7F800001),
    1: (0, 1, 2, 255, 128, 127, 3, 254),
    2: (0, 1, (1 << 64) - 1, 1 << 63, (1 << 63) - 1, (1 << 53) + 1, 17, 999),
    4: (0, 1 << 63, 0x3FF0000000000000, 0xBFF0000000000000,
        0x7FF0000000000000, 0xFFF0000000000000, 0x7FF8000000001234, 0x7FF0000000000001),
    5: (0, 0x8000, 0x3C00, 0xBC00, 0x7C00, 0xFC00, 0x7E35, 0x7C01),
    6: (0, 0x8000, 0x3F80, 0xBF80, 0x7F80, 0xFF80, 0x7FC5, 0x7F81),
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def file_identity(path):
    path = Path(path).resolve(strict=True)
    before = path.stat()
    need(stat.S_ISREG(before.st_mode), "regular file: " + str(path))
    size, h = 0, hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            size += len(block)
            h.update(block)
    after = path.stat()
    fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns", "st_mode")
    need(all(getattr(before, k) == getattr(after, k) for k in fields) and size == before.st_size,
         "file changed while read: " + str(path))
    return dict(bytes=size, sha256=h.hexdigest())


def recipe(dtype, shape, strides=None, offset=0, storage_elements=None, seed=0):
    shape = list(shape)
    if strides is None:
        steps, step = [], 1
        for size in reversed(shape):
            steps.append(step)
            step *= max(1, size)
        strides = list(reversed(steps))
    else:
        strides = list(strides)
    minimum = offset + 1 + sum((n - 1) * s for n, s in zip(shape, strides)) if math.prod(shape) else 0
    storage_elements = max(minimum, offset) if storage_elements is None else storage_elements
    need(len(shape) == len(strides) and storage_elements >= minimum and offset <= storage_elements, "recipe geometry")
    width, patterns = DTYPES[dtype][1], BITS[dtype]
    raw = b"".join(patterns[(i + seed) % len(patterns)].to_bytes(width, "little") for i in range(storage_elements))
    return dict(dtype=dtype, shape=shape, strides=strides, offset=offset, storage_elements=storage_elements,
                width=width, physical_hex=raw.hex())


def other(dtype, shape, seed):
    return recipe(dtype, shape, [0] * len(shape), 1, 3, seed)


def cases():
    rows = []
    def add(name, source, sizes=None, target=None):
        row = dict(id=name, input=source, action=2 if target is not None else 1)
        row["other" if target is not None else "sizes"] = target if target is not None else list(sizes)
        rows.append(row)
    codes = [0, 1, 2, 4, 5, 6]
    for di, dtype in enumerate([*codes, 7]):
        od = 0 if dtype == 7 else codes[(di + 1) % len(codes)]
        for rank in range(65):
            shape = [1] * rank
            if rank >= 2:
                shape[-1] = 2
            source = recipe(dtype, shape, offset=1, storage_elements=5, seed=rank)
            prefix = f"d{dtype}-r{rank}"
            add(prefix + "-identity", source, shape)
            add(prefix + "-preserve", source, [-1] * rank)
            add(prefix + "-stretch", source, [3] if rank == 0 else [3] + shape[1:])
            target = [2] + shape if rank < 64 else [2] + shape[1:]
            add(prefix + "-as", source, target=other(od, target, rank + 3))
            if rank < 64:
                add(prefix + "-leading-singleton", source, [1] + shape)
        geometries = [
            ("scalar-offset", [], [], 2, 5, [[], [1], [3], [1, 1], [2, 1, 3], [0], [1, 0], [0, 2]]),
            ("singleton-strides", [1, 1], [7, 9], 1, 4, [[1, 3, 1], [3, 1], [1, 1, 1], [1, 0, 1], [0, 1], [0, 0]]),
            ("empty-stride", [0], [7], 0, 0, [[1, 0], [2, 0], [-1], [1, -1], [0, 0]]),
            ("gapped-singleton", [1], [7], 1, 3, [[0], [1], [3], [1, 1], [3, 1], [1, 3], [2, 1, 3]]),
            ("gapped-column", [2, 1], [5, 11], 2, 9, [[2, 3], [1, 2, 3], [4, 2, 1], [-1, -1], [-1, 3]]),
            ("gapped-row", [1, 2], [99, 3], 2, 7, [[3, 2], [1, 3, 2], [1, 1, 2], [0, 2], [-1, -1]]),
            ("transpose-offset", [2, 1, 3], [1, 0, 2], 1, 10, [[2, 4, 3], [1, 2, 1, 3], [2, 0, 3], [-1, -1, -1]]),
            ("overlapping-source", [2, 1, 3], [0, 23, 0], 3, 6, [[2, 7, 3], [1, 2, 1, 3], [2, 0, 3]]),
            ("empty-offset", [0, 1], [11, 5], 2, 4, [[0, 3], [2, 0, 3], [-1, 0], [1, 0, 1]]),
            ("empty-dimension-limit", [1, 0], [17, 9], 0, 0, [[262144, 0], [0, 262144, 0], [1, 1, 0]]),
            ("maximum-singleton-stride", [1], [(1 << 63) - 1], 0, 1, [[1, 1], [1, 1, 1], [1, 3], [0]]),
        ]
        for label, shape, strides, offset, storage, targets in geometries:
            source = recipe(dtype, shape, strides, offset, storage, di)
            for number, sizes in enumerate(targets):
                add(f"d{dtype}-{label}-{number}", source, sizes)
                if all(n >= 0 for n in sizes):
                    add(f"d{dtype}-{label}-{number}-as", source, target=other(od, sizes, number))
        empty = recipe(dtype, [0] + [1] * 63, [0] * 63 + [9], storage_elements=0)
        add(f"d{dtype}-rank64-empty", empty, [0] + [2] * 3 + [1] * 60)
        add(f"d{dtype}-rank64-empty-as", empty, target=other(od, [0] + [2] * 3 + [1] * 60, 0))
        invalid = [
            ("lower-rank", [2, 1], [2]), ("lower-rank-scalar", [2, 1], []),
            ("non-singleton", [2], [3]), ("non-singleton-zero", [2], [0]),
            ("empty-to-singleton", [0], [1]), ("empty-to-positive", [0], [2]),
            ("leading-preserve", [1], [-1, 1]), ("leading-preserve-scalar", [], [-1]),
            ("negative-singleton", [1], [-2]), ("negative-source-axis", [2], [-2]),
            ("negative-leading", [1], [-2, 1]), ("negative-scalar", [], [-2]),
            ("minimum-signed-size", [1], [-(1 << 63)]),
        ]
        for label, shape, target in invalid:
            source = recipe(dtype, shape, storage_elements=4, seed=2)
            add(f"d{dtype}-reject-{label}", source, target)
            if all(n >= 0 for n in target):
                add(f"d{dtype}-reject-{label}-as", source, target=other(od, target, 1))
    original = rows[:2676]
    need(digest(original) == "bebc4f7e36194e32530510223414020de2828250c97f003de35bc069025f42c7",
         "every original2676 recipe remains an identical ordered prefix")
    for row in list(rows):
        if row["input"]["dtype"] != 7 and row["action"] == 2:
            old_target = row["other"]
            target = recipe(7, old_target["shape"], old_target["strides"],
                            old_target["offset"], old_target["storage_elements"], 0)
            add(row["id"] + "-target-int32", row["input"], target=target)
    need(len({r["id"] for r in rows}) == len(rows) == CASE_COUNT and digest(rows) == POPULATION,
         "frozen3836 original plus Int32 and both mixed-target populations")
    return rows



def make_tensor(torch, row):
    backing = bytearray.fromhex(row["physical_hex"])
    dtype = getattr(torch, DTYPES[row["dtype"]][0])
    base = torch.frombuffer(backing, dtype=dtype) if backing else torch.empty(0, dtype=dtype)
    value = torch.as_strided(base, row["shape"], row["strides"], row["offset"]).detach()
    need(not value.requires_grad and value.grad_fn is None, "reference inputs must be no-AD")
    return value, backing


def snapshot(value, dtype, source=None):
    physical = bytes(value.untyped_storage())
    shape, strides = list(value.shape), list(value.stride())
    offset, count, width = value.storage_offset(), value.numel(), value.element_size()
    logical = bytearray()
    if count:
        for coords in itertools.product(*(range(n) for n in shape)):
            at = width * (offset + sum(i * s for i, s in zip(coords, strides)))
            need(0 <= at and at + width <= len(physical), "actual address outside Storage")
            logical.extend(physical[at:at + width])
    need(len(logical) == count * width, "actual logical byte count")
    out = dict(dtype=dtype, torch_dtype=str(value.dtype), shape=shape, strides=strides, offset=offset,
               numel=count, width=width, storage_bytes=len(physical), logical_hex=logical.hex(),
               physical_hex=physical.hex(), version=value._version)
    if source is not None:
        out["shares_storage"] = value.untyped_storage()._cdata == source.untyped_storage()._cdata
    return out


def identity(value, source):
    return dict(tensor_impl=int(value._cdata), storage_impl=int(value.untyped_storage()._cdata),
                storage_data_ptr=value.untyped_storage().data_ptr(), tensor_data_ptr=value.data_ptr(),
                version=value._version, is_view=value._is_view(), base_is_input=value._base is source,
                requires_grad=value.requires_grad,
                grad_fn=None if value.grad_fn is None else type(value.grad_fn).__name__)


def observe(torch, row):
    source, backing = make_tensor(torch, row["input"])
    dtype = row["input"]["dtype"]
    item = dict(row, input_before=snapshot(source, dtype), input_identity=identity(source, source))
    target, target_backing = None, None
    if row["action"] == 2:
        target, target_backing = make_tensor(torch, row["other"])
        item["other_before"] = snapshot(target, row["other"]["dtype"])
    try:
        result = source.expand(tuple(row["sizes"])) if row["action"] == 1 else source.expand_as(target)
    except (RuntimeError, ValueError, IndexError, TypeError, OverflowError) as exc:
        item["outcome"] = dict(status="error", exception_type=type(exc).__name__,
                               exception_module=type(exc).__module__, message=str(exc))
        item["input_after"] = snapshot(source, dtype)
        if target is not None:
            item["other_after"] = snapshot(target, row["other"]["dtype"])
        return item
    item["outcome"] = dict(status="success", result=snapshot(result, dtype, source),
                           identity=identity(result, source))
    item["input_after"] = snapshot(source, dtype)
    if target is not None:
        item["other_after"] = snapshot(target, row["other"]["dtype"])
    item["mutations"] = []
    for on, number in (("input", 0), ("result", 1)):
        (source if on == "input" else result).fill_(number)
        mutation = dict(target=on, value=number, input=snapshot(source, dtype),
                        result=snapshot(result, dtype, source), external_input_hex=bytes(backing).hex())
        if target is not None:
            mutation.update(other=snapshot(target, row["other"]["dtype"]),
                            external_other_hex=bytes(target_backing).hex())
        item["mutations"].append(mutation)
    weak = weakref.ref(source)
    del source
    retained = weak() is not None
    after_release = snapshot(result, dtype)
    # The actual C++ base identity is distinct from Python weak-reference facts.
    base_impl = None if result._base is None else int(result._base._cdata)
    del result
    item["lifetime"] = dict(input_retained_by_view=retained, base_tensor_impl_after_input_release=base_impl,
                            result_after_input_release=after_release,
                            input_released_after_view_release=weak() is None)
    return item


def source_identities(repository):
    names = ("tests/capacity2409_retained_triangle_v1/expand_reference.py", "tests/capacity2409_retained_triangle_v1/expand_review.py",
             "tools/current_runtime/rankn_clone_common_v1/upstream/ExpandUtils.cpp",
             "compatibility/pytorch-oracle-lock.json", "compatibility/pytorch-official-wheel-members.json")
    return {name: file_identity(repository / name) for name in names}


def installed_members(torch, anchor):
    root = Path(torch.__file__).resolve().parent.parent
    need(Path(torch._C.__file__).resolve() == root / "torch/_C.cpython-312-x86_64-linux-gnu.so",
         "actual extension outside pinned package")
    rewritten = anchor["captured_core_members"]["original-wheel-RECORD"]
    observed = {}
    for name, row in anchor["members"].items():
        if row["kind"] != "file" or name == rewritten:
            continue
        path = root / name
        need(path.resolve().is_relative_to(root), "member escapes installed root")
        observed[name] = file_identity(path)
        need(observed[name] == {key: row[key] for key in ("bytes", "sha256")}, "installed bytes differ: " + name)
    need(len(observed) == 12567, "all immutable official wheel members")
    return dict(root=str(root), count=len(observed), members=observed)


def dump(path, value):
    with path.open("x") as stream:
        stream.write(canonical(value) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--output", type=Path)
    mode.add_argument("--emit-cases", type=Path)
    parser.add_argument("--wheel", type=Path)
    parser.add_argument("--repository", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--lock", type=Path)
    args = parser.parse_args()
    rows = cases()
    if args.emit_cases is not None:
        args.emit_cases.parent.mkdir(parents=True, exist_ok=True)
        with args.emit_cases.open("x") as stream:
            for row in rows:
                stream.write(canonical(row) + "\n")
        print(canonical(dict(status="INPUT_RECIPES_ONLY", count=len(rows), population_sha256=digest(rows),
                             cases=file_identity(args.emit_cases), torch_executed=False)))
        return
    need(args.wheel is not None, "actual reference requires --wheel")
    need(sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize, "use Python -I -B without -O")
    need(sys.version_info[:2] == (3, 12) and platform.python_implementation() == "CPython"
         and platform.machine() == "x86_64" and sys.platform == "linux", "Linux x86-64 CPython3.12 required")
    repository = args.repository.resolve(strict=True)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.rankn-expand225.reference.v1", status="RUNNING",
                  torch_executed=False, native_executed=False, count=0, planned_count=len(rows),
                  population_sha256=digest(rows),
                  custody_scope="original wheel and all immutable installed wheel members before/after; actual process maps",
                  supported_domain="CPU strided no-AD; dtypes0/1/2/4/5/6/7; ranks0..64")
    started, lock = time.monotonic(), None
    try:
        if args.lock is not None:
            path = args.lock.resolve(strict=True)
            lock = path.open("rb")
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            st = os.fstat(lock.fileno())
            report["lock"] = dict(path=str(path), device=st.st_dev, inode=st.st_ino,
                                  flock="LOCK_EX|LOCK_NB", held_before_torch_import=True)
        report["sources_before"] = source_identities(repository)
        report["wheel_before"] = file_identity(args.wheel)
        need(report["wheel_before"] == WHEEL, "official pinned wheel identity")
        anchor_path = repository / "compatibility/pytorch-official-wheel-members.json"
        need(file_identity(anchor_path)["sha256"] == ANCHOR, "fixed official member anchor")
        anchor = json.loads(anchor_path.read_bytes())
        need(anchor["wheel"]["sha256"] == WHEEL["sha256"] and len(anchor["members"]) == 13337, "member anchor census")
        for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
            os.environ[name] = "1"
        os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
        need("torch" not in sys.modules, "Torch imported before reference admission")
        import torch
        need(str(torch.__version__) == VERSION and torch.version.git_version == GIT, "Torch version/build pin")
        need(all(getattr(torch.version, name, None) is None for name in ("cuda", "hip", "xpu")), "CPU-only reference")
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        need(torch.backends.cpu.get_cpu_capability() == "AVX2", "AVX2 reference capability")
        installed_before = installed_members(torch, anchor)
        dump(output / "installed-before.json", installed_before)
        libtorch = str(Path(installed_before["root"]) / "torch/lib/libtorch_cpu.so")
        maps_before = Path("/proc/self/maps").read_text()
        need(libtorch in maps_before, "actual pinned libtorch_cpu mapping")
        (output / "maps-before.txt").write_text(maps_before)
        report["process"] = dict(pid=os.getpid(), executable=str(Path(sys.executable).resolve()),
                                 python=file_identity(sys.executable), script=file_identity(__file__),
                                 python_version=sys.version, argv=sys.orig_argv,
                                 platform=dict(system=sys.platform, machine=platform.machine()),
                                 flags={k: getattr(sys.flags, k) for k in
                                        ("isolated", "ignore_environment", "no_user_site", "dont_write_bytecode", "optimize")},
                                 torch_version=str(torch.__version__), torch_git=torch.version.git_version)
        counts = {"1": {"success": 0, "error": 0}, "2": {"success": 0, "error": 0}}
        with (output / "cases.jsonl").open("x") as stream:
            for row in rows:
                report["torch_executed"] = True
                actual = observe(torch, row)
                stream.write(canonical(actual) + "\n")
                counts[str(row["action"])][actual["outcome"]["status"]] += 1
                report["count"] += 1
        installed_after = installed_members(torch, anchor)
        dump(output / "installed-after.json", installed_after)
        need(installed_before == installed_after, "immutable installation changed")
        maps_after = Path("/proc/self/maps").read_text()
        need(libtorch in maps_after, "actual pinned mapping after execution")
        (output / "maps-after.txt").write_text(maps_after)
        report["sources_after"], report["wheel_after"] = source_identities(repository), file_identity(args.wheel)
        need(report["sources_before"] == report["sources_after"] and report["wheel_before"] == report["wheel_after"],
             "reference sources or original wheel changed")
        report.update(status="PASS_ACTUAL_PINNED_TORCH_EXPAND_REFERENCE", counts=counts,
                      observations=file_identity(output / "cases.jsonl"), immutable_installed_members=12567,
                      artifacts={n: file_identity(output / n) for n in
                                 ("installed-before.json", "installed-after.json", "maps-before.txt", "maps-after.txt")})
    except BaseException as exc:
        report.update(status="FAIL_EXPAND_REFERENCE", exception_type=type(exc).__name__,
                      message=str(exc), traceback=traceback.format_exc())
        raise
    finally:
        report["elapsed_seconds"] = time.monotonic() - started
        dump(output / "report.json", report)
        if lock is not None:
            lock.close()
    print(canonical({k: report[k] for k in ("status", "count", "counts", "population_sha256", "torch_executed", "native_executed")}))


if __name__ == "__main__":
    main()

