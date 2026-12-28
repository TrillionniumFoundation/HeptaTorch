#!/usr/bin/env python3
"""Exercise the published r50 source restore and six archive rejection controls.

This uses the real 110-file package, invokes the public entrypoint in isolated
children, and retains commands, identities, and streams. Native compilation is
the workflow's separate next step. Only the Python standard library is needed.
"""

import argparse
import collections
import hashlib
import io
import json
import lzma
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import time
import traceback


REPOSITORY = Path(__file__).resolve().parents[1]
GROUPS = {"source82": 82, "client14": 14, "canonical-client14": 14}
NEGATIVES = (
    ("parent_path", "unsafe or unknown source member path"),
    ("absolute_path", "unsafe or unknown source member path"),
    ("duplicate_member", "duplicate archive member"),
    ("symlink_member", "ordinary source files required"),
    ("member_hash", "source member identity mismatch"),
    ("archive_hash", "source archive identity mismatch"),
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def read_payloads(archive_raw, files):
    """Read test inputs independently of the entrypoint under test."""
    result = {}
    with tarfile.open(fileobj=io.BytesIO(archive_raw), mode="r:xz") as archive:
        for member in archive:
            require(member.isfile() and not member.sparse, "regular fixture member")
            require(member.name in files and member.name not in result, "unique listed fixture member")
            with archive.extractfile(member) as stream:
                raw = stream.read()
            require(identity(raw) == files[member.name], "fixture member identity")
            result[member.name] = raw
    require(set(result) == set(files), "complete fixture archive")
    require(dict(collections.Counter(name.split("/")[0] for name in files)) == GROUPS,
            "fixture must contain exactly 82 + 14 + 14 files")
    return result


def changed_archive(payloads, control, absolute_escape):
    first = next(name for name, raw in payloads.items() if raw)
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w", format=tarfile.PAX_FORMAT) as archive:
        def add(name, raw, *, symlink=False):
            member = tarfile.TarInfo(name)
            member.mode = 0o644
            member.mtime = 0
            if symlink:
                member.type = tarfile.SYMTYPE
                member.linkname = "../symlink-escape"
                archive.addfile(member)
            else:
                member.size = len(raw)
                archive.addfile(member, io.BytesIO(raw))

        for name, raw in payloads.items():
            if name == first and control == "member_hash":
                raw = bytes([raw[0] ^ 1]) + raw[1:]
            add(name, raw, symlink=name == first and control == "symlink_member")
        if control == "parent_path":
            add("../relative-escape", b"must not be written\n")
        elif control == "absolute_path":
            add(str(absolute_escape), b"must not be written\n")
        elif control == "duplicate_member":
            add(first, payloads[first])
    return lzma.compress(buffer.getvalue(), preset=0)


def invoke(entry, package, restored, name, output, records):
    command = [sys.executable, "-I", "-S", "-B", str(entry),
               "--package", str(package), "--output", str(restored), "--source-only"]
    record = {"name": name, "command": command, "environment": {},
              "timeout_seconds": 90, "status": "RUNNING",
              "package_index": identity((package / "SOURCE_INDEX.json").read_bytes()),
              "package_archive": identity((package / "SOURCE.tar.xz").read_bytes())}
    records.append(record)
    started = time.monotonic()
    try:
        process = subprocess.run(command, cwd=REPOSITORY, env={}, stdin=subprocess.DEVNULL,
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=90)
        stdout, stderr = process.stdout, process.stderr
        record.update(exit_code=process.returncode, timed_out=False)
    except subprocess.TimeoutExpired as error:
        stdout, stderr = error.stdout or b"", error.stderr or b""
        record.update(exit_code=None, timed_out=True)
    record.update(elapsed_seconds=time.monotonic() - started, output_created=restored.exists())
    for stream, raw in (("stdout", stdout), ("stderr", stderr)):
        path = output / "logs" / (name + "." + stream)
        path.write_bytes(raw)
        record[stream] = {"path": str(path), **identity(raw)}
    require(not record["timed_out"], name + " timed out")
    return record, stdout, stderr


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--entry", type=Path, default=REPOSITORY / "tools/current_runtime/r50.py")
    parser.add_argument("--package", type=Path, default=REPOSITORY / "runtime/current96_r50")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
            and not sys.flags.optimize, "run with -I -S -B and assertions enabled")
    entry, package, output = (p.resolve() for p in (args.entry, args.package, args.output))
    require(not output.exists(), "output must be fresh")
    output.mkdir(parents=True)
    (output / "logs").mkdir()
    report = {"schema": "heptatorch.current96-r50.entry-controls.v1", "status": "RUNNING",
              "scope": "source restore and malformed archive rejection", "controls": [],
              "native_executed": False, "full_pytorch_rewrite_complete": False}
    started = time.monotonic()
    try:
        entry_raw = entry.read_bytes()
        index_raw = (package / "SOURCE_INDEX.json").read_bytes()
        archive_raw = (package / "SOURCE.tar.xz").read_bytes()
        index = json.loads(index_raw)
        require(identity(archive_raw) == {k: index["archive"][k] for k in ("bytes", "sha256")},
                "published fixture archive identity")
        payloads = read_payloads(archive_raw, index["files"])
        report.update(entry={"path": str(entry), **identity(entry_raw)},
                      test_script=identity(Path(__file__).read_bytes()),
                      source_index=identity(index_raw), source_archive=identity(archive_raw))
        with tempfile.TemporaryDirectory(prefix="fixtures-", dir=output) as directory:
            work = Path(directory)
            valid = work / "valid-package"
            valid.mkdir()
            (valid / "SOURCE_INDEX.json").write_bytes(index_raw)
            (valid / "SOURCE.tar.xz").write_bytes(archive_raw)
            restored = work / "valid-restored"
            record, stdout, stderr = invoke(entry, valid, restored, "valid", output, report["controls"])
            require(record["exit_code"] == 0 and not stderr, "valid source-only restore failed")
            actual = json.loads((restored / "REPORT.json").read_bytes())
            require(json.loads(stdout)["status"] == actual["status"] == "PASS_SOURCE_RESTORE",
                    "valid restore status")
            require(actual["source_files"] == 110 and actual["groups"] == GROUPS
                    and actual["all110_source_files_rechecked"] is True, "valid complete restore")
            require(actual["source_index"] == identity(index_raw)
                    and actual["source_archive"] == identity(archive_raw), "valid source identity binding")
            candidate = restored / "candidate"
            members = {str(path.relative_to(candidate)): path
                       for path in candidate.rglob("*") if path.is_file()}
            require(set(members) == set(index["files"]), "restored exact member set")
            require(all(not path.is_symlink() and identity(path.read_bytes()) == index["files"][name]
                        for name, path in members.items()), "restored per-file identities")
            record.update(status="PASS", verified_files=len(members))
            write_json(output / "SOURCE_RESTORE.json", actual)

            absolute_escape = work / "absolute-escape"
            for name, message in NEGATIVES:
                invalid = work / (name + "-package")
                invalid.mkdir()
                changed = archive_raw if name == "archive_hash" else changed_archive(payloads, name, absolute_escape)
                mutated_index = json.loads(index_raw)
                mutated_index["archive"] = {"path": "SOURCE.tar.xz", **identity(changed)}
                if name == "archive_hash":
                    sha = mutated_index["archive"]["sha256"]
                    mutated_index["archive"]["sha256"] = ("1" if sha[0] == "0" else "0") + sha[1:]
                (invalid / "SOURCE.tar.xz").write_bytes(changed)
                write_json(invalid / "SOURCE_INDEX.json", mutated_index)
                restored = work / (name + "-restored")
                record, stdout, stderr = invoke(entry, invalid, restored, name, output, report["controls"])
                require(record["exit_code"] == 1 and not stdout, name + " was not rejected cleanly")
                failure = json.loads(stderr)
                require(failure["status"] == "FAIL" and message in failure["error"],
                        name + " failed for an unrelated reason")
                require(not restored.exists(), name + " wrote output before complete validation")
                require(not absolute_escape.exists() and not (work / "relative-escape").exists()
                        and not (work / "symlink-escape").exists(), name + " wrote an escaped file")
                record.update(status="PASS", rejection=failure["error"], expected_error=message,
                              no_output_created=True)

        require(entry.read_bytes() == entry_raw, "entrypoint changed during controls")
        require(len(report["controls"]) == 7 and all(c["status"] == "PASS" for c in report["controls"]),
                "complete positive and negative controls")
        report.update(status="PASS", positive_controls=1, rejected_negative_controls=6)
    except Exception as error:
        report.update(status="FAIL", error={"type": type(error).__name__, "message": str(error)},
                      traceback=traceback.format_exc())
    finally:
        report["elapsed_seconds"] = time.monotonic() - started
        write_json(output / "REPORT.json", report)
    print(json.dumps({"status": report["status"], "controls": len(report["controls"]),
                      "report": str(output / "REPORT.json"), "error": report.get("error")}, sort_keys=True))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
