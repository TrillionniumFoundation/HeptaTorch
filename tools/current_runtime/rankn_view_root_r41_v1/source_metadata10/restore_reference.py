#!/usr/bin/env python3
"""Restore the exact original metadata10 reference package, without executing it."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import subprocess
import tarfile

COMMIT = "01655c73c79ca03d8c8bbe0b9f9c63efe761cc9d"
FILES = {
 "manifest.json": (6792, "d5f16ae61310927b5f2ea38235740d72cd3bdfdb8e9f7d8db5768f508379cf2b", "dac8dfaca44c6c2de7dfdc6d2a5cc7ab8c4baf94"),
 "complete.tar.xz": (2170176, "858e5d2b60aed8ee881c8b1b524c161b676e261f1176efe207b00e8af8e4b9ba", "f2cb150e770230732e98a8ad109cf02d14f5a94b"),
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def p9(s):
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_uid, s.st_gid,
            s.st_size, s.st_mtime_ns, s.st_ctime_ns]


def read(path):
    before = path.lstat()
    assert path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode) and before.st_nlink == 1
    raw = path.read_bytes()
    assert p9(before) == p9(path.lstat())
    return raw, before


def dump(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "consumer", "accepted-inputs", "output"):
        p.add_argument("--" + name, required=True, type=Path)
    args = p.parse_args()
    assert all(x.is_absolute() for x in (args.repository, args.consumer, args.accepted_inputs, args.output))
    assert args.consumer.resolve(strict=True) == args.consumer
    args.output.mkdir(parents=True, exist_ok=False)
    original = json.loads(read(args.accepted_inputs)[0])
    for path, row in original.items():
        raw, s = read(Path(path))
        assert len(raw) == row["bytes"] and sha(raw) == row["sha256"] and p9(s) == row["physical9"]
    captured = {}
    transports = {}
    for name, (size, digest, blob) in FILES.items():
        relative = "validation/cat-metadata10-reference/" + name
        command = ["git", "show", COMMIT + ":" + relative]
        result = subprocess.run(command, cwd=args.repository, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, timeout=180, check=False)
        raw = result.stdout
        transports[name] = dict(argv=command, exit_code=result.returncode,
                                stderr_bytes=len(result.stderr), stderr_sha256=sha(result.stderr))
        with (args.output / (name + ".git.stderr")).open("xb") as stream:
            stream.write(result.stderr)
        assert result.returncode == 0 and len(raw) == size and sha(raw) == digest
        assert hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == blob
        with (args.output / name).open("xb") as stream:
            stream.write(raw)
        captured[name] = raw
    manifest = json.loads(captured["manifest.json"])
    assert manifest["file_count"] == len(manifest["files"]) == 15
    assert manifest["payload_bytes"] == sum(r["bytes"] for r in manifest["files"].values()) == 10351608
    assert manifest["archive"] == dict(path="complete.tar.xz", bytes=len(captured["complete.tar.xz"]),
                                       sha256=sha(captured["complete.tar.xz"]))
    seen = set()
    with tarfile.open(fileobj=io.BytesIO(captured["complete.tar.xz"]), mode="r:xz") as archive:
        for member in archive:
            name = PurePosixPath(member.name)
            assert name.parts and str(name) == member.name and not name.is_absolute()
            assert ".." not in name.parts and "\\" not in member.name
            assert member.isfile() and member.name not in seen and member.name in manifest["files"]
            seen.add(member.name)
            raw = archive.extractfile(member).read()
            row = manifest["files"][member.name]
            assert member.size == len(raw) == row["bytes"] and sha(raw) == row["sha256"] and member.mode == row["mode"]
    assert seen == set(manifest["files"])
    parent = args.consumer
    for part in ("validation", "cat-metadata10-reference"):
        parent = parent / part
        if not parent.exists():
            parent.mkdir()
        assert parent.resolve(strict=True) == parent and stat.S_ISDIR(parent.lstat().st_mode)
    installed = {}
    for name, raw in captured.items():
        target = parent / name
        if target.exists():
            actual, s = read(target)
            assert actual == raw
            installed[name] = dict(existing_exact=True, bytes=len(raw), sha256=sha(raw), physical9=p9(s))
            continue
        temporary = parent / (".restoring-" + name)
        fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644)
        try:
            with os.fdopen(fd, "wb") as stream:
                stream.write(raw)
                stream.flush()
                os.fsync(stream.fileno())
            assert read(temporary)[0] == raw
            os.link(temporary, target, follow_symlinks=False)
        finally:
            temporary.unlink()
        actual, s = read(target)
        assert actual == raw
        installed[name] = dict(existing_exact=False, bytes=len(raw), sha256=sha(raw), physical9=p9(s))
    for path, row in original.items():
        raw, s = read(Path(path))
        assert len(raw) == row["bytes"] and sha(raw) == row["sha256"] and p9(s) == row["physical9"]
    report = dict(schema="heptatorch.root64.metadata10.reference-restoration.v1",
                  status="PASS_FIXED_ORIGINAL_REFERENCE_RESTORED", commit=COMMIT,
                  original_members=15, original_payload_bytes=10351608, every_member_checked=True,
                  git_transports=transports, installed=installed,
                  original_accepted_inputs=len(original), all_original_inputs_unchanged=True,
                  native_executed=False, Torch_executed=False, reference_python_executed=False,
                  reference_values_modified=False, original_missing_dependency_failure_preserved=True)
    dump(args.output / "report.json", report)
    print(json.dumps(dict(status=report["status"], members=15, original_inputs=len(original))), flush=True)


if __name__ == "__main__":
    main()
