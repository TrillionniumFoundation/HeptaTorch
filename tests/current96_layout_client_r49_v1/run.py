#!/usr/bin/env python3
"""Check public native layout copies against independent byte and layout oracles."""
import argparse
import contextlib
import hashlib
import itertools
import json
import math
from pathlib import Path
import struct
import sys
import traceback


ADDITIONAL = ("float16", "bfloat16", "uint8", "int8", "int16", "int32", "complex32",
              "float8_e4m3fn", "float8_e4m3fnuz", "float8_e5m2", "float8_e5m2fnuz")
LEGACY = ("float32", "float64", "int64", "bool")
GEOMETRIES = ("scalar", "rank1", "rank2", "rank3", "rank4", "transpose", "gap",
              "offset_gap", "overlap", "empty", "singleton", "permute")


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def files(root):
    return {p.relative_to(root).as_posix(): pin(p.read_bytes()) for p in sorted(root.rglob("*.py"))}


def describe(exc):
    return {"type": type(exc).__name__, "status": getattr(exc, "status", None), "message": str(exc)}


def words(name):
    if name == "float16":
        return struct.pack("<8H", 0, 0x8000, 0x3c00, 0xbc00, 0x7c00, 0xfc00, 0x7e55, 0x7d15)
    if name == "bfloat16":
        return struct.pack("<8H", 0, 0x8000, 0x3f80, 0xbf80, 0x7f80, 0xff80, 0x7fc5, 0x7f85)
    if name == "float32":
        return struct.pack("<8I", 0, 0x80000000, 0x3f800000, 0xbf800000,
                           0x7f800000, 0xff800000, 0x7fc00055, 0x7f800015)
    if name == "float64":
        return struct.pack("<8Q", 0, 1 << 63, 0x3ff0000000000000, 0xbff0000000000000,
                           0x7ff0000000000000, 0xfff0000000000000,
                           0x7ff8000000000055, 0x7ff0000000000015)
    if name == "bool":
        return bytes([0, 1, 1, 0, 0, 1, 0, 1])
    if name in ("uint8", "int8"):
        return bytes([0, 255, 128, 127, 1, 254, 85, 170])
    if name in ("int16", "int32", "int64"):
        bits = {"int16": 16, "int32": 32, "int64": 64}[name]
        return struct.pack("<8" + {16: "h", 32: "i", 64: "q"}[bits],
                           0, -1, -(1 << (bits - 1)), (1 << (bits - 1)) - 1, 1, -2, 85, -86)
    if name.startswith("float8"):
        return bytes([0, 128, 1, 127, 255, 126, 254, 85])
    if name.startswith("complex"):
        return words({"complex32": "float16", "complex64": "float32", "complex128": "float64"}[name]) * 2
    raise AssertionError(name)


def strides(shape):
    result, step = [], 1
    for size in reversed(shape):
        result.append(step)
        step *= max(size, 1)
    return tuple(reversed(result))


def contiguous(shape, stride):
    if math.prod(shape) == 0:
        return True
    expected = 1
    for size, step in reversed(list(zip(shape, stride))):
        if size != 1 and step != expected:
            return False
        expected *= size
    return True


def channels(shape):
    n, c, h, w = shape
    return (h * w * c, 1, w * c, c)


def channel_contiguous(shape, stride):
    expected = 1
    for axis in (1, 3, 2, 0):
        if shape[axis] != 1 and stride[axis] != expected:
            return False
        expected *= shape[axis]
    return True


def gather(raw, width, shape, stride, offset=0):
    return b"".join(raw[(offset + sum(i * s for i, s in zip(index, stride))) * width:
                       (offset + sum(i * s for i, s in zip(index, stride)) + 1) * width]
                    for index in itertools.product(*(range(size) for size in shape)))


