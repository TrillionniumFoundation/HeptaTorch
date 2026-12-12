#!/usr/bin/env python3
"""Verify ordered raw archive parts and safely restore all original evidence."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import tarfile


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--evidence", type=Path, default=Path(__file__).with_name("evidence"))
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    manifest = json.loads((args.evidence/"archive-manifest.json").read_text())
    parts = []
    for number, part in enumerate(manifest["parts"]):
        require(part["ordinal"] == number, "archive parts are out of order")
        require(Path(part["path"]).name == part["path"], "part path must be a simple filename")
        raw = (args.evidence/part["path"]).read_bytes()
        require(len(raw) == part["bytes"] <= 3*1024*1024 and sha(raw) == part["sha256"],
                "archive part length or SHA-256 differs")
        parts.append(raw)
    archive = b"".join(parts)
    require(len(archive) == manifest["archive_bytes"] and sha(archive) == manifest["archive_sha256"],
            "reassembled archive identity differs")
    index_raw = gzip.decompress((args.evidence/"archive-members.json.gz").read_bytes())
    require(sha(index_raw) == manifest["members_sha256"], "member index identity differs")
    index_rows = json.loads(index_raw)
    expected = {row["path"]: row for row in index_rows}
    require(len(expected) == len(index_rows) == manifest["files"], "duplicate or missing index member")
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:gz") as tar:
        members = tar.getmembers()
        require(len(members) == len(expected) and {m.name for m in members} == set(expected),
                "archive member inventory differs")
        for member in members:
            path = PurePosixPath(member.name)
            require(member.isfile() and not path.is_absolute() and ".." not in path.parts
                    and member.size == expected[member.name]["bytes"], "unsafe or mismatched member")
        # Validate every payload before creating any restored output.
        for member in members:
            raw = tar.extractfile(member).read()
            require(len(raw) == member.size and sha(raw) == expected[member.name]["sha256"],
                    "archive member payload differs: "+member.name)
        args.output.mkdir(parents=True, exist_ok=False)
        for member in members:
            destination = args.output.joinpath(*PurePosixPath(member.name).parts)
            destination.parent.mkdir(parents=True, exist_ok=True)
            with destination.open("xb") as out:
                out.write(tar.extractfile(member).read())
    print(json.dumps(dict(status="PASS_COMPLETE_EVIDENCE_RESTORE", files=len(members),
                          archive_sha256=sha(archive), output=str(args.output.resolve())),sort_keys=True))


if __name__ == "__main__":
    main()
