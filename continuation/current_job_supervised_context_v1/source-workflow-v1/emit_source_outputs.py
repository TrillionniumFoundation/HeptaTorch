#!/usr/bin/env python3
"""One complete-or-INDEX console budget after the independent SOURCE parent stopped."""
import argparse
import copy
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import traceback
import types

PREFIX = "continuation/current_job_supervised_context_v1/source-workflow-v1/"
SELF_PATH = PREFIX + "emit_source_outputs.py"
INPUT_PATH = PREFIX + "workflow-input.json"
WORKFLOW_PATH = ".github/workflows/hia-supervised-current-context-source.yml"
CONTEXT_FIELDS = ["GITHUB_ACTIONS","GITHUB_REPOSITORY","GITHUB_REF","GITHUB_WORKFLOW","GITHUB_JOB","GITHUB_SHA","GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_WORKSPACE","RUNNER_TEMP","HIA_CANONICAL_NATIVE_SOURCE_DIR","UNION_SCOPE","MSE4005_SCOPE","HIA_COMMON_SOURCE_DIR"]
STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
PIN_FIELDS = {"path", "blob_sha", "bytes", "sha256"}
MAX_FILE = 64 * 1024 * 1024
MAX_REPORT = 16 * 1024 * 1024
CONSOLE_LIMIT = 2 * 1024 * 1024
ORIGINAL_EMITTER = {"path":"continuation/f64_permute_gradient_layout_v1/owned-leaf-native-v1/emit_complete_outputs.py","blob_sha":"d45fe0ba7ca6e6c13ba38c7c9c1bd94924c44433","bytes":16093,"sha256":"337c3e7d3a3abf478b73aef1b91417fa8d243474f0e5489a9439eaa9f48c2e72"}

def need(condition, message):
    if not condition:
        raise ValueError("context SOURCE: " + message)


def exact_value(left, right):
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return set(left) == set(right) and all(exact_value(left[key], right[key]) for key in left)
    if type(left) is list:
        return len(left) == len(right) and all(exact_value(a, b) for a, b in zip(left, right))
    return left == right


def identity(raw):
    need(type(raw) is bytes, "whole immutable bytes")
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def decode(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    def invalid(value):
        raise ValueError("context SOURCE: non-finite JSON constant")
    need(type(raw) is bytes, "whole JSON bytes")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=invalid)


def encode(value):
    raw = (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True, allow_nan=False) + "\n").encode("utf-8")
    need(exact_value(decode(raw), value), "complete JSON-native exact type and value round trip")
    return raw


def checked_pin(pin, absolute):
    need(type(pin) is dict and set(pin) == PIN_FIELDS and type(pin["path"]) is str,
         "closed four-field source pin")
    path = PurePosixPath(pin["path"])
    need(path.parts and path.is_absolute() is absolute and str(path) == pin["path"]
         and all(part not in ("", ".", "..") for part in path.parts),
         "exact canonical source pin path")
    need(type(pin["bytes"]) is int and 0 < pin["bytes"] <= MAX_FILE, "complete positive source byte count")
    for key, size in (("blob_sha", 40), ("sha256", 64)):
        need(type(pin[key]) is str and len(pin[key]) == size
             and all(char in "0123456789abcdef" for char in pin[key]), "complete source identity")
    return copy.deepcopy(pin)


def whole(path, expected=None, maximum=MAX_FILE):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path and not path.is_symlink(),
         "canonical complete regular path")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and 0 <= before.st_size <= maximum, "one whole bounded regular file")
    first = {key: getattr(before, key) for key in STAT_FIELDS}
    with path.open("rb") as stream:
        opened = {key: getattr(os.fstat(stream.fileno()), key) for key in STAT_FIELDS}
        raw = stream.read(before.st_size + 1)
        eof = stream.read(1)
        closed = {key: getattr(os.fstat(stream.fileno()), key) for key in STAT_FIELDS}
    after = {key: getattr(path.lstat(), key) for key in STAT_FIELDS}
    need(first == opened == closed == after and len(raw) == before.st_size and eof == b"",
         "complete EOF and unchanged physical file")
    actual = identity(raw)
    if expected is not None:
        need(type(expected) is dict and set(expected) == PIN_FIELDS
             and expected["path"] == str(path)
             and exact_value(actual, {key: expected[key] for key in actual}),
             "whole fixed source identity and path")
    return raw, dict(path=str(path), identity=actual, stat=first)


