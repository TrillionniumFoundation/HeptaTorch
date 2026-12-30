#!/usr/bin/env python3
"""Observe one local CPython prefix for an independent exact-wheel reference run.

This creates evidence only. It neither installs Torch nor invokes HeptaTorch,
and it cannot confer any qualification from a historical H environment.
"""
import argparse
import ast
import email.parser
import hashlib
import importlib
import json
import os
from pathlib import Path
import pathlib
import re
import resource
import signal
import stat
import sys
import time
import traceback
import zlib

CONTROLLER = (39519, "3b7e2def4dc4e97ab9f227a7edccbed84d542abd5928a380c055f8556aa96a05")
SMOKE = (3292, "d48f328a9bd976cec038f9b1aa273a49979fcc8a1b1350203170bdee44a8c1d3")
MAX_ENTRIES = 12000
MAX_PREFIX_BYTES = 536870912
MAX_OUTPUT_BYTES = 16777216
HELPERS = ("enc", "pin", "physical", "fp", "rel", "need", "entity", "ordinary_root",
           "stable_file", "input_bytes", "walk_tree", "content_projection",
           "normalize_name", "parse_metadata", "distribution_metadata")

def need(ok, message):
    if not ok:
        raise ValueError(message)

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def physical(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_nlink,
            info.st_size, info.st_mtime_ns, info.st_ctime_ns)

def regular(path, expected=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path,
         "complete physical input path")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_NONBLOCK)
    try:
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
             "single-link regular input")
        need(before.st_size <= MAX_OUTPUT_BYTES, "bounded control input")
        blocks = []
        while True:
            block = os.read(fd, 65536)
            if not block:
                break
            blocks.append(block)
        raw = b"".join(blocks)
        need(physical(before) == physical(os.fstat(fd)) == physical(path.lstat())
             and len(raw) == before.st_size, "whole stable control input")
        if expected is not None:
            need((len(raw), pin(raw)["sha256"]) == expected, "fixed complete control identity")
        return raw
    finally:
        os.close(fd)

def original_helpers(raw):
    text = raw.decode("utf-8", "strict")
    lines = text.splitlines(keepends=True)
    nodes = {node.name: node for node in ast.parse(text).body
             if isinstance(node, ast.FunctionDef)}
    need(all(name in nodes for name in HELPERS), "all original pure helper definitions")
    scope = dict(ast=ast, hashlib=hashlib, json=json, os=os, pathlib=pathlib,
                 stat=stat, sys=sys, re=re, email=email, __builtins__=__builtins__)
    identities = {}
    for name in HELPERS:
        node = nodes[name]
        need(not node.decorator_list, "original helper has no decorator execution")
        body = "".join(lines[node.lineno - 1:node.end_lineno])
        exec(compile(body, "original-environment-helper/" + name, "exec"), scope)
        identities[name] = pin(body.encode())
    return scope, identities

def emit(root, name, value):
    need("/" not in name and name not in ("", ".", ".."), "fixed evidence filename")
    raw = value if isinstance(value, bytes) else enc(value)
    need(len(raw) <= MAX_OUTPUT_BYTES, "bounded complete evidence output")
    path = root / name
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(regular(path) == raw, "complete evidence readback")
    return {"path": str(path), **pin(raw)}

def compress(root, name, value):
    decoded = enc(value)
    need(len(decoded) <= MAX_OUTPUT_BYTES, "bounded complete prefix JSON")
    raw = zlib.compress(decoded, 6)
    decoder = zlib.decompressobj()
    actual = decoder.decompress(raw, len(decoded) + 1)
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
         and actual == decoded and decoder.flush() == b"",
         "complete one-stream exact prefix proof")
    return {"compressed": emit(root, name, raw), "decoded": pin(decoded)}

def fail_alarm(signum, frame):
    raise TimeoutError("independent Python observation alarm")

