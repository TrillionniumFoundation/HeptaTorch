#!/usr/bin/env python3
"""Stream and verify a lossless multipart archive; optionally materialize it."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat


def need(value, message):
    if not value:
        raise ValueError(message)


def no_duplicates(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate archive-manifest key")
        result[key] = value
    return result


def identity(value):
    return (value.st_dev, value.st_ino, value.st_mode, value.st_size,
            value.st_mtime_ns, value.st_ctime_ns)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, type=Path)
    destination = parser.add_mutually_exclusive_group(required=True)
    destination.add_argument("--verify-only", action="store_true")
    destination.add_argument("--output", type=Path)
    args = parser.parse_args()
    source = args.manifest.resolve(strict=True)
    raw = source.read_bytes()
    data = json.loads(raw, object_pairs_hook=no_duplicates)
    need(data["schema"] == "heptatorch.lossless-multipart-archive.v1"
         and data["content_changed"] is False, "known lossless transport format")
    archive = data["archive"]
    need(type(archive["bytes"]) is int and 0 < archive["bytes"] <= 1 << 30,
         "bounded complete archive length")
    need(data["parts"] and len({row["path"] for row in data["parts"]}) == len(data["parts"]),
         "one ordered identity for each archive part")
    combined = hashlib.sha256()
    git = hashlib.sha1(b"blob " + str(archive["bytes"]).encode() + b"\0")
    total = 0
    output = temporary = stream = None
    if args.output:
        output = args.output.absolute()
        need(not output.exists() and not output.is_symlink(), "fresh output archive required")
        output.parent.mkdir(parents=True, exist_ok=True)
        temporary = output.with_name(output.name + ".assembling-" + str(os.getpid()))
        stream = temporary.open("xb")
    try:
        for row in data["parts"]:
            name = PurePosixPath(row["path"])
            need(str(name) == row["path"] and not name.is_absolute()
                 and not {".", "..", ""} & set(name.parts), "canonical archive-part path")
            path = source.parent / name
            before = path.lstat()
            need(stat.S_ISREG(before.st_mode) and path.resolve(strict=True) == path
                 and before.st_size == row["bytes"], "complete regular physical archive part")
            part_sha = hashlib.sha256()
            part_git = hashlib.sha1(b"blob " + str(row["bytes"]).encode() + b"\0")
            count = 0
            with path.open("rb") as item:
                while block := item.read(1 << 20):
                    count += len(block)
                    part_sha.update(block)
                    part_git.update(block)
                    combined.update(block)
                    git.update(block)
                    if stream:
                        stream.write(block)
            need(identity(before) == identity(path.lstat()) and count == row["bytes"]
                 and part_sha.hexdigest() == row["sha256"]
                 and part_git.hexdigest() == row["git_blob_sha1"], "unchanged original part bytes")
            total += count
        need(total == archive["bytes"] and combined.hexdigest() == archive["sha256"]
             and git.hexdigest() == archive["git_blob_sha1"], "entire original archive reconstructed exactly")
        need(source.read_bytes() == raw, "archive manifest unchanged during reconstruction")
        if stream:
            stream.flush()
            os.fsync(stream.fileno())
            stream.close()
            stream = None
            os.link(temporary, output)
        print(json.dumps(dict(schema="heptatorch.lossless-multipart-verification.v1",
            archive=archive, parts=len(data["parts"]), all_part_and_whole_hashes_verified=True,
            output=str(output) if output else None, numerical_qualification_transferred=False),
            sort_keys=True), flush=True)
    finally:
        if stream:
            stream.close()
        if temporary and temporary.exists():
            temporary.unlink()


if __name__ == "__main__":
    main()
