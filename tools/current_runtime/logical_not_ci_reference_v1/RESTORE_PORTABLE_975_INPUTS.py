#!/usr/bin/env python3
"""Create an independent local input bank from committed exact reference bytes.

This copies the original92 reference inputs and recovered975 checkpoint.
It does not execute INSTALL, Torch, native code, or an old H qualification.
"""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import resource
import signal
import stat
import sys
import time
import traceback

PACKAGE = "tools/current_runtime/r54_logical_not_comparison_route_v1"
FIXED = (35150, "a6f5e40a5853425976420d117042fd599c004ae2c9e389b53d4e1fc2ca14fb5e")
CHECKPOINT = (11294, "4490ac78e0c4fdd2ccca6ed3144336f7f57cf41fcc3913280197c957c2324cd9")
ANCHOR = (2227036, "0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0")
MAX_FILE = 16777216
MAX_TOTAL = 33554432

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def git_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def identity(s):
    return (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size,
            s.st_mtime_ns, s.st_ctime_ns, s.st_uid, s.st_gid)

def relative(value):
    need(type(value) is str, "text relative name")
    path = PurePosixPath(value)
    need(value and str(path) == value and not path.is_absolute()
         and ".." not in path.parts, "closed canonical relative name")
    return path

def read(path, wanted):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, "physical input without symlink")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
    try:
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
             and before.st_size == wanted[0] and before.st_size <= MAX_FILE,
             "fixed-size single-link regular input")
        parts = []
        while True:
            block = os.read(fd, 65536)
            if not block:
                break
            parts.append(block)
        raw = b"".join(parts)
        need(identity(before) == identity(os.fstat(fd)) == identity(path.lstat())
             and (len(raw), pin(raw)["sha256"]) == wanted, "whole stable input and SHA256")
        return raw, list(identity(before))
    finally:
        os.close(fd)

def emit(root, name, raw):
    name = relative(name)
    need(len(raw) <= MAX_FILE, "bounded output file")
    path = root.joinpath(*name.parts)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(read(path, (len(raw), pin(raw)["sha256"]))[0] == raw, "all output bytes read back")
    return {"path": str(path), **pin(raw), "git_sha1": git_blob(raw)}

def alarm(signum, frame):
    raise TimeoutError("bounded independent source restoration")

