#!/usr/bin/env python3
"""Pack or read back complete evidence bytes with per-member SHA-256 checks."""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import tarfile


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def safe_name(name):
    path = PurePosixPath(name)
    if path.is_absolute() or not path.parts or any(p in (".", "..") for p in path.parts):
        raise ValueError("unsafe archive path: " + name)
    if str(path) != name:
        raise ValueError("noncanonical archive path: " + name)
    return name


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def readback(directory, manifest, output=None):
    assert manifest["schema"] == "heptatorch.empty-offset-evidence-archive.v1"
    chunks = []
    for record in manifest["parts"]:
        name = safe_name(record["path"])
        assert len(PurePosixPath(name).parts) == 1
        raw = (directory / name).read_bytes()
        assert len(raw) == record["bytes"] and sha(raw) == record["sha256"]
        chunks.append(raw)
    raw = b"".join(chunks)
    assert len(raw) == manifest["archive_bytes"] and sha(raw) == manifest["archive_sha256"]
    expected = {r["path"]: r for r in manifest["members"]}
    assert len(expected) == len(manifest["members"])
    if output is not None:
        output.mkdir(parents=True, exist_ok=False)
    seen, size = set(), 0
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:xz") as archive:
        for member in archive:
            name = safe_name(member.name)
            assert member.isfile() and name not in seen and name in expected
            record = expected[name]
            contents = archive.extractfile(member).read()
            assert member.size == len(contents) == record["bytes"]
            assert sha(contents) == record["sha256"] and member.mode == record["mode"]
            seen.add(name)
            size += len(contents)
            if output is not None:
                target = output / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(contents)
                target.chmod(member.mode)
    assert seen == set(expected) and size == manifest["member_bytes"]
    return {"schema": "heptatorch.empty-offset-archive-readback.v1", "status": "PASS",
            "archive_sha256": sha(raw), "parts_verified": len(chunks),
            "complete_members_verified": len(seen), "complete_member_bytes_verified": size,
            "native_executed": False, "pytorch_executed": False}


def pack(args):
    paths = {}
    for value in args.input:
        prefix, separator, path = value.partition("=")
        if not separator:
            raise ValueError("input must be ARCHIVE_NAME=SOURCE_PATH")
        safe_name(prefix)
        source = Path(path).resolve(strict=True)
        if source.is_file():
            if prefix in paths:
                raise ValueError("duplicate archive input")
            paths[prefix] = source
        else:
            for child in sorted(source.rglob("*")):
                if child.is_symlink():
                    raise ValueError("archive input must not contain symlinks")
                if child.is_file():
                    name = safe_name(prefix + "/" + child.relative_to(source).as_posix())
                    if name in paths:
                        raise ValueError("duplicate archive input")
                    paths[name] = child
    assert paths
    args.output.mkdir(parents=True, exist_ok=False)
    archive_path = args.output / "evidence.tar.xz"
    members = []
    with tarfile.open(archive_path, mode="w:xz", format=tarfile.PAX_FORMAT, preset=3) as archive:
        for name, path in sorted(paths.items()):
            raw = path.read_bytes()
            mode = 0o755 if path.stat().st_mode & 0o111 else 0o644
            member = tarfile.TarInfo(name)
            member.size, member.mode = len(raw), mode
            member.uid = member.gid = member.mtime = 0
            member.uname = member.gname = ""
            archive.addfile(member, io.BytesIO(raw))
            members.append({"path": name, "bytes": len(raw), "sha256": sha(raw), "mode": mode})
    for record in members:
        assert sha(paths[record["path"]].read_bytes()) == record["sha256"], "input changed during archive"
    raw = archive_path.read_bytes()
    parts = []
    for index, at in enumerate(range(0, len(raw), 3 * 1024 * 1024)):
        name = "evidence.tar.xz.part-%03d" % index
        chunk = raw[at:at + 3 * 1024 * 1024]
        (args.output / name).write_bytes(chunk)
        parts.append({"path": name, "bytes": len(chunk), "sha256": sha(chunk)})
    manifest = {"schema": "heptatorch.empty-offset-evidence-archive.v1",
                "archive_sha256": sha(raw), "archive_bytes": len(raw),
                "member_bytes": sum(r["bytes"] for r in members), "members": members, "parts": parts,
                "all_source_files_unchanged_during_pack": True}
    report = readback(args.output, manifest)
    save(args.output / "archive.json", manifest)
    save(args.output / "archive-readback.json", report)
    archive_path.unlink()
    print(json.dumps(report, sort_keys=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    packing = commands.add_parser("pack")
    packing.add_argument("--input", action="append", required=True)
    packing.add_argument("--output", type=Path, required=True)
    for name in ("verify", "unpack"):
        command = commands.add_parser(name)
        command.add_argument("--archive", type=Path, required=True)
        if name == "unpack":
            command.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    import sys
    assert not sys.flags.optimize
    if args.command == "pack":
        pack(args)
    else:
        manifest = json.loads(args.archive.read_text())
        output = args.output if args.command == "unpack" else None
        print(json.dumps(readback(args.archive.parent, manifest, output), sort_keys=True))


if __name__ == "__main__":
    main()
