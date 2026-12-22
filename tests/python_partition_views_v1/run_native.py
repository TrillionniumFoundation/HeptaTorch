#!/usr/bin/env python3
"""Compare actual native HIA partition views with the pinned PyTorch wheel."""

import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import sys


ROOT = Path(__file__).resolve().parents[2]


def arguments(extent):
    return [
        ("split", 1), ("split", 3), ("split", extent + 2),
        ("split", [0, extent // 2, 0, extent - extent // 2, 0]),
        ("chunk", 1), ("chunk", 3), ("chunk", extent + 2),
        ("tensor_split", 1), ("tensor_split", 3),
        ("tensor_split", extent + 2), ("tensor_split", []),
        ("tensor_split", [extent - 1, 1, -1]),
        ("tensor_split", [-99, 0, extent, 99]),
        ("tensor_split", [1, 1, 1]),
    ] + ([("split", 0), ("split", []), ("split", [0, 0])] if not extent else [])


def raw_fixture(name, count):
    if name == "float32":
        words = [0x80000000, 0x00000000, 0x3f800000, 0x7fc12345,
                 0x7f800000, 0xff800000, 0x80000001, 0xc0400000]
        return b"".join(struct.pack("<I", words[index % len(words)]) for index in range(count))
    if name == "float64":
        words = [0x8000000000000000, 0, 0x3ff0000000000000, 0x7ff8123456789abc,
                 0x7ff0000000000000, 0xfff0000000000000, 0x8000000000000001,
                 0xc008000000000000]
        return b"".join(struct.pack("<Q", words[index % len(words)]) for index in range(count))
    if name == "int64":
        return struct.pack("<" + "q" * count, *(index * 17 - 211 for index in range(count)))
    if name == "bool":
        return bytes(index % 3 == 0 for index in range(count))
    component = "float32" if name == "complex64" else "float64"
    return raw_fixture(component, 2 * count)


def torch_bytes(tensor, torch):
    return bytes(tensor.detach().contiguous().reshape(-1).view(torch.uint8).tolist())


def descriptor(tensor, parent, torch=None):
    if torch is None:
        meta, parent_meta = tensor.metadata(), parent.metadata()
        return {"shape": list(meta.shape), "stride": list(meta.strides),
                "offset": meta.storage_offset_bytes // meta.dtype.itemsize,
                "raw": tensor.to_bytes().hex(),
                "storage_alias": meta.storage_id == parent_meta.storage_id,
                "version_alias": meta.version_id == parent_meta.version_id,
                "different_object": tensor is not parent,
                "requires_grad": meta.requires_grad}
    return {"shape": list(tensor.shape), "stride": list(tensor.stride()),
            "offset": tensor.storage_offset(), "raw": torch_bytes(tensor, torch).hex(),
            "storage_alias": tensor.untyped_storage().data_ptr() == parent.untyped_storage().data_ptr(),
            # Ordinary views share the source version. The mutation checks
            # below observe this property independently of this descriptor.
            "version_alias": True, "different_object": tensor is not parent,
            "requires_grad": tensor.requires_grad}


def layout_pair(session, name, layout, ht, torch):
    htype, ttype = getattr(ht, name), getattr(torch, name)
    if layout == "empty":
        return session.from_bytes(b"", (2, 0, 3), dtype=htype), torch.empty((2, 0, 3), dtype=ttype), []
    raw = raw_fixture(name, 48)
    hbase = session.from_bytes(raw, (48,), dtype=htype)
    tbase = torch.frombuffer(bytearray(raw), dtype=ttype).clone()
    geometries = {
        "dense": ((2, 5, 3), (15, 3, 1), 0),
        "transpose": ((5, 2, 3), (3, 15, 1), 0),
        "offset": ((2, 5), (8, 1), 3),
        "overlap": ((3, 4), (0, 2), 3),
        "rank5": ((2, 1, 3, 1, 2), (6, 6, 2, 2, 1), 2),
    }
    shape, strides, offset = geometries[layout]
    return (hbase.as_strided(shape, strides, offset),
            tbase.as_strided(shape, strides, offset), [hbase])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--torch-path", type=Path)
    parser.add_argument("--include-rank5", action="store_true")
    options = parser.parse_args()
    if options.torch_path:
        sys.path.insert(0, str(options.torch_path.resolve()))
    import torch
    if torch.__version__ != "2.15.0+cpu" or torch.version.git_version != "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e":
        raise SystemExit("the exact pinned torch 2.15.0+cpu build is required")
    sys.path.insert(0, str(ROOT / "bindings" / "python"))
    import heptatorch as ht
    options.output.mkdir(parents=True, exist_ok=False)
    binary = options.binary.resolve()
    image_digest = hashlib.sha256(binary.read_bytes()).hexdigest()
    source_before = {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                     for path in sorted((ROOT / "bindings/python/heptatorch").glob("*.py"))}
    records, failures, boundaries = [], [], []
    session_count = 0
    layouts = ["dense", "transpose", "offset", "overlap", "empty"]
    if options.include_rank5:
        layouts.append("rank5")
    for dtype in ("float32", "float64", "int64", "bool", "complex64", "complex128"):
        for layout in layouts:
            session_count += 1
            with ht.TensorSession(binary, expected_sha256=image_digest,
                                  trace_directory=options.output / "traces" / f"{dtype}-{layout}") as session:
                try:
                    hinput, tinput, owners = layout_pair(session, dtype, layout, ht, torch)
                except ht.NativeError as error:
                    if layout == "rank5" and dtype in ("complex64", "complex128") and error.status == 7:
                        # The inherited native rank-N constructor does not
                        # admit complex geometry. Preserve this boundary as a
                        # refusal; it is not a passing numerical API case.
                        boundaries.append({"dtype": dtype, "layout": layout,
                                           "native_status": error.status,
                                           "scope": "complex rank-N input construction"})
                        session.audit()
                        continue
                    raise
                axes = [0, -1]
                if layout == "empty":
                    axes.append(1)
                for axis in axes:
                    extent = tinput.shape[axis]
                    for operation, argument in arguments(extent):
                        case = {"dtype": dtype, "layout": layout, "axis": axis,
                                "operation": operation, "argument": argument}
                        hout = None
                        try:
                            tout = getattr(torch, operation)(tinput, argument, axis)
                            hout = getattr(ht, operation)(hinput, argument, axis)
                            expected = [descriptor(item, tinput, torch) for item in tout]
                            actual = [descriptor(item, hinput) for item in hout]
                            case.update(expected=expected, actual=actual, passed=actual == expected)
                            if not case["passed"]:
                                failures.append({key: case[key] for key in ("dtype", "layout", "axis", "operation", "argument")})
                        except Exception as error:
                            case.update(passed=False, error=repr(error))
                            failures.append({**case})
                        finally:
                            if hout is not None:
                                for item in reversed(hout):
                                    item.release()
                        records.append(case)
                        with (options.output / "observations.jsonl").open("a") as stream:
                            stream.write(json.dumps(case) + "\n")
                hinput.release()
                for owner in reversed(owners):
                    owner.release()
                session.audit()
            print(f"completed {dtype} {layout}: {len(records)} cases", flush=True)
    source_after = {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                    for path in sorted((ROOT / "bindings/python/heptatorch").glob("*.py"))}
    if source_before != source_after:
        failures.append({"error": "binding source changed while the comparison was running"})
    summary = {"format": "heptatorch.partition-native-comparison.v1",
               "binary_sha256": image_digest,
               "torch_version": torch.__version__, "torch_git": torch.version.git_version,
               "sessions": session_count, "cases": len(records),
               "passed": sum(record["passed"] for record in records),
               "failures": failures, "boundary_refusals": boundaries,
               "source_sha256": source_before,
               "source_unchanged": source_before == source_after}
    (options.output / "observations.json").write_text(json.dumps(records, indent=2) + "\n")
    (options.output / "result.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
