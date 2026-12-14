#!/usr/bin/env python3
"""Retain explicitly selected original files in a lossless split archive."""
import argparse
import hashlib
import io
import json
import lzma
from pathlib import Path, PurePosixPath
import stat
import tarfile


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    before = path.lstat()
    if not stat.S_ISREG(before.st_mode):
        raise ValueError("regular original file required: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    attributes = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns", "st_mode")
    if len(raw) != before.st_size or any(getattr(before, name) != getattr(after, name) for name in attributes):
        raise ValueError("original changed during retention: " + str(path))
    return raw, stat.S_IMODE(before.st_mode)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--files", type=Path, required=True, help="JSON object of archive relative name to exact original absolute path")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--temporary-archive", type=Path, required=True)
    args = parser.parse_args()
    selection = json.loads(args.files.read_bytes())
    if args.temporary_archive.exists():
        raise FileExistsError(args.temporary_archive)
    args.output.mkdir(parents=True, exist_ok=False)
    records = {}
    with args.temporary_archive.open("xb") as target, lzma.LZMAFile(target, "wb", preset=6) as compressed, tarfile.open(fileobj=compressed, mode="w|") as archive:
        for name, original in sorted(selection.items()):
            relative = PurePosixPath(name)
            if relative.is_absolute() or str(relative) != name or ".." in relative.parts or "\\" in name:
                raise ValueError("normalized archive path required")
            path = Path(original)
            if not path.is_absolute():
                raise ValueError("explicit absolute original path required")
            raw, mode = read(path)
            if mode not in (0o444, 0o500, 0o600, 0o644, 0o700, 0o755):
                raise ValueError("unsupported retained mode: " + str(mode))
            metadata = tarfile.TarInfo(name)
            metadata.size, metadata.mode, metadata.mtime = len(raw), mode, 0
            metadata.uid = metadata.gid = 0
            metadata.uname = metadata.gname = ""
            archive.addfile(metadata, io.BytesIO(raw))
            records[name] = dict(bytes=len(raw), sha256=sha(raw), mode=mode)
    parts, total, hasher = [], 0, hashlib.sha256()
    with args.temporary_archive.open("rb") as stream:
        for number, raw in enumerate(iter(lambda: stream.read(2 << 20), b"")):
            name = f"originals.tar.xz.part{number:03d}"
            (args.output / name).write_bytes(raw)
            parts.append(dict(name=name, bytes=len(raw), sha256=sha(raw)))
            total += len(raw)
            hasher.update(raw)
    for name, original in sorted(selection.items()):
        raw, mode = read(Path(original))
        if dict(bytes=len(raw), sha256=sha(raw), mode=mode) != records[name]:
            raise ValueError("original changed across archive creation: " + name)
    result = dict(schema="heptatorch.complete-retained-records.v1", archive_bytes=total,
                  archive_sha256=hasher.hexdigest(), parts=parts, files=records,
                  uncompressed_bytes=sum(row["bytes"] for row in records.values()),
                  every_selected_original_rechecked=True,
                  external_fixed_input="Official Torch2.15.0+cpu wheel SHA2560955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3,209530490bytes; not duplicated.")
    (args.output / "archive.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(files=len(records), uncompressed_bytes=result["uncompressed_bytes"],
                         archive_bytes=total, archive_sha256=result["archive_sha256"], parts=len(parts)), sort_keys=True))


if __name__ == "__main__":
    main()
