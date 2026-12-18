#!/usr/bin/env python3
"""Package an existing CPython runtime without installed third-party packages."""
from __future__ import annotations
import argparse
import hashlib
import io
import json
import lzma
import os
from pathlib import Path
import stat
import sys
import tarfile

EXCLUDED_COMPONENTS = frozenset(("site-packages", "__pycache__"))


def need(ok, message):
    if not ok:
        raise RuntimeError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(st):
    return {k: getattr(st, k) for k in ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")}


def read_regular(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "regular single-link source: " + str(path))
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        need(identity(os.fstat(fd)) == identity(before), "opened source identity")
        with os.fdopen(fd, "rb", closefd=False) as handle:
            raw = handle.read()
        need(identity(os.fstat(fd)) == identity(before) == identity(path.lstat()), "stable whole source read")
        need(len(raw) == before.st_size, "complete source bytes")
    finally:
        os.close(fd)
    return raw, identity(before)


def entries(root):
    result = {}
    excluded = []
    for current, directories, files in os.walk(root, followlinks=False):
        current = Path(current)
        directories.sort()
        files.sort()
        for name in list(directories):
            if name in EXCLUDED_COMPONENTS:
                excluded.append(str((current / name).relative_to(root)))
                directories.remove(name)
        for name in directories + files:
            path = current / name
            relative = path.relative_to(root).as_posix()
            st = path.lstat()
            mode = stat.S_IMODE(st.st_mode)
            need(not mode & 0o7000, "no special execution mode")
            row = {"path": relative, "mode": mode, "source_physical": identity(st)}
            if stat.S_ISDIR(st.st_mode):
                row["kind"] = "directory"
            elif stat.S_ISLNK(st.st_mode):
                target = os.readlink(path)
                need(target and not os.path.isabs(target), "relative runtime symlink")
                resolved = path.resolve(strict=True)
                rel_target = resolved.relative_to(root)
                need(not any(p in EXCLUDED_COMPONENTS for p in rel_target.parts), "runtime link must not depend on excluded installed packages/cache")
                row.update(kind="symlink", target=target)
                need(identity(path.lstat()) == row["source_physical"], "stable source symlink")
            elif stat.S_ISREG(st.st_mode):
                raw, physical = read_regular(path)
                need(physical == row["source_physical"], "same whole-file source identity")
                row.update(kind="file", bytes=len(raw), sha256=sha(raw))
            else:
                raise RuntimeError("unsupported source entry: " + relative)
            result[relative] = row
    return dict(sorted(result.items())), sorted(excluded)


def tarinfo(name, mode, kind):
    info = tarfile.TarInfo(name)
    info.mode = mode
    info.uid = info.gid = 0
    info.uname = info.gname = ""
    info.mtime = 0
    info.type = kind
    return info


def package(root, output):
    root = root.absolute()
    need(root == root.resolve(strict=True) and root.is_dir(), "canonical source runtime root")
    need(tuple(sys.version_info[:3]) == (3, 12, 16), "packager requires actual Python 3.12.16")
    need(Path(sys.base_prefix).resolve() == root, "pack the interpreter actually executing this program")
    need(not output.exists() and not output.is_symlink(), "new output directory")
    output.mkdir(parents=True, mode=0o700)
    before, excluded = entries(root)
    need("bin/python3.12" in before and before["bin/python3.12"]["kind"] == "file", "real runtime executable")
    manifest = dict(schema="heptatorch.reference-python31216.runtime-members.v1", source_root=str(root), source_python=sys.version, version=[3, 12, 16], excluded_components=sorted(EXCLUDED_COMPONENTS), excluded_directory_roots=excluded, members=list(before.values()), third_party_packages_included=False, Torch_executed=False, HIA_native_executed=False)
    manifest_raw = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    manifest_path = output / "manifest.json"
    manifest_path.write_bytes(manifest_raw)
    archive = output / "runtime.tar.xz"
    with lzma.open(archive, "wb", preset=6) as compressed:
        with tarfile.open(fileobj=compressed, mode="w|") as tar:
            info = tarinfo("manifest.json", 0o644, tarfile.REGTYPE)
            info.size = len(manifest_raw)
            tar.addfile(info, io.BytesIO(manifest_raw))
            tar.addfile(tarinfo("runtime", 0o755, tarfile.DIRTYPE))
            for rel, row in before.items():
                typ = {"file": tarfile.REGTYPE, "directory": tarfile.DIRTYPE, "symlink": tarfile.SYMTYPE}[row["kind"]]
                info = tarinfo("runtime/" + rel, row["mode"], typ)
                if row["kind"] == "file":
                    raw, physical = read_regular(root / rel)
                    need(physical == row["source_physical"] and sha(raw) == row["sha256"] and len(raw) == row["bytes"], "all source bytes agree while packing")
                    info.size = len(raw)
                    tar.addfile(info, io.BytesIO(raw))
                elif row["kind"] == "symlink":
                    info.linkname = row["target"]
                    tar.addfile(info)
                else:
                    tar.addfile(info)
    after, after_excluded = entries(root)
    need(before == after and excluded == after_excluded, "entire runtime population/bytes/modes/physical identities unchanged")
    archive_raw = archive.read_bytes()
    # Reading every decompressed byte also verifies XZ integrity and EOF.
    tar_raw = lzma.decompress(archive_raw)
    with tarfile.open(fileobj=io.BytesIO(tar_raw), mode="r:") as tar:
        members = tar.getmembers()
        need(len({m.name for m in members}) == len(members), "unique archive members")
        need([m.name for m in members] == ["manifest.json", "runtime"] + ["runtime/" + rel for rel in before], "entire exact archive census")
        need(tar.extractfile(members[0]).read() == manifest_raw, "whole archived manifest")
        for member in members[2:]:
            row = before[member.name[len("runtime/"):]]
            need(member.mode == row["mode"] and member.uid == member.gid == member.mtime == 0, "complete archive metadata")
            if row["kind"] == "file":
                raw = tar.extractfile(member).read()
                need(member.isfile() and len(raw) == row["bytes"] and sha(raw) == row["sha256"], "whole archived member bytes")
            elif row["kind"] == "symlink":
                need(member.issym() and member.linkname == row["target"], "archived symlink target")
            else:
                need(member.isdir(), "archived directory")
    report = dict(schema="heptatorch.reference-python31216.runtime-package.v1", status="PASS_COMPLETE_EXISTING_INTERPRETER_PACKAGE_ONLY", source_root=str(root), source_python=sys.version, manifest={"path":str(manifest_path), "bytes":len(manifest_raw), "sha256":sha(manifest_raw)}, archive={"path":str(archive),"bytes":len(archive_raw),"sha256":sha(archive_raw),"decompressed_tar_bytes":len(tar_raw)}, files=sum(x["kind"]=="file" for x in before.values()), file_bytes=sum(x.get("bytes",0) for x in before.values()), directories=sum(x["kind"]=="directory" for x in before.values()), symlinks=sum(x["kind"]=="symlink" for x in before.values()), all_members_reopened=True, all_source_identities_unchanged=True, Torch_executed=False, HIA_native_executed=False, reference_installation_qualified=False)
    (output / "package-report.json").write_text(json.dumps(report, indent=2, sort_keys=True)+"\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    package(args.source, args.output)
