#!/usr/bin/env python3
"""Reassemble the exact published lifecycle archive from its three Git blobs."""
import argparse
import hashlib
import json
from pathlib import Path
import re

MANIFEST_SHA256 = "5fbb731b79ddfc7b837d6cd408717d83ade6bf93d752c16262c4e143ac7f9b67"


def require(value, message):
    if not value:
        raise ValueError(message)


def restore(directory, output):
    manifest_bytes = (directory / "archive-parts.json").read_bytes()
    require(hashlib.sha256(manifest_bytes).hexdigest() == MANIFEST_SHA256,
            "published manifest bytes must match the fixed source pin")
    manifest = json.loads(manifest_bytes)
    require(manifest["schema"] == "heptatorch.empty-saved.complete-archive-parts.v1",
            "complete lifecycle archive manifest schema")
    require(len(manifest["parts"]) == 3, "all three parts are required")
    complete = hashlib.sha256()
    offset = 0
    created = False
    try:
        with output.open("xb") as destination:
            created = True
            for number, row in enumerate(manifest["parts"]):
                expected = "parts/empty-saved-view-complete.tar.xz.part-%03d" % number
                require(row["path"] == expected and row["offset"] == offset,
                        "parts must retain the original order and contiguous offsets")
                require(type(row["bytes"]) is int and 0 < row["bytes"] <= 6_144_000,
                        "bounded complete binary part")
                require(re.fullmatch(r"[0-9a-f]{64}", row["sha256"]) is not None,
                        "part SHA256 must be explicit")
                source = directory / row["path"]
                require(source.is_file() and not source.is_symlink(), "regular binary part")
                digest = hashlib.sha256()
                git_digest = hashlib.sha1(b"blob " + str(row["bytes"]).encode() + b"\0")
                size = 0
                with source.open("rb") as stream:
                    while True:
                        raw = stream.read(1 << 20)
                        if not raw:
                            break
                        size += len(raw)
                        require(size <= row["bytes"], "no extra bytes in a part")
                        digest.update(raw)
                        git_digest.update(raw)
                        complete.update(raw)
                        destination.write(raw)
                require(size == row["bytes"] and digest.hexdigest() == row["sha256"]
                        and git_digest.hexdigest() == row["git_blob_sha1"],
                        "complete part bytes and both published hashes")
                offset += size
            require(offset == manifest["archive_bytes"]
                    and complete.hexdigest() == manifest["archive_sha256"],
                    "complete archive bytes and trusted final SHA256")
    except BaseException:
        if created:
            output.unlink(missing_ok=True)
        raise
    return dict(status="PASS_EXACT_ARCHIVE_REASSEMBLY_ONLY", output=str(output),
                bytes=offset, sha256=complete.hexdigest(), parts=3,
                numerical_jobs_reexecuted=False, archive_members_replayed=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(restore(Path(__file__).resolve().parent, args.output), sort_keys=True))


if __name__ == "__main__":
    main()
