#!/usr/bin/env python3
"""Collect actual fixed-version Torch repeat/tile observations at SymInt boundaries."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import torch

HERE = Path(__file__).resolve().parent
VERSION = "2.15.0+cpu"
COMMIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
FACTORS = (-(1 << 63), -(1 << 63) + 1, -(1 << 62) - 2,
           -(1 << 62) - 1, -(1 << 62), -(1 << 62) + 1,
           -17, -2, -1, 0, 1, (1 << 63) - 1)

def pin(path):
    raw = path.read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not (sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__):
        raise ValueError("run private Torch Python with -I -B")
    if torch.__version__ != VERSION or torch.version.git_version != COMMIT:
        raise ValueError("exact selected CPU Torch required")
    torch.set_num_threads(1)
    rows, messages = [], {}
    for dtype_id, dtype in ((0, torch.float32), (1, torch.bool), (2, torch.int64),
                            (4, torch.float64), (5, torch.float16), (6, torch.bfloat16)):
        for shape, axis in (((0,), 0), ((2, 0, 3), 1), ((0, 1), 0)):
            source = torch.empty(shape, dtype=dtype, device="cpu")
            for action in (1, 2):
                for factor in FACTORS:
                    factors = [1] * len(shape)
                    factors[axis] = factor
                    row = dict(dtype=dtype_id, shape=list(shape), axis=axis,
                               action=action, factors=factors)
                    before = source._version
                    try:
                        value = source.repeat(factors) if action == 1 else torch.tile(source, factors)
                        row.update(status="success", output_shape=list(value.shape),
                                   output_strides=list(value.stride()), output_numel=value.numel(),
                                   output_storage_bytes=value.untyped_storage().nbytes(),
                                   output_version=value._version)
                    except (RuntimeError, IndexError, OverflowError) as error:
                        message = str(error)
                        digest = hashlib.sha256(message.encode()).hexdigest()
                        messages[digest] = message
                        row.update(status="error", exception_type=type(error).__name__, message_sha256=digest)
                    row["input_unchanged"] = source._version == before and tuple(source.shape) == shape
                    if not row["input_unchanged"]:
                        raise AssertionError("source changed")
                    rows.append(row)
    report = dict(schema="heptatorch.repeat-empty-guard.actual-boundary-reference.v1",
                  status="PASS_ACTUAL_TORCH_BOUNDARY_CAPTURE", torch_executed=True,
                  torch_version=torch.__version__, torch_git=torch.version.git_version,
                  torch_file=pin(Path(torch.__file__)), producer=pin(Path(__file__)),
                  upstream={name: pin(HERE / "upstream" / name) for name in ("SymInt.h", "SymIntArrayRef.h", "LICENSE")},
                  cases=len(rows), successes=sum(r["status"] == "success" for r in rows),
                  errors=sum(r["status"] == "error" for r in rows),
                  rows=rows, messages=messages, native_executed=False,
                  whole_wheel_custody_reverified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "cases", "successes", "errors", "torch_version", "torch_git")}, sort_keys=True))

if __name__ == "__main__":
    main()
