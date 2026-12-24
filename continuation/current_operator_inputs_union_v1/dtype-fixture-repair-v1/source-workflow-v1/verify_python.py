#!/usr/bin/env python3
"""Compile every pinned runtime Python body before any project module is loaded."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback

PREFIX = "continuation/current_operator_inputs_union_v1/dtype-fixture-repair-v1/source-workflow-v1/"
SCHEMA = "heptatorch.current-operator-inputs-union.python-preflight.v1"
STATUS = "PASS_COMPLETE_FIXED_RUNTIME_PYTHON_COMPILE_ONLY"
REPORT = "python-compile-report.json"
LIMIT = 64 << 20
PUBLIC_FIELDS = ("GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_REF", "GITHUB_WORKFLOW",
                 "GITHUB_JOB", "GITHUB_SHA", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
                 "GITHUB_WORKSPACE", "RUNNER_TEMP")


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def unique_pairs(pairs):
    result = {}
    for name, value in pairs:
        need(name not in result, "no duplicate JSON object keys")
        result[name] = value
    return result


def forbidden_constant(value):
    raise ValueError("non-finite JSON constant " + value)


def decode(raw):
    return json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=unique_pairs,
                      parse_constant=forbidden_constant)


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode()


def same(left, right):
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return set(left) == set(right) and all(same(left[key], right[key]) for key in left)
    if type(left) in (list, tuple):
        return len(left) == len(right) and all(same(a, b) for a, b in zip(left, right))
    return left == right


def physical(value):
    return dict(device=value.st_dev, inode=value.st_ino, mode=value.st_mode, links=value.st_nlink,
                uid=value.st_uid, gid=value.st_gid, bytes=value.st_size,
                mtime_ns=value.st_mtime_ns, ctime_ns=value.st_ctime_ns)


def no_links(path):
    need(path.is_absolute() and path.resolve(strict=True) == path
         and not any(item.is_symlink() for item in (path, *path.parents)),
         "absolute canonical path with no linked component")


def relative(root, name):
    need(type(name) is str and name and not name.startswith("/")
         and "\0" not in name and "\\" not in name
         and all(part not in ("", ".", "..") for part in name.split("/")),
         "exact relative file path")
    path = root / name
    no_links(path)
    need(path.is_relative_to(root), "file remains within fixed repository")
    return path


def whole(path, pin=None):
    no_links(path)
    before = path.stat(follow_symlinks=False)
    need(stat.S_ISREG(before.st_mode) and 0 <= before.st_size <= LIMIT,
         "whole regular file within unchanged64MiB limit")
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        opened = os.fstat(descriptor)
        need(same(physical(before), physical(opened)), "same file on open")
        parts = []
        count = 0
        while True:
            part = os.read(descriptor, min(1 << 20, LIMIT + 1 - count))
            if not part:
                break
            parts.append(part)
            count += len(part)
            need(count <= LIMIT, "whole input never truncated")
        raw = b"".join(parts)
        need(len(raw) == before.st_size
             and same(physical(before), physical(os.fstat(descriptor)))
             and same(physical(before), physical(path.stat(follow_symlinks=False))),
             "whole input bytes and all nine physical fields unchanged")
    finally:
        os.close(descriptor)
    actual = identity(raw)
    if pin is not None:
        need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
             and type(pin["bytes"]) is int
             and same(actual, {key: pin[key] for key in actual}),
             "whole exact three-field identity")
    return raw, dict(path=str(path), identity=actual, physical=physical(before))


def environment(root, retained, scope):
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated == sys.flags.no_site == sys.flags.dont_write_bytecode == 1
         and sys.flags.optimize == 0 and os.uname().sysname == "Linux"
         and os.uname().machine == "aarch64", "actual isolated CPython3.12 ARM compile process")
    no_links(root)
    no_links(retained)
    no_links(scope)
    need(root.is_dir() and retained.is_dir() and scope.is_dir() and root != retained and Path.cwd() == root,
         "actual repository cwd and existing fresh evidence directory")
    context = {name: os.environ.get(name) for name in PUBLIC_FIELDS}
    need(all(type(value) is str and value and "\0" not in value for value in context.values()),
         "all original ten public job fields")
    need(context["GITHUB_ACTIONS"] == "true"
         and context["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
         and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215"
         and context["GITHUB_JOB"] == "operator-inputs-union-fixture-source"
         and root == Path(context["GITHUB_WORKSPACE"]) / ".operator-inputs-union-fixture-current"
         and retained == Path(context["GITHUB_WORKSPACE"]) / ".operator-inputs-union-fixture-retained"
         and scope.parent == Path(context["RUNNER_TEMP"])
         and scope.name == "heptatorch-operator-inputs-union-fixture-source-" + context["GITHUB_RUN_ID"]
             + "-" + context["GITHUB_RUN_ATTEMPT"]
         and not scope.is_relative_to(Path(context["GITHUB_WORKSPACE"])),
         "exact independent operator union SOURCE job and evidence paths")
    return context


def contract(root, retained, input_path, input_sha256, scope):
    context = environment(root, retained, scope)
    need(input_path == root / PREFIX / "workflow-input.json", "fixed full input path")
    raw, fact = whole(input_path)
    need(type(input_sha256) is str and identity(raw)["sha256"] == input_sha256,
         "caller-bound whole workflow input")
    value = decode(raw)
    need(value["schema"] == "heptatorch.current-operator-inputs-union.source-workflow-input.v1"
         and type(value["files"]) is list and type(value["file_count"]) is int
         and type(value["python_count"]) is int and type(value["full_file_bytes"]) is int,
         "typed complete workflow population")
    own = value["programs"]["syntax_preflight"]
    need(own["path"] == PREFIX + "verify_python.py"
         and Path(__file__).absolute() == root / own["path"],
         "fixed independent preflight entry")
    whole(root / own["path"], own)
    need(whole(root / ".git/HEAD")[0] == (context["GITHUB_SHA"] + "\n").encode()
         and whole(retained / ".git/HEAD")[0] == (value["retained_commit"] + "\n").encode(),
         "actual current and immutable retained detached checkout heads")
    return value, fact, context


def observe_files(root, value, compile_bodies):
    rows, names = [], set()
    total, compiled = 0, 0
    for pin in value["files"]:
        need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
             and type(pin["bytes"]) is int and pin["bytes"] >= 0
             and type(pin["path"]) is str and pin["path"] not in names,
             "complete unique typed runtime pin")
        names.add(pin["path"])
        path = relative(root, pin["path"])
        raw, fact = whole(path, pin)
        is_python = pin["path"].endswith(".py")
        if is_python:
            if compile_bodies:
                compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
            compiled += 1
        total += len(raw)
        rows.append(dict(pin=pin, complete_file=fact, compiled_python=is_python))
    need(len(rows) == value["file_count"] and compiled == value["python_count"]
         and total == value["full_file_bytes"]
         and value["programs"]["syntax_preflight"]["path"] in names,
         "every fixed runtime file and Python body included exactly once")
    return dict(complete_runtime_files=rows, complete_file_count=len(rows),
                complete_python_count=compiled, complete_file_bytes=total)


def observe_retained(retained, value, compile_bodies):
    pins = value["retained_files"]
    need(type(pins) is list and len(pins) == 68, "all original68 retained carrier files")
    rows, names = [], set()
    total, compiled = 0, 0
    for pin in pins:
        need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
             and type(pin["bytes"]) is int and pin["bytes"] >= 0
             and type(pin["path"]) is str and pin["path"] not in names,
             "complete unique typed retained pin")
        names.add(pin["path"])
        path = relative(retained, pin["path"])
        raw, fact = whole(path, pin)
        is_python = pin["path"].endswith(".py")
        if is_python:
            if compile_bodies:
                compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
            compiled += 1
        total += len(raw)
        rows.append(dict(pin=pin, complete_file=fact, compiled_python=is_python))
    need(compiled == sum(pin["path"].endswith(".py") for pin in pins),
         "every fixed retained Python body included")
    return dict(complete_retained_files=rows, complete_retained_file_count=len(rows),
                complete_retained_python_count=compiled, complete_retained_file_bytes=total,
                complete_all_fixed_python_count=value["python_count"] + compiled)


def read_complete(repository, retained_root, input_path, input_sha256, scope):
    root, retained, input_path, scope = Path(repository), Path(retained_root), Path(input_path), Path(scope)
    value, input_fact, context = contract(root, retained, input_path, input_sha256, scope)
    raw, unused = whole(scope / REPORT)
    report = decode(raw)
    fields = dict(**observe_files(root, value, False), **observe_retained(retained, value, False))
    expected = dict(schema=SCHEMA, status=STATUS, complete_workflow_input=input_fact,
                    actual_context=context, **fields,
                    compile_mode="exec", compile_dont_inherit=True, compile_optimize=0,
                    project_module_imports=0, project_code_executed=False, pycache_written=False,
                    actual_CPython_compilation=True, actual_HIA=False, actual_Torch=False,
                    numeric_qualification=False, full_PyTorch_qualification=False)
    need(same(report, expected), "complete stopped compile report and every original runtime file re-read")
    return dict(report=dict(path=str(scope / REPORT), **identity(raw)), value=report,
                complete_runtime_roster_rechecked=True, recompiled_on_read=False,
                actual_HIA=False, actual_Torch=False, numeric_qualification=False)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository", "retained-root", "input", "input-sha256", "scope"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    root, retained, input_path, scope = (Path(args.repository), Path(args.retained_root),
                                         Path(args.input), Path(args.scope))
    report = dict(schema=SCHEMA, status="FAIL_FIXED_RUNTIME_PYTHON_COMPILE_PRESERVED",
                  actual_CPython_compilation=False, actual_HIA=False, actual_Torch=False,
                  numeric_qualification=False, full_PyTorch_qualification=False)
    exit_code = 1
    try:
        value, input_fact, context = contract(root, retained, input_path, args.input_sha256, scope)
        need(set(item.name for item in scope.iterdir()) <= {"python-compile.stdout", "python-compile.stderr"},
             "preflight precedes all project module loading and evidence stages")
        report.update(complete_workflow_input=input_fact, actual_context=context)
        fields = dict(**observe_files(root, value, True), **observe_retained(retained, value, True))
        report = dict(schema=SCHEMA, status=STATUS, complete_workflow_input=input_fact,
                      actual_context=context, **fields,
                      compile_mode="exec", compile_dont_inherit=True, compile_optimize=0,
                      project_module_imports=0, project_code_executed=False, pycache_written=False,
                      actual_CPython_compilation=True, actual_HIA=False, actual_Torch=False,
                      numeric_qualification=False, full_PyTorch_qualification=False)
        exit_code = 0
    except BaseException as error:
        report.update(status="FAIL_FIXED_RUNTIME_PYTHON_COMPILE_PRESERVED",
                      error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    finally:
        path = scope / REPORT
        raw = encode(report)
        need(len(raw) <= LIMIT and not path.exists() and not path.is_symlink(),
             "fresh whole compile evidence")
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        try:
            with os.fdopen(descriptor, "wb") as stream:
                need(stream.write(raw) == len(raw), "whole compile report write")
                stream.flush()
                os.fsync(stream.fileno())
        except BaseException:
            raise
        need(whole(path)[0] == raw, "complete compile report readback")
        print(json.dumps(dict(status=report["status"],
            report=dict(path=str(path), **identity(raw)),
            actual_CPython_compilation=report["actual_CPython_compilation"],
            actual_HIA=False, actual_Torch=False, numeric_qualification=False), sort_keys=True), flush=True)
    if exit_code == 0:
        read_complete(root, retained, input_path, args.input_sha256, scope)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