def write_new(path, value, raw=False):
    path = Path(path)
    data = value if raw else encode(value)
    need(type(data) is bytes and len(data) <= MAX_REPORT, "complete bounded retained bytes")
    need(path.parent.resolve(strict=True) == path.parent and not path.exists() and not path.is_symlink(),
         "fresh complete retained output")
    with path.open("xb") as stream:
        need(stream.write(data) == len(data), "entire retained output write")
        stream.flush()
        os.fsync(stream.fileno())
    saved, fact = whole(path, maximum=MAX_REPORT)
    need(saved == data, "complete retained output readback")
    return fact


def error_record(error):
    return dict(type=type(error).__name__, message=str(error),
                traceback=traceback.format_exception(type(error), error, error.__traceback__))


def source_module(root, pin, name):
    pin = checked_pin(pin, False)
    path = root / pin["path"]
    raw, fact = whole(path, dict(pin, path=str(path)))
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module, fact


def public_context():
    need(all(name in os.environ for name in CONTEXT_FIELDS), "actual current job has all fourteen public fields")
    result = {name: os.environ[name] for name in CONTEXT_FIELDS}
    need(all(type(value) is str and value and "\0" not in value for value in result.values()),
         "complete public current-job strings")
    return result


def flag_state():
    return {name: getattr(sys.flags, name) for name in (
        "isolated", "no_site", "no_user_site", "ignore_environment", "dont_write_bytecode", "optimize")}


def flags_for(reference):
    return dict(isolated=1, no_site=0 if reference else 1, no_user_site=1,
                ignore_environment=1, dont_write_bytecode=1, optimize=0)


def empty_authority():
    return dict(source_only=True, actual_native=False, actual_Torch=False,
                actual_HIA_compiler=False, Runtime_constructed=False, Tensor_constructed=False,
                Owner_constructed=False, native_qualification_granted=False,
                numerical_qualification_granted=False, full_PyTorch_qualification=False)


