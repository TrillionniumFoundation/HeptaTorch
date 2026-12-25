#!/usr/bin/env python3
"""Actual CPython compile gate for the complete portable-oracle input closure."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/pytorch_portable_private_import_origin_oracle_v1"
COMMON = {
    "path": "continuation/pytorch_portable_private_import_origin_oracle_v1/common.py",
    "blob_sha": "25b4e00a48eea22b06d83030c3d609793e1d5f9a",
    "bytes": 16402,
    "sha256": "6bc63fa88bc2de91b3324231e4e05597af2f64c5283dc55723832a0b4c5f6e17"
}

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw,
                                    usedforsecurity=False).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def main():
    parser = argparse.ArgumentParser()
    for name in ("repository", "input", "input-sha256", "output"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    root, output = Path(args.repository).absolute(), Path(args.output).absolute()
    raw = (root / COMMON["path"]).read_bytes()
    if identity(raw) != {k: COMMON[k] for k in ("blob_sha", "bytes", "sha256")}:
        raise ValueError("whole fixed portable common library")
    A = types.ModuleType("portable_compile_common")
    A.__file__ = str(root / COMMON["path"])
    exec(compile(raw, A.__file__, "exec"), A.__dict__)
    A.need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
           and sys.flags.isolated == 1 and sys.flags.no_site == 1
           and sys.flags.dont_write_bytecode == 1 and sys.flags.optimize == 0,
           "actual CPython3.12 isolated no-site no-bytecode preflight")
    A.need(A.plain(root).is_dir() and not A.plain(output).exists()
           and not output.is_relative_to(root), "fresh independent preflight output")
    output.mkdir(parents=False)
    result = dict(schema="heptatorch.portable-frozen-source.preflight.v1",
                  status="FAIL_PORTABLE_SOURCE_PREFLIGHT", actual_CPython_compile=True,
                  actual_Torch_executed=False, actual_CPU_compilation=False, actual_HIA=False,
                  exact_source_oracle_qualification=False, native_numeric_qualification=False,
                  full_PyTorch_qualification=False, files=[], errors=[])
    custody = A.Custody()
    try:
        input_path = A.plain(args.input)
        A.need(input_path == root / PREFIX / "input.json", "fixed portable input path")
        source = custody.read(input_path, limit=8 << 20)
        A.need(identity(source)["sha256"] == args.input_sha256, "whole externally fixed input SHA")
        I = A.decode(source)
        A.need(I["schema"] == "heptatorch.portable-frozen-pytorch-source.input.v1"
               and A.same(I["programs"]["common"], COMMON)
               and Path(__file__).absolute() == root / I["programs"]["preflight"]["path"],
               "complete current preflight and common binding")
        names = [p["path"] for p in I["files"]]
        A.need(names == sorted(set(names)) and len(names) == I["file_count"]
               and sum(p["bytes"] for p in I["files"]) == I["file_bytes"]
               and sum(name.endswith(".py") for name in names) == I["python_files"],
               "complete input census")
        for pin in I["files"]:
            record = dict(path=pin["path"], complete_identity=False, Python_compiled=False)
            try:
                path = root / A.relative(pin["path"])
                body = custody.read(path, pin, limit=8 << 20)
                record["fact"] = custody.facts[str(path)]
                record["complete_identity"] = True
                if pin["path"].endswith(".py"):
                    compile(body, str(path), "exec")
                    record["Python_compiled"] = True
            except BaseException as error:
                record["error"] = dict(type=type(error).__name__, message=str(error),
                                       traceback=traceback.format_exc())
                result["errors"].append(record["error"])
            result["files"].append(record)
        custody.stable()
        A.need(not result["errors"]
               and len(result["files"]) == I["file_count"]
               and sum(row["Python_compiled"] for row in result["files"]) == I["python_files"],
               "every whole runtime input and Python compilation completed")
        result.update(status="PASS_COMPLETE_PORTABLE_SOURCE_PREFLIGHT",
                      complete_input=identity(source), file_count=I["file_count"],
                      python_files=I["python_files"], file_bytes=I["file_bytes"])
    except BaseException as error:
        result["error"] = dict(type=type(error).__name__, message=str(error),
                               traceback=traceback.format_exc())
    fact = A.save(output / "REPORT.json", result)
    print(json.dumps(dict(status=result["status"], report=A.simple(fact)), sort_keys=True))
    return 0 if result["status"] == "PASS_COMPLETE_PORTABLE_SOURCE_PREFLIGHT" else 1

if __name__ == "__main__":
    raise SystemExit(main())
