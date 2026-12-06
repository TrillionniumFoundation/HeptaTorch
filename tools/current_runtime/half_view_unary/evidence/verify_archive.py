#!/usr/bin/env python3
"""Verify every retained native/oracle file against its original byte census."""
import hashlib
import io
import json
from pathlib import Path
import tarfile

HERE = Path(__file__).resolve().parent


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    index = json.loads((HERE / "index.json").read_bytes())
    for name, binding in index["files"].items():
        path = HERE / name
        raw = path.read_bytes()
        assert len(raw) == binding["bytes"] and digest(raw) == binding["sha256"]
    census = json.loads((HERE / "archive-members.json").read_bytes())
    chunks, offset = [], 0
    for part in index["archive"]["ordered_parts"]:
        path = HERE / part["path"]
        assert path.is_file() and not path.is_symlink() and part["offset"] == offset
        raw = path.read_bytes()
        assert len(raw) == part["bytes"] and digest(raw) == part["sha256"]
        chunks.append(raw)
        offset += len(raw)
    archive = b"".join(chunks)
    assert len(archive) == index["archive"]["bytes"]
    assert digest(archive) == index["archive"]["sha256"]
    rows = {row["path"]: row for row in census["members"]}
    assert len(rows) == len(census["members"]) == census["member_count"] == index["archive"]["member_count"]
    checked = 0
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:gz") as stream:
        members = stream.getmembers()
        assert len(members) == len(rows)
        assert {member.name for member in members} == set(rows)
        for member in members:
            row = rows[member.name]
            assert member.isfile() and member.size == row["bytes"] and member.mode == row["mode"]
            raw = stream.extractfile(member).read()
            assert len(raw) == row["bytes"] and digest(raw) == row["sha256"]
            checked += len(raw)
    assert checked == census["expanded_bytes"] == index["archive"]["expanded_bytes"]
    print(json.dumps({"status": "PASS_ARCHIVE_READBACK", "members": len(rows), "expanded_bytes": checked,
                      "archive_sha256": index["archive"]["sha256"]}, sort_keys=True))


if __name__ == "__main__":
    main()
