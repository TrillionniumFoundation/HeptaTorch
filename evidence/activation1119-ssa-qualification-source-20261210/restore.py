#!/usr/bin/env python3
"""Restore a fully pinned SSA1119 qualification source archive into fresh regular files."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import stat
import tarfile


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def data(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def relative(name):
    need(isinstance(name, str) and name and "\\" not in name and "\x00" not in name,
         "one nonempty literal POSIX member path")
    path = PurePosixPath(name)
    need(not path.is_absolute() and str(path) == name
         and all(part not in ("", ".", "..") for part in name.split("/")),
         "canonical relative member; no path escape")
    return path


def stable(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(path.is_absolute() and path.resolve(strict=True) == path
         and stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         "canonical complete single-link input")
    raw = path.read_bytes()
    after = path.lstat()
    key = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(key(before) == key(after) and (expected is None or sha(raw) == expected),
         "whole stable input matches independent digest")
    return raw


def validate_manifest(raw):
    manifest = json.loads(raw)
    need(manifest["schema"] == "heptatorch.ssa1119-qualification-source.cas.v1",
         "exact evidence container schema")
    rows = manifest["files"]
    need(isinstance(rows, list) and rows and len(rows) == manifest["file_count"],
         "complete declared file population")
    names, objects = set(), {}
    for row in rows:
        need(set(row) == {"path", "bytes", "mode", "sha256"}, "complete fixed member fields")
        name = str(relative(row["path"]))
        need(name not in names, "no duplicate restored path")
        names.add(name)
        need(type(row["bytes"]) is int and row["bytes"] >= 0
             and type(row["mode"]) is int and 0 <= row["mode"] <= 0o777
             and re.fullmatch(r"[0-9a-f]{64}", row["sha256"]), "fixed size/mode/content identity")
        digest = row["sha256"]
        need(digest not in objects or objects[digest] == row["bytes"], "one size per complete object")
        objects[digest] = row["bytes"]
    need([row["path"] for row in rows] == sorted(names), "canonical complete member order")
    need(sum(row["bytes"] for row in rows) == manifest["original_bytes"]
         and len(objects) == manifest["unique_objects"]
         and sum(objects.values()) == manifest["unique_bytes"], "all file/object totals")
    return manifest, objects


def restore(archive, manifest_path, expected_archive, expected_manifest, output):
    original_manifest = stable(manifest_path, expected_manifest)
    manifest, objects = validate_manifest(original_manifest)
    archive_bytes = stable(archive, expected_archive)
    output = Path(output).absolute()
    need(not output.exists() and not output.is_symlink()
         and output.parent.resolve(strict=True) == output.parent,
         "fresh output beneath a canonical existing parent; no overwrite")
    expected_names = {"manifest.json"} | {"objects/" + digest for digest in objects}
    blobs = {}
    with tarfile.open(archive, "r:xz") as stream:
        members = stream.getmembers()
        need(len(members) == len(expected_names) and {m.name for m in members} == expected_names,
             "all and only exact container members; no duplicates")
        for member in members:
            need(member.isfile() and not member.issym() and not member.islnk()
                 and member.mode == 0o400 and not member.pax_headers,
                 "regular immutable container member; no link or extra metadata")
            relative(member.name)
            expected_size = len(original_manifest) if member.name == "manifest.json" else objects[member.name[8:]]
            need(member.size == expected_size, "exact declared container member length")
            reader = stream.extractfile(member)
            need(reader is not None, "complete regular container member")
            raw = reader.read(expected_size + 1)
            need(len(raw) == expected_size, "no omitted or trailing member bytes")
            if member.name == "manifest.json":
                need(raw == original_manifest, "internal and independently pinned external manifest identical")
            else:
                digest = member.name[8:]
                need(sha(raw) == digest, "full physical object content digest")
                blobs[digest] = raw
    need(set(blobs) == set(objects), "complete unique object population read")
    output.mkdir(exist_ok=False)
    identities = set()
    for row in manifest["files"]:
        destination = output.joinpath(*relative(row["path"]).parts)
        destination.parent.mkdir(parents=True, exist_ok=True)
        need(destination.parent.resolve(strict=True).is_relative_to(output), "restoration remains inside output")
        with destination.open("xb") as stream:
            stream.write(blobs[row["sha256"]])
        destination.chmod(row["mode"])
        actual = destination.lstat()
        need(stat.S_ISREG(actual.st_mode) and actual.st_nlink == 1
             and stat.S_IMODE(actual.st_mode) == row["mode"]
             and actual.st_size == row["bytes"] and sha(destination.read_bytes()) == row["sha256"],
             "restored independent complete regular member has exact bytes and mode")
        need((actual.st_dev, actual.st_ino) not in identities, "each restored path owns a distinct inode")
        identities.add((actual.st_dev, actual.st_ino))
    actual_paths = {str(p.relative_to(output)) for p in output.rglob("*") if p.is_file()}
    need(actual_paths == {row["path"] for row in manifest["files"]}
         and not any(p.is_symlink() for p in output.rglob("*")), "complete restored path census")
    need(stable(archive, expected_archive) == archive_bytes
         and stable(manifest_path, expected_manifest) == original_manifest,
         "archive and manifest reread byte-identical")
    return dict(status="PASS_ALL_COMPLETE_MEMBERS_RESTORED_AS_INDEPENDENT_REGULAR_FILES",
                files=len(manifest["files"]), original_bytes=manifest["original_bytes"],
                unique_objects=len(objects), unique_bytes=manifest["unique_bytes"],
                archive_bytes=len(archive_bytes), archive_sha256=expected_archive,
                manifest_sha256=expected_manifest, all_member_sha256_size_mode_exact=True,
                no_symlinks_or_hardlinks=True, distinct_file_inodes=len(identities),
                native_execution_performed=False, numerical_qualification_transferred=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--expected-archive-sha256", required=True)
    parser.add_argument("--expected-manifest-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    result = restore(args.archive.absolute(), args.manifest.absolute(), args.expected_archive_sha256,
                     args.expected_manifest_sha256, args.output)
    with args.report.open("xb") as stream:
        stream.write(data(result))
    print(json.dumps(result, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
