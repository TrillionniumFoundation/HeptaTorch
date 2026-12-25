"""Compile every complete fixed Python input before optional-profile project code."""
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback

FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
CONTEXT = ("GITHUB_ACTIONS", "GITHUB_REPOSITORY", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT",
           "GITHUB_JOB", "GITHUB_SHA", "GITHUB_REF", "GITHUB_WORKFLOW",
           "GITHUB_WORKSPACE", "RUNNER_OS", "RUNNER_TEMP")
PREFIX = "continuation/main64_object_layout_observation_v1/outer-source-adapter-v1/"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read_complete(path, limit):
    need(path.is_absolute() and not path.is_symlink() and ".." not in path.parts,
         "canonical regular-file path")
    for parent in path.parents:
        need(not parent.is_symlink(), "no symlinked input parent")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and 0 <= before.st_size <= limit, "whole input file within fixed bound")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as stream:
        opened = os.fstat(stream.fileno())
        need(all(getattr(before, key) == getattr(opened, key) for key in FIELDS),
             "same opened complete input")
        raw = stream.read(limit + 1)
        after = os.fstat(stream.fileno())
    final = path.lstat()
    need(len(raw) == before.st_size and len(raw) <= limit
         and all(getattr(before, key) == getattr(after, key) == getattr(final, key) for key in FIELDS),
         "whole stable input and physical fields")
    return raw, dict(path=str(path), identity=identity(raw),
                     physical={key: getattr(final, key) for key in FIELDS})


def decode(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "unique JSON input key")
            result[key] = value
        return result
    def constant(value):
        raise ValueError("non-finite JSON constant " + value)
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)


def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    need(len(raw) <= 2 << 20, "complete preflight report within fixed2MiB")
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "complete preflight report write")
        stream.flush()
        os.fsync(stream.fileno())
    need(read_complete(path, 2 << 20)[0] == raw, "entire preflight report readback")
    return identity(raw)


def main():
    need(len(sys.argv) == 5, "ROOT INPUT SHA SCOPE required")
    repository, input_path, expected_sha, scope = (
        Path(sys.argv[1]).resolve(strict=True), Path(sys.argv[2]).resolve(strict=True),
        sys.argv[3], Path(sys.argv[4]).resolve(strict=True))
    report = dict(schema="heptatorch.main4396-observing-two-cold.actual-preflight.v1",
        status="FAIL_ACTUAL_OPERATOR_PROFILE_PREFLIGHT", records=[], failures=[],
        actual_CPython=True, actual_SOURCE_controls=False, actual_HIA=False, actual_Torch=False)
    exit_code = 1
    try:
        need(__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
             and sys.flags.no_site and sys.dont_write_bytecode,
             "actual CPython3.12 -I -S -B before project entry")
        context = {key: os.environ[key] for key in CONTEXT}
        need(context["GITHUB_ACTIONS"] == "true" and context["GITHUB_JOB"] == "main4396-source-cold"
             and context["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
             and context["RUNNER_OS"] == "Linux"
             and repository == Path(context["GITHUB_WORKSPACE"]) / ".main4396-source-cold-current"
             and Path.cwd() == repository
             and scope == Path(context["GITHUB_WORKSPACE"]) /
                 ("main4396-source-cold-" + context["GITHUB_RUN_ID"] + "-" + context["GITHUB_RUN_ATTEMPT"]),
             "real fixed workflow job, checkout and run-attempt scope")
        save(scope / "current-job.json", context)
        need(input_path == repository / PREFIX / "workflow-input.json",
             "fixed optional-profile workflow input")
        raw, fact = read_complete(input_path, 1 << 20)
        need(identity(raw)["sha256"] == expected_sha, "whole workflow input SHA256")
        W = decode(raw)
        need(W["schema"] == "heptatorch.main4396-observing-two-cold.workflow-input.v1"
             and W["build_driver_variant"] == "main64-object-layout-observation-v1"
             and W["profile"] == "main-f32-current86-adamw-fourteen-conv-pair-public-source-v1" and W["job"] == context["GITHUB_JOB"],
             "fixed explicit optional profile")
        report["input"] = fact
        rows = W["files"]
        need(type(rows) is list and [pin["path"] for pin in rows] == sorted({pin["path"] for pin in rows}),
             "complete unique sorted runtime paths")
        total, compiled = 0, 0
        for pin in rows:
            row = dict(path=pin["path"], status="FAIL")
            try:
                relative = Path(pin["path"])
                need(not relative.is_absolute() and ".." not in relative.parts
                     and type(pin["bytes"]) is int and 0 <= pin["bytes"] <= 32 << 20,
                     "fixed input relative path and exact byte bound")
                body, whole = read_complete(repository / relative, pin["bytes"])
                need(identity(body) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
                     "entire declared runtime identity")
                total += len(body)
                row["whole_file"] = whole
                if pin["path"].endswith(".py"):
                    compile(body, str(repository / relative), "exec", dont_inherit=True, optimize=0)
                    compiled += 1
                    row["compiled"] = True
                row["status"] = "PASS"
            except BaseException as error:
                failure = dict(path=pin["path"], type=type(error).__name__,
                               message=str(error), traceback=traceback.format_exc())
                row["error"] = failure
                report["failures"].append(failure)
            report["records"].append(row)
        report.update(files=len(rows), compiled_python=compiled, full_file_bytes=total)
        need(len(rows) == W["file_count"] and total == W["full_file_bytes"]
             and compiled == W["python_count"]
             and compiled == sum(pin["path"].endswith(".py") for pin in rows)
             and report["failures"] == [],
             "every whole runtime input and every Python program pass before project execution")
        report["status"] = "PASS_ACTUAL_COMPLETE_OPERATOR_PROFILE_PREFLIGHT"
        exit_code = 0
    except BaseException as error:
        report["primary_error"] = dict(type=type(error).__name__, message=str(error),
                                       traceback=traceback.format_exc())
    pin = save(scope / "preflight-report.json", report)
    print(json.dumps(dict(status=report["status"], report=pin,
        files=report.get("files", 0), compiled_python=report.get("compiled_python", 0),
        failures=len(report["failures"]), actual_HIA=False, actual_Torch=False),
        sort_keys=True, allow_nan=False), flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
