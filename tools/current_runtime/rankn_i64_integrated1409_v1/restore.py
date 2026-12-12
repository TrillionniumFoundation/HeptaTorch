#!/usr/bin/env python3
"""Restore the complete fresh 1409 build and finite native control records."""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import tarfile


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    evidence = Path(__file__).resolve().parent / "evidence"
    manifest = json.loads((evidence / "fresh-build-controls-manifest.json").read_bytes())
    need(manifest["schema"] == "heptatorch.integrated1409.fresh-build-controls.v1", "manifest schema")
    name = manifest["path"]
    need(Path(name).name == name and name not in (".", ".."), "archive basename")
    raw = (evidence / name).read_bytes()
    need((len(raw), sha(raw)) == (manifest["bytes"], manifest["sha256"]), "complete archive identity")
    entries = {}
    for row in manifest["files"]:
        path = PurePosixPath(row["path"])
        need(not path.is_absolute() and str(path) == row["path"] and ".." not in path.parts
             and row["path"] not in entries, "unique normalized relative member")
        entries[row["path"]] = row
    output = args.output.resolve()
    need(not output.exists(), "fresh restoration directory required")
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:xz") as archive:
        members = archive.getmembers()
        need(len(members) == len(entries) and {m.name for m in members} == entries.keys(), "exact archive members")
        output.mkdir(parents=True)
        for member in members:
            row = entries[member.name]
            need(member.isfile() and member.size == row["bytes"] and member.mode == row["mode"], "regular exact member")
            content = archive.extractfile(member).read()
            need(len(content) == row["bytes"] and sha(content) == row["sha256"], "complete member identity")
            target = output / member.name
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                stream.write(content)
            target.chmod(row["mode"])
            need(target.read_bytes() == content, "restored content identity")
    print(json.dumps(dict(status="PASS_FRESH_1409_BUILD_AND_CONTROLS_RESTORED", files=len(entries),
                          bytes=sum(row["bytes"] for row in entries.values()), runtime_executed_here=False)))


if __name__ == "__main__":
    main()
