#!/usr/bin/env python3
"""Differential native view geometry and F32 expansion-gradient checks."""

import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]

FIXTURES = [
    ("scalar", (), None, None, 0, (2, 3)),
    ("scalar_identity", (), None, None, 0, ()),
    ("scalar_ones", (), None, None, 0, (1, 1)),
    ("scalar_empty", (), None, None, 0, (0, 3)),
    ("row", (1, 3), None, None, 0, (4, 3)),
    ("identity", (1, 3), None, None, 0, (-1, -1)),
    ("leading", (1, 3), None, None, 0, (2, 4, 3)),
    ("leading_one", (1, 3), None, None, 0, (1, -1, -1)),
    ("empty_row", (1, 3), None, None, 0, (0, 3)),
    ("column", (3, 1), None, None, 0, (3, 4)),
    ("column_empty", (3, 1), None, None, 0, (-1, 0)),
    ("two_singletons", (1, 1, 3), None, None, 0, (2, 4, -1)),
    ("strided", (20,), (1, 3), (10, 2), 1, (4, 3)),
    ("overlap", (1,), (1, 3), (0, 0), 0, (4, 3)),
    ("offset", (20,), (3, 1), (2, 1), 3, (3, 4)),
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--torch-path", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.torch_path.resolve()))
    import torch
    if torch.__version__ != "2.15.0+cpu" or torch.version.git_version != "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e":
        raise SystemExit("the pinned torch 2.15.0+cpu build is required")
    sys.path.insert(0, str(ROOT / "bindings/python"))
    import heptatorch as ht
    args.output.mkdir(parents=True, exist_ok=False)
    digest = hashlib.sha256(args.binary.read_bytes()).hexdigest()
    before = hashlib.sha256((ROOT / "bindings/python/heptatorch/_tensor.py").read_bytes()).hexdigest()
    records = []
    sessions = 0

    def tbytes(tensor):
        dense = tensor.detach().reshape(-1).clone(memory_format=torch.contiguous_format)
        return bytes(dense.view(torch.uint8).tolist()).hex()

    def compare(name, actual, expected):
        row = {"case": name, "actual": actual, "expected": expected, "passed": actual == expected}
        records.append(row)
        with (args.output / "observations.jsonl").open("a") as stream:
            stream.write(json.dumps(row) + "\n")

    for fixture, shape, view_shape, view_strides, offset, target in FIXTURES:
        for tracked, computed in ((False, False), (True, False), (True, True)):
            name = f"{fixture}-tracked{int(tracked)}-computed{int(computed)}"
            sessions += 1
            with ht.TensorSession(args.binary, expected_sha256=digest,
                                  trace_directory=args.output / "traces" / name) as session:
                count = math.prod(shape)
                raw = struct.pack("<" + "f" * count, *[index / 8 + 0.25 for index in range(count)])
                hx = session.from_bytes(raw, shape, dtype=ht.float32, requires_grad=tracked)
                tx = torch.frombuffer(bytearray(raw), dtype=torch.float32).clone().reshape(shape).requires_grad_(tracked)
                hp, tp = (hx * 2, tx * 2) if computed else (hx, tx)
                if view_shape is not None:
                    hp, tp = hp.as_strided(view_shape, view_strides, offset), tp.as_strided(view_shape, view_strides, offset)
                ty = tp.expand(target)
                expected = {"shape": list(ty.shape), "stride": list(ty.stride()),
                            "offset": ty.storage_offset(), "raw": tbytes(ty),
                            "storage_alias": ty.untyped_storage().data_ptr() == tp.untyped_storage().data_ptr(),
                            "requires_grad": ty.requires_grad}
                try:
                    hy = hp.expand(target)
                    meta, parent_meta = hy.metadata(), hp.metadata()
                    actual = {"shape": list(meta.shape), "stride": list(meta.strides),
                              "offset": meta.storage_offset_bytes // 4, "raw": hy.to_bytes().hex(),
                              "storage_alias": meta.storage_id == parent_meta.storage_id,
                              "requires_grad": meta.requires_grad}
                except Exception as error:
                    actual = {"error": type(error).__name__, "message": str(error)}
                    hy = None
                compare(name + "-geometry", actual, expected)
                if tracked:
                    tloss = ty.sum()
                    tloss.backward(retain_graph=True)
                    expected_grad = tbytes(tx.grad)
                    tloss.backward()
                    expected_second = tbytes(tx.grad)
                    try:
                        if hy is None:
                            raise RuntimeError("expand did not create a native output")
                        hloss = hy.sum()
                        hloss.backward(retain_graph=True)
                        grad = hx.grad
                        actual_grad = grad.to_bytes().hex()
                        grad.release()
                        hloss.backward()
                        grad = hx.grad
                        actual_second = grad.to_bytes().hex()
                        grad.release()
                    except Exception as error:
                        actual_grad = {"error": type(error).__name__, "message": str(error)}
                        actual_second = {"not_executed": "native view or first backward failed"}
                    compare(name + "-gradient", actual_grad, expected_grad)
                    compare(name + "-accumulated-gradient", actual_second, expected_second)
                session.audit()
    invalid = [((1, 3), (3,)), ((1, 3), (4, 4)), ((1, 3), (-1, 4, 3)),
               ((), (-1,)), ((3, 1), (0, 4))]
    for index, (shape, target) in enumerate(invalid):
        sessions += 1
        with ht.TensorSession(args.binary, expected_sha256=digest,
                              trace_directory=args.output / "traces" / f"invalid-{index}") as session:
            hx = session.ones(shape, requires_grad=True)
            tx = torch.ones(shape, requires_grad=True)
            try:
                hx.expand(target)
                actual = "accepted"
            except Exception as error:
                actual = type(error).__name__
            try:
                tx.expand(target)
                expected = "accepted"
            except Exception as error:
                expected = type(error).__name__
            compare(f"invalid-{index}", actual, expected)
            session.audit()
    after = hashlib.sha256((ROOT / "bindings/python/heptatorch/_tensor.py").read_bytes()).hexdigest()
    result = {"format": "heptatorch.tracked-f32-expand.v1", "binary_sha256": digest,
              "torch_version": torch.__version__, "torch_git": torch.version.git_version,
              "sessions": sessions, "cases": len(records), "passed": sum(row["passed"] for row in records),
              "failures": [row for row in records if not row["passed"]],
              "tensor_source_sha256": before, "source_unchanged": before == after}
    (args.output / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
    return int(bool(result["failures"]) or before != after)


if __name__ == "__main__":
    raise SystemExit(main())
