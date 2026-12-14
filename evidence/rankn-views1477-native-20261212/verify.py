#!/usr/bin/env python3
"""Verify complete retained bundles; optionally restore every original member."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import tarfile


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def local_name(name):
    need(isinstance(name, str) and name not in ("", ".", "..")
         and PurePosixPath(name).name == name and "\\" not in name,
         "one local regular-file name")
    return name


def manifest(here):
    description = json.loads((here / "archive.json").read_bytes())
    if "manifest_gzip" in description:
        identity = description["manifest_gzip"]
        compressed = (here / local_name(identity["path"])).read_bytes()
        need(len(compressed) == identity["bytes"] and sha(compressed) == identity["sha256"],
             "complete compressed manifest identity")
        data = gzip.decompress(compressed)
        need(len(data) == identity["uncompressed_bytes"]
             and sha(data) == identity["uncompressed_sha256"], "complete original manifest identity")
    else:
        data = (here / local_name(description["manifest_file"])).read_bytes()
        need(len(data) == description["manifest_bytes"]
             and sha(data) == description["manifest_sha256"], "complete manifest identity")
    result = json.loads(data)
    need(result["schema"] == "heptatorch.retained-native-records.v2"
         and result["full_pytorch_rewrite_complete"] is False, "bounded original v2 archive")
    for name in ("archive", "archive_bytes", "archive_sha256", "archive_parts", "files_count", "total_file_bytes"):
        need(description[name] == result[name], "descriptor and complete manifest agree: " + name)
    return result


def archive(here, index):
    parts, names, offset = [], set(), 0
    need(isinstance(index["archive_parts"], list) and index["archive_parts"], "nonempty split archive")
    for row in index["archive_parts"]:
        name = local_name(row["name"])
        need(name not in names and type(row["offset"]) is int and row["offset"] == offset
             and type(row["bytes"]) is int and 0 < row["bytes"] <= 8 * 1024 * 1024,
             "unique consecutive bounded archive part")
        data = (here / name).read_bytes()
        need(len(data) == row["bytes"] and sha(data) == row["sha256"], "complete part identity: " + name)
        parts.append(data)
        names.add(name)
        offset += len(data)
    raw = b"".join(parts)
    need(offset == index["archive_bytes"] and sha(raw) == index["archive_sha256"],
         "complete original gzip byte identity")
    return raw


def verify(here, restore=None):
    index = manifest(here)
    raw = archive(here, index)
    expected = {row["path"]: row for row in index["files"]}
    need(len(expected) == len(index["files"]) == index["files_count"], "complete unique file manifest")
    if restore is not None:
        restore.mkdir(parents=True, exist_ok=False)
    seen, total = set(), 0
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as stream:
        for member in stream:
            path = PurePosixPath(member.name)
            need(member.isfile() and not path.is_absolute() and ".." not in path.parts
                 and "\\" not in member.name and str(path) == member.name
                 and member.name in expected and member.name not in seen,
                 "one declared regular archive member")
            data = stream.extractfile(member).read()
            row = expected[member.name]
            need(len(data) == member.size == row["bytes"] and member.mode == row["mode"]
                 and sha(data) == row["sha256"], "exact original file bytes/mode: " + member.name)
            if restore is not None:
                output = restore / member.name
                output.parent.mkdir(parents=True, exist_ok=True)
                with output.open("xb") as target:
                    target.write(data)
                output.chmod(member.mode)
            seen.add(member.name)
            total += len(data)
    need(seen == set(expected) and total == index["total_file_bytes"], "every original file consumed")
    return dict(bundle=here.name, status="PASS_COMPLETE_RECORDS_RESTORED" if restore else "PASS_COMPLETE_RECORDS_VERIFIED",
                files=len(seen), original_file_bytes=total, archive_bytes=len(raw), archive_sha256=sha(raw),
                native_executed=False, torch_executed=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", choices=("all", "main", "controls", "interop"), default="all")
    parser.add_argument("--restore", type=Path, help="new destination; one child directory per complete bundle")
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    if args.restore:
        args.restore.mkdir(parents=True, exist_ok=False)
    names = ("main", "controls", "interop") if args.bundle == "all" else (args.bundle,)
    result = [verify(here / name, args.restore / name if args.restore else None) for name in names]
    print(json.dumps(dict(status="PASS_COMPLETE_BUNDLES", bundles=result,
                          native_executed=False, torch_executed=False,
                          full_pytorch_rewrite_complete=False), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