def input_case(session, dtype, geometry, objects):
    shape = {"scalar": (), "rank1": (8,), "rank2": (2, 4), "rank3": (2, 2, 2),
             "rank4": (1, 2, 2, 2), "transpose": (2, 4), "gap": (16,),
             "offset_gap": (20,), "overlap": (4,), "empty": (8,),
             "singleton": (8,), "permute": (2, 2, 2)}[geometry]
    count = math.prod(shape)
    raw = (words(dtype.name) * ((count + 7) // 8))[:count * dtype.itemsize]
    root = session.from_bytes(raw, shape, dtype=dtype)
    objects.append(root)
    assert root.to_bytes() == raw, "literal transport changed raw input bits"
    x, offset, layout = root, 0, strides(shape)
    if geometry == "transpose":
        x, shape, layout = root.transpose(0, 1), (4, 2), (1, 4)
    elif geometry == "permute":
        x, shape, layout = root.permute(2, 0, 1), (2, 2, 2), (1, 4, 2)
    elif geometry in ("gap", "offset_gap", "overlap", "empty", "singleton"):
        shape, layout, offset = {
            "gap": ((2, 4), (8, 2), 0), "offset_gap": ((2, 4), (9, 2), 3),
            "overlap": ((2, 4), (0, 1), 0), "empty": ((0, 4), (17, 2), 2),
            "singleton": ((1, 2, 1, 4), (99, 4, 50, 1), 0),
        }[geometry]
        x = root.as_strided(shape, layout, offset)
    if x is not root:
        objects.append(x)
    expected = gather(raw, dtype.itemsize, shape, layout, offset)
    assert x.shape == shape and x.stride() == layout and x.storage_offset() == offset
    assert x.to_bytes() == expected, "native view differs from independent byte gather"
    return x, root, expected, shape, layout


def release_all(objects):
    seen = set()
    errors = []
    for obj in reversed(objects):
        if id(obj) not in seen and not obj._released:
            seen.add(id(obj))
            try:
                obj.release()
            except Exception as exc:
                errors.append(describe(exc))
    return errors


def reject(function, expected):
    try:
        function()
    except expected as exc:
        return describe(exc)
    raise AssertionError("operation did not reject as expected")


def check_copy(y, x, expected, shape, layout, dtype):
    meta, original = y.metadata(), x.metadata()
    assert y is not x and meta.storage_id != original.storage_id, "clone aliases source storage"
    assert meta.version_id != original.version_id, "clone aliases source version state"
    assert meta.dtype is dtype and meta.shape == shape and meta.strides == layout
    assert meta.storage_offset_bytes == 0 and not meta.requires_grad
    assert y.to_bytes() == expected, "copy changed exact payload bytes"


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--client", type=Path, required=True)
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--native-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--baseline", action="store_true")
    args = parser.parse_args()
    args.client, args.native = args.client.resolve(strict=True), args.native.resolve(strict=True)
    before, native = files(args.client), pin(args.native.read_bytes())
    assert len(before) == 14 and native["sha256"] == args.native_sha256
    args.output.mkdir(parents=True, exist_ok=False)
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(args.client))
    import heptatorch as ht
    rows = []

    def record(session, label, function):
        row, objects = {"case": label}, []
        rows.append(row)
        try:
            row.update(function(objects) or {})
            assert session.audit()
            row["status"] = "PASS"
        except Exception as exc:
            row.update(status="FAIL", error=describe(exc), traceback=traceback.format_exc())
        finally:
            errors = release_all(objects)
            if errors:
                row.update(status="FAIL", release_errors=errors)
            try:
                assert session.audit()
                row["audit_after_release"] = True
            except Exception as exc:
                row.update(status="FAIL", audit_error=describe(exc))

    for name in (ADDITIONAL if args.baseline else LEGACY + ADDITIONAL):
        dtype = getattr(ht, name)
        with ht.TensorSession(args.native, expected_sha256=args.native_sha256,
                              trace_directory=args.output / name) as session:
            for geometry in (("rank2", "transpose") if args.baseline else GEOMETRIES):
                def check(objects, geometry=geometry):
                    x, root, expected, shape, layout = input_case(session, dtype, geometry, objects)
                    initial = x.metadata(), root.to_bytes()
                    if args.baseline:
                        rejected = [reject(call, (NotImplementedError, AttributeError, TypeError)) for call in (
                            lambda: x.is_contiguous(), lambda: x.contiguous(),
                            lambda: x.clone(memory_format=ht.preserve_format))]
                        return {"expected_public_rejections": rejected}
                    query = contiguous(shape, layout)
                    assert x.is_contiguous() is query
                    preserve = strides(shape) if geometry in ("gap", "offset_gap", "overlap") else layout
                    copies = []
                    for label, function, expected_strides in (
                        ("default", lambda: x.clone(), preserve),
                        ("preserve", lambda: x.clone(memory_format=ht.preserve_format), preserve),
                        ("none", lambda: x.clone(memory_format=None), preserve),
                        ("contiguous", lambda: x.clone(memory_format=ht.contiguous_format), strides(shape)),
                    ):
                        y = function()
                        objects.append(y)
                        check_copy(y, x, expected, shape, expected_strides, dtype)
                        copies.append(y)
                    y = x.contiguous()
                    if y is not x:
                        objects.append(y)
                        check_copy(y, x, expected, shape, strides(shape), dtype)
                        copies.append(y)
                    assert (y is x) is query and y.contiguous() is y
                    if len(shape) == 4:
                        assert x.is_contiguous(memory_format=ht.channels_last) is channel_contiguous(shape, layout)
                        y = x.clone(memory_format=ht.channels_last)
                        objects.append(y)
                        check_copy(y, x, expected, shape, channels(shape), dtype)
                        copies.append(y)
                        y = x.contiguous(memory_format=ht.channels_last)
                        if y is not x:
                            objects.append(y)
                            check_copy(y, x, expected, shape, channels(shape), dtype)
                            copies.append(y)
                        assert y.contiguous(memory_format=ht.channels_last) is y
                    assert (x.metadata(), root.to_bytes()) == initial, "layout operation mutated source"
                    if x is not root:
                        x.release()
                    root.release()
                    for y in copies:
                        assert y.to_bytes() == expected, "copy lost ownership after source release"
                    return {"shape": shape, "input_strides": layout, "preserve_strides": preserve,
                            "raw_bytes": pin(expected), "copies_survive_source_release": len(copies)}
                record(session, name + "/" + geometry, check)
            if not args.baseline:
                def ownership(objects):
                    x, root, expected, shape, layout = input_case(session, dtype, "transpose", objects)
                    y = x.clone()
                    objects.append(y)
                    old_x, old_y = x._version, y._version
                    y.fill_(0)
                    assert y.to_bytes() == b"\0" * len(expected)
                    assert x.to_bytes() == expected and x._version == old_x
                    assert y._version == old_y + 1
                    root.fill_(1)
                    assert root._version == old_x + 1 and x._version == old_x + 1
                    assert y._version == old_y + 1 and y.to_bytes() == b"\0" * len(expected)
                    x.release()
                    root.release()
                    assert y.to_bytes() == b"\0" * len(expected)
                    return {"independent_bytes": True, "independent_versions": True}
                record(session, name + "/ownership_versions", ownership)
        print(name, "complete", flush=True)

    if not args.baseline:
        with ht.TensorSession(args.native, expected_sha256=args.native_sha256,
                              trace_directory=args.output / "boundaries") as session:
            for rank in range(5, 65):
                def high_rank(objects, rank=rank):
                    x = session.from_bytes(b"\0\x80", (1,) * rank, dtype=ht.float16)
                    objects.append(x)
                    for function in (lambda: x.is_contiguous(), lambda: x.contiguous(),
                                     lambda: x.clone(memory_format=ht.preserve_format)):
                        reject(function, NotImplementedError)
                    return {"rank": rank, "public_rejections": 3}
                record(session, "rank_limit/" + str(rank), high_rank)
            for name in ("complex64", "complex128"):
                def complex_rejected(objects, name=name):
                    dtype = getattr(ht, name)
                    x, root, expected, shape, layout = input_case(session, dtype, "transpose", objects)
                    for function in (lambda: x.is_contiguous(), lambda: x.contiguous(),
                                     lambda: x.clone(memory_format=ht.preserve_format)):
                        reject(function, NotImplementedError)
                    return {"public_rejections": 3}
                record(session, name + "/rejected", complex_rejected)
            for name in ("float16", "bfloat16"):
                for disabled in (False, True):
                    def half_grad(objects, name=name, disabled=disabled):
                        x = session.ones((2, 2), dtype=getattr(ht, name))
                        objects.append(x)
                        x.requires_grad_(True)
                        with ht.no_grad() if disabled else contextlib.nullcontext():
                            for function in (lambda: x.is_contiguous(), lambda: x.contiguous(),
                                             lambda: x.clone(memory_format=ht.preserve_format)):
                                reject(function, NotImplementedError)
                        assert x.requires_grad
                        return {"requires_grad": True, "no_grad": disabled, "public_rejections": 3}
                    record(session, name + "/requires_grad/" + str(disabled), half_grad)
            for name in ("float16", "complex32"):
                def squeezed(objects, name=name):
                    dtype = getattr(ht, name)
                    raw = words(name)
                    root = session.from_bytes(raw, (1, 1, 1, 2, 4), dtype=dtype)
                    objects.append(root)
                    x = root.squeeze()
                    objects.append(x)
                    assert x.shape == (2, 4) and x._rankn
                    assert x.is_contiguous() and x.contiguous() is x
                    y = x.clone(memory_format=ht.preserve_format)
                    objects.append(y)
                    assert y.to_bytes() == raw
                    root.release()
                    x.release()
                    assert y.to_bytes() == raw
                    return {"result_rank": 2, "high_rank_parent_released": True}
                record(session, name + "/squeezed_rankn", squeezed)
            def invalid_arguments(objects):
                x = session.ones((2, 4), dtype=ht.float16)
                objects.append(x)
                count = 0
                for function in (x.is_contiguous, x.contiguous, x.clone):
                    for args_, kwargs in (((0,), {}), ((), {"memory_format": 0}), ((), {"unexpected": True})):
                        reject(lambda: function(*args_, **kwargs), TypeError)
                        count += 1
                for function in (x.clone, x.contiguous):
                    for fmt in (ht.channels_last, ht.channels_last_3d):
                        reject(lambda: function(memory_format=fmt), RuntimeError)
                        count += 1
                assert not x.is_contiguous(memory_format=ht.channels_last)
                assert not x.is_contiguous(memory_format=ht.channels_last_3d)
                return {"public_rejections": count}
            record(session, "invalid_arguments", invalid_arguments)
        for name in ("float32", "float64"):
            for disabled in (False, True):
                with ht.TensorSession(args.native, expected_sha256=args.native_sha256,
                                      trace_directory=args.output / (name + "-grad-" + str(disabled))) as session:
                    def legacy_grad(objects, disabled=disabled, name=name):
                        dtype = getattr(ht, name)
                        root = session.tensor([[1, 2, 3], [4, 5, 6]], dtype=dtype, requires_grad=True)
                        objects.append(root)
                        x = root.transpose(0, 1)
                        objects.append(x)
                        with ht.no_grad() if disabled else contextlib.nullcontext():
                            y = x.clone(memory_format=ht.preserve_format)
                            objects.append(y)
                            z = x.contiguous()
                            objects.append(z)
                            assert y.requires_grad is (not disabled) and z.requires_grad is (not disabled)
                        if not disabled:
                            seed = session.tensor([[1, 2], [3, 4], [5, 6]], dtype=dtype)
                            objects.append(seed)
                            y.backward(seed)
                            grad = root.grad
                            objects.append(grad)
                            assert grad.to_bytes() == struct.pack("<6" + ("f" if name == "float32" else "d"), 1, 3, 5, 2, 4, 6)
                        return {"requires_grad": not disabled, "no_grad": disabled, "legacy_backward": not disabled}
                    record(session, name + "/legacy_grad/" + str(disabled), legacy_grad)
    assert files(args.client) == before and pin(args.native.read_bytes()) == native
    failures = [row for row in rows if row["status"] != "PASS"]
    result = {"schema": "heptatorch.storage-layout-qualification.r49.v1",
              "status": "PASS" if not failures else "FAIL", "baseline": args.baseline,
              "cases": len(rows), "passed": len(rows) - len(failures), "failed": len(failures),
              "client_files": before, "native": native, "runner": pin(Path(__file__).read_bytes()),
              "workers": 1, "native_compiled": False, "source_changed": False, "torch_executed": False,
              "oracle": "independent input bit patterns, coordinate byte gather, layout formulas and ownership invariants",
              "rows": rows}
    (args.output / "RESULT.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: result[key] for key in ("status", "cases", "passed", "failed")}), flush=True)
    return bool(failures)


if __name__ == "__main__":
    raise SystemExit(main())