def restrict_mutations(output):
    output = str(output)
    def allowed_path(value):
        if isinstance(value, int):
            value = os.readlink("/proc/self/fd/" + str(value))
        value = os.fsdecode(value)
        path = os.path.abspath(value)
        need(path == output or path.startswith(output + os.sep),
             "observation writes remain inside its fresh evidence directory")
    def audit(event, args):
        if (event == "import" and
                (args[0] == "torch" or str(args[0]).startswith("torch."))):
            raise RuntimeError("Torch import forbidden during Python prefix observation")
        if (event in ("subprocess.Popen", "os.system", "os.posix_spawn", "os.posix_spawnp")
                or event.startswith("os.exec") or event.startswith("socket.connect")):
            raise RuntimeError("no subprocess or network during Python prefix observation")
        if event == "open":
            path, mode, flags = args
            writable = bool(flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND))
            writable = writable or (isinstance(mode, str) and any(c in mode for c in "wax+"))
            if writable:
                allowed_path(path)
        elif event in ("os.remove", "os.rmdir", "os.mkdir", "os.chmod", "os.utime", "os.truncate"):
            allowed_path(args[0])
        elif event in ("os.rename", "os.link"):
            allowed_path(args[0])
            allowed_path(args[1])
        elif event == "os.symlink":
            raise RuntimeError("no new symlinks in observation output")
    sys.addaudithook(audit)