def emit(args):
    root = Path(args.repository).absolute()
    context = public_context()
    workspace, runner_temp = Path(context["GITHUB_WORKSPACE"]), Path(context["RUNNER_TEMP"])
    need(root == workspace / ".frontend" and root.resolve(strict=True) == root
         and Path.cwd() == root and runner_temp.resolve(strict=True) == runner_temp
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and flag_state() == flags_for(False) and __debug__ and "torch" not in sys.modules,
         "actual current isolated SOURCE emission process")
    input_path = Path(args.input).absolute()
    need(input_path == root / INPUT_PATH, "exact complete emission input path")
    raw, input_fact = whole(input_path, maximum=1 << 20)
    need(input_fact["identity"]["sha256"] == args.input_sha256, "whole caller-bound emission input")
    value = decode(raw)
    need(value["schema"] == "heptatorch.supervised-context.independent-source-wrapper.v1.input"
         and value["namespace"] == PREFIX and value["source_only"] is True
         and value["actual_native"] is value["actual_Torch"] is value["actual_HIA_compiler"] is False
         and exact_value(value["programs"]["original_emitter"], ORIGINAL_EMITTER),
         "unchanged complete original two-MiB SOURCE emitter")
    own_pin = checked_pin(value["programs"]["emitter"], False)
    need(own_pin["path"] == SELF_PATH and Path(__file__).resolve(strict=True) == root / SELF_PATH
         and Path(sys.argv[0]).resolve(strict=True) == root / SELF_PATH, "actual fixed emission program")
    whole(root / SELF_PATH, dict(own_pin, path=str(root / SELF_PATH)))
    workflow, workflow_fact = whole(root / WORKFLOW_PATH, maximum=1 << 20)
    template = value["complete_workflow_template"]
    need(type(template) is str and template.count("__WRAPPER_INPUT_SHA256__") == 3
         and workflow == template.replace("__WRAPPER_INPUT_SHA256__", args.input_sha256).encode("utf-8"),
         "entire same actual workflow before bounded emission")
    suffix = context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"]
    wrapper = runner_temp / ("hia-context-source-wrapper-" + suffix)
    common = runner_temp / ("hia-context-independent-source-" + suffix)
    need(os.environ.get("CONTEXT_SOURCE_WRAPPER_DIR") == str(wrapper)
         and context["HIA_COMMON_SOURCE_DIR"] == str(common)
         and wrapper.resolve(strict=True) == wrapper and common.resolve(strict=True) == common,
         "exact independent complete retained SOURCE roots")
    directory = wrapper / "emission"
    need(not directory.exists() and not directory.is_symlink(), "fresh single bounded emission directory")
    directory.mkdir(mode=0o700)
    original, original_fact = source_module(root, ORIGINAL_EMITTER, "original_complete_SOURCE_output_emitter")
    need(original.LIMIT == CONSOLE_LIMIT, "one unchanged shared two-MiB console budget")
    original.controls(directory)
    source = common / "supervised-context-source"
    execution = wrapper / "execution"
    roles = (
        ("wrapper-gate", execution / "gate-summary.json"),
        ("wrapper-report", execution / "report.json"),
        ("complete-stopped-source", execution / "complete-stopped-source.json"),
        ("original-source-gate", source / "gate-summary.json"),
        ("original-source-report", source / "report.json"),
        ("failure-diagnostics", execution / "failure-diagnostics.json"),
        ("outer-supervisor", execution / "parent-process/runner.json"),
        ("outer-stdout", execution / "parent-process/runner.stdout"),
        ("outer-stderr", execution / "parent-process/runner.stderr"),
        ("wrapper-stdout", wrapper / "wrapper.stdout"),
        ("wrapper-stderr", wrapper / "wrapper.stderr"),
        ("wrapper-exit", wrapper / "wrapper.exit"),
        ("emitter-source-controls", directory / "emitter-source-controls/report.json"),
    )
    framed_path = directory / "complete-framed-console.txt"
    with framed_path.open("xb") as stream:
        receipt = original.emit_complete_or_index(directory, roles, stream)
        stream.flush()
        os.fsync(stream.fileno())
    framed, framed_fact = whole(framed_path, maximum=CONSOLE_LIMIT)
    need(receipt["console_bytes_limit"] == CONSOLE_LIMIT
         and type(receipt["actual_console_bytes"]) is int
         and receipt["actual_console_bytes"] == len(framed) <= CONSOLE_LIMIT
         and receipt["partial_JSON_payload_emitted"] is False
         and [row["role"] for row in receipt["entries"]] == [row[0] for row in roles],
         "whole original framed output and every role within one global budget")
    report = dict(schema="heptatorch.supervised-context.independent-source-wrapper.emission.v1",
        status="COMPLETE_RETAINED_FILES_WITH_ONE_BOUNDED_CONSOLE",
        complete_original_emitter=original_fact, wrapper_input=input_fact, actual_workflow=workflow_fact,
        complete_framed_console=framed_fact, complete_original_index=receipt,
        console_bytes_limit=CONSOLE_LIMIT,
        all_stdout_stderr_retained=all(row["mode"] != "missing" for row in receipt["entries"]
            if row["role"] in ("outer-stdout", "outer-stderr", "wrapper-stdout", "wrapper-stderr")),
        output_truncated=False, INDEX_promoted_to_whole=False, actual_CPython=True, actual_file_IO=True,
        **empty_authority())
    write_new(directory / "emission-report.json", report)
    need(sys.stdout.buffer.write(framed) == len(framed), "entire bounded original frame stream emitted once")
    sys.stdout.buffer.flush()
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repository", required=True, type=Path)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--input-sha256", required=True)
    return emit(parser.parse_args())


if __name__ == "__main__":
    raise SystemExit(main())
