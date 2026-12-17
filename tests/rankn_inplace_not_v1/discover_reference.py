#!/usr/bin/env python3
"""Observe actual Bool/I64 in-place unary behavior, including alias storage bytes."""
import argparse
import fcntl
import gc
import gzip
import hashlib
import itertools
import json
import os
from pathlib import Path
import platform
import struct
import sys
import traceback

TORCH_VERSION = "2.15.0+cpu"
TORCH_GIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def identity(path):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), "ordinary complete input")
    before = path.stat()
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    after = path.stat()
    fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, key) == getattr(after, key) for key in fields),
         "complete unchanged input while hashing")
    return dict(bytes=after.st_size, sha256=digest)


def cases():
    geometries = [
        ("contiguous", [8], [1], 3),
        ("transpose", [2, 3], [1, 2], 4),
        ("holes", [3, 2], [5, 2], 1),
        ("equal_stride_overlap", [3, 3], [1, 1], 2),
        ("unequal_stride_overlap", [3, 3], [1, 2], 2),
        ("expanded", [2, 3], [0, 1], 2),
        ("all_zero_stride", [2, 3], [0, 0], 2),
        ("singleton_zero_stride", [1, 3, 1], [0, 1, 0], 2),
        ("empty", [2, 0, 3], [0, 93, 2], 3),
        ("channels_last", [2, 2, 2, 3], [12, 1, 6, 2], 1),
        ("rank16", [1] * 15 + [3], [0] * 15 + [2], 2),
        ("rank64", [1] * 63 + [3], [0] * 63 + [2], 2),
    ]
    output = []
    for word in range(256):
        raw = bytearray([37, 0, 255, word, 2, 128, 1, 73])
        output.append(dict(id=f"bool-scalar-{word:03}", dtype=1, shape=[],
                           strides=[], offset=3, physical_hex=raw.hex()))
    integers = [0, 1, -1, 2, -2, -(1 << 63), (1 << 63) - 1,
                0x5555555555555555, -0x5555555555555556]
    for index, word in enumerate(integers):
        raw = b"".join(struct.pack("<q", v) for v in [37, 0, -1, word, 2, -128, 1, 73])
        output.append(dict(id=f"i64-scalar-{index:02}", dtype=2, shape=[],
                           strides=[], offset=3, physical_hex=raw.hex()))
    for dtype in (1, 2):
        words = list(range(256)) if dtype == 1 else integers
        raw = bytes(words) if dtype == 1 else b"".join(struct.pack("<q", words[i % len(words)]) for i in range(256))
        for name, shape, strides, offset in geometries:
            output.append(dict(id=f"d{dtype}-{name}", dtype=dtype, shape=shape,
                               strides=strides, offset=offset, physical_hex=raw.hex()))
    need(len(output) == len({row["id"] for row in output}) == 289, "complete new discovery population")
    return output


def snapshot(value):
    storage = value.untyped_storage()
    physical = bytes(storage)
    width = value.element_size()
    coordinates = itertools.product(*(range(size) for size in value.shape))
    logical = []
    for point in coordinates:
        address = value.storage_offset() + sum(a * b for a, b in zip(point, value.stride()))
        logical.append(physical[address * width:(address + 1) * width].hex())
    return dict(shape=list(value.shape), strides=list(value.stride()),
                offset=value.storage_offset(), numel=value.numel(),
                element_bytes=width, dtype=str(value.dtype),
                physical_hex=physical.hex(), logical_words=logical,
                version=value._version, requires_grad=value.requires_grad,
                grad_fn=None if value.grad_fn is None else type(value.grad_fn).__name__)


