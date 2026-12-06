#!/usr/bin/env python3
"""Read every retained archive byte and verify the recorded square evidence."""
import hashlib
import json
from pathlib import Path
import tarfile

HERE = Path(__file__).resolve().parent


def need(condition, message):
    if not condition:
        raise ValueError(message)


def digest(stream):
    value = hashlib.sha256()
    count = 0
    while block := stream.read(65536):
        value.update(block)
        count += len(block)
    return count, value.hexdigest()


def file_digest(path):
    with path.open("rb") as stream:
        return digest(stream)


def main():
    index = json.loads((HERE / "index.json").read_bytes())
    need(index["whole_ci_invocation_passed"] is False,
         "this component record must not promote the failed complete CI calls")
    for row in index["documents"]:
        need(file_digest(HERE / row["path"]) == (row["bytes"], row["sha256"]),
             "evidence document differs: " + row["path"])
    recorded = index["raw_archive"]
    archive = HERE / recorded["path"]
    need(file_digest(archive) == (recorded["bytes"], recorded["sha256"]),
         "complete compressed archive differs")
    manifest = json.loads((HERE / recorded["member_manifest"]).read_bytes())
    expected = {row["path"]: row for row in manifest["members"]}
    need(len(expected) == len(manifest["members"]), "duplicate expected archive member")
    observed = {}
    with tarfile.open(archive, "r|gz") as stream:
        for member in stream:
            need(member.isfile() and member.name in expected and member.name not in observed,
                 "unexpected archive entry: " + member.name)
            reader = stream.extractfile(member)
            need(reader is not None, "archive member has no readable data")
            size, sha = digest(reader)
            row = expected[member.name]
            need(size == member.size == row["bytes"] and sha == row["sha256"],
                 "archive member differs: " + member.name)
            observed[member.name] = sha
    need(observed.keys() == expected.keys(), "archive member set differs")
    need(observed["candidate/heptatorch"] == index["native_sha256"], "native image differs")
    need(observed["candidate/runtime.hepta"] == index["source_sha256"], "HIA source differs")
    first = json.loads((HERE / "cold-builds/first-build.json").read_bytes())
    second = json.loads((HERE / "cold-builds/second-build.json").read_bytes())
    need(first["units"] == second["units"] and len(first["units"]) == 16,
         "the two cold object lists differ")
    for side, build in (("first", first), ("second", second)):
        need(build["source_sha256"] == index["source_sha256"] and
             build["native_sha256"] == index["native_sha256"], "cold build identity differs")
        for unit in build["units"]:
            name = "cold-objects/" + side + "/" + unit["name"] + ".o"
            need(observed[name] == unit["object_sha256"], "cold object bytes differ: " + name)
    print(json.dumps({"status": "ALL_RETAINED_BYTES_VERIFIED", "members": len(observed),
                      "native_sha256": index["native_sha256"],
                      "whole_ci_invocation_passed": False}, sort_keys=True))


if __name__ == "__main__":
    main()
