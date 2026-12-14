#!/usr/bin/env python3
"""Restore split original evidence bytes; validate all parts and file readbacks.

No executable, compiler, model or reference producer is launched.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import tarfile


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def safe_relative(name):
    path = PurePosixPath(name)
    need(isinstance(name, str) and not path.is_absolute() and path.parts
         and all(part not in (".", "..") for part in path.parts)
         and str(path) == name and "\\" not in name, "normalized relative member required")
    return path


def restore(manifest_path, output):
    raw_manifest = manifest_path.read_bytes()
    manifest = json.loads(raw_manifest)
    need(manifest["schema"] == "heptatorch.complete-retained-records.v1", "known original-byte archive schema")
    chunks, part_names = [], set()
    for part in manifest["parts"]:
        name = safe_relative(part["name"])
        need(len(name.parts) == 1 and part["name"] not in part_names, "unique same-directory archive part")
        part_names.add(part["name"])
        path = manifest_path.parent / part["name"]
        need(path.is_file() and not path.is_symlink(), "regular archive part")
        raw = path.read_bytes()
        need(len(raw) == part["bytes"] and sha(raw) == part["sha256"], "complete exact part " + part["name"])
        chunks.append(raw)
    archive = b"".join(chunks)
    need(len(archive) == manifest["archive_bytes"] and sha(archive) == manifest["archive_sha256"], "entire original archive")
    output.mkdir(parents=True, exist_ok=False)
    restored, total = set(), 0
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:xz") as stream:
        for member in stream:
            relative = safe_relative(member.name)
            need(member.isfile() and member.name in manifest["files"] and member.name not in restored,
                 "one explicitly declared regular member")
            expected = manifest["files"][member.name]
            need(member.size == expected["bytes"] and member.mode == expected["mode"]
                 and member.mode in (0o444, 0o500, 0o600, 0o644, 0o700, 0o755),
                 "declared complete member size and ordinary retained mode")
            raw = stream.extractfile(member).read()
            need(len(raw) == expected["bytes"] and sha(raw) == expected["sha256"], "exact member " + member.name)
            target = output.joinpath(*relative.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as destination:
                destination.write(raw)
            target.chmod(member.mode)
            need(target.read_bytes() == raw and target.stat().st_mode & 0o777 == expected["mode"],
                 "complete physical readback " + member.name)
            restored.add(member.name)
            total += len(raw)
    need(restored == set(manifest["files"]), "all declared original files restored")
    need(manifest_path.read_bytes() == raw_manifest, "archive manifest remained unchanged")
    report = dict(status="PASS_COMPLETE_ORIGINAL_BYTE_RESTORATION", files=len(restored), bytes=total,
                  archive_sha256=manifest["archive_sha256"], manifest_sha256=sha(raw_manifest),
                  every_member_physically_read_back=True, native_executed=False, torch_executed=False)
    (output / "restoration.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "run with assertions enabled")
    print(json.dumps(restore(args.manifest.resolve(strict=True), args.output.absolute()), sort_keys=True))


if __name__ == "__main__":
    main()
