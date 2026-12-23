#!/usr/bin/env python3
"""Compile complete fixed, workflow-inline, and generated Python before native."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
ROSTER = dict(blob_sha="132a6bfcbd7e86aafc6f396ab96a97c8ded7186c", bytes=7475,
              sha256="ef77c50e01839298c27342d10c751da1442ebcd9691dc1a2c6187800fc441a9e")
WRAPPER = {"path":"continuation/f64_nested_sub_v1/allocation-followup-v1/private-output-capacity-v1/ci-v1/supervise_private.py","blob_sha":"1a8ab71a926165915c406f60c0b7847cb451ae5b","bytes":6838,"sha256":"70fe8e441e507bdad9932a6cd0aa6df6a53040024bd76f270a1e49c55c25b9cc"}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def bind(path, expected=None):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and path.is_file(), "canonical regular complete source")
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(all(getattr(before, key) == getattr(after, key) for key in fields), "stable complete source")
    need(expected is None or identity(raw) == {key: expected[key] for key in ("blob_sha", "bytes", "sha256")},
         "whole fixed source triple")
    return raw


def compile_one(raw, label, rows, kind):
    compile(raw, label, "exec", dont_inherit=True, optimize=0)
    rows.append(dict(source=label, identity=identity(raw), kind=kind, complete_source_compiled=True))


def workflow_programs(raw):
    text = raw.decode("utf-8", "strict")
    lines = text.splitlines(keepends=True)
    blocks, commands, index = [], [], 0
    while index < len(lines):
        line = lines[index]
        match = re.fullmatch(r"( *)python3\.12[^\n]*<<'([A-Za-z_][A-Za-z_0-9]*)'\s*\n?", line)
        if match:
            indentation, delimiter = match.groups()
            start = index + 1
            index += 1
            body = []
            while index < len(lines) and lines[index].rstrip("\r\n") != indentation + delimiter:
                need(lines[index].startswith(indentation), "whole inline Python has its original YAML indentation")
                body.append(lines[index][len(indentation):])
                index += 1
            need(index < len(lines), "complete closed Python heredoc")
            blocks.append((start, "".join(body).encode("utf-8")))
        for command in re.finditer(r"\bpython3\.12\b[^\n]*?\s-c\s+'([^']*)'", line):
            commands.append((index + 1, command.group(1).encode("utf-8")))
        index += 1
    need(len(blocks) == 7 and len(commands) == 2, "complete original seven inline programs and two Python command bodies")
    return blocks, commands


def collect(value, pins):
    if isinstance(value, dict):
        if isinstance(value.get("path"), str) and value["path"].endswith(".py") and all(
                key in value for key in ("blob_sha", "bytes", "sha256")):
            path = value["path"]
            need(not path.startswith("/") and "\\" not in path and ".." not in Path(path).parts,
                 "normalized fixed Python source path")
            pin = {key: value[key] for key in ("path", "blob_sha", "bytes", "sha256")}
            need(pins.setdefault(path, pin) == pin, "one complete Python source pin per path")
        for item in value.values():
            collect(item, pins)
    elif isinstance(value, list):
        for item in value:
            collect(item, pins)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--workflow", type=Path)
    mode.add_argument("--generated", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "actual isolated CPython3.12 with assertions")
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), "fresh complete Python preflight")
    output.mkdir(parents=True)
    report = dict(schema="heptatorch.f64.nested-sub.private-capacity.python-preflight.v1",
                  status="FAIL_COMPLETE_PYTHON_COMPILE", sources=[], actual_CPython=True,
                  actual_native=False, actual_Torch=False, error=None)
    try:
        own = bind(Path(__file__).resolve())
        compile_one(own, str(Path(__file__).resolve()), report["sources"], "actual-preflight-program")
        if args.workflow is not None:
            workflow = args.workflow.resolve(strict=True)
            raw = bind(workflow)
            need(raw.startswith(b"name: Unified4005 F64 MSE scalar view44 native\n")
                 and os.environ.get("GITHUB_WORKFLOW") == "Unified4005 F64 MSE scalar view44 native"
                 and os.environ.get("GITHUB_JOB") == "native",
                 "unchanged actual workflow name and native job; original context guard remains mandatory")
            report["workflow"] = identity(raw)
            blocks, commands = workflow_programs(raw)
            for start, body in blocks:
                compile_one(body, str(workflow) + ":heredoc:" + str(start), report["sources"], "complete-workflow-heredoc")
            for start, body in commands:
                compile_one(body, str(workflow) + ":command:" + str(start), report["sources"], "complete-workflow-command")
            roster_path = HERE.parent / "all-physical-roster.json"
            roster_raw = bind(roster_path, ROSTER)
            roster = json.loads(roster_raw)
            need(len(roster["rows"]) == 11, "complete published private-capacity source population")
            pins = {}
            for row in roster["rows"]:
                bind(ROOT / row["path"], row["after"])
                collect(row["after"], pins)
            allocation = ROOT / "continuation/f64_nested_sub_v1/allocation-followup-v1/allocation-input.json"
            I = json.loads(bind(allocation))
            F = json.loads(bind(ROOT / I["main_fixture"]["path"], I["main_fixture"]))
            collect(I, pins)
            collect(F, pins)
            collect(WRAPPER, pins)
            for path in sorted(pins):
                compile_one(bind(ROOT / path, pins[path]), str(ROOT / path),
                            report["sources"], "complete-fixed-Python")
            need(len(pins) >= 12, "complete fixed private and original nested Python population")
            report.update(source_roster=ROSTER, fixed_source_count=len(pins),
                          inline_programs=len(blocks), command_programs=len(commands))
        else:
            directory = args.generated.resolve(strict=True)
            paths = sorted(directory.rglob("*.py"))
            need(paths and all(path.resolve(strict=True).is_relative_to(directory) for path in paths),
                 "complete generated Python source population")
            for path in paths:
                compile_one(bind(path), str(path), report["sources"], "complete-generated-Python")
            report["generated_source_count"] = len(paths)
        report["status"] = "PASS_COMPLETE_PYTHON_COMPILE_BEFORE_NATIVE"
    except BaseException:
        report["error"] = traceback.format_exc()
        raise
    finally:
        raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
        (output / "report.json").write_bytes(raw)
        print(json.dumps(dict(status=report["status"], complete_report=identity(raw),
                              complete_sources=len(report["sources"]), actual_CPython=True,
                              actual_native=False, actual_Torch=False), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
