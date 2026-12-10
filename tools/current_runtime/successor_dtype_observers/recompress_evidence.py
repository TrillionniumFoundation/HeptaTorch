#!/usr/bin/env python3
"""Recompress an existing complete evidence tar stream with a larger LZMA2 dictionary."""
import argparse
import hashlib
import json
import lzma
from pathlib import Path
import stat
import tarfile

def sha_file(path):
    value = hashlib.sha256()
    with path.open("rb") as stream:
        while block := stream.read(1024 * 1024):
            value.update(block)
    return value.hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--expected-archive-sha256", required=True)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--expected-manifest-sha256", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    assert sha_file(args.archive) == args.expected_archive_sha256
    assert sha_file(args.manifest) == args.expected_manifest_sha256
    assert not args.output.exists() and not args.output.with_suffix(".receipt.json").exists()
    manifest_raw = args.manifest.read_bytes()
    manifest = json.loads(manifest_raw)
    digest = hashlib.sha256()
    count = 0
    filters = [{"id": lzma.FILTER_LZMA2, "preset": 6, "dict_size": 256 * 1024 * 1024}]
    with lzma.open(args.archive, "rb") as incoming, lzma.open(args.output, "xb", filters=filters) as outgoing:
        while block := incoming.read(1024 * 1024):
            digest.update(block)
            count += len(block)
            outgoing.write(block)
    second = hashlib.sha256()
    second_count = 0
    with lzma.open(args.output, "rb") as stream:
        while block := stream.read(1024 * 1024):
            second.update(block)
            second_count += len(block)
    assert (second.hexdigest(), second_count) == (digest.hexdigest(), count)
    rows = manifest["members"]
    with tarfile.open(args.output, "r:xz") as archive:
        assert archive.getnames() == [row["member"] for row in rows] + [args.manifest.name]
        for row in rows:
            member = archive.getmember(row["member"])
            assert member.isfile() and member.size == row["bytes"] and member.mode == row["mode"]
            raw = archive.extractfile(member).read()
            assert len(raw) == row["bytes"] and hashlib.sha256(raw).hexdigest() == row["sha256"]
            path = Path(row["physical_path"])
            assert path.stat().st_size == row["bytes"] and stat.S_IMODE(path.stat().st_mode) == row["mode"]
            assert sha_file(path) == row["sha256"]
        assert archive.extractfile(args.manifest.name).read() == manifest_raw
    assert sha_file(args.archive) == args.expected_archive_sha256
    assert sha_file(args.manifest) == args.expected_manifest_sha256
    result = dict(schema="heptatorch.complete-evidence-large-dictionary-transport.v1",
        status="PASS_EXACT_TAR_STREAM_AND_EVERY_ORIGINAL_MEMBER",
        previous_archive=str(args.archive), previous_archive_sha256=args.expected_archive_sha256,
        previous_archive_bytes=args.archive.stat().st_size,
        archive_path=str(args.output), archive_bytes=args.output.stat().st_size,
        archive_sha256=sha_file(args.output), manifest_path=str(args.manifest),
        manifest_sha256=args.expected_manifest_sha256,
        original_files=len(rows), original_bytes=manifest["original_bytes"],
        uncompressed_tar_bytes=count, uncompressed_tar_sha256=digest.hexdigest(),
        unchanged_full_tar_stream=True, every_original_member_bytes_mode_and_sha256_rechecked=True,
        all_original_files_unchanged_after_archiving=True, lzma2_dictionary_bytes=256 * 1024 * 1024)
    args.output.with_suffix(".receipt.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True), flush=True)

if __name__ == "__main__":
    main()
