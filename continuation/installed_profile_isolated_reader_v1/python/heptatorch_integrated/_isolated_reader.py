"""Run the complete frozen profile reader in a real isolated CPython child."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
import traceback
import types
import uuid

PROFILE = "operator-inputs-gc-f64-root-seed-i64-power-heaviside-v1"
READER = {
    "path": "continuation/integrated_root_seed_profile_v1/build.py",
    "blob_sha": "65b261e0e5d5ca121a974bd6c77d16839705ff46",
    "bytes": 82855,
    "sha256": "487ffdbb74325a8b9d0e1085f55f3f23201a7e0102b2c73c5eb27ae9a110ff42"
}
INPUT = {
    "path": "continuation/integrated_root_seed_profile_v1/input.json",
    "blob_sha": "e76afc035407fe730a994985db8dc502dd8d6b36",
    "bytes": 141269,
    "sha256": "eaeeb8654392c8baa92a4351ac8118f205db9e08620e3a0d78747069c3990946"
}
SUPERVISOR = {
    "blob_sha": "d4341ebeaea9423433f92b1ea19807445a843724",
    "bytes": 9586,
    "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
}
READ_SECONDS = 600
READBACK_LIMIT = 64 << 20
STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
               "st_size", "st_mtime_ns", "st_ctime_ns")
EVIDENCE = []


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def decode(raw):
    def pairs(items):
        value = {}
        for key, item in items:
            need(key not in value, "unique reader JSON key")
            value[key] = item
        return value
    def constant(value):
        raise ValueError("non-finite reader JSON constant: " + value)
    value = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=constant)
    need(type(value) is dict, "complete reader JSON object")
    return value


def same(left, right):
    if type(left) is not type(right):
        return False
    if type(left) is dict:
        return left.keys() == right.keys() and all(same(left[k], right[k]) for k in left)
    if type(left) is list:
        return len(left) == len(right) and all(same(a, b) for a, b in zip(left, right))
    return type(left) in (str, int, float, bool, type(None)) and left == right


def fields(value):
    return {name: str(getattr(value, name)) for name in STAT_FIELDS}


def whole(path, expected=None, limit=READBACK_LIMIT):
    path = Path(path)
    need(path.is_absolute() and ".." not in path.parts,
         "absolute complete reader file")
    for part in (path, *path.parents):
        need(not part.is_symlink(), "no symlink in complete reader file")
    before = path.lstat()
    need(type(limit) is int and 0 <= before.st_size <= limit
         and stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "complete single regular reader file within bound")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as stream:
        need(fields(before) == fields(os.fstat(stream.fileno())),
             "same complete reader file before open")
        raw = stream.read(limit + 1)
        after = os.fstat(stream.fileno())
    need(len(raw) == before.st_size and fields(before) == fields(after)
         == fields(path.lstat()), "whole reader file stable through read")
    if expected is not None:
        need(type(expected) is dict and set(expected) in (
            {"blob_sha", "bytes", "sha256"}, {"path", "blob_sha", "bytes", "sha256"}),
            "complete reader file identity fields")
        actual = identity(raw)
        need(all(type(expected[k]) is type(actual[k]) and expected[k] == actual[k]
                 for k in actual), "complete reader file identity")
    return raw


def write(path, value):
    raw = encode(value)
    need(len(raw) <= READBACK_LIMIT, "complete reader report within original64MiB")
    path = Path(path)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "wb") as stream:
        need(stream.write(raw) == len(raw), "whole reader report write")
        stream.flush()
        os.fsync(stream.fileno())
    pin = dict(path=str(path), **identity(raw))
    need(whole(path, pin) == raw, "whole reader report stopped readback")
    return pin


def module(raw, path, label):
    value = types.ModuleType("_heptatorch_isolated_" + label + "_" + uuid.uuid4().hex)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def error_record(error):
    return dict(type=type(error).__name__, message=str(error),
                traceback="".join(traceback.format_exception(error)))


def directory(value, label):
    path = Path(value).expanduser().resolve(strict=True)
    need(path.is_dir() and path.is_absolute(), label + " canonical directory")
    return path


def complete_evidence():
    """Return whole retained reports; these never replace a new profile read."""
    return [dict(pin=dict(pin), value=decode(whole(Path(pin["path"]), pin)))
            for pin in tuple(EVIDENCE)]


def child(request_path, request_sha256):
    request_path = Path(request_path).resolve(strict=True)
    request_raw = whole(request_path, limit=1 << 20)
    need(identity(request_raw)["sha256"] == request_sha256,
         "complete parent request SHA256")
    request = decode(request_raw)
    need(set(request) == {"schema", "repository", "profile_root", "profile", "reader",
                         "input", "helper", "supervisor", "interpreter", "output",
                         "read_seconds"}, "complete isolated reader request fields")
    need(request["schema"] == "heptatorch.installed-profile.reader-request.v1"
         and request["profile"] == PROFILE and same(request["reader"], READER)
         and same(request["input"], INPUT) and type(request["read_seconds"]) is int
         and request["read_seconds"] == READ_SECONDS,
         "exact frozen reader request contract")
    repository = directory(request["repository"], "repository")
    profile_root = directory(request["profile_root"], "profile")
    output = directory(request["output"], "reader evidence")
    need(request_path == output / "request.json"
         and str(repository) == request["repository"] and str(profile_root) == request["profile_root"]
         and str(output) == request["output"], "exact independent reader roots")
    need(not output.is_relative_to(profile_root), "reader evidence is outside build profile")
    helper_path = Path(__file__).resolve(strict=True)
    need(request["helper"]["path"] == str(helper_path),
         "request identifies executing complete helper")
    whole(helper_path, request["helper"], 1 << 20)
    supervisor_path = helper_path.parent / "_supervisor.py"
    need(request["supervisor"]["path"] == str(supervisor_path)
         and same({key: request["supervisor"][key] for key in SUPERVISOR}, SUPERVISOR),
         "complete original installed supervisor identity")
    whole(supervisor_path, request["supervisor"], 1 << 20)
    interpreter = Path(sys.executable).resolve(strict=True)
    need(request["interpreter"]["path"] == str(interpreter),
         "same exact CPython executable")
    whole(interpreter, request["interpreter"], 32 << 20)
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated == 1 and sys.flags.no_site == 1
         and sys.flags.dont_write_bytecode == 1 and sys.flags.optimize == 0,
         "real CPython3.12 -I -S -B without optimization")
    need(dict(os.environ) == {"PATH": os.defpath, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}
         and Path.cwd() == repository, "actual BASE3 reader environment and repository cwd")
    program_path, input_path = repository / READER["path"], repository / INPUT["path"]
    program_raw = whole(program_path, READER, 1 << 20)
    whole(input_path, INPUT, 1 << 20)
    P = module(program_raw, program_path, "producer")
    observation = dict(
        schema="heptatorch.installed-profile.reader-child.v1", status="RUNNING",
        request=dict(path=str(request_path), **identity(request_raw)),
        repository=str(repository), profile_root=str(profile_root), profile=PROFILE,
        pid=os.getpid(), ppid=os.getppid(), argv=list(sys.argv), cwd=str(Path.cwd()),
        environment=dict(os.environ), interpreter=dict(request["interpreter"]),
        flags=dict(isolated=sys.flags.isolated, no_site=sys.flags.no_site,
                   dont_write_bytecode=sys.flags.dont_write_bytecode, optimize=sys.flags.optimize),
        reader=READER, input=INPUT, helper=request["helper"], supervisor=request["supervisor"],
        complete_profile_readback=None, complete_internal_streams={})
    primary = None
    try:
        with (output / "reader.stdout").open("x", encoding="utf-8") as out, (
                output / "reader.stderr").open("x", encoding="utf-8") as err:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                value = P.read_profile(repository, input_path, INPUT["sha256"], profile_root,
                                       profile=PROFILE)
        raw = encode(value)
        need(len(raw) <= READBACK_LIMIT and same(value, decode(raw)),
             "complete original producer JSON return within original64MiB")
        observation["complete_profile_readback"] = write(output / "complete-profile-readback.json", value)
        observation["status"] = "PASS_COMPLETE_ISOLATED_PROFILE_READER"
    except BaseException as error:
        primary = error
        observation["status"] = "FAIL"
        observation["error"] = error_record(error)
        raise
    finally:
        try:
            for name in ("stdout", "stderr"):
                path = output / ("reader." + name)
                if path.exists():
                    observation["complete_internal_streams"][name] = dict(
                        path=str(path), **identity(whole(path)))
            for path, pin in ((helper_path, request["helper"]),
                              (supervisor_path, request["supervisor"]),
                              (interpreter, request["interpreter"]),
                              (program_path, READER), (input_path, INPUT)):
                whole(path, pin, max(32 << 20, pin["bytes"]))
            write(output / "child-report.json", observation)
        except BaseException as retention:
            if primary is None:
                raise
            primary.add_note("isolated reader retention: " + repr(retention)
                             + "; evidence=" + str(output))


def read_full_profile(repository, profile_root, helper_pin):
    """Use the original supervisor and a real child; never limit a public with-body."""
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),
         "public profile reader requires CPython3.12")
    repository = directory(repository, "repository")
    profile_root = directory(profile_root, "profile")
    helper_path = Path(__file__).resolve(strict=True)
    helper_raw = whole(helper_path, helper_pin, 1 << 20)
    supervisor_path = helper_path.parent / "_supervisor.py"
    supervisor_raw = whole(supervisor_path, SUPERVISOR, 1 << 20)
    program_path, input_path = repository / READER["path"], repository / INPUT["path"]
    program_raw = whole(program_path, READER, 1 << 20)
    whole(input_path, INPUT, 1 << 20)
    interpreter_path = Path(sys.executable).resolve(strict=True)
    interpreter_pin = dict(path=str(interpreter_path),
                           **identity(whole(interpreter_path, limit=32 << 20)))
    P = module(program_raw, program_path, "producer")
    S = module(supervisor_raw, supervisor_path, "supervisor")
    evidence_parent = directory("/tmp", "Linux evidence parent")
    need(not evidence_parent.is_relative_to(profile_root)
         and not evidence_parent.is_relative_to(repository),
         "fresh evidence parent is outside source and build profile")
    output = Path(tempfile.mkdtemp(prefix="heptatorch-profile-reader-", dir=evidence_parent))
    need(output == output.resolve(strict=True) and stat.S_IMODE(output.stat().st_mode) == 0o700,
         "fresh private reader evidence directory")
    supervisor_output = output / "supervisor"
    supervisor_output.mkdir(mode=0o700)
    request = dict(
        schema="heptatorch.installed-profile.reader-request.v1",
        repository=str(repository), profile_root=str(profile_root), profile=PROFILE,
        reader=READER, input=INPUT, helper=dict(path=str(helper_path), **identity(helper_raw)),
        supervisor=dict(path=str(supervisor_path), **SUPERVISOR),
        interpreter=interpreter_pin, output=str(output), read_seconds=READ_SECONDS)
    request_pin = write(output / "request.json", request)
    child_argv = [str(helper_path), "--request", request_pin["path"],
                  "--request-sha256", request_pin["sha256"]]
    argv = [str(interpreter_path), "-I", "-S", "-B", *child_argv]
    proof = dict(
        schema="heptatorch.installed-profile.isolated-reader-proof.v1", status="RUNNING",
        request=request_pin, argv=argv, read_seconds=READ_SECONDS,
        complete_stop=None, complete_child=None, complete_profile_readback=None,
        complete_evidence_files={}, body_deadline_added=False,
        producer_source_assertions_changed=False, prior_report_used_as_new_read=False)
    custody = P.Custody()
    primary = None
    try:
        for path, pin in ((helper_path, request["helper"]),
                          (supervisor_path, request["supervisor"]),
                          (interpreter_path, interpreter_pin),
                          (program_path, READER), (input_path, INPUT)):
            custody.read(path, pin, max(32 << 20, pin["bytes"]))
        returned = S.execute(argv, supervisor_output, READ_SECONDS, cwd=repository,
                             mirror_stderr=False)
        proof["complete_stop"] = P.stopped(
            P.api(), custody, S, supervisor_output, argv, READ_SECONDS, returned,
            (0, 1), empty_stderr=False)
        report_path = output / "child-report.json"
        report_raw = custody.read(report_path, limit=READBACK_LIMIT)
        report = decode(report_raw)
        proof["complete_child"] = dict(path=str(report_path), **identity(report_raw), value=report)
        need(report["schema"] == "heptatorch.installed-profile.reader-child.v1"
             and same(report["request"], request_pin)
             and report["repository"] == str(repository)
             and report["profile_root"] == str(profile_root) and report["profile"] == PROFILE
             and report["pid"] == returned["pid"] and report["ppid"] == os.getpid()
             and report["argv"] == child_argv and report["cwd"] == str(repository)
             and same(report["environment"], {"PATH": os.defpath, "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"})
             and same(report["flags"], dict(isolated=1, no_site=1, dont_write_bytecode=1, optimize=0))
             and same(report["interpreter"], interpreter_pin)
             and same(report["reader"], READER) and same(report["input"], INPUT)
             and same(report["helper"], request["helper"])
             and same(report["supervisor"], request["supervisor"]),
             "complete actual isolated child and original supervisor identity")
        for name in ("stdout", "stderr"):
            pin = report["complete_internal_streams"][name]
            need(pin["path"] == str(output / ("reader." + name)),
                 "exact complete internal reader stream path")
            custody.read(Path(pin["path"]), pin, READBACK_LIMIT)
        need(all(report["complete_internal_streams"][name]["bytes"] == 0
                 for name in ("stdout", "stderr")),
             "original successful SOURCE reader has no unconsumed stdout/stderr")
        need(returned["exit_code"] == 0 and returned["stderr_bytes"] == 0
             and returned["stdout_bytes"] == 0
             and report["status"] == "PASS_COMPLETE_ISOLATED_PROFILE_READER"
             and "error" not in report,
             "successful complete child reader; original failure is retained in " + str(output))
        pin = report["complete_profile_readback"]
        need(type(pin) is dict and pin["path"] == str(output / "complete-profile-readback.json"),
             "complete new profile readback path")
        raw = custody.read(Path(pin["path"]), pin, READBACK_LIMIT)
        result = decode(raw)
        need(raw == encode(result) and result["repository"] == str(repository)
             and result["profile_root"] == str(profile_root) and result["profile"] == PROFILE,
             "whole fresh profile result and actual roots")
        custody.stable()
        proof["complete_profile_readback"] = pin
        proof["complete_parent_custody"] = custody.files
        proof["status"] = "PASS_COMPLETE_ISOLATED_PROFILE_READER"
        return result, raw
    except BaseException as error:
        primary = error
        proof["status"] = "FAIL"
        proof["error"] = error_record(error)
        error.add_note("complete isolated profile-reader evidence retained at " + str(output))
        raise
    finally:
        try:
            for path in sorted(output.rglob("*")):
                if path.is_dir():
                    continue
                raw = whole(path)
                proof["complete_evidence_files"][str(path.relative_to(output))] = dict(
                    path=str(path), **identity(raw))
            pin = write(output / "reader-proof.json", proof)
            EVIDENCE.append(pin)
        except BaseException as retention:
            if primary is None:
                raise
            primary.add_note("isolated profile-reader final retention: " + repr(retention)
                             + "; evidence=" + str(output))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request", required=True)
    parser.add_argument("--request-sha256", required=True)
    args = parser.parse_args()
    child(args.request, args.request_sha256)


if __name__ == "__main__":
    main()
