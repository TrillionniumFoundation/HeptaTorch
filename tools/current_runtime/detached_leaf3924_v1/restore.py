"""Restore complete native observations after checking every archived byte."""
import argparse
import base64
import hashlib
import io
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import stat
import tarfile


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--index-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw_index = (args.bundle / "index.json").read_bytes()
    need(pin(raw_index)["sha256"] == args.index_sha256, "complete expected index identity")
    index = json.loads(raw_index)
    need(index["schema"] == "heptatorch.detached-leaf3924.execution-evidence.v1", "index schema")
    need(index["archive_file"] == "observations.tar.xz.b64", "fixed archive filename")
    encoded = (args.bundle / index["archive_file"]).read_bytes()
    need(pin(encoded) == index["encoded"], "complete encoded stream")
    compressed = base64.b64decode(b"".join(encoded.splitlines()), validate=True)
    need(pin(compressed) == index["compressed"], "complete compressed stream")
    raw = lzma.decompress(compressed, format=lzma.FORMAT_XZ)
    need(pin(raw) == index["tar"], "complete decompressed stream and XZ checksum")
    expected = {item["path"]: item for item in index["members"]}
    need(len(expected) == len(index["members"]) == index["member_count"], "unique member set")
    files, observed = [], set()
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as archive:
        for member in archive.getmembers():
            path = PurePosixPath(member.name)
            need(not path.is_absolute() and path.parts and ".." not in path.parts
                 and "." not in path.parts and member.name == path.as_posix(), "safe member path")
            need(member.isfile() and member.name not in observed and member.name in expected,
                 "unique expected regular member")
            observed.add(member.name)
            wanted = expected[member.name]
            data = archive.extractfile(member).read()
            need(pin(data) == {key: wanted[key] for key in ("bytes", "sha256")}
                 and member.mode == wanted["mode"], "whole member bytes and mode")
            files.append((path, data, member.mode))
    need(observed == set(expected) and sum(len(data) for _, data, _ in files) == index["member_bytes"],
         "entire original member population")
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    for path, data, mode in files:
        target = output.joinpath(*path.parts)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        os.chmod(target, mode)
        need(target.read_bytes() == data and stat.S_IMODE(target.stat().st_mode) == mode,
             "fresh physical restoration")
    report = {"schema": "heptatorch.detached-leaf3924.evidence-restoration.v1", "status": "PASS",
              "index": pin(raw_index), "files": len(files), "bytes": index["member_bytes"],
              "output": str(output), "physical_files_are_new": True,
              "archived_code_executed": False, "native_executable_executed": False}
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
