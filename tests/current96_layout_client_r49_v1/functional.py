#!/usr/bin/env python3
"""Portable functional clone forwarding and exact byte/layout checks."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback


DTYPES = ("float32", "float64", "int64", "bool", "float16", "bfloat16", "uint8",
          "int8", "int16", "int32", "complex32", "float8_e4m3fn", "float8_e4m3fnuz",
          "float8_e5m2", "float8_e5m2fnuz")


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def tree(root):
    return {p.relative_to(root).as_posix(): pin(p.read_bytes()) for p in sorted(root.rglob("*.py"))}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--client", type=Path, required=True)
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--native-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.client, args.native = args.client.resolve(strict=True), args.native.resolve(strict=True)
    before, native = tree(args.client), pin(args.native.read_bytes())
    assert len(before) == 14 and native["sha256"] == args.native_sha256
    args.output.mkdir(parents=True, exist_ok=False)
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(args.client))
    import heptatorch as ht
    rows = []
    for name in DTYPES:
        dtype = getattr(ht, name)
        width = dtype.itemsize
        raw = (bytes(i % 2 for i in range(8)) if name == "bool" else
               bytes((i * 37 + 11) % 256 for i in range(8 * width)))
        with ht.TensorSession(args.native, expected_sha256=args.native_sha256,
                              trace_directory=args.output / name) as session:
            for transposed in (False, True):
                row, objects = {"dtype": name, "transposed": transposed}, []
                rows.append(row)
                try:
                    root = session.from_bytes(raw, (2, 4), dtype=dtype)
                    objects.append(root)
                    x = root.transpose(0, 1) if transposed else root
                    if x is not root:
                        objects.append(x)
                    indices = (0, 4, 1, 5, 2, 6, 3, 7) if transposed else range(8)
                    expected = b"".join(raw[i * width:(i + 1) * width] for i in indices)
                    assert x.to_bytes() == expected
                    copies = []
                    for kwargs in ({}, {"memory_format": None}, {"memory_format": ht.preserve_format},
                                   {"memory_format": ht.contiguous_format}):
                        y = ht.clone(x, **kwargs)
                        objects.append(y)
                        expected_strides = ((2, 1) if transposed else (4, 1)) if kwargs.get(
                            "memory_format") is ht.contiguous_format else x.stride()
                        assert y.shape == x.shape and y.stride() == expected_strides
                        assert y.dtype is dtype and y.to_bytes() == expected
                        assert y.metadata().storage_id != x.metadata().storage_id
                        copies.append(y)
                    if x is not root:
                        x.release()
                    root.release()
                    assert all(y.to_bytes() == expected for y in copies)
                    assert session.audit()
                    row.update(status="PASS", exact_bytes=pin(expected), copied_variants=len(copies))
                except Exception as exc:
                    row.update(status="FAIL", error={"type": type(exc).__name__, "message": str(exc)},
                               traceback=traceback.format_exc())
                finally:
                    for tensor in reversed(objects):
                        if not tensor._released:
                            tensor.release()
                    assert session.audit()
            if name == "float16":
                x = session.ones((2, 4), dtype=dtype)
                row = {"case": "functional_argument_validation"}
                rows.append(row)
                try:
                    for call in (lambda: ht.clone(1), lambda: ht.clone(x, 0),
                                 lambda: ht.clone(x, memory_format=0), lambda: ht.clone(x, unknown=True)):
                        try:
                            call()
                        except TypeError:
                            pass
                        else:
                            raise AssertionError("functional clone accepted invalid arguments")
                    row.update(status="PASS", public_rejections=4)
                except Exception as exc:
                    row.update(status="FAIL", error={"type": type(exc).__name__, "message": str(exc)})
                finally:
                    x.release()
                    assert session.audit()
    assert tree(args.client) == before and pin(args.native.read_bytes()) == native
    failed = sum(row["status"] != "PASS" for row in rows)
    result = {"schema": "heptatorch.storage-layout-functional.r49.v1", "status": "FAIL" if failed else "PASS",
              "cases": len(rows), "passed": len(rows) - failed, "failed": failed, "rows": rows,
              "client_files": before, "native": native, "runner": pin(Path(__file__).read_bytes()),
              "workers": 1, "native_compiled": False, "torch_executed": False}
    (args.output / "RESULT.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: result[key] for key in ("status", "cases", "passed", "failed")}))
    return bool(failed)


if __name__ == "__main__":
    raise SystemExit(main())
