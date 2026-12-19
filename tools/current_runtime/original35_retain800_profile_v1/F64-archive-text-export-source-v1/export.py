#!/usr/bin/env python3
"""Losslessly export frozen archive parts as bounded UTF-8 base64 files."""
import base64
import hashlib
import json
from pathlib import Path
import stat
import sys

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()

def need(ok, message):
    if not ok:
        raise ValueError(message)

def identity(path):
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode) and s.st_nlink == 1, "one physical regular file: " + str(path))
    return [s.st_dev, s.st_ino, s.st_size, stat.S_IMODE(s.st_mode), s.st_mtime_ns, s.st_ctime_ns, s.st_nlink]

def digest(path):
    h = hashlib.sha256()
    n = 0
    with path.open("rb") as stream:
        for raw in iter(lambda: stream.read(1048576), b""):
            n += len(raw)
            h.update(raw)
    return dict(bytes=n, sha256=h.hexdigest())

def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(0o644)
    need(path.read_bytes() == raw and identity(path)[3] == 0o644, "complete exported file and mode")
    return dict(path=path.name, bytes=len(raw), sha256=sha(raw), git_blob=blob(raw), mode=0o644)

def json_bytes(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated explicit archive transport")
    package = Path(__file__).resolve().parent
    policy = json.loads((package / "policy.json").read_bytes())
    lock = json.loads((package / "source-lock.json").read_bytes())
    source_pins = {}
    for row in lock["files"]:
        p = package / row["path"]
        raw = p.read_bytes()
        need(len(raw) == row["bytes"] and sha(raw) == row["sha256"] and identity(p)[3] == row["mode"],
             "whole frozen source: " + row["path"])
        source_pins[str(p)] = identity(p)
    output = package.parent / "actual-v1"
    output.mkdir()
    catalog_path = Path(policy["catalog_path"])
    catalog_identity = identity(catalog_path)
    raw_catalog = catalog_path.read_bytes()
    need(len(raw_catalog) == policy["catalog_bytes"] and sha(raw_catalog) == policy["catalog_sha256"]
         and raw_catalog == (package / "parts-catalog.original.json").read_bytes(),
         "complete exact original catalog and integer timestamps")
    catalog = json.loads(raw_catalog)
    need(catalog["part_count"] == len(catalog["parts"]) == 107 and len(catalog["archives"]) == 4,
         "complete four original archives and all 107 parts")
    need(sum(p["bytes"] for p in catalog["parts"]) == 110005396, "entire unchanged archive denominator")
    archives = {a["path"]:a for a in catalog["archives"]}
    need(len(archives) == 4, "unique original source archives")
    before = {}
    for name, row in archives.items():
        p = Path(name)
        before[name] = identity(p)
        need(before[name] == row["source_identity"], "original source identity: " + name)
        need(digest(p) == {k:row[k] for k in ("bytes", "sha256")}, "complete original archive: " + name)
    records = []
    chunks = 0
    for number, part in enumerate(catalog["parts"]):
        source = Path(part["source"])
        need(str(source) in archives and part["bytes"] <= 1048576 and part["mode"] == 0o644,
             "bounded original immutable part")
        need(identity(source) == before[str(source)], "source unchanged before part")
        with source.open("rb") as stream:
            stream.seek(part["offset"])
            raw = stream.read(part["bytes"])
        need(len(raw) == part["bytes"] and sha(raw) == part["sha256"] and blob(raw) == part["git_blob"],
             "whole original part byte and Git identity")
        chunk_rows = []
        directory = output / "parts" / ("p%04d" % number)
        for chunk, offset in enumerate(range(0, len(raw), policy["decoded_chunk_bytes"])):
            payload = raw[offset:offset + policy["decoded_chunk_bytes"]]
            encoded = base64.b64encode(payload)
            need(len(encoded) <= 60000 and base64.b64decode(encoded, validate=True) == payload,
                 "canonical bounded lossless base64")
            name = "chunk%03d.b64" % chunk
            row = write(directory / name, encoded)
            row.update(offset=offset, decoded_bytes=len(payload), decoded_sha256=sha(payload))
            chunk_rows.append(row)
            chunks += 1
        recovered = b"".join(base64.b64decode((directory / row["path"]).read_bytes(), validate=True)
                             for row in chunk_rows)
        need(recovered == raw and sha(recovered) == part["sha256"], "all exported chunks reconstruct complete part")
        descriptor = dict(schema="heptatorch.original-archive-bounded-text-part.v1",
                          original_part=part, number=number, chunks=chunk_rows,
                          native_or_Torch_executed=False, numerical_qualification_transferred=False)
        meta = write(directory / "part.json", json_bytes(descriptor))
        records.append(dict(number=number, original_part=part, descriptor=meta,
                            directory=directory.relative_to(output).as_posix(), chunks=len(chunk_rows)))
    for name, row in archives.items():
        need(identity(Path(name)) == before[name]
             and digest(Path(name)) == {k:row[k] for k in ("bytes", "sha256")},
             "complete original archive unchanged after all export reads")
    need(identity(catalog_path) == catalog_identity and catalog_path.read_bytes() == raw_catalog,
         "entire original catalog remains unchanged")
    for name, old in source_pins.items():
        need(identity(Path(name)) == old, "frozen source remains physically unchanged")
    report = dict(schema="heptatorch.original35.F64-archive-text-export.v1",
                  status="PASS_COMPLETE_ORIGINAL_ARCHIVE_TEXT_EXPORT",
                  catalog_bytes=len(raw_catalog), catalog_sha256=sha(raw_catalog),
                  part_count=len(records), decoded_bytes=sum(p["bytes"] for p in catalog["parts"]),
                  chunk_count=chunks, parts=records, archives=catalog["archives"],
                  all_original_archive_bytes_preserved=True, original_source_identities_preserved=True,
                  native_or_Torch_executed=False, numerical_qualification_transferred=False,
                  Git_transfer_complete=False, full_pytorch_rewrite_complete=False)
    report_record = write(output / "report.json", json_bytes(report))
    summary = {key:report[key] for key in ("schema", "status", "part_count", "decoded_bytes", "chunk_count",
                "native_or_Torch_executed", "Git_transfer_complete", "full_pytorch_rewrite_complete")}
    summary["report"] = report_record
    write(output / "summary.json", json_bytes(summary))
    print(json.dumps(summary, sort_keys=True), flush=True)

if __name__ == "__main__":
    main()
