#!/usr/bin/env python3
"""Execute native no_grad cast copies from tracked rank-5..64 tensors."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys
import traceback

sys.dont_write_bytecode = True


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def flatten(value):
    return [x for part in value for x in flatten(part)] if isinstance(value, list) else [value]


def strides(shape):
    stride, result = 1, []
    for size in reversed(shape):
        result.append(stride)
        stride *= max(size, 1)
    return tuple(reversed(result))


def case(session, ht, source_dtype, target_dtype, rank, layout, memory_format):
    shape = (2,) + (1,) * (rank - 2) + (3,)
    values = [-2., -1., 0., 1., 2., 3.]
    raw = struct.pack("<" + ("f" if source_dtype == "float32" else "d") * len(values), *values)
    root = session.from_bytes(raw, shape, dtype=getattr(ht, source_dtype), requires_grad=True)
    source = (root if layout == "contiguous" else
              root.as_strided(tuple(reversed(shape)), tuple(reversed(strides(shape))), 0))
    source_meta = source.metadata()
    expected = values if layout == "contiguous" else [values[i] for i in (0, 3, 1, 4, 2, 5)]
    with ht.no_grad():
        output = source.to(getattr(ht, target_dtype), copy=True,
                           memory_format=getattr(ht, memory_format))
    metadata = output.metadata()
    require(metadata.dtype is getattr(ht, target_dtype), "native destination dtype")
    require(metadata.shape == source_meta.shape, "native destination rank/shape")
    expected_strides = (source_meta.strides if memory_format == "preserve_format"
                        else strides(metadata.shape))
    require(metadata.strides == expected_strides, "native destination strides")
    require(flatten(output.tolist()) == expected, "native cast logical values")
    require(not output.requires_grad and output.is_leaf and output.grad_fn is None,
            "no_grad produces an untracked native leaf")
    require(source.requires_grad and root.requires_grad, "input tracking state is preserved")
    require(metadata.storage_id != source_meta.storage_id, "cast has independent native Storage")
    require(metadata.version_id != source_meta.version_id, "cast has independent VersionCounter")
    require(session.audit(), "audit before parent release")
    if source is not root:
        source.release()
    root.release()
    require(flatten(output.tolist()) == expected, "cast survives source/view public release")
    require(session.audit(), "audit after parent release")
    output.release()
    require(session.audit(), "audit after all public releases")
    return {"shape": metadata.shape, "strides": metadata.strides, "values": expected,
            "requires_grad": False, "is_leaf": True, "native_audit": True}


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--native", type=Path, required=True)
    p.add_argument("--client", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--small", action="store_true")
    args = p.parse_args()
    native = args.native.resolve(strict=True)
    sha = hashlib.sha256(native.read_bytes()).hexdigest()
    client = args.client.resolve(strict=True)
    sys.path.insert(0, str(client))
    import heptatorch as ht
    require(Path(ht.__file__).resolve().is_relative_to(client), "selected client")
    args.output.mkdir(parents=True, exist_ok=False)
    configs = []
    for rank in ((5, 64) if args.small else range(5, 65)):
        for source_dtype, target_dtype in (("float32", "float64"), ("float64", "float32")):
            for layout in ("contiguous", "as_strided"):
                configs.append((source_dtype, target_dtype, rank, layout, "preserve_format"))
    if not args.small:
        for rank in (5, 6, 16, 32, 64):
            for source_dtype in ("float32", "float64"):
                for target_dtype in (source_dtype, "int64"):
                    for layout in ("contiguous", "as_strided"):
                        configs.append((source_dtype, target_dtype, rank, layout, "contiguous_format"))
    rows = []
    for index, config in enumerate(configs):
        row = dict(zip(("source_dtype", "target_dtype", "rank", "layout", "memory_format"), config))
        try:
            with ht.TensorSession(native, expected_sha256=sha,
                                  trace_directory=args.output / "traces" / str(index).zfill(4)) as session:
                row["observations"] = case(session, ht, *config)
            row["passed"] = True
        except Exception as error:
            row.update(passed=False, error_type=type(error).__name__, error=str(error),
                       traceback=traceback.format_exc())
            print(index, config, type(error).__name__, str(error), flush=True)
        rows.append(row)
    report = {"schema": "heptatorch.rankn-native-no-grad-cast.r48.v1", "native_sha256": sha,
              "native": str(native), "client": str(client), "cases": len(rows),
              "passed": sum(row["passed"] for row in rows),
              "failed": sum(not row["passed"] for row in rows), "observations": rows,
              "native_executed": True, "torch_executed": False,
              "full_pytorch_qualification": False, "active_grad_rankn_cast_implemented": False,
              "reference": "exact integral values and independent physical-storage permutation"}
    (args.output / "RESULT.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: report[k] for k in ("cases", "passed", "failed")}), flush=True)
    return int(report["failed"] != 0)


if __name__ == "__main__":
    raise SystemExit(main())
