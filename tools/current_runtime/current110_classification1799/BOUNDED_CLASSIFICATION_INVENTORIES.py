#!/usr/bin/env python3
"""Lossless, bounded metadata shards for complete classification inventories.

This module transports and validates records; it does not execute a numerical
case or grant SOURCE, native, or PyTorch qualification. Every original record is
retained. A consumer must read every shard before accepting the collection.
"""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat

SHARD_LIMIT = 524288
MANIFEST_LIMIT = 65536
COLLECTION_LIMIT = 67108864
MAX_SHARDS = 128
KINDS = {"complete-input-files": ("list", 100000),
         "complete-numerical-files": ("mapping", 50000)}
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
REF_SCHEMA = "heptatorch.classification1799.complete-collection-reference.v1"
INDEX_SCHEMA = "heptatorch.classification1799.complete-collection-index.v1"


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encode(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")


def parse(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "duplicate inventory JSON field")
            result[key] = value
        return result
    def constant(value):
        raise ValueError("nonfinite inventory JSON value: " + value)
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)


def physical(path):
    path = Path(os.path.abspath(path))
    need(not any(p.is_symlink() for p in (path, *path.parents)), "ordinary inventory path")
    return path


def relative(value):
    need(type(value) is str and value and not any(ord(c) < 32 for c in value), "nonempty inventory member name")
    path = PurePosixPath(value)
    need(not path.is_absolute() and path.as_posix() == value
         and all(p not in ("", ".", "..") for p in path.parts), "normalized relative inventory member")
    return value


def check_pin(row, maximum):
    need(type(row) is dict and set(row) == {"bytes", "sha256"}
         and type(row["bytes"]) is int and 0 <= row["bytes"] <= maximum
         and type(row["sha256"]) is str and re.fullmatch("[0-9a-f]{64}", row["sha256"]),
         "bounded exact inventory identity")


def read_file(path, expected):
    path = physical(path)
    check_pin(dict(zip(("bytes", "sha256"), expected)), SHARD_LIMIT)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
    try:
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
             and before.st_size == expected[0], "bounded single-link inventory file")
        blocks = []
        remaining = before.st_size
        while remaining:
            block = os.read(fd, min(65536, remaining))
            need(block, "complete inventory file before EOF")
            blocks.append(block)
            remaining -= len(block)
        need(os.read(fd, 1) == b"", "exact inventory EOF")
        raw = b"".join(blocks)
        after = os.fstat(fd)
        need(tuple(getattr(before, f) for f in FIELDS) == tuple(getattr(after, f) for f in FIELDS)
             == tuple(getattr(path.lstat(), f) for f in FIELDS), "inventory physical version unchanged")
        need((len(raw), hashlib.sha256(raw).hexdigest()) == expected, "whole inventory file identity")
        return raw
    finally:
        os.close(fd)


def check_record(value, kind):
    if KINDS[kind][0] == "mapping":
        need(type(value) is list and len(value) == 2, "whole keyed numerical inventory record")
        key, row = value
        relative(key)
    else:
        row = value
        key = row.get("path") if type(row) is dict else None
    need(type(row) is dict and set(row) == {"path", "bytes", "sha256", "version"}, "complete original file identity record")
    need(type(row["path"]) is str and row["path"].startswith("/")
         and os.path.normpath(row["path"]) == row["path"]
         and not any(ord(c) < 32 for c in row["path"]), "absolute original record path")
    need(type(row["bytes"]) is int and row["bytes"] >= 0
         and type(row["sha256"]) is str and re.fullmatch("[0-9a-f]{64}", row["sha256"]), "whole original content identity")
    version = row["version"]
    need(type(version) is list and len(version) == 7 and all(type(x) is int for x in version)
         and stat.S_ISREG(version[2]) and version[3] >= 1 and version[4] == row["bytes"],
         "all seven original physical version fields")
    return key, row


