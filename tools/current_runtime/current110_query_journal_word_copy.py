#!/usr/bin/env python3
"""Verify or cold-build the complete source-owned current110 profile."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import types

EXPECTED_PROFILE = {'bytes': 22752, 'sha256': 'b4788e3c02966ced2bb82344f96658dc5ba4d1529406ee03455aba2f6a0d9d87'}


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def parse(raw):
    def pairs(items):
        out = {}
        for key, value in items:
            need(key not in out, "duplicate JSON key: " + key)
            out[key] = value
        return out
    def constant(value):
        raise ValueError("nonfinite JSON value: " + value)
    value = json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)
    need(isinstance(value, dict), "JSON object required")
    return value


def clean(path):
    path = Path(os.path.abspath(path))
    need(all(not p.is_symlink() for p in (path, *path.parents)), "symlink path refused")
    return path


def relative(root, name):
    need(isinstance(name, str) and name and "\\" not in name, "relative source path required")
    p = PurePosixPath(name)
    need(not p.is_absolute() and str(p) == name and ".." not in p.parts, "noncanonical source path")
    return root.joinpath(*p.parts)


def version(s):
    return (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns)


def read(path, pin):
    path = clean(path)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
    try:
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_size == pin["bytes"], "regular file with exact size required: " + str(path))
        blocks, total = [], 0
        while total <= pin["bytes"]:
            block = os.read(fd, min(65536, pin["bytes"] - total + 1))
            if not block:
                break
            blocks.append(block)
            total += len(block)
        after = os.fstat(fd)
        raw = b"".join(blocks)
        need(version(before) == version(after) == version(path.lstat()), "input changed during read")
        need(identity(raw) == {k: pin[k] for k in ("bytes", "sha256")}, "source identity mismatch: " + str(path))
        return raw, version(after)
    finally:
        os.close(fd)


def inventory(root, folder, tracked):
    observed, ignored = set(), []
    base = relative(root, folder)
    need(base.is_dir() and not base.is_symlink(), "ordinary source directory required")
    for directory, dirs, files in os.walk(base, followlinks=False):
        need(all(not (Path(directory) / n).is_symlink() for n in dirs), "source directory symlink refused")
        for name in files:
            path = Path(directory) / name
            need(stat.S_ISREG(path.lstat().st_mode), "nonregular source member refused")
            relative_name = path.relative_to(root).as_posix()
            p = PurePosixPath(relative_name)
            cache = re.fullmatch(r"([A-Za-z_][A-Za-z_0-9]*)\.cpython-[0-9]+(?:\.opt-[012])?\.pyc", p.name)
            if len(p.parts) >= 3 and p.parts[-2] == "__pycache__" and cache and str(p.parent.parent / (cache[1] + ".py")) in tracked:
                ignored.append(relative_name)
            else:
                observed.add(relative_name)
    need(observed == {p for p in tracked if p.startswith(folder + "/")}, "complete source membership differs: " + folder)
    return sorted(ignored)


def load(package):
    package = clean(package)
    raw, v = read(package / "PROFILE.json", EXPECTED_PROFILE)
    profile = parse(raw)
    need(profile["schema"] == "heptatorch.current110.production-source.v1" and len(profile["files"]) == 110,
         "complete current110 production profile required")
    need(profile["runtime_qualified"] is False and profile["full_pytorch_rewrite_complete"] is False,
         "this entry cannot grant runtime qualification")
    rows = dict(profile["files"])
    for key in ("builder", "stack_inspector"):
        item = profile[key]
        need(item["path"] not in rows, "duplicate production helper")
        rows[item["path"]] = {k: item[k] for k in ("bytes", "sha256")}
    data, versions, ignored = {"PROFILE.json": raw}, {"PROFILE.json": v}, []
    for folder in profile["source_roots"].values():
        ignored += inventory(package, folder, profile["files"])
    for name, pin in sorted(rows.items()):
        data[name], versions[name] = read(relative(package, name), pin)
    builder_path = relative(package, profile["builder"]["path"])
    builder = types.ModuleType("_heptatorch_current110_original_builder")
    builder.__file__ = str(builder_path)
    exec(compile(data[profile["builder"]["path"]], str(builder_path), "exec"), builder.__dict__)
    need(builder.LIMITS == profile["original14_limits"]
         and builder.COMPILER == profile["toolchain"]["compiler"]["sha256"]
         and builder.LINKER == profile["toolchain"]["linker"]["sha256"]
         and builder.INSPECTOR == profile["stack_inspector"]["sha256"], "original build policy differs")
    return {"package": package, "profile": profile, "rows": rows, "data": data,
            "versions": versions, "builder": builder, "ignored": sorted(ignored)}


def recheck(c):
    rows = dict(c["rows"])
    rows["PROFILE.json"] = EXPECTED_PROFILE
    for name, pin in sorted(rows.items()):
        raw, v = read(relative(c["package"], name), pin)
        need(raw == c["data"][name] and v == c["versions"][name], "production input changed: " + name)
    for folder in c["profile"]["source_roots"].values():
        inventory(c["package"], folder, c["profile"]["files"])


def check(c):
    p, root, builder = c["profile"], c["package"], c["builder"]
    manifest = relative(root, p["source_manifest"])
    def bind(path, expected=None):
        name = clean(path).relative_to(root).as_posix()
        need(name in c["data"], "undeclared builder input")
        raw = c["data"][name]
        need(expected is None or identity(raw)["sha256"] == expected, "builder source identity differs")
        return raw
    _, _, summary = builder.check_sources(parse(c["data"][p["source_manifest"]]), manifest.parent, bind)
    need(all(summary[k] == v for k, v in p["source_counts"].items()), "complete source counts differ")
    recheck(c)
    return {"schema": "heptatorch.current110.production-source-check.v1",
            "status": "PASS_COMPLETE110_SOURCE_ONLY", "profile": EXPECTED_PROFILE,
            "source_origin_index": p["source_origin_index"], "source_files": 110,
            "source_bytes": sum(r["bytes"] for r in p["files"].values()), "source": summary,
            "all_inputs_unchanged": True, "ignored_generated_bytecode_caches": c["ignored"],
            "original14_limits": p["original14_limits"], "native_tools_executed": False,
            "native_sha256": None, "expected_native_sha256": p["expected_native_sha256"],
            "runtime_qualified": False, "full_pytorch_rewrite_complete": False}


def build(c, compiler, linker, output):
    p, root = c["profile"], c["package"]
    output = clean(output)
    need(not output.exists() and output != root and root not in output.parents and output not in root.parents,
         "fresh build output outside the production package required")
    tools = []
    for role, path in (("compiler", compiler), ("linker", linker)):
        path = clean(path)
        raw, v = read(path, p["toolchain"][role])
        tools.append((role, path, raw, v))
    source_check = check(c)
    manifest = relative(root, p["source_manifest"])
    result = c["builder"].main(["--manifest", str(manifest), "--source-root", str(manifest.parent),
        "--compiler", str(tools[0][1]), "--linker", str(tools[1][1]), "--output", str(output)])
    need(result == 0, "original cold builder failed; its original build.json and streams are preserved")
    report = parse((output / "build.json").read_bytes())
    need(report["status"] == "PASS_NATIVE_BUILD_ONLY" and report["all_inputs_unchanged"] is True
         and report["limits"] == p["original14_limits"] and len(report["units"]) == 64,
         "complete original native build report required")
    processes = report["processes"]
    need(len(processes) == 65 and processes[-1]["name"] == "link"
         and all(r.get("started") is True and r.get("exit_code") == 0
                 and r.get("stdout_EOF") is True and r.get("stderr_EOF") is True
                 and r.get("stderr_bytes") == 0 and not r.get("timed_out") for r in processes),
         "all original 64 compiler and one linker invocations required")
    native = {"bytes": report["native_bytes"], "sha256": report["native_sha256"]}
    read(output / "heptatorch", native)
    need(p["expected_native_sha256"] is None or native["sha256"] == p["expected_native_sha256"],
         "native image differs from the reviewed expected binding")
    for role, path, before, v in tools:
        after, after_v = read(path, p["toolchain"][role])
        need(after == before and after_v == v, "native tool changed during build")
    recheck(c)
    entry = {"schema": "heptatorch.current110.production-build.v1", "status": "PASS_NATIVE_BUILD_ONLY",
             "source_check": source_check, "native": native, "expected_native_sha256": p["expected_native_sha256"],
             "original_builder": p["builder"], "complete_tool_processes": 65,
             "numerical_acceptance_executed": False, "runtime_qualified": False,
             "full_pytorch_rewrite_complete": False, "supervised_gate_not_replaced": p["original_supervised_gate"]}
    with (output / "CURRENT110_ENTRY.json").open("xb") as f:
        f.write((json.dumps(entry, indent=2, sort_keys=True, allow_nan=False) + "\n").encode())
        f.flush()
        os.fsync(f.fileno())
    return entry


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--package", type=Path, default=Path(__file__).resolve().parents[2] / "runtime/current110")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="check all110 and the complete original HIA composition")
    b = sub.add_parser("build", help="complete original cold build; no runtime qualification")
    for name in ("output", "compiler", "linker"):
        b.add_argument("--" + name, type=Path, required=True)
    sub.add_parser("client-path", help="print one verified client source directory").add_argument(
        "--client", choices=("matching", "canonical"), default="matching")
    args = parser.parse_args(argv)
    try:
        need(not sys.flags.optimize, "assertions must be enabled for the original stack inspector")
        c = load(args.package)
        if args.command == "client-path":
            recheck(c)
            print(relative(c["package"], c["profile"]["source_roots"][args.client]))
            return 0
        result = check(c) if args.command == "check" else build(c, args.compiler, args.linker, args.output)
        print(json.dumps(result, sort_keys=True))
        return 0
    except Exception as error:
        print(json.dumps({"status": "FAIL", "error_type": type(error).__name__, "error": str(error)},
                         sort_keys=True), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