def tensor_identity(value):
    return dict(tensor_impl=value._cdata, storage_impl=value.untyped_storage()._cdata,
                data_pointer=value.data_ptr(), storage_pointer=value.untyped_storage().data_ptr())


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--oracle-lock", type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__, "isolated Python with all assertions")
    need(sys.version_info[:2] == (3, 12) and platform.machine() == "x86_64", "fixed architecture/interpreter family")
    args.output.mkdir(parents=True, exist_ok=False)
    source = Path(__file__).read_bytes()
    (args.output / "producer.py").write_bytes(source)
    recipes = cases()
    (args.output / "cases.json").write_text(json.dumps(recipes, sort_keys=True, indent=2) + "\n")
    args.oracle_lock.parent.mkdir(parents=True, exist_ok=True)
    lock = args.oracle_lock.open("a+b")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[key] = "1"
    os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
    import torch
    need(torch.__version__ == TORCH_VERSION and torch.version.git_version == TORCH_GIT,
         "actual fixed PyTorch executable code")
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    members = [Path(torch.__file__), Path(torch._C.__file__), Path(torch.__file__).parent / "lib/libtorch_cpu.so"]
    loaded_before = {str(path): identity(path) for path in members}
    (args.output / "maps-before.txt").write_text(Path("/proc/self/maps").read_text())
    rows, actual_calls, successes, failures = [], 0, 0, 0
    try:
        with gzip.open(args.output / "observations.jsonl.gz", "wt", encoding="utf-8") as stream:
            for recipe in recipes:
                for operator in ("logical_not_", "bitwise_not_"):
                    backing = bytearray.fromhex(recipe["physical_hex"])
                    dtype = torch.bool if recipe["dtype"] == 1 else torch.int64
                    base = torch.frombuffer(backing, dtype=dtype)
                    value = torch.as_strided(base, recipe["shape"], recipe["strides"], recipe["offset"])
                    alias = value.detach()
                    initial = snapshot(value)
                    initial_identity = tensor_identity(value)
                    alias_identity = tensor_identity(alias)
                    base_identity = tensor_identity(base)
                    events = []
                    for iteration in (1, 2):
                        before, alias_before = snapshot(value), snapshot(alias)
                        actual_calls += 1
                        try:
                            result = getattr(value, operator)()
                        except Exception as error:
                            failures += 1
                            events.append(dict(iteration=iteration, status="error", error_type=type(error).__name__,
                                message=str(error), before=before, after=snapshot(value),
                                alias_before=alias_before, alias_after=snapshot(alias),
                                same_input_identity=tensor_identity(value) == initial_identity,
                                same_alias_identity=tensor_identity(alias) == alias_identity,
                                same_base_identity=tensor_identity(base) == base_identity))
                        else:
                            successes += 1
                            events.append(dict(iteration=iteration, status="success", before=before,
                                after=snapshot(value), result=snapshot(result), return_is_self=result is value,
                                result_identity=tensor_identity(result), alias_before=alias_before,
                                alias_after=snapshot(alias),
                                same_input_identity=tensor_identity(value) == initial_identity,
                                same_alias_identity=tensor_identity(alias) == alias_identity,
                                same_base_identity=tensor_identity(base) == base_identity))
                            del result
                    before_release = snapshot(alias)
                    del value, base, backing
                    gc.collect()
                    after_release = snapshot(alias)
                    record = dict(id=recipe["id"], operator=operator, original_recipe=recipe,
                        initial=initial, initial_identity=initial_identity, alias_identity=alias_identity,
                        base_identity=base_identity, events=events,
                        alias_before_parent_release=before_release, alias_after_parent_release=after_release)
                    stream.write(json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n")
                    rows.append(record)
                    del alias
        loaded_after = {str(path): identity(path) for path in members}
        need(loaded_before == loaded_after and Path(__file__).read_bytes() == source,
             "all three actual loaded Torch members and producer remain unchanged")
        (args.output / "maps-after.txt").write_text(Path("/proc/self/maps").read_text())
        with gzip.open(args.output / "observations.jsonl.gz", "rt", encoding="utf-8") as stream:
            readback = [json.loads(line) for line in stream]
        need(readback == rows and actual_calls == 1156 and len(rows) == 578,
             "every actual call and complete gzip EOF read back")
        errors = [dict(id=row["id"], operator=row["operator"], events=[event for event in row["events"] if event["status"] == "error"])
                  for row in rows if any(event["status"] == "error" for event in row["events"])]
        report = dict(schema="heptatorch.inplace-not.actual-discovery.v1",
            status="PASS_COMPLETE_ACTUAL_DISCOVERY_CAPTURE", cases=len(recipes), observation_rows=len(rows),
            actual_Torch_calls=actual_calls, successful_calls=successes, failed_calls=failures,
            torch_version=str(torch.__version__), torch_git=torch.version.git_version,
            cpu_capability=torch.backends.cpu.get_cpu_capability(), python=sys.version, interpreter=sys.executable,
            loaded_members_before=loaded_before, loaded_members_after=loaded_after,
            errors=errors, outputs={p.name: identity(p) for p in args.output.iterdir() if p.is_file()},
            native_executed=False, numerical_native_qualification=False, full_pytorch_rewrite_complete=False,
            scope="289 Bool/I64 recipes, both actual in-place operators twice, all complete alias storage observations")
        (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
        print(json.dumps({key: report[key] for key in ("status", "cases", "observation_rows", "actual_Torch_calls", "successful_calls", "failed_calls")}, sort_keys=True))
    except BaseException:
        (args.output / "failure.json").write_text(json.dumps(dict(captured_rows=len(rows), actual_calls=actual_calls,
            successful_calls=successes, failed_calls=failures, traceback=traceback.format_exc()), sort_keys=True, indent=2) + "\n")
        raise


if __name__ == "__main__":
    main()
