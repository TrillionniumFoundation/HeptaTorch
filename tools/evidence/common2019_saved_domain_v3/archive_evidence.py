#!/usr/bin/env python3
"""Package execution evidence without rewriting names or following symlinks.

GitHub artifact uploads reject otherwise valid POSIX names such as ``fold:x``.
Keep these names, file modes, links and bytes inside a PAX tar. Upload only the
tar, its complete member manifest, and SHA256SUMS. Missing requested inputs are
recorded so a failed build can still publish its partial execution evidence;
an empty selection, a special file or an unstable input aborts publication.

This is transport, not numerical qualification. In particular, a successfully
archived partial run must not make the producer's failed CI step successful.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import tarfile
import tempfile


ARCHIVE = "native-evidence.tar"
MANIFEST = "manifest.json"
CHECKSUMS = "SHA256SUMS"


def identity(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_size,
            info.st_mtime_ns, info.st_ctime_ns, info.st_uid, info.st_gid)


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


class DigestReader:
    def __init__(self, stream):
        self.stream = stream
        self.digest = hashlib.sha256()
        self.size = 0

    def read(self, size=-1):
        data = self.stream.read(size)
        self.digest.update(data)
        self.size += len(data)
        return data


def relative_name(value):
    path = PurePosixPath(value)
    if (not value or "\x00" in value or path.is_absolute()
            or str(path) != value or any(part in (".", "..") for part in path.parts)):
        raise ValueError("expected a normalized relative evidence path: " + repr(value))
    return path


def pack(output, roots, includes):
    output = Path(output).absolute()
    if output.exists() or output.is_symlink():
        raise FileExistsError("evidence output already exists: " + str(output))
    if not roots or not includes:
        raise ValueError("at least one root and include are required")
    resolved_roots = {}
    for label, directory in roots.items():
        if relative_name(label).parts != (label,):
            raise ValueError("root labels must contain one path component")
        root = Path(directory).resolve(strict=True)
        if not root.is_dir():
            raise ValueError("evidence root is not a directory: " + str(root))
        resolved_roots[label] = root
    selections = []
    selected_names = set()
    selected_ancestors = set()
    for name in includes:
        relative = relative_name(name)
        if relative.parts[0] not in resolved_roots or len(relative.parts) < 2:
            raise ValueError("include must name a path below a configured root: " + name)
        source = resolved_roots[relative.parts[0]].joinpath(*relative.parts[1:])
        # Never traverse a symlink in an include's parent directories. A final
        # symlink itself is evidence and is preserved without opening its target.
        cursor = resolved_roots[relative.parts[0]]
        for component in relative.parts[1:-1]:
            cursor /= component
            if cursor.is_symlink():
                raise ValueError("include traverses a symlink: " + str(cursor))
        if output == source or source in output.parents:
            raise ValueError("output must not be inside an evidence selection")
        if (relative in selected_names or relative in selected_ancestors
                or any(parent in selected_names for parent in relative.parents)):
            raise ValueError("duplicate or overlapping evidence selection: " + name)
        selections.append((relative, source))
        selected_names.add(relative)
        selected_ancestors.update(relative.parents)
    output.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix="." + output.name + "-", dir=output.parent))
    members = []
    missing = []
    hardlinks = {}
    try:
        archive = staging / ARCHIVE
        with tarfile.open(archive, mode="w", format=tarfile.PAX_FORMAT) as tar:
            def add(source, name):
                before = source.lstat()
                info = tarfile.TarInfo(name)
                info.mode = stat.S_IMODE(before.st_mode)
                info.uid, info.gid = before.st_uid, before.st_gid
                info.mtime = before.st_mtime_ns // 1_000_000_000
                info.pax_headers["mtime"] = (str(info.mtime) + "."
                    + str(before.st_mtime_ns % 1_000_000_000).zfill(9))
                record = {"path": name, "mode": format(info.mode, "04o"),
                          "uid": info.uid, "gid": info.gid,
                          "mtime_ns": before.st_mtime_ns}
                if stat.S_ISDIR(before.st_mode):
                    info.type = tarfile.DIRTYPE
                    record["kind"] = "directory"
                    tar.addfile(info)
                    members.append(record)
                    with os.scandir(source) as entries:
                        names = sorted((entry.name for entry in entries), key=os.fsencode)
                    for child in names:
                        add(source / child, name + "/" + child)
                elif stat.S_ISLNK(before.st_mode):
                    info.type = tarfile.SYMTYPE
                    info.linkname = os.readlink(source)
                    record.update(kind="symlink", target=info.linkname,
                                  target_sha256=hashlib.sha256(os.fsencode(info.linkname)).hexdigest())
                    tar.addfile(info)
                    members.append(record)
                elif stat.S_ISREG(before.st_mode):
                    # O_NOFOLLOW closes the lstat/open race without reading an
                    # external target if a regular file is replaced by a link.
                    fd = os.open(source, os.O_RDONLY | os.O_NOFOLLOW)
                    with os.fdopen(fd, "rb") as stream:
                        if identity(os.fstat(stream.fileno())) != identity(before):
                            raise ValueError("evidence changed before reading: " + str(source))
                        reader = DigestReader(stream)
                        previous = hardlinks.get((before.st_dev, before.st_ino))
                        if previous is None:
                            info.type = tarfile.REGTYPE
                            info.size = before.st_size
                            tar.addfile(info, reader)
                        else:
                            info.type = tarfile.LNKTYPE
                            info.linkname = previous[0]
                            for _ in iter(lambda: reader.read(1024 * 1024), b""):
                                pass
                            tar.addfile(info)
                            record["hardlink_to"] = info.linkname
                        if (reader.size != before.st_size or stream.read(1)
                                or identity(os.fstat(stream.fileno())) != identity(before)):
                            raise ValueError("evidence changed while reading: " + str(source))
                        digest = reader.digest.hexdigest()
                        if previous is not None and digest != previous[1]:
                            raise ValueError("hardlink content changed: " + str(source))
                        if before.st_nlink > 1:
                            hardlinks[(before.st_dev, before.st_ino)] = (name, digest)
                        record.update(kind="file", size=reader.size, sha256=digest)
                        members.append(record)
                else:
                    raise ValueError("unsupported evidence file type: " + str(source))
                if identity(source.lstat()) != identity(before):
                    raise ValueError("evidence changed while archiving: " + str(source))

            for relative, source in selections:
                if not os.path.lexists(source):
                    missing.append(str(relative))
                else:
                    add(source, str(relative))
        if not any(member["kind"] != "directory" for member in members):
            raise ValueError("no evidence files or links were found")
        archive_sha = sha256_file(archive)
        manifest = {
            "schema": "heptatorch-evidence-archive-v1",
            "qualification": "transport-only",
            "source_roots": {label: str(path) for label, path in resolved_roots.items()},
            "requested_inputs": includes,
            "missing_inputs": missing,
            "archive": {"path": ARCHIVE, "size": archive.stat().st_size,
                        "sha256": archive_sha},
            "members": members,
        }
        manifest_path = staging / MANIFEST
        manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        (staging / CHECKSUMS).write_text(archive_sha + "  " + ARCHIVE + "\n"
            + sha256_file(manifest_path) + "  " + MANIFEST + "\n", encoding="ascii")
        # No upload-visible file exists until the complete bundle has closed.
        staging.rename(output)
        return manifest
    finally:
        if staging.exists():
            shutil.rmtree(staging)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--root", action="append", required=True, metavar="LABEL=PATH")
    parser.add_argument("--include", action="append", required=True, metavar="LABEL/RELATIVE_PATH")
    args = parser.parse_args()
    roots = {}
    for raw in args.root:
        label, separator, path = raw.partition("=")
        if not separator or not path or label in roots:
            parser.error("expected distinct --root LABEL=PATH values")
        roots[label] = path
    manifest = pack(args.output, roots, args.include)
    print(json.dumps({"status": "EVIDENCE_ARCHIVED", "qualification": "transport-only",
                      "archive_sha256": manifest["archive"]["sha256"],
                      "members": len(manifest["members"]),
                      "missing_inputs": manifest["missing_inputs"]}, sort_keys=True))


if __name__ == "__main__":
    main()