def write_collection(root, kind, values):
    need(kind in KINDS, "known complete inventory kind")
    shape, limit = KINDS[kind]
    need(type(values) is (list if shape == "list" else dict) and len(values) <= limit,
         "entire original collection within unchanged transport bounds")
    root = physical(root)
    directory = root / kind
    need(root.is_dir() and root.resolve(strict=True) == root, "ordinary inventory parent")
    directory.mkdir(mode=0o700, exist_ok=False)
    rows, buffered, buffered_count, count, byte_count = [], bytearray(), 0, 0, 0
    digest, seen = hashlib.sha256(), set()
    def save(name, raw):
        with (directory / name).open("xb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        need(read_file(directory / name, (len(raw), hashlib.sha256(raw).hexdigest())) == raw,
             "whole new inventory shard readback")
    def flush():
        nonlocal buffered, buffered_count
        if not buffered_count:
            return
        need(len(rows) < MAX_SHARDS, "bounded complete shard count")
        raw = bytes(buffered)
        name = "%05d.jsonl" % len(rows)
        save(name, raw)
        rows.append({"name": name, **pin(raw), "first_record": count - buffered_count, "records": buffered_count})
        buffered, buffered_count = bytearray(), 0
    records = values if shape == "list" else ([key, value] for key, value in values.items())
    for value in records:
        key, _ = check_record(value, kind)
        need(key not in seen, "no omitted or repeated original inventory identity")
        seen.add(key)
        line = encode(value)
        need(len(line) <= SHARD_LIMIT, "one complete record fits the original bounded metadata transport")
        if buffered_count and len(buffered) + len(line) > SHARD_LIMIT:
            flush()
        buffered.extend(line)
        buffered_count += 1
        count += 1
        byte_count += len(line)
        need(byte_count <= COLLECTION_LIMIT, "bounded total inventory record bytes")
        digest.update(line)
    flush()
    manifest = {"schema": INDEX_SCHEMA, "kind": kind, "shape": shape, "records": count,
                "records_bytes": byte_count, "records_sha256": digest.hexdigest(),
                "shard_limit": SHARD_LIMIT, "shards": rows}
    raw = encode(manifest)
    need(len(raw) <= MANIFEST_LIMIT, "bounded complete inventory index")
    save("INDEX.json", raw)
    reference = {"schema": REF_SCHEMA, "directory": kind, "manifest": pin(raw)}
    read_collection(root, reference, kind)
    return reference


def read_collection(root, reference, kind, read=read_file, visit=None):
    need(kind in KINDS and type(reference) is dict
         and set(reference) == {"schema", "directory", "manifest"}
         and reference["schema"] == REF_SCHEMA and reference["directory"] == kind,
         "one exact complete inventory reference")
    check_pin(reference["manifest"], MANIFEST_LIMIT)
    root = physical(root)
    directory = physical(root / kind)
    need(directory.resolve(strict=True) == directory and directory.is_dir(), "ordinary complete inventory directory")
    expected = reference["manifest"]
    first = read(directory / "INDEX.json", (expected["bytes"], expected["sha256"]))
    manifest = parse(first)
    shape, limit = KINDS[kind]
    need(type(manifest) is dict and set(manifest) == {"schema", "kind", "shape", "records", "records_bytes",
              "records_sha256", "shard_limit", "shards"}
         and manifest["schema"] == INDEX_SCHEMA and manifest["kind"] == kind and manifest["shape"] == shape
         and manifest["shard_limit"] == SHARD_LIMIT, "complete inventory index schema")
    need(type(manifest["records"]) is int and 0 <= manifest["records"] <= limit
         and type(manifest["records_bytes"]) is int and 0 <= manifest["records_bytes"] <= COLLECTION_LIMIT
         and type(manifest["records_sha256"]) is str and re.fullmatch("[0-9a-f]{64}", manifest["records_sha256"])
         and type(manifest["shards"]) is list and len(manifest["shards"]) <= MAX_SHARDS,
         "bounded complete collection counts")
    names = {"INDEX.json"} | {"%05d.jsonl" % i for i in range(len(manifest["shards"]))}
    need({p.name for p in directory.iterdir()} == names, "no missing or extra inventory shard")
    count, byte_count, seen, digest = 0, 0, set(), hashlib.sha256()
    for index, row in enumerate(manifest["shards"]):
        need(type(row) is dict and set(row) == {"name", "bytes", "sha256", "first_record", "records"}
             and row["name"] == "%05d.jsonl" % index and type(row["first_record"]) is int
             and row["first_record"] == count and type(row["records"]) is int
             and 0 < row["records"] <= limit - count, "ordered complete nonempty inventory shard")
        check_pin({k: row[k] for k in ("bytes", "sha256")}, SHARD_LIMIT)
        raw = read(directory / row["name"], (row["bytes"], row["sha256"]))
        need(raw and raw.endswith(b"\n"), "complete final record and inventory shard EOF")
        lines = raw.splitlines(keepends=True)
        need(len(lines) == row["records"], "entire original shard record population")
        for line in lines:
            value = parse(line)
            need(encode(value) == line, "canonical complete inventory record bytes")
            key, value_row = check_record(value, kind)
            need(key not in seen, "no duplicated inventory identity across shards")
            seen.add(key)
            if visit is not None:
                visit(key, value_row)
            count += 1
        byte_count += len(raw)
        need(byte_count <= COLLECTION_LIMIT, "entire original inventory byte bound")
        digest.update(raw)
    need((count, byte_count, digest.hexdigest()) ==
         (manifest["records"], manifest["records_bytes"], manifest["records_sha256"]),
         "complete collection identity including every record and all EOFs")
    for row in manifest["shards"]:
        read(directory / row["name"], (row["bytes"], row["sha256"]))
    need(read(directory / "INDEX.json", (expected["bytes"], expected["sha256"])) == first
         and {p.name for p in directory.iterdir()} == names, "all complete shards stable after validation")
    return {"kind": kind, "records": count, "records_bytes": byte_count,
            "records_sha256": digest.hexdigest(), "shards": len(manifest["shards"]),
            "all_records_and_EOFs_read": True, "execution_performed": False}


