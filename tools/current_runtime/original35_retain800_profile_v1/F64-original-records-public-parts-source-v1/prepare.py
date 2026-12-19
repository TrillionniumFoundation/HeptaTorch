#!/usr/bin/env python3
"""Freeze complete old-failure and new-success archive part identities."""
import hashlib
import json
import lzma
from pathlib import Path
import stat
import sys

def need(value, message):
    if not value:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()

def identity(path):
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode) and s.st_nlink == 1, "ordinary unchanged archive")
    return [s.st_dev,s.st_ino,s.st_size,stat.S_IMODE(s.st_mode),s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]

def main():
    package = Path(__file__).resolve().parent
    policy = json.loads((package / "policy.json").read_bytes())
    output = package.parent / "actual-v1"
    output.mkdir()
    records = []
    archives = []
    for group in policy["groups"]:
        for role in ("archive","compressed_index"):
            row = group[role]
            path = Path(row["path"]).resolve(strict=True)
            before = identity(path)
            whole = hashlib.sha256()
            parts = []
            offset = 0
            with path.open("rb") as stream:
                while True:
                    raw = stream.read(1048576)
                    if not raw:
                        break
                    whole.update(raw)
                    part = dict(path=group["name"] + "/" + role + "/part-%04d.bin" % len(parts),
                                source=str(path), offset=offset, bytes=len(raw), sha256=sha(raw),
                                git_blob=blob(raw), mode=0o644)
                    parts.append(part)
                    records.append(part)
                    offset += len(raw)
            need(identity(path) == before and offset == row["bytes"] and whole.hexdigest() == row["sha256"], "complete frozen archive bytes")
            archives.append(dict(group=group["name"], role=role, path=str(path), bytes=offset,
                                 sha256=whole.hexdigest(), source_identity=before, parts=parts))
        index_path = Path(group["index"]["path"]).resolve(strict=True)
        raw_index = index_path.read_bytes()
        need(len(raw_index) == group["index"]["bytes"] and sha(raw_index) == group["index"]["sha256"], "entire original index")
        with lzma.open(group["compressed_index"]["path"],"rb") as stream:
            need(stream.read() == raw_index, "compressed index has every original byte")
        index = json.loads(raw_index)
        need(index["member_count"] == group["member_count"] and index["member_bytes"] == group["member_bytes"], "complete original member census")
    result = dict(schema="heptatorch.original35.full-F64-record-public-parts.v1",
                  status="PASS_ALL_FROZEN_ARCHIVE_BYTES_AND_EXACT_PART_CATALOG_ONLY",
                  archives=archives, parts=records, part_count=len(records),
                  all_original_report_bytes_preserved=True, native_or_Torch_executed=False,
                  source_policy=policy, full_pytorch_rewrite_complete=False)
    (output / "catalog.json").write_text(json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+"\n")
    raw = (output / "catalog.json").read_bytes()
    summary = dict(status=result["status"],parts=len(records),bytes=sum(r["bytes"] for r in records),
                   catalog=dict(bytes=len(raw),sha256=sha(raw)))
    (output / "summary.json").write_text(json.dumps(summary,indent=2,sort_keys=True)+"\n")
    print(json.dumps(summary,sort_keys=True),flush=True)

if __name__ == "__main__":
    main()
