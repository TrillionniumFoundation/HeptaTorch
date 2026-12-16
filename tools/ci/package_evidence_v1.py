#!/usr/bin/env python3
"""Preserve Linux evidence names and modes inside a completely read-back tar."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import tarfile
import traceback


def need(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def inventory(root, excludes):
    result = {}

    def visit(path, relative):
        if relative != "." and any(relative == item or relative.startswith(item + "/") for item in excludes):
            return
        before = path.lstat()
        row = dict(mode=stat.S_IMODE(before.st_mode))
        if stat.S_ISREG(before.st_mode):
            row.update(type="file", bytes=before.st_size, sha256=digest(path))
        elif stat.S_ISDIR(before.st_mode):
            row.update(type="directory")
        elif stat.S_ISLNK(before.st_mode):
            row.update(type="symlink", target=os.readlink(path))
        else:
            raise ValueError("unsupported evidence entry: " + relative)
        after = path.lstat()
        need((before.st_dev, before.st_ino, before.st_mode, before.st_size, before.st_mtime_ns)
             == (after.st_dev, after.st_ino, after.st_mode, after.st_size, after.st_mtime_ns),
             "entry unchanged during complete inventory: " + relative)
        result[relative] = row
        if row["type"] == "directory":
            for child in sorted(path.iterdir()):
                visit(child, child.name if relative == "." else relative + "/" + child.name)

    visit(root, ".")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--exclude", action="append", default=[])
    args = parser.parse_args()
    root, output = args.root.resolve(strict=True), args.output.resolve()
    need(root.is_dir() and not output.exists() and not output.is_relative_to(root),
         "existing input directory and fresh archive outside that directory")
    excludes = sorted(set(args.exclude))
    need(all(item and not PurePosixPath(item).is_absolute() and ".." not in PurePosixPath(item).parts
             and item != "." and not item.endswith("/") for item in excludes), "explicit relative exclusions")
    output.parent.mkdir(parents=True, exist_ok=True)
    manifest = output.with_name(output.name + ".manifest.jsonl.gz")
    verification = output.with_name(output.name + ".verification.json")
    failure = output.with_name(output.name + ".failure.json")
    need(not any(path.exists() for path in (manifest, verification, failure)), "fresh archive metadata")
    try:
        before = inventory(root, excludes)
        with gzip.open(manifest, "wt", encoding="utf-8") as stream:
            for name, row in sorted(before.items()):
                stream.write(json.dumps(dict(path=name, **row), sort_keys=True) + "\n")
        with tarfile.open(output, "w:gz", format=tarfile.PAX_FORMAT, compresslevel=6) as archive:
            for name, row in sorted(before.items()):
                path = root if name == "." else root / name
                current = path.lstat()
                info = tarfile.TarInfo(name)
                info.mode, info.uid, info.gid, info.mtime = row["mode"], current.st_uid, current.st_gid, current.st_mtime
                if row["type"] == "directory":
                    info.type = tarfile.DIRTYPE
                    archive.addfile(info)
                elif row["type"] == "symlink":
                    info.type, info.linkname = tarfile.SYMTYPE, row["target"]
                    archive.addfile(info)
                else:
                    info.type, info.size = tarfile.REGTYPE, row["bytes"]
                    with path.open("rb") as stream:
                        archive.addfile(info, stream)
        observed = {}
        with tarfile.open(output, "r:gz") as archive:
            for member in archive:
                need(member.name in before and member.name not in observed, "one original archive entry: " + member.name)
                row = dict(mode=member.mode)
                if member.isfile():
                    with archive.extractfile(member) as stream:
                        sha256 = hashlib.file_digest(stream, "sha256").hexdigest()
                    row.update(type="file", bytes=member.size, sha256=sha256)
                elif member.isdir():
                    row.update(type="directory")
                elif member.issym():
                    row.update(type="symlink", target=member.linkname)
                else:
                    raise ValueError("unexpected archived entry type: " + member.name)
                need(row == before[member.name], "every original byte, mode and link target: " + member.name)
                observed[member.name] = row
        # Tar iteration can stop before consuming the gzip footer.
        with gzip.open(output, "rb") as stream:
            while stream.read(1024 * 1024):
                pass
        need(observed == before, "complete original archive census")
        need(inventory(root, excludes) == before, "all original entries unchanged after complete readback")
        report = dict(schema="heptatorch.complete-evidence-tar.v1", status="PASS_COMPLETE_EVIDENCE_TAR_READBACK",
            root=str(root), exclusions=excludes, entries=len(before),
            files=sum(row["type"] == "file" for row in before.values()),
            original_bytes=sum(row.get("bytes", 0) for row in before.values()),
            archive=dict(path=str(output), bytes=output.stat().st_size, sha256=digest(output)),
            manifest=dict(path=str(manifest), bytes=manifest.stat().st_size, sha256=digest(manifest)),
            all_original_paths_bytes_modes_and_links_retained=True, full_gzip_crc_read=True,
            original_inputs_unchanged=True, numerical_qualification_added_by_packaging=False)
        verification.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps(report, sort_keys=True))
    except BaseException:
        failure.write_text(json.dumps(dict(status="FAIL_EVIDENCE_TAR_PACKAGING", traceback=traceback.format_exc(),
            root=str(root), archive=str(output), original_inputs_deleted=False), indent=2, sort_keys=True) + "\n")
        raise


if __name__ == "__main__":
    main()
