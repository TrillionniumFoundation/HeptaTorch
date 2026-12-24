#!/usr/bin/env python3
"""Compile the entire caller-pinned runtime using stdlib before any project module is loaded."""
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback

PREFIX = "continuation/public_backward_retain_none_v1/owner-cleanup-repair-v1/empty-page-reclaim-v1/production-backward-workflow-v1/"
STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
               "st_size", "st_mtime_ns", "st_ctime_ns")
PUBLIC_FIELDS = ("GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_REF", "GITHUB_WORKFLOW",
                 "GITHUB_JOB", "GITHUB_SHA", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
                 "GITHUB_WORKSPACE", "RUNNER_TEMP")


def need(condition, message):
    if not condition:
        raise ValueError(message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def fields(value):
    return {name: str(getattr(value, name)) for name in STAT_FIELDS}


def read_complete(path, limit):
    need(path.is_absolute() and path.resolve(strict=True) == path
         and not any(part.is_symlink() for part in (path, *path.parents)), "canonical complete input")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and 0 <= before.st_size <= limit,
         "single-link regular whole input within fixed bound")
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW), "rb") as stream:
        need(fields(os.fstat(stream.fileno())) == fields(before), "same opened input")
        raw = stream.read(limit + 1)
        need(fields(os.fstat(stream.fileno())) == fields(before), "all opened input fields stable")
    need(len(raw) == before.st_size and fields(path.lstat()) == fields(before),
         "all complete input bytes and nine fields stable")
    return raw, dict(path=str(path), identity=identity(raw), stat=fields(before))


def read_fixed(root, pin):
    need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
         and type(pin["bytes"]) is int and 0 <= pin["bytes"] <= 64 << 20,
         "complete typed fixed runtime descriptor")
    relative = Path(pin["path"])
    need(type(pin["path"]) is str and not relative.is_absolute()
         and str(relative) == pin["path"] and all(part not in ("", ".", "..") for part in relative.parts),
         "canonical repository-relative runtime file")
    raw, fact = read_complete(root / relative, pin["bytes"])
    need(fact["identity"] == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
         "all three whole runtime file identities")
    return raw, fact


def main():
    need(len(sys.argv) == 5, "exact ROOT INPUT INPUT_SHA256 SCOPE arguments")
    root, input_path, expected_sha, scope = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], Path(sys.argv[4])
    report = dict(schema="heptatorch.public-backward-retain-none.runtime-preflight.v1",
        status="ENTERED", files=[], failures=[], primary=None,
        actual_CPython=sys.implementation.name == "cpython",
        actual_SOURCE_controls=False, actual_HIA=False, actual_Torch=False,
        native_numeric_qualification=False, full_PyTorch_qualification=False)
    exit_code = 1
    try:
        need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
             and sys.flags.isolated == sys.flags.no_site == sys.flags.dont_write_bytecode == 1
             and sys.flags.optimize == 0, "actual isolated CPython3.12 -I -S -B")
        context = {name: os.environ[name] for name in PUBLIC_FIELDS}
        need(all(type(value) is str and value and "\0" not in value for value in context.values()),
             "all ten actual public job fields")
        workspace, temporary = Path(context["GITHUB_WORKSPACE"]), Path(context["RUNNER_TEMP"])
        need(root == workspace / ".empty-page-backward-current" and Path.cwd() == root
             and root.resolve(strict=True) == root
             and input_path == root / PREFIX / "workflow-input.json"
             and scope == temporary / ("heptatorch-empty-page-backward-"
                 + context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"])
             and scope.resolve(strict=True) == scope and scope.is_dir()
             and not scope.is_relative_to(workspace)
             and not any(part.is_symlink() for part in (scope, *scope.parents)),
             "exact same-job fresh output and current checkout")
        need(context["GITHUB_ACTIONS"] == "true"
             and context["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
             and context["GITHUB_JOB"] == "empty-page-backward"
             and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215"
             and (root / ".git/HEAD").read_bytes() == (context["GITHUB_SHA"] + "\n").encode(),
             "exact current job and detached current SHA")
        need(set(path.name for path in scope.iterdir()) <= {"preflight.stdout", "preflight.stderr"},
             "fresh preflight evidence scope")
        raw, input_fact = read_complete(input_path, 1 << 20)
        need(identity(raw)["sha256"] == expected_sha, "caller-pinned complete workflow JSON")
        W = json.loads(raw)
        need(W["schema"] == "heptatorch.empty-page-reclaim.backward-workflow-input.v1"
             and type(W["file_count"]) is int and type(W["python_count"]) is int
             and 0 < W["python_count"] <= W["file_count"]
             and type(W["files"]) is list and len(W["files"]) == W["file_count"]
             and W["public_context_fields"] == list(PUBLIC_FIELDS)
             and len({pin["path"] for pin in W["files"]}) == W["file_count"]
             and [pin["path"] for pin in W["files"]] == sorted(pin["path"] for pin in W["files"]),
             "entire fixed sorted runtime and exact declared Python population")
        report.update(input_fact=input_fact, actual_context=context,
            python=dict(executable=str(Path(sys.executable).resolve(strict=True)),
                        version=sys.version, pid=os.getpid(),
                        isolated=sys.flags.isolated, no_site=sys.flags.no_site,
                        dont_write_bytecode=sys.flags.dont_write_bytecode, optimize=sys.flags.optimize))
        total, compiled = 0, []
        for pin in W["files"]:
            row = dict(pin=pin, complete_read=False, python=pin["path"].endswith(".py"), compiled=False, error=None)
            try:
                raw, fact = read_fixed(root, pin)
                total += len(raw)
                row.update(complete_read=True, fact=fact)
                if row["python"]:
                    compile(raw, pin["path"], "exec", dont_inherit=True, optimize=0)
                    row["compiled"] = True
                    compiled.append(pin)
            except BaseException as error:
                row["error"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
                report["failures"].append(dict(path=pin["path"], error=row["error"]))
            report["files"].append(row)
        report.update(complete_file_bytes=total, complete_compiled_python=compiled,
                      complete_runtime_file_count=len(report["files"]), compiled_python_count=len(compiled))
        need(total == W["full_file_bytes"] and len(compiled) == W["python_count"] and report["failures"] == [],
             "every whole fixed file read and every complete Python file compiled before project entry")
        report["status"] = "PASS_ACTUAL_COMPLETE_RUNTIME_CPYTHON_COMPILE_ONLY"
        exit_code = 0
    except BaseException as error:
        report.update(status="FAIL_ACTUAL_RUNTIME_PREFLIGHT_PRESERVED",
                      primary=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    need(len(raw) <= 2 << 20, "bounded complete preflight report")
    with (scope / "preflight-report.json").open("xb") as stream:
        need(stream.write(raw) == len(raw), "complete preflight report write")
        stream.flush()
        os.fsync(stream.fileno())
    need(read_complete(scope / "preflight-report.json", 2 << 20)[0] == raw, "whole preflight report readback")
    print(json.dumps(dict(status=report["status"], report=identity(raw),
        files=report.get("complete_runtime_file_count", 0), compiled=report.get("compiled_python_count", 0),
        failures=len(report["failures"]), actual_SOURCE_controls=False, actual_HIA=False, actual_Torch=False),
        sort_keys=True, allow_nan=False), flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
