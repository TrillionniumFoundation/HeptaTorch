#!/usr/bin/env python3
"""Bounded actual Torch discovery; no HIA or complete-contract qualification."""
import argparse
import fcntl
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def identity(path):
    path = Path(path)
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    return dict(bytes=path.stat().st_size, sha256=digest)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__
    assert sys.version_info[:2] == (3, 12) and platform.machine() == "x86_64"
    args.output.mkdir(parents=True, exist_ok=False)
    source = Path(__file__).read_bytes()
    (args.output / "producer.py").write_bytes(source)
    lock = (ROOT / "build/strict-oracle.lock").open("a+b")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[key] = "1"
    os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
    import torch
    assert torch.__version__ == "2.15.0+cpu"
    assert torch.version.git_version == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    members = [Path(torch.__file__), Path(torch._C.__file__), Path(torch.__file__).parent / "lib/libtorch_cpu.so"]
    before = {str(path): identity(path) for path in members}
    (args.output / "maps-before.txt").write_text(Path("/proc/self/maps").read_text())
    rows = []
    raw_left = bytearray(a for a in range(256) for b in range(256))
    raw_right = bytearray(b for a in range(256) for b in range(256))
    left = torch.frombuffer(raw_left, dtype=torch.bool).reshape(256, 256)
    right = torch.frombuffer(raw_right, dtype=torch.bool).reshape(256, 256)
    (args.output / "left.raw").write_bytes(raw_left)
    (args.output / "right.raw").write_bytes(raw_right)
    for name in ("bitwise_and", "bitwise_or", "bitwise_xor"):
        value = getattr(torch, name)(left, right)
        actual = bytes(value.untyped_storage())
        destination = args.output / (name + ".raw")
        destination.write_bytes(actual)
        truth = bytes(int((bool(a) and bool(b)) if name == "bitwise_and" else
                          (bool(a) or bool(b)) if name == "bitwise_or" else
                          (bool(a) != bool(b))) for a in range(256) for b in range(256))
        rows.append(dict(operation=name, shape=list(value.shape), strides=list(value.stride()),
            dtype=str(value.dtype), offset=value.storage_offset(), version=value._version,
            output=identity(destination), canonical_output=all(v in (0, 1) for v in actual),
            normalized_truth_equal=actual == truth,
            difference_count=sum(a != b for a, b in zip(actual, truth)),
            first_differences=[dict(left=i // 256, right=i % 256, actual=a, normalized=b)
                for i, (a, b) in enumerate(zip(actual, truth)) if a != b][:32]))
    assert bytes(left.untyped_storage()) == raw_left and bytes(right.untyped_storage()) == raw_right
    mixed = []
    bool_words = bytearray([0, 1, 2, 127, 128, 255, 0, 2])
    bool_tensor = torch.frombuffer(bool_words, dtype=torch.bool)
    integers = torch.tensor([0, -1, -2, 1, -(1 << 63), (1 << 63) - 1, -3, 2], dtype=torch.int64)
    for a, b, order in ((bool_tensor, integers, "Bool-I64"), (integers, bool_tensor, "I64-Bool")):
        for name in ("bitwise_and", "bitwise_or", "bitwise_xor"):
            value = getattr(torch, name)(a, b)
            mixed.append(dict(order=order, operation=name, dtype=str(value.dtype),
                strides=list(value.stride()), physical_hex=bytes(value.untyped_storage()).hex(),
                values=value.tolist(), bool_input_hex=bytes(bool_words).hex(), integer_values=integers.tolist()))
    after = {str(path): identity(path) for path in members}
    assert before == after and Path(__file__).read_bytes() == source
    (args.output / "maps-after.txt").write_text(Path("/proc/self/maps").read_text())
    report = dict(schema="heptatorch.bool-bitwise.actual-discovery.v1", status="PASS_ACTUAL_REFERENCE_OBSERVATION",
        torch_version=str(torch.__version__), torch_git=torch.version.git_version,
        cpu_capability=torch.backends.cpu.get_cpu_capability(), python=sys.version,
        interpreter=sys.executable, loaded_members_before=before, loaded_members_after=after,
        exhaustive_Bool_pairs=65536, actions=3, comparisons=196608, mixed_calls=len(mixed),
        Bool_results=rows, mixed_results=mixed, native_executed=False,
        source=identity(Path(__file__)), complete_contract_qualification=False)
    (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "exhaustive_Bool_pairs", "actions", "mixed_calls")}))


if __name__ == "__main__":
    main()
