#!/usr/bin/env python3
"""Real HIA/Torch checks for partition gradients, aliases and index inputs."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import sys
import threading

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--torch-path", type=Path)
    options = parser.parse_args()
    if options.torch_path:
        sys.path.insert(0, str(options.torch_path.resolve()))
    import torch
    if torch.__version__ != "2.15.0+cpu" or torch.version.git_version != "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e":
        raise SystemExit("the exact pinned torch 2.15.0+cpu build is required")
    sys.path.insert(0, str(ROOT / "bindings/python"))
    import heptatorch as ht
    binary = options.binary.resolve()
    digest = hashlib.sha256(binary.read_bytes()).hexdigest()
    sources = {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
               for path in sorted((ROOT / "bindings/python/heptatorch").glob("*.py"))}
    options.output.mkdir(parents=True, exist_ok=False)
    rows = []
    session_count = 0

    def session(name):
        nonlocal session_count
        session_count += 1
        return ht.TensorSession(binary, expected_sha256=digest,
                                trace_directory=options.output / "traces" / name)

    def raw(tensor, is_torch=False):
        if is_torch:
            return bytes(tensor.detach().contiguous().reshape(-1).view(torch.uint8).tolist()).hex()
        return tensor.to_bytes().hex()

    def compare(name, actual, expected):
        record = {"case": name, "actual": actual, "expected": expected, "passed": actual == expected}
        rows.append(record)
        with (options.output / "observations.jsonl").open("a") as stream:
            stream.write(json.dumps(record) + "\n")

    for dtype in ("float32", "float64", "int64", "bool", "complex64", "complex128"):
        for operation, arg in (("split", 3), ("chunk", 3), ("tensor_split", 3)):
            name = f"mutation-{dtype}-{operation}"
            with session(name) as native:
                values = [bool(i % 2) for i in range(8)] if dtype == "bool" else list(range(8))
                if dtype.startswith("complex"):
                    values = [complex(i, -i) for i in range(8)]
                hx = native.tensor(values, dtype=getattr(ht, dtype))
                tx = torch.tensor(values, dtype=getattr(torch, dtype))
                hy, ty = getattr(hx, operation)(arg), getattr(tx, operation)(arg)
                before = hx.metadata().version
                torch_before = tx._version
                fill = 9 + 2j if dtype.startswith("complex") else 9
                hy[1].fill_(fill)
                ty[1].fill_(fill)
                actual = {"parent": raw(hx), "views": [raw(y) for y in hy],
                          "version_deltas": [y.metadata().version - before for y in hy]}
                expected = {"parent": raw(tx, True), "views": [raw(y, True) for y in ty],
                            "version_deltas": [y._version - torch_before for y in ty]}
                compare(name, actual, expected)
                hx.release()
                compare(name + "-parent-release", [raw(y) for y in hy], [raw(y, True) for y in ty])
                for y in reversed(hy):
                    y.release()
                native.audit()

    for dtype in ("float32", "float64"):
        for operation, arg in (("split", [2, 0, 6]), ("chunk", 3),
                               ("tensor_split", [6, 2, -1])):
            for computed in (False, True):
                name = f"gradient-{dtype}-{operation}-computed{int(computed)}"
                with session(name) as native:
                    hx = native.tensor([float(i + 1) for i in range(8)],
                                       dtype=getattr(ht, dtype), requires_grad=True)
                    tx = torch.tensor([float(i + 1) for i in range(8)],
                                      dtype=getattr(torch, dtype), requires_grad=True)
                    hb, tb = (hx * 2, tx * 2) if computed else (hx, tx)
                    ty = getattr(tb, operation)(arg)
                    tterms = [part.sum() * index for index, part in enumerate(ty, 1)]
                    tloss = tterms[0]
                    for term in tterms[1:]:
                        tloss = tloss + term
                    tloss.backward(retain_graph=True)
                    expected_first = raw(tx.grad, True)
                    tloss.backward()
                    expected_second = raw(tx.grad, True)
                    try:
                        hy = getattr(hb, operation)(arg)
                        terms = [part.sum() * index for index, part in enumerate(hy, 1)]
                        hloss = terms[0]
                        for term in terms[1:]:
                            hloss = hloss + term
                        hloss.backward(retain_graph=True)
                        gradient = hx.grad
                        actual_first = raw(gradient)
                        gradient.release()
                        hloss.backward()
                        gradient = hx.grad
                        actual_second = raw(gradient)
                        gradient.release()
                    except Exception as error:
                        actual_first = {"native_error": type(error).__name__, "message": str(error)}
                        actual_second = {"not_executed": "the first backward path failed"}
                    compare(name, actual_first, expected_first)
                    compare(name + "-accumulated", actual_second, expected_second)
                    native.audit()

    with session("index-data") as data, session("index-values") as index_session:
        hx, tx = data.tensor(list(range(8)), dtype=ht.int64), torch.arange(8, dtype=torch.int64)
        for index, (value, dtype) in enumerate(((3, "int64"), ([6, 2, -1], "int64"),
                                               ([], "int64"), (3.0, "float32"),
                                               ([[3]], "int64"))):
            hi = index_session.tensor(value, dtype=getattr(ht, dtype))
            ti = torch.tensor(value, dtype=getattr(torch, dtype))
            try:
                ty = tx.tensor_split(ti)
                expected = [raw(part, True) for part in ty]
            except Exception as error:
                expected = type(error).__name__
            try:
                hy = hx.tensor_split(hi)
                actual = [raw(part) for part in hy]
                for part in reversed(hy):
                    part.release()
            except Exception as error:
                actual = type(error).__name__
            compare(f"index-tensor-{index}", actual, expected)
            hi.release()
        hraw = index_session.tensor([6, 99, 2, 99, -1], dtype=ht.int64)
        hstride = hraw.as_strided((3,), (2,), 0)
        tstride = torch.tensor([6, 99, 2, 99, -1], dtype=torch.int64).as_strided((3,), (2,), 0)
        hy, ty = hx.tensor_split(hstride), tx.tensor_split(tstride)
        compare("strided-cross-session-indices", [raw(y) for y in hy], [raw(y, True) for y in ty])
        for y in hy:
            y.release()
        hstride.release()
        hraw.release()
        for index, (value, dtype) in enumerate(((2, "int64"), ([2], "int64"),
                                               (2.8, "float64"), (True, "bool"),
                                               (2 + 0j, "complex64"), (2 + 1j, "complex128"),
                                               ([2, 3], "int64"), (float("nan"), "float64"),
                                               (float("inf"), "float64"))):
            hi = index_session.tensor(value, dtype=getattr(ht, dtype))
            ti = torch.tensor(value, dtype=getattr(torch, dtype))
            try:
                expected = [raw(part, True) for part in tx.split(ti)]
            except Exception as error:
                expected = type(error).__name__
            try:
                hy = hx.split(hi)
                actual = [raw(part) for part in hy]
                for part in reversed(hy):
                    part.release()
            except Exception as error:
                actual = type(error).__name__
            compare(f"split-tensor-size-{index}", actual, expected)
            hi.release()
        hx.release()
        data.audit()
        index_session.audit()

    with session("reciprocal-a") as a, session("reciprocal-b") as b:
        xa, xb = a.tensor(list(range(8)), dtype=ht.int64), b.tensor(list(range(8)), dtype=ht.int64)
        ia, ib = a.tensor([2, 6], dtype=ht.int64), b.tensor([3, 5], dtype=ht.int64)
        barrier = threading.Barrier(2)

        def partition(source, indices):
            barrier.wait(timeout=10)
            ys = source.tensor_split(indices)
            result = [y.tolist() for y in ys]
            for y in ys:
                y.release()
            return result

        with ThreadPoolExecutor(max_workers=2) as pool:
            fa, fb = pool.submit(partition, xa, ib), pool.submit(partition, xb, ia)
            compare("reciprocal-session-locks", [fa.result(timeout=20), fb.result(timeout=20)],
                    [[[0, 1, 2], [3, 4], [5, 6, 7]], [[0, 1], [2, 3, 4, 5], [6, 7]]])
        for tensor in (xa, xb, ia, ib):
            tensor.release()
        a.audit()
        b.audit()
    sources_after = {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                     for path in sorted((ROOT / "bindings/python/heptatorch").glob("*.py"))}
    summary = {"format": "heptatorch.partition-lifecycle.v1", "binary_sha256": digest,
               "torch_version": torch.__version__, "torch_git": torch.version.git_version,
               "sessions": session_count, "cases": len(rows),
               "passed": sum(row["passed"] for row in rows),
               "failures": [row for row in rows if not row["passed"]],
               "source_sha256": sources, "source_unchanged": sources == sources_after}
    (options.output / "result.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    return int(bool(summary["failures"]) or not summary["source_unchanged"])


if __name__ == "__main__":
    raise SystemExit(main())
