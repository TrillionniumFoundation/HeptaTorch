#!/usr/bin/env python3
"""Run the unchanged 59 Generator ABI cases on common2711 with workspace32 tools."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import tarfile
import time

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = "08a61e25450142adcdcd9741ea298d2bcbfd9063fa195c2d824574217e394e88"
SOURCE = "d4f5fc7d5729fd8928d3ebf955eae970a51a0ebc7a8037ac1ddc8792ff47ed53"
IMAGE = "56f847253bbac1256714b503accb8465f25021ba073bf3b0d74aa45a2861c39d"
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
ENTROPY_LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
TOOLS = {
    "stack-module-compiler": COMPILER,
    "stack-linker-runtime": "083667843c5ff479e5a282c0fc5053c75257c696291a4c9baf4f2ad0de2bee89",
    "stack-linker-session": "c7f152c0d10368b6ad891c5af34334ab41f2e83726b635fe931236e2d25f66bb",
}
ORIGINAL_TOOLS = {
    "stack-linker-runtime": "0c5176e3aa968631ae592b887c5dc3cf1e8e3f48f73593f076e9d7965ffacfd7",
    "stack-linker-session": "aae650e8822ef0b1e74d15108ad1d0f17ec791205ed5a158ec60b709f48f0e16",
}
SOURCES = {
    "test_entry.py": "c20269158ddbb011afa86b95c9f186b19e6ee2199930f96f1800827d4cd8ce0b",
    "client.py": "08ce910cbb5199fec9c7f062a896dd46a88ffbb1b67f06fdc5f1453bf5df2b07",
    "probe.hia": "d9fe0187c86792d8ddfbbd1c85d5916ce8c88eb46e9698bc8760ea4d4bf66111",
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


class Inputs:
    def __init__(self):
        self.records = {}

    def read(self, path, expected=None):
        path = Path(path).absolute()
        need(path.is_file() and not path.is_symlink(), "regular complete input: " + str(path))
        before = path.stat()
        raw = path.read_bytes()
        after = path.stat()
        attrs = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
        need(all(getattr(before, key) == getattr(after, key) for key in attrs), "stable complete input")
        record = dict(bytes=len(raw), sha256=sha(raw), mode=after.st_mode & 0o7777)
        need(expected is None or record["sha256"] == expected, "fixed input identity: " + str(path))
        need(self.records.setdefault(str(path), record) == record, "input changed: " + str(path))
        return raw

    def recheck(self):
        for path, record in list(self.records.items()):
            self.read(path, record["sha256"])


def source_package(archive, output, inputs):
    inputs.read(archive, ARCHIVE)
    result = {}
    with tarfile.open(archive, "r:xz") as tar:
        for name, expected in SOURCES.items():
            members = [member for member in tar.getmembers() if member.name == name]
            need(len(members) == 1 and members[0].isfile(), "one exact original source " + name)
            raw = tar.extractfile(members[0]).read()
            need(sha(raw) == expected, "whole original ABI test source " + name)
            result[name] = raw
    original = result["test_entry.py"]
    derived = original
    for name, old in ORIGINAL_TOOLS.items():
        before, after = old.encode(), TOOLS[name].encode()
        need(derived.count(before) == 1 and after not in derived, "one tool identity specialization")
        derived = derived.replace(before, after, 1)
    inverse = derived
    for name, old in reversed(list(ORIGINAL_TOOLS.items())):
        inverse = inverse.replace(TOOLS[name].encode(), old.encode(), 1)
    need(inverse == original, "whole original test source recovered")
    definitions = lambda raw: {node.name: ast.dump(node, include_attributes=False)
                              for node in ast.parse(raw).body
                              if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    need(definitions(original) == definitions(derived), "every original test function and assertion unchanged")
    result["test_entry.py"] = derived
    output.mkdir()
    (output / "test_entry_original.py").write_bytes(original)
    for name, raw in result.items():
        (output / name).write_bytes(raw)
        inputs.read(output / name, sha(raw))
    return dict(original_sha256=sha(original), derived_sha256=sha(derived),
                changed_tool_constants=list(ORIGINAL_TOOLS), whole_original_source_inverse=True,
                all_original_function_and_assertion_AST_unchanged=True,
                client_and_HIA_probe_bytes_unchanged=True)


def bind_build(build, tools, inputs):
    report = json.loads(inputs.read(build / "build.json"))
    need(report["schema"] == "heptatorch.complete-runtime-build.v1"
         and report["status"] == "PASS_NATIVE_BUILD_ONLY" and report["all_inputs_unchanged"] is True
         and report["objects_reused"] is False and report["functions"] == 2711
         and report["units_planned"] == 52 and report["source_sha256"] == SOURCE
         and report["native_sha256"] == IMAGE and report["compiler_sha256"] == COMPILER
         and report["linker_sha256"] == ENTROPY_LINKER, "complete fixed common2711 build")
    inputs.read(build / "runtime.hepta", SOURCE)
    inputs.read(build / "heptatorch", IMAGE)
    inputs.read(build / "toolchain/stack-linker-session", ENTROPY_LINKER)
    manifest = json.loads(inputs.read(build / "manifest.json", report["manifest_sha256"]))
    need(len(manifest["units"]) == len(report["units"]) == 52, "all52 original units")
    seen = set()
    for planned, actual in zip(manifest["units"], report["units"]):
        name = planned["name"]
        need(name == actual["name"] and re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", name)
             and name not in seen, "ordered unique unit names")
        seen.add(name)
        need(actual["compiler_exit"] == 0 and actual["compiler_stderr_bytes"] == 0,
             "every original compilation succeeded")
        inputs.read(build / (name + ".hepta"), actual["source_sha256"])
        obj = inputs.read(build / (name + ".o"), actual["object_sha256"])
        need(len(obj) == actual["object_bytes"], "whole original object")
    for name, expected in TOOLS.items():
        path = tools / "native" / name
        inputs.read(path, expected)
        need(os.access(path, os.X_OK), "executable pinned native tool")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, default=ROOT)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--stack-build", type=Path, required=True,
                        help="An actual workspace32 cold build containing native/.")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "use python3 -I -S -B without optimization")
    repository, build, tools = (path.resolve(strict=True) for path in
                                 (args.repository, args.build, args.stack_build))
    output = args.output.absolute()
    need(not output.exists(), "fresh output directory")
    inputs = Inputs()
    inputs.read(Path(__file__).resolve())
    build_report = bind_build(build, tools, inputs)
    archive = repository / "validation/current-generator131-source/complete.tar.xz"
    inputs.read(archive, ARCHIVE)
    output.mkdir(parents=True)
    report = dict(schema="heptatorch.workspace32-original59.v1", status="FAIL",
                  source_sha256=SOURCE, native_sha256=IMAGE, original_cases=59,
                  original_objects=52, runtime_qualified=False,
                  full_Generator131_qualified=False, full_pytorch_rewrite_complete=False)
    try:
        report["source_adaptation"] = source_package(archive, output / "sources", inputs)
        bootstrap = "import runpy,sys;sys.path.insert(0,sys.argv[1]);sys.argv=sys.argv[2:];runpy.run_path(sys.argv[0],run_name='__main__')"
        argv = [sys.executable, "-I", "-S", "-B", "-c", bootstrap,
                str(output / "sources"), str(output / "sources/test_entry.py"),
                "--build", str(build), "--stack-build", str(tools), "--output", str(output / "original59")]
        started = time.monotonic()
        process = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
        timed_out = False
        try:
            stdout, stderr = process.communicate(timeout=600)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(process.pid, signal.SIGKILL)
            stdout, stderr = process.communicate()
        for name, raw in (("stdout", stdout), ("stderr", stderr)):
            (output / (name + ".bin")).write_bytes(raw)
        report["process"] = dict(argv=argv, exit_code=process.returncode, timed_out=timed_out,
                                 stdout_EOF=True, stderr_EOF=True, elapsed_seconds=time.monotonic()-started,
                                 stdout_sha256=sha(stdout), stderr_sha256=sha(stderr))
        need(not timed_out and process.returncode == 0 and stderr == b"", "complete original59 native execution")
        original = json.loads(inputs.read(output / "original59/report.json"))
        need(original["status"] == "PASS" and original["case_count"] == len(original["cases"]) == 59
             and all(row["status"] == "PASS" for row in original["cases"])
             and len({row["case"] for row in original["cases"]}) == 59
             and original["production_image_sha256"] == IMAGE
             and original["test_source_sha256"] == report["source_adaptation"]["derived_sha256"],
             "all59 original cases and actual image identity")
        inputs.recheck()
        report.update(status="PASS_ORIGINAL59_COMMON2711_WORKSPACE32", original_report=original,
                      all_inputs_unchanged=True, native_executed=True,
                      source_function_count=build_report["functions"])
    finally:
        report["inputs"] = inputs.records
        (output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "original_cases", "original_objects",
                     "source_sha256", "native_sha256", "full_Generator131_qualified")}, sort_keys=True))


if __name__ == "__main__":
    main()
