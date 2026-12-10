#!/usr/bin/env python3
"""Observe the fixed real Torch Tanhshrink graph before choosing a native formula.

This is an exploratory reference-only record, never a native qualification.
It holds the same process lock used by strict runtime qualifications.
"""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import struct
import sys


def words(tensor):
    return [hex(value & 0xffffffff) for value in tensor.detach().reshape(-1).view(dtype=torch.int32).tolist()]


def main():
    global torch
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--oracle-lock", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.dont_write_bytecode
    assert args.output.is_absolute() and not args.output.exists()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.oracle_lock.open("a+b") as lock:
        print("WAITING_SHARED_ORACLE_LOCK", flush=True)
        fcntl.flock(lock, fcntl.LOCK_EX)
        import torch
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        assert torch.version.git_version == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
        assert os.environ["ATEN_CPU_CAPABILITY"] == "avx2"
        values = [0.0, -0.0, 2**-24, -2**-24, 2**-12, -2**-12,
                  0.125, -0.125, 0.5, -0.5, 1.0, -1.0, 4.0, -4.0,
                  8.0, -8.0, 10.0, -10.0, float("inf"), -float("inf"), float("nan")]
        numeric = []
        for extent in (1, 8, 16, 17, 33):
            for value in values:
                x = torch.full((extent,), value, dtype=torch.float32, requires_grad=True)
                t = x.tanh()
                y = torch.nn.functional.tanhshrink(x)
                for seed_word in (0, 0x80000000, 0x3f800000, 0xbf800000, 0x7f800000):
                    seed_value = struct.unpack("<f", struct.pack("<I", seed_word))[0]
                    seed = torch.full_like(x, seed_value)
                    actual, = torch.autograd.grad(y, x, seed, retain_graph=True)
                    square = t.detach() * t.detach()
                    composed = seed + ((-seed) * (1 - square))
                    simplified = seed * square
                    numeric.append(dict(extent=extent, input=words(x), tanh=words(t),
                        output=words(y), seed_word=hex(seed_word), actual_gradient=words(actual),
                        composite_gradient=words(composed), simplified_gradient=words(simplified)))
        geometry = []
        for shape, stride, extent in (((2, 1, 3), (1, 100, 2), 6),
                                      ((2, 0), (1, 2), 4),
                                      ((33, 3), (0, 1), 3),
                                      ((3, 4), (8, 2), 23)):
            root = torch.full((extent,), 0.5, requires_grad=True)
            x = torch.as_strided(root, shape, stride, 0)
            t = x.tanh()
            y = torch.nn.functional.tanhshrink(x)
            geometry.append(dict(shape=list(shape), input_strides=list(stride),
                tanh_strides=list(t.stride()), output_strides=list(y.stride()),
                output_storage_bytes=y.untyped_storage().nbytes()))
        mutation = []
        for kind in ("input", "output", "saved-tanh"):
            x = torch.tensor([0.5, -1.0], requires_grad=True)
            y = torch.nn.functional.tanhshrink(x)
            saved = y.grad_fn.next_functions[1][0]._saved_result
            saved_before = words(saved)
            with torch.no_grad():
                {"input":x, "output":y, "saved-tanh":saved}[kind].add_(1)
            error = None
            try:
                y.backward(torch.ones_like(y))
            except RuntimeError as exc:
                error = str(exc)
            mutation.append(dict(kind=kind, saved_before=saved_before,
                succeeded=error is None, error=error,
                gradient=None if x.grad is None else words(x.grad)))
        report = dict(schema="heptatorch.tanhshrink-f32.reference-probe.v1",
            status="REFERENCE_ONLY", torch_version=torch.__version__,
            torch_build_commit=torch.version.git_version, python=sys.version,
            torch_init_sha256=hashlib.sha256(Path(torch.__file__).read_bytes()).hexdigest(),
            cpu_capability=torch.backends.cpu.get_cpu_capability(),
            numeric=numeric, geometry=geometry, mutations=mutation,
            native_executed=False, numerical_qualification_transferred=False)
        with args.output.open("x") as stream:
            json.dump(report, stream, sort_keys=True, indent=2)
            stream.write("\n")
        print(json.dumps(dict(status=report["status"], numeric_cases=len(numeric),
            geometry=geometry, mutations=mutation)), flush=True)


if __name__ == "__main__":
    main()
