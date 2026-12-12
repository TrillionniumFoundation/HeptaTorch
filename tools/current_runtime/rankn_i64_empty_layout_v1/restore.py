#!/usr/bin/env python3
"""Restore all selected original 1396 evidence files with exact bytes and modes."""
import argparse
import gzip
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
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--evidence", type=Path, default=Path(__file__).resolve().parent/"evidence")
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    manifest = json.loads((a.evidence/"archive-manifest.json").read_bytes())
    parts = []
    for index, row in enumerate(manifest["parts"]):
        need(row["ordinal"] == index and Path(row["path"]).name == row["path"], "ordered archive parts")
        raw = (a.evidence/row["path"]).read_bytes()
        need(len(raw) == row["bytes"] and sha(raw) == row["sha256"], "exact archive part")
        parts.append(raw)
    raw_archive = b"".join(parts)
    need(len(raw_archive) == manifest["archive_bytes"] and sha(raw_archive) == manifest["archive_sha256"], "whole archive")
    raw_index = gzip.decompress((a.evidence/"archive-members.json.gz").read_bytes())
    need(sha(raw_index) == manifest["members_sha256"], "whole original index")
    rows = json.loads(raw_index)
    entries = {r["path"]:r for r in rows}
    need(len(rows) == len(entries) == manifest["files"], "all unique files")
    output = a.output.resolve()
    need(not output.exists(), "fresh output directory")
    with tarfile.open(fileobj=io.BytesIO(raw_archive), mode="r:xz") as tar:
        members = tar.getmembers()
        need(len(members) == len(entries) and {m.name for m in members} == set(entries), "complete exact population")
        for m in members:
            path, row = PurePosixPath(m.name), entries[m.name]
            need(m.isfile() and not path.is_absolute() and ".." not in path.parts and str(path) == m.name
                 and m.size == row["bytes"] and m.mode == row["mode"], "normalized regular original")
        output.mkdir(parents=True)
        for m in members:
            row, raw = entries[m.name], tar.extractfile(m).read()
            need(len(raw) == row["bytes"] and sha(raw) == row["sha256"], "complete original content")
            target = output/m.name
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                stream.write(raw)
            target.chmod(row["mode"])
            need(target.read_bytes() == raw and target.stat().st_mode & 0o777 == row["mode"], "restored bytes and mode")
    print(json.dumps(dict(status="PASS_COMPLETE_1396_ORIGINALS_RESTORED", files=len(entries),
        bytes=sum(r["bytes"] for r in rows), archive_sha256=sha(raw_archive), exact_modes_preserved=True,
        output=str(output)), sort_keys=True))


if __name__ == "__main__":
    main()
