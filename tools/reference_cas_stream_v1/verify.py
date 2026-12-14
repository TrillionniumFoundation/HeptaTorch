#!/usr/bin/env python3
"""Verify a pinned original CAS archive without expanding its member files.

This is a distinct physical-carrier contract. Original paths and modes remain
catalog facts; they are never represented as live files or live provenance.
All compressed bytes, all CAS objects and all logical catalog entries are
checked. No native, Torch, or historical semantic qualification is inferred.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import tarfile

CHUNK = 1 << 20


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def document(raw):
    def unique(pairs):
        result = {}
        for name, value in pairs:
            need(name not in result, "duplicate JSON key: " + name)
            result[name] = value
        return result

    def finite(value):
        raise AssertionError("nonfinite JSON literal: " + value)
    return json.loads(raw, object_pairs_hook=unique, parse_constant=finite)


def metadata(value):
    return [value.st_dev, value.st_ino, value.st_size, value.st_mode,
            value.st_mtime_ns, value.st_ctime_ns, value.st_nlink]


def regular(path):
    path = Path(path).absolute()
    info = path.lstat()
    need(stat.S_ISREG(info.st_mode) and info.st_nlink == 1,
         "one ordinary physical carrier file: " + str(path))
    return path, metadata(info)


def file_identity(path, expected=None):
    path, before = regular(path)
    size = before[2]
    digest = hashlib.sha256()
    git = hashlib.sha1(b"blob " + str(size).encode() + b"\0")
    total = 0
    with path.open("rb") as stream:
        need(metadata(os.fstat(stream.fileno())) == before, "same opened carrier")
        for raw in iter(lambda: stream.read(CHUNK), b""):
            digest.update(raw)
            git.update(raw)
            total += len(raw)
        need(metadata(os.fstat(stream.fileno())) == before, "opened carrier unchanged")
    need(metadata(path.lstat()) == before and total == size, "whole stable carrier")
    result = dict(path=str(path), bytes=total, sha256=digest.hexdigest(),
                  git_blob_sha1=git.hexdigest(), mode=stat.S_IMODE(before[3]),
                  physical_metadata=before)
    if expected is not None:
        for key in ("bytes", "sha256", "git_blob_sha1"):
            if key in expected:
                need(result[key] == expected[key], "whole carrier " + key)
    return result


def read_json(path, expected):
    identity = file_identity(path, expected)
    raw = Path(path).read_bytes()
    need(len(raw) == identity["bytes"]
         and hashlib.sha256(raw).hexdigest() == identity["sha256"]
         and metadata(Path(path).lstat()) == identity["physical_metadata"],
         "same complete JSON carrier bytes")
    return document(raw), identity


def objects_from_catalog(catalog, manifest):
    need(catalog["schema"] == "heptatorch.dimensions1409.complete-source-cold-reference-catalog.v1",
         "explicit original CAS catalog schema")
    objects, names = {}, set()
    for row in catalog["members"]:
        name = row["restore_path"]
        parts = PurePosixPath(name)
        need(isinstance(name, str) and name and not parts.is_absolute()
             and all(p not in ("", ".", "..") for p in name.split("/"))
             and "\\" not in name and name not in names,
             "unique safe logical catalog path")
        names.add(name)
        need(type(row["bytes"]) is int and row["bytes"] >= 0
             and re.fullmatch(r"[0-9a-f]{64}", row["sha256"])
             and re.fullmatch(r"[0-9a-f]{40}", row["git_blob_sha1"]),
             "complete logical member identity")
        mode = int(row["mode"], 8)
        need(row["mode"] == oct(mode) and 0 <= mode <= 0o777,
             "original logical permission mode")
        need(isinstance(row["absolute_original"], str)
             and PurePosixPath(row["absolute_original"]).is_absolute(),
             "original path retained as historical metadata")
        identity = {key: row[key] for key in ("bytes", "sha256", "git_blob_sha1")}
        previous = objects.setdefault(row["sha256"], identity)
        need(previous == identity, "all aliases have one complete content identity")
    counts = dict(original_files=len(names),
                  original_bytes=sum(row["bytes"] for row in catalog["members"]),
                  unique_objects=len(objects),
                  unique_bytes=sum(row["bytes"] for row in objects.values()))
    need(all(catalog[key] == value == manifest[key] for key, value in counts.items()),
         "entire logical and unique catalog census")
    need(catalog["source_sha256"] == manifest["source_sha256"], "same historical source")
    return objects, counts


def verify(archive, catalog_path, manifest_path, manifest_sha256, consumers=None):
    """Consumers, if supplied, receive every byte of their named CAS object.

    A consumer implements feed(bytes) and finish(). It cannot replace the
    independent complete hashing, full catalog census or carrier stability
    checks. An incomplete/raising consumer produces no successful report.
    """
    consumers = dict(consumers or {})
    manifest, manifest_identity = read_json(manifest_path, {"sha256": manifest_sha256})
    need(manifest["schema"] == "heptatorch.dimensions1409.archive-split.v1",
         "supported explicitly pinned original archive contract")
    catalog, catalog_identity = read_json(catalog_path, manifest["catalog"])
    expected, counts = objects_from_catalog(catalog, manifest)
    need(set(consumers) <= set(expected), "every requested consumer has a catalog object")
    archive_identity = file_identity(archive, manifest["original_archive"])
    seen, consumer_results = {}, {}
    with Path(archive).open("rb") as physical:
        need(metadata(os.fstat(physical.fileno())) == archive_identity["physical_metadata"],
             "same actual compressed carrier descriptor")
        with tarfile.open(fileobj=physical, mode="r|xz") as stream:
            for member in stream:
                need(member.isfile() and not member.issparse() and not member.linkname
                     and not member.pax_headers and member.mode == 0o444,
                     "ordinary complete original read-only CAS member")
                match = re.fullmatch(r"objects/([0-9a-f]{64})", member.name)
                need(match is not None, "exact CAS member name")
                key = match.group(1)
                need(key in expected and key not in seen, "exact unique full object census")
                record = expected[key]
                need(member.size == record["bytes"], "exact uncompressed object size")
                digest = hashlib.sha256()
                git = hashlib.sha1(b"blob " + str(member.size).encode() + b"\0")
                total = 0
                payload = stream.extractfile(member)
                need(payload is not None, "readable ordinary member payload")
                for raw in iter(lambda: payload.read(CHUNK), b""):
                    digest.update(raw)
                    git.update(raw)
                    total += len(raw)
                    if key in consumers:
                        consumers[key].feed(raw)
                need(total == record["bytes"] and digest.hexdigest() == key
                     and git.hexdigest() == record["git_blob_sha1"],
                     "all original object bytes and both hashes")
                seen[key] = dict(record, carrier_mode=member.mode)
                if key in consumers:
                    consumer_results[key] = consumers[key].finish()
        need(metadata(os.fstat(physical.fileno())) == archive_identity["physical_metadata"],
             "compressed carrier descriptor unchanged after all members")
    need(set(seen) == set(expected), "all original objects consumed, none missing")
    need(set(consumer_results) == set(consumers), "all requested consumers completed")
    for original in (manifest_identity, catalog_identity, archive_identity):
        need(file_identity(original["path"], original) == original,
             "complete physical carrier identity unchanged after traversal")
    return dict(schema="heptatorch.original-cas-stream.v1",
                status="PASS_COMPLETE_ORIGINAL_CAS_BYTES_WITHOUT_EXPANSION",
                physical_inputs=[manifest_identity, catalog_identity, archive_identity],
                counts=counts, objects=seen, consumer_results=consumer_results,
                original_logical_modes_and_paths_preserved_in_pinned_catalog=True,
                original_files_materialized=False, historical_filesystem_rechecked=False,
                original_numerical_predicates_executed=False, native_executed=False,
                torch_executed=False, native_qualification_transferred=False,
                full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("archive", "catalog", "manifest", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--expected-manifest-sha256", required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize, "isolated unoptimized stdlib-only carrier reader")
    result = verify(args.archive, args.catalog, args.manifest, args.expected_manifest_sha256)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n")
    print(json.dumps({"status": result["status"], **result["counts"]}, sort_keys=True))


if __name__ == "__main__":
    main()