def observe(args, output):
    controller = regular(Path(args.original_controller).resolve(strict=True), CONTROLLER)
    smoke = regular(Path(args.original_smoke).resolve(strict=True), SMOKE)
    helpers, helper_pins = original_helpers(controller)
    source = helpers["ordinary_root"](Path(sys.base_prefix))
    need(Path(sys.prefix).resolve(strict=True) == source and sys.prefix == sys.base_prefix,
         "one complete independent base prefix, not a borrowed venv")
    need(not output.is_relative_to(source) and not source.is_relative_to(output),
         "evidence output separate from interpreter source")
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.platform == "linux" and os.uname().machine == "x86_64",
         "actual CPython312 Linux x86_64 matches the fixed official wheel ABI")
    python = Path(sys.executable).resolve(strict=True)
    need(python == source / "bin/python3.12", "actual Python is the complete prefix interpreter")
    python_before = helpers["stable_file"](python)
    site = source / "lib/python3.12/site-packages"
    distributions = helpers["distribution_metadata"](site)
    need(set(distributions) == {"pip"}, "source prefix contains only its original pip distribution")
    pip = distributions["pip"]
    need(isinstance(pip["version"], str) and re.fullmatch(r"[A-Za-z0-9.+!_-]+", pip["version"]),
         "one explicit observed pip version")
    source_before = helpers["walk_tree"](source, MAX_ENTRIES, MAX_PREFIX_BYTES)
    smoke_tree = ast.parse(smoke.decode("utf-8", "strict"))
    assignments = [node for node in smoke_tree.body if isinstance(node, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id == "names" for t in node.targets)]
    need(len(assignments) == 1, "one original full37 module declaration")
    names = ast.literal_eval(assignments[0].value)
    need(type(names) is tuple and len(names) == len(set(names)) == 37
         and all(type(n) is str for n in names), "all original37 standard library imports")
    imported = {}
    for name in names:
        module = importlib.import_module(name)
        filename = getattr(module, "__file__", None)
        item = {"origin": getattr(module.__spec__, "origin", None), "physical_file": None}
        if filename is not None:
            path = Path(filename).resolve(strict=True)
            need(path.is_relative_to(source), "every imported file is in the complete source prefix")
            item["physical_file"] = {"path": str(path), **helpers["stable_file"](path)}
        imported[name] = item
    need("torch" not in sys.modules, "Torch has not been imported")
    source_after = helpers["walk_tree"](source, MAX_ENTRIES, MAX_PREFIX_BYTES)
    need(source_before == source_after and helpers["stable_file"](python) == python_before
         and helpers["distribution_metadata"](site) == distributions,
         "all original prefix bytes, links, modes and physical identities unchanged")
    need(regular(Path(args.original_controller).resolve(strict=True), CONTROLLER) == controller
         and regular(Path(args.original_smoke).resolve(strict=True), SMOKE) == smoke,
         "whole original helper and smoke sources unchanged")
    before_row = compress(output, "COMPLETE_PREFIX_BEFORE.json.zlib", source_before)
    after_row = compress(output, "COMPLETE_PREFIX_AFTER.json.zlib", source_after)
    projected = helpers["content_projection"](source_before)
    pip_metadata = Path(pip["directory"]) / "METADATA"
    pip_content = helpers["stable_file"](pip_metadata)["content"]
    inputs = {
        "schema": "r54.logical-not.independent-linux-python-prefix.v1",
        "source_prefix": str(source),
        "source_python": {"path": str(python), **python_before["content"]},
        "source_pip_metadata": {"path": str(pip_metadata), **pip_content},
        "python_version": list(sys.version_info[:3]), "pip_version": pip["version"],
        "source_content_projection": pin(enc(projected)),
        "source_before": before_row, "source_after": after_row,
        "original37_modules": imported, "complete_original_helpers": helper_pins,
        "H_environment_qualification_inherited": False,
        "Torch_executed": False, "native_executed": False,
        "reference_qualification": None, "native_qualification": None,
    }
    inputs_row = emit(output, "OBSERVED_PYTHON_INPUTS.json", inputs)
    return {"status": "PASS_INDEPENDENT_COMPLETE_PYTHON_PREFIX_ONLY",
            "inputs": inputs_row, "original37_modules": imported,
            "complete_original_helpers": helper_pins,
            "prefix_entries": source_before["entries"],
            "prefix_bytes": source_before["bytes"],
            "all_complete_prefix_identities_unchanged": True,
            "source_content_projection": pin(enc(projected)),
            "source_before": before_row, "source_after": after_row}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--original-controller", required=True, type=Path)
    parser.add_argument("--original-smoke", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args(argv)
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "isolated assertion-enabled standard-library invocation")
    output = Path(os.path.abspath(args.output))
    need(output.parent.resolve(strict=True) == output.parent
         and not output.exists() and not output.is_symlink(), "one fresh physical evidence directory")
    source = Path(sys.base_prefix).resolve(strict=True)
    need(not output.is_relative_to(source) and not source.is_relative_to(output),
         "output is independent of the source interpreter")
    resource.setrlimit(resource.RLIMIT_CPU, (15, 15))
    resource.setrlimit(resource.RLIMIT_AS, (268435456, 268435456))
    resource.setrlimit(resource.RLIMIT_FSIZE, (MAX_OUTPUT_BYTES, MAX_OUTPUT_BYTES))
    signal.signal(signal.SIGALRM, fail_alarm)
    signal.alarm(30)
    output.mkdir(mode=0o700, exist_ok=False)
    restrict_mutations(output)
    start = time.monotonic()
    report = {"schema": "r54.logical-not.independent-linux-python-observation.v1",
              "status": "FAIL", "actual_argv": list(sys.orig_argv),
              "actual_executable": sys.executable, "actual_python_version": sys.version,
              "cpu_seconds": 15, "alarm_seconds": 30, "address_space_bytes": 268435456,
              "H_environment_qualification_inherited": False, "Torch_executed": False,
              "native_executed": False, "reference_qualification": None,
              "native_qualification": None}
    emit(output, "START.json", report)
    failure = None
    try:
        report.update(observe(args, output))
    except BaseException:
        failure = traceback.format_exc()
        report["status"] = "FAIL"
        report["error"] = failure
    report["elapsed_seconds"] = time.monotonic() - start
    row = emit(output, "REPORT.json", report)
    print(json.dumps({"status": report["status"], "report": row,
                      "reference_qualification": None, "native_qualification": None},
                     sort_keys=True), flush=True)
    if failure:
        print(failure, file=sys.stderr)
    return 1 if failure else 0

if __name__ == "__main__":
    raise SystemExit(main())