def prepare(args):
    repo = args.repo.resolve(strict=True)
    checkpoint = args.checkpoint.resolve(strict=True)
    need(repo == args.repo.absolute() and checkpoint == args.checkpoint.absolute(),
         "canonical existing input roots")
    fixed_path = repo / PACKAGE / "installer-v1/FIXED.json"
    fixed_raw, fixed_version = read(fixed_path, FIXED)
    fixed = json.loads(fixed_raw)
    ledger_path = checkpoint / "DELIVERY_LEDGER.offline-recovery-v1.json"
    ledger_raw, ledger_version = read(ledger_path, CHECKPOINT)
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "r54.logical-not.native975.offline-recovery-ledger.v1"
         and ledger["files_count"] == len(ledger["files"]) == 29
         and ledger["checkpoint_only"] is True
         and ledger["native_qualification"] is None and ledger["reference_qualification"] is None,
         "complete source-only offline checkpoint")
    need(len(fixed["files"]) == 91 and set(fixed["copies"]) ==
         {"repository/compatibility/pytorch-official-wheel-members.json"},
         "all91 original source inputs plus one complete official manifest")
    rows = [
        {"source": str(fixed_path), "target": "FIXED.original.json", "bytes": len(fixed_raw),
         "sha256": pin(fixed_raw)["sha256"], "version": fixed_version, "raw": fixed_raw},
        {"source": str(ledger_path), "target": "checkpoint/DELIVERY_LEDGER.offline-recovery-v1.json",
         "bytes": len(ledger_raw), "sha256": pin(ledger_raw)["sha256"],
         "version": ledger_version, "raw": ledger_raw},
    ]
    for name, wanted in sorted(fixed["files"].items()):
        path = (repo / PACKAGE / "route-v2").joinpath(*relative(name).parts)
        raw, version = read(path, (wanted["bytes"], wanted["sha256"]))
        need(git_blob(raw) == wanted["git_blob"], "whole original source Git object")
        rows.append({"source": str(path), "target": "reference-inputs/" + name,
                     **pin(raw), "version": version, "raw": raw})
    anchor_name = "repository/compatibility/pytorch-official-wheel-members.json"
    wanted = fixed["copies"][anchor_name]
    need((wanted["bytes"], wanted["sha256"]) == ANCHOR, "one exact official manifest copy")
    path = repo / "compatibility/pytorch-official-wheel-members.json"
    raw, version = read(path, ANCHOR)
    rows.append({"source": str(path), "target": "reference-inputs/" + anchor_name,
                 **pin(raw), "version": version, "raw": raw})
    names = set()
    for row in ledger["files"]:
        name = str(relative(row["name"]))
        need(name not in names, "unique checkpoint member")
        names.add(name)
        path = checkpoint.joinpath(*relative(name).parts)
        raw, version = read(path, (row["bytes"], row["sha256"]))
        need(git_blob(raw) == row["git_sha1"], "whole checkpoint Git object")
        rows.append({"source": str(path), "target": "checkpoint/" + name,
                     **pin(raw), "version": version, "raw": raw})
    need(len(rows) == 123 and len({r["target"] for r in rows}) == 123
         and sum(r["bytes"] for r in rows) <= MAX_TOTAL, "complete bounded123-file source bank")
    compiled = []
    for row in rows:
        if row["target"].endswith(".py"):
            tree = ast.parse(row["raw"].decode("utf-8", "strict"), filename=row["target"])
            compile(tree, row["target"], "exec")
            compiled.append(row["target"])
    need(sum(name.startswith('reference-inputs/') for name in compiled) == 71,
         'all original71 reference Python sources compile')
    return rows, compiled

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "isolated nonoptimized standard-library invocation")
    destination = Path(os.path.abspath(args.output))
    need(destination.parent.resolve(strict=True) == destination.parent
         and not destination.exists() and not destination.is_symlink(), "fresh physical source bank")
    for root in (args.repo.resolve(strict=True), args.checkpoint.resolve(strict=True)):
        need(root != destination and root not in destination.parents and destination not in root.parents,
             "source bank independent of both input roots")
    resource.setrlimit(resource.RLIMIT_CPU, (15, 15))
    resource.setrlimit(resource.RLIMIT_AS, (268435456, 268435456))
    resource.setrlimit(resource.RLIMIT_FSIZE, (MAX_FILE, MAX_FILE))
    signal.signal(signal.SIGALRM, alarm)
    signal.alarm(30)
    started = time.monotonic()
    rows, compiled = prepare(args)
    destination.mkdir(mode=0o700, exist_ok=False)
    report = {"schema": "r54.logical-not.independent-linux-source-bank.v1", "status": "FAIL",
              "actual_argv": list(sys.orig_argv), "python": sys.version,
              "original_reference_files": 92, "checkpoint_files": 29,
              "source_bank_only": True, "local_reference_execution_ready": False,
              "contains_historical_environment_declarations": True,
              "old_H_qualification_inherited": False, "Torch_executed": False,
              "native_executed": False, "reference_qualification": None,
              "native_qualification": None, "cpu_seconds": 15,
              "alarm_seconds": 30, "address_space_bytes": 268435456}
    emit(destination, "START.json", enc(report))
    failure = None
    try:
        outputs = {}
        for row in rows:
            outputs[row["target"]] = emit(destination, row["target"], row["raw"])
        final_inputs = []
        for row in rows:
            raw, version = read(Path(row["source"]), (row["bytes"], row["sha256"]))
            need(raw == row["raw"] and version == row["version"],
                 "every original input byte and physical identity unchanged")
            final_inputs.append({"path": row["source"], **pin(raw), "version": version})
        need(len(outputs) == 123 and len(final_inputs) == 123, "all complete inputs and outputs")
        report.update(status="PASS_EXACT123_INDEPENDENT_SOURCE_BANK_ONLY",
                      files=outputs, complete_input_reads=final_inputs,
                      all_complete_input_versions_unchanged=True,
                      compiled_without_execution=compiled,
                      original_reference_AST=71, all_target_files=123)
        emit(destination, "SOURCE_BANK_HANDOFF.json", enc({
            "schema": "r54.logical-not.independent-linux-source-bank-handoff.v1",
            "root": str(destination), "reference_inputs": str(destination / "reference-inputs"),
            "repository": str(destination / "reference-inputs/repository"),
            "checkpoint": str(destination / "checkpoint"),
            "native_sources": str(destination / "checkpoint/source"),
            "original_cases": outputs["reference-inputs/ORIGINAL731_FIXED_INPUT.json"],
            "additional_cases": outputs["reference-inputs/ADDITIONAL244_PROJECTED_INPUT.json"],
            "local_reference_execution_ready": False,
            "reference_qualification": None, "native_qualification": None}))
    except BaseException:
        failure = traceback.format_exc()
        report["status"] = "FAIL"
        report["error"] = failure
    report["elapsed_seconds"] = time.monotonic() - started
    row = emit(destination, "REPORT.json", enc(report))
    print(json.dumps({"status": report["status"], "report": row,
                      "reference_qualification": None, "native_qualification": None},
                     sort_keys=True), flush=True)
    if failure:
        print(failure, file=sys.stderr)
    return 1 if failure else 0

if __name__ == "__main__":
    raise SystemExit(main())
