#!/usr/bin/env python3
"""Supervise the new source builder/readback and retain a bounded complete console."""
import argparse
import base64
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import stat
import sys
import time
import traceback

PREFIX = "continuation/pytorch_canonical_wheel_metadata_oracle_v1/"
LIMIT = 2 * 1024 * 1024
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
          "st_size", "st_mtime_ns", "st_ctime_ns")

def need(value, message):
    if not value:
        raise ValueError(message)

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw,
                                    usedforsecurity=False).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def load(repository, input_path, expected_sha256):
    raw = input_path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == expected_sha256, "fixed workflow input")
    value = json.loads(raw)
    own = value["programs"]["driver"]
    need(Path(__file__).resolve() == repository / own["path"]
         and identity(Path(__file__).read_bytes()) == {key: own[key] for key in ("blob_sha", "bytes", "sha256")},
         "complete original workflow driver")
    pin = value["programs"]["build"]
    source = (repository / pin["path"]).read_bytes()
    need(identity(source) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
         "complete original source-build producer")
    module = importlib.util.module_from_spec(
        importlib.util.spec_from_loader("_frozen_source_producer", loader=None))
    module.__file__ = str(repository / pin["path"])
    exec(compile(source, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    parsed, input_pin, facts = module.bind(repository, input_path, expected_sha256)
    need(parsed == value, "independent complete input parse")
    return module, value, input_pin, facts

def supervisor(A, value, repository, output, input_path, input_sha256, mode):
    context = A.context(repository, output, "run" if mode == "run" else "read")
    transport = output.parent / (output.name + "-transport")
    directory = transport / mode
    need(not directory.exists(), "each parent phase attempted once")
    directory.mkdir(parents=True)
    seconds = value["budgets"]["parent_seconds" if mode == "run" else "read_seconds"]
    environment = {key: os.environ[key] for key in A.CONTEXT_KEYS}
    environment.update(GITHUB_WORKSPACE=os.environ["GITHUB_WORKSPACE"],
                       RUNNER_TEMP=os.environ["RUNNER_TEMP"],
                       HOME=os.environ["HOME"], PATH="/usr/bin:/bin", LANG="C.UTF-8", LC_ALL="C.UTF-8",
                       PYTHONNOUSERSITE="1", PYTHONDONTWRITEBYTECODE="1")
    original = A.Supervisor(directory, time.monotonic() + seconds + 30, environment)
    original.start_stage(mode, seconds)
    report = dict(schema="heptatorch.frozen-pytorch-source.parent.v1", phase=mode,
                  status="FAIL_EXACT_SOURCE_PARENT", context=context, input=A.simple(A.file_fact(input_path)),
                  actual_HIA=False, native_numeric_qualification=False, full_PyTorch_qualification=False)
    try:
        argv = ["/usr/bin/python3.12", "-I", "-S", "-B",
                str(repository / value["programs"]["build"]["path"]), mode,
                "--repository", str(repository), "--input", str(input_path),
                "--input-sha256", input_sha256, "--output", str(output)]
        original.command(argv, repository, seconds)
        report["status"] = "PASS_COMPLETE_EXACT_SOURCE_PARENT"
        result = 0
    except BaseException as error:
        report["error"] = dict(type=type(error).__name__, message=str(error),
                              traceback=traceback.format_exc())
        result = 1
    finally:
        report["processes"] = original.records
        A.save(directory / "parent-report.json", report)
    print(json.dumps(dict(status=report["status"], phase=mode,
                          process_count=len(original.records), output=str(directory)), sort_keys=True))
    return result

def packet(kind, value):
    return ("OWNED_LEAF-" + kind + " " + json.dumps(value, sort_keys=True, allow_nan=False) + "\n").encode("ascii")

def read_complete(path):
    path = path.absolute()
    need(path.resolve(strict=True) == path and not path.is_symlink(), "original complete retained path")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single complete retained file")
    git = hashlib.sha1(b"blob " + str(before.st_size).encode() + b"\0", usedforsecurity=False)
    sha = hashlib.sha256()
    blocks = [] if before.st_size <= LIMIT else None
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(all(getattr(before, key) == getattr(opened, key) for key in FIELDS), "opened retained original")
        left = before.st_size
        while left:
            block = stream.read(min(left, 65536))
            need(block and len(block) <= left, "complete stream")
            left -= len(block)
            git.update(block)
            sha.update(block)
            if blocks is not None:
                blocks.append(block)
        need(stream.read(1) == b"", "whole original EOF")
        after = os.fstat(stream.fileno())
    final = path.lstat()
    need(all(getattr(before, key) == getattr(after, key) == getattr(final, key) for key in FIELDS),
         "stable retained nine fields")
    pin = dict(blob_sha=git.hexdigest(), bytes=before.st_size, sha256=sha.hexdigest())
    fact = dict(path=str(path), identity=pin, physical={key: getattr(final, key) for key in FIELDS})
    return None if blocks is None else b"".join(blocks), fact

def emit_complete_or_index(directory, roles, output):
    entries = []
    for role, name in roles:
        path = directory / name
        if not path.exists() and not path.is_symlink():
            line = packet("MISSING", dict(role=role, path=str(path), complete_file_retained=False))
            entries.append(dict(role=role, mode="missing", fact=None, index=line,
                                complete=None, selected=line))
            continue
        raw, fact = read_complete(path)
        index = packet("INDEX_ONLY", dict(role=role, fact=fact,
                       complete_local_file_retained=True, complete_file_read=True,
                       partial_payload_emitted=False,
                       reason="complete original retained; bounded console",
                       console_bytes_limit=LIMIT))
        complete = None
        if raw is not None:
            parts = [raw[index:index + 24576] for index in range(0, len(raw), 24576)] or [b""]
            lines = [packet("COMPLETE", dict(role=role, identity=fact["identity"], parts=len(parts)))]
            for ordinal, part in enumerate(parts):
                lines.append(packet("PART", dict(role=role, index=ordinal, bytes=len(part),
                             sha256=hashlib.sha256(part).hexdigest(),
                             base64=base64.b64encode(part).decode("ascii"))))
            complete = b"".join(lines)
        entries.append(dict(role=role, mode="index-only", fact=fact, index=index,
                            complete=complete, selected=index))
    used = sum(len(row["index"]) for row in entries)
    need(used <= LIMIT, "all original role indices fit the fixed budget")
    priority = ("source-build-failure", "stopped-reader-failure",
                "last-failed-process-stderr", "actual-Torch-identity",
                "first-checkout-byte-difference", "complete-checkout-materializations",
                "last-materialization-observed", "last-materialization-result")
    candidates = sorted((row for row in entries if row["complete"] is not None),
                        key=lambda row: (row["role"] not in priority,
                                         len(row["complete"]) - len(row["index"]), row["role"]))
    for row in candidates:
        extra = len(row["complete"]) - len(row["index"])
        if used + extra <= LIMIT:
            used += extra
            row["mode"] = "complete"
            row["selected"] = row["complete"]
    actual = 0
    for row in entries:
        actual += len(row["selected"])
        need(actual <= LIMIT and output.write(row["selected"]) == len(row["selected"]),
             "one shared complete console budget")
    output.flush()
    need(actual == used, "exact emitted byte count")
    return dict(schema="heptatorch.frozen-pytorch-source.console-index.v1",
                status="COMPLETE_FILES_RETAINED_WITH_BOUNDED_CONSOLE",
                console_bytes_limit=LIMIT, actual_console_bytes=actual,
                partial_JSON_payload_emitted=False,
                entries=[dict(role=row["role"], mode=row["mode"], complete_file_fact=row["fact"])
                         for row in entries])

def emit(A, value, repository, output):
    A.context(repository, output, "read" if output.exists() else "run")
    transport = output.parent / (output.name + "-transport")
    transport.mkdir(exist_ok=True)
    roles = []
    for role, name in (
        ("source-build-failure", "FAILURE.json"),
        ("first-checkout-byte-difference", "checkout-materialization-first.json"),
        ("complete-checkout-materializations", "checkout-materialization.json"),
        ("stopped-reader-failure", "READBACK-FAILURE.json"),
        ("source-build-report", "REPORT.json"), ("complete-stopped-readback", "READBACK.json"),
        ("actual-Torch-identity", "identity.json"), ("identity-request", "identity-request.json"),
        ("complete-source-summary", "source-summary.json"), ("complete-built-wheel-summary", "wheel-summary.json"),
        ("complete-build-dependencies", "dependencies.json"),
        ("original-source-before", "source-before.json"), ("original-source-after", "source-after.json"),
        ("complete-built-wheel", "wheel.json"), ("complete-installed-files", "installed-files.json"),
        ("all-original-sources", "source-tracked-complete.tar.gz"),
        ("actual-CMake-configuration", "build-records/CMakeCache.txt")):
        roles.append((role, str(output.relative_to(output.parent) / name)))
    for name in ("preflight.json", "preflight.stdout", "preflight.stderr",
                 "driver-run.stdout", "driver-run.stderr", "driver-run.exit",
                 "driver-read.stdout", "driver-read.stderr", "driver-read.exit"):
        roles.append(("original-" + name.replace(".", "-"),
                      str(transport.relative_to(output.parent) / name)))
    for phase in ("run", "read"):
        for role, name in (("receipt", "processes/0000/process.json"),
                           ("stdout", "processes/0000/stdout"), ("stderr", "processes/0000/stderr"),
                           ("report", "parent-report.json")):
            roles.append(("original-parent-" + phase + "-" + role,
                          str(transport.relative_to(output.parent) / phase / name)))
    materializations = output / "checkout-materialization"
    if materializations.is_dir():
        directories = sorted(materializations.iterdir())
        need(all(path.is_dir() and not path.is_symlink()
                 and len(path.name) == 6 and path.name.isascii() and path.name.isdigit()
                 for path in directories), "fixed materialization directory names")
        if directories:
            last = directories[-1]
            for role, name in (("observed", "observed.json"), ("result", "record.json"),
                               ("original-worktree", "worktree-before")):
                roles.append(("last-materialization-" + role,
                              str((last / name).relative_to(output.parent))))
            complete_result = last / "record.json"
            if complete_result.is_file():
                result = A.decode(A.read_bytes(complete_result, A.REPORT_LIMIT)[0])
                canonical_stdout = Path(result["canonical_process_stdout"]["path"])
                need(canonical_stdout.is_relative_to(output), "original canonical blob inside this scope")
                roles.append(("last-materialization-canonical-stdout",
                              str(canonical_stdout.relative_to(output.parent))))
    failure_record = None
    report_path = output / "REPORT.json"
    if report_path.is_file():
        report = A.decode(A.read_bytes(report_path, A.REPORT_LIMIT)[0])
        failures = [row for row in report.get("processes", [])
                    if row.get("returncode") != 0 or row.get("timed_out")
                    or row.get("stream_limit_exceeded") or row.get("process_group_cleanup")]
        if failures:
            failure_record = failures[-1]
    if failure_record:
        for key in ("stderr", "stdout"):
            original = Path(failure_record[key]["path"])
            need(original.is_relative_to(output), "failed child is inside this scope")
            roles.append(("last-failed-process-" + key, str(original.relative_to(output.parent))))
        roles.append(("last-failed-process-receipt",
                      str(Path(failure_record["receipt"]).relative_to(output.parent))))
    need(len({role for role, _ in roles}) == len(roles), "unique bounded output roles")
    capture = io.BytesIO()
    index = emit_complete_or_index(output.parent, roles, capture)
    raw = capture.getvalue()
    A.save(transport / "emission-index.json", index)
    with (transport / "complete-framed-console.txt").open("xb") as handle:
        handle.write(raw)
    need(read_complete(transport / "complete-framed-console.txt")[0] == raw,
         "whole stopped console saved before emission")
    need(sys.stdout.buffer.write(raw) == len(raw), "one console emission")
    sys.stdout.buffer.flush()
    return 0

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("mode", choices=("run", "read", "emit"))
    for name in ("repository", "input", "input-sha256", "output"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
         and sys.flags.no_site and sys.dont_write_bytecode, "real isolated CPython3.12 parent")
    repository = Path(args.repository).resolve()
    output = Path(args.output).absolute()
    A, value, input_pin, facts = load(repository, Path(args.input).resolve(), args.input_sha256)
    if args.mode == "emit":
        return emit(A, value, repository, output)
    return supervisor(A, value, repository, output, Path(args.input).resolve(), args.input_sha256, args.mode)

if __name__ == "__main__":
    raise SystemExit(main())