def verify_stage(root, worker, inventory, read=read_file, copied=None):
    need(worker.get("inventory_format") == "complete-bounded-shards-v1"
         and inventory.get("schema") == "heptatorch.classification1799.ci-classification1799.complete-output-readback.v2",
         "explicit lossless inventory layout")
    input_summary = read_collection(root, worker["input_files"], "complete-input-files", read)
    logical_root = PurePosixPath(inventory["root"])
    need(logical_root.is_absolute() and str(logical_root) == inventory["root"]
         and logical_root.name == "actual-numerical" and logical_root.parent.name == "classification1799"
         and worker["native_result"]["path"] == str(logical_root / "REPORT.json")
         and worker["complete_output_readback"]["path"] == str(logical_root.parent / "COMPLETE_NUMERICAL_OUTPUTS.json"),
         "same complete logical numerical output family")
    totals = {"bytes": 0, "report": False}
    prefix = "classification1799/actual-numerical/"
    def visit(key, row):
        need(row["path"] == str(logical_root / key), "every numerical record has its exact original path")
        totals["bytes"] += row["bytes"]
        totals["report"] |= key == "REPORT.json"
        if copied is not None:
            item = copied[prefix + key]
            need((item["bytes"], item["sha256"]) == (row["bytes"], row["sha256"])
                 and item["original_version"][:7] == row["version"],
                 "every original numerical identity equals its complete transported bytes")
    numerical = read_collection(root, inventory["files"], "complete-numerical-files", read, visit)
    need(totals["report"] and numerical["records"] > 0 and totals["bytes"] == inventory["bytes"]
         and type(inventory["bytes"]) is int and 0 <= inventory["bytes"] <= 209715200
         and type(inventory["allocated_bytes"]) is int and 0 <= inventory["allocated_bytes"] <= 209715200
         and all(inventory.get(key) is True for key in ("all1799_cases_and5397_calls",
             "all_original_gradient_and_negative_populations", "entire_original24MiB_allocation_control_retained",
             "complete_outputs_fully_read")) and inventory.get("full_pytorch_rewrite_complete") is False,
         "all original numerical records and unchanged file, allocation and population limits")
    if copied is not None:
        need(numerical["records"] == sum(key.startswith(prefix) for key in copied),
             "no unlisted complete numerical artifact file")
    return {"inputs": input_summary, "numerical_outputs": numerical,
            "complete_original_records_preserved": True, "execution_performed": False}
