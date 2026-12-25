#!/usr/bin/env python3
"""Compile every fixed Python input before the finite power collector starts."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import traceback

def need(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def physical(st):
    return {key: str(getattr(st, key)) for key in (
        "st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
        "st_size", "st_mtime_ns", "st_ctime_ns")}

def whole(path, expected=None, limit=32 << 20):
    for part in (path, *path.parents):
        need(not part.is_symlink(), "complete original regular path")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and 0 <= before.st_size <= limit, "complete regular file within fixed bound")
    raw = path.read_bytes()
    need(len(raw) == before.st_size and physical(before) == physical(path.lstat()),
         "whole stable file")
    pin = identity(raw)
    if expected is not None:
        need(pin == {key: expected[key] for key in pin}, "all three exact fixed identities")
    return raw, dict(path=str(path), **pin, stat=physical(before))

def main():
    parser = argparse.ArgumentParser()
    for name in ("repository", "input", "input-sha256", "output"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    root, ip, out = map(lambda s: Path(s).absolute(), (args.repository, args.input, args.output))
    need(not out.exists() and out.parent.is_dir() and not out.is_relative_to(root),
         "fresh external complete compilation report")
    report = dict(schema="heptatorch.i64-tensor-power.portable-compile-preflight.v1",
                  status="FAIL_COMPLETE_POWER_PYTHON_PREFLIGHT", complete=False,
                  actual_CPython=True, actual_Torch=False, actual_HIA=False,
                  full_PyTorch_qualification=False, files=[], compiled=[], errors=[])
    try:
        need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
             and sys.flags.isolated == 1 and sys.flags.no_site == 1
             and sys.flags.dont_write_bytecode == 1 and sys.flags.optimize == 0 and __debug__,
             "actual original CPython3.12 -I -S -B")
        raw, fact = whole(ip, limit=1 << 20)
        need(fact["sha256"] == args.input_sha256
             and ip == root / "continuation/i64_tensor_power_v1/portable-private-import-functional-v1/functional-input.json",
             "complete exact finite collector input")
        value = json.loads(raw)
        need(value["schema"] == "heptatorch.i64-tensor-power.portable-functional-input.v1"
             and value["source_commit"] == "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457",
             "fixed exact-source collector schema")
        pins = value["files"]
        need([p["path"] for p in pins] == sorted({p["path"] for p in pins})
             and len(pins) == value["file_count"]
             and sum(p["bytes"] for p in pins) == value["full_file_bytes"]
             and sum(p["path"].endswith(".py") for p in pins) == value["python_count"],
             "complete derived dependency census")
        report["input"] = fact
        for p in pins:
            try:
                name = PurePosixPath(p["path"])
                need(not name.is_absolute() and str(name) == p["path"]
                     and ".." not in name.parts and "\\" not in p["path"], "exact relative source path")
                body, f = whole(root / name, p)
                report["files"].append(f)
                if p["path"].endswith(".py"):
                    compile(body, str(root / name), "exec", dont_inherit=True, optimize=0)
                    report["compiled"].append(p)
            except BaseException as failure:
                report["errors"].append(dict(path=p["path"], type=type(failure).__name__,
                    message=str(failure), traceback=traceback.format_exc()))
        need(not report["errors"] and len(report["compiled"]) == value["python_count"]
             and len(report["files"]) == value["file_count"], "every complete fixed Python source compiled")
        report.update(status="PASS_COMPLETE_POWER_PYTHON_PREFLIGHT", complete=True,
                      file_count=len(pins), python_count=len(report["compiled"]),
                      full_file_bytes=sum(p["bytes"] for p in pins))
    except BaseException as failure:
        report["error"] = dict(type=type(failure).__name__, message=str(failure),
                                traceback=traceback.format_exc())
    raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    need(len(raw) <= 64 << 20, "complete preflight report bound")
    with out.open("xb") as stream:
        need(stream.write(raw) == len(raw), "complete preflight report")
    need(whole(out, identity(raw), 64 << 20)[0] == raw, "whole preflight report readback")
    print(json.dumps(dict(status=report["status"], report=dict(path=str(out), **identity(raw)),
                          file_count=len(report["files"]), python_count=len(report["compiled"])),
                     sort_keys=True), flush=True)
    return 0 if report["complete"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
