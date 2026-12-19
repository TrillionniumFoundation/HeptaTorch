#!/usr/bin/env python3
"""Restore the exact published parent capture, optionally checking every source body."""
import argparse
import base64
import hashlib
import json
import os
import stat
import sys
import zlib
from pathlib import Path

PACKAGE = "tools/current_runtime/joint3837_fill_reshape_v1/evidence/current-body-capture-v1"
INDEX = dict(bytes=2165, sha256="31a9652ecfaa49fc0e7580232f82f7b5d40658d8f52ff0d2cbf3c3a6add7ccb6")
COMPRESSED = dict(bytes=425845, sha256="4aa2b6eda4caffec5340c0032a516216d3adebc95641fb585d159b8d3e72a911")
DECOMPRESSED = dict(bytes=2447960, sha256="7858813355c802f6c06164c532468bb0c72de9f79ed98d27552a32ce794255a1")
AGGREGATE = dict(bytes=12564779, sha256="1b15b7fcfa5a5c0196c2fc14c707b818b62d284c49920c9c0fc2f545e70071d0")


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def identity(info):
    return [info.st_dev, info.st_ino, info.st_mode, info.st_nlink, info.st_size,
            info.st_mtime_ns, info.st_ctime_ns]


def read(path, expected, ledger):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink == 1,
         "ordinary single-link input: " + str(path))
    need(stat.S_IMODE(before.st_mode) == 0o644, "original source mode: " + str(path))
    raw = path.read_bytes()
    need(identity(before) == identity(path.lstat()) and pin(raw) == expected,
         "complete stable pinned input: " + str(path))
    key = str(path.resolve())
    row = dict(**pin(raw), physical=identity(before))
    need(key not in ledger or ledger[key] == row, "input identity changed")
    ledger[key] = row
    return raw


def restore(repository, output, aggregate=None):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "run with python3 -I -S -B")
    os.umask(0o022)
    package = repository.resolve(strict=True) / PACKAGE
    output = output.absolute()
    need(not output.exists() and not output.is_symlink(), "choose a new output directory")
    ledger = {}
    index = json.loads(read(package / "index.json", INDEX, ledger))
    need(index["compressed"] == COMPRESSED and index["decompressed"] == DECOMPRESSED
         and index["whole_source"] == AGGREGATE and index["source_mode"] == 0o644,
         "complete original capture identities")
    need(len(index["parts"]) == 9 and index["captured_bodies"] == 280
         and index["function_count"] == 3836, "complete original capture population")
    encoded = []
    for number, row in enumerate(index["parts"]):
        need(row["path"] == "parts/part-%03d.b64" % number, "complete ordered part names")
        raw = read(package / row["path"], {key: row[key] for key in ("bytes", "sha256")}, ledger)
        need(raw.endswith(b"\n") and b"\n" not in raw[:-1], "canonical base64 part")
        encoded.append(raw[:-1])
    packed = base64.b64decode(b"".join(encoded), validate=True)
    need(pin(packed) == COMPRESSED, "complete reconstructed gzip")
    decoder = zlib.decompressobj(31)
    raw = decoder.decompress(packed, DECOMPRESSED["bytes"] + 1)
    need(len(raw) <= DECOMPRESSED["bytes"] and not decoder.unconsumed_tail,
         "bounded complete gzip decompression")
    raw += decoder.flush()
    need(decoder.eof and not decoder.unused_data and pin(raw) == DECOMPRESSED,
         "complete gzip CRC, EOF and decompressed SHA")
    capture = json.loads(raw)
    need(capture["source"] == AGGREGATE and capture["function_count"] == 3836
         and not capture["duplicate_names"] and len(capture["bodies"]) == 280,
         "original capture source and selected-body population")
    need(capture["source_mode"] == 0o644 and len(capture["all_function_index"]) == 3836,
         "original full index and source mode")
    source = None if aggregate is None else read(aggregate, AGGREGATE, ledger)
    position = len(capture["source_prefix"].encode())
    names = set()
    for row in capture["all_function_index"]:
        name = row["name"]
        need(name not in names and row["offset"] == position
             and row["end"] - row["offset"] == row["bytes"], "complete unique contiguous function index")
        names.add(name)
        expected = {key: row[key] for key in ("bytes", "sha256")}
        if name in capture["bodies"]:
            body = capture["bodies"][name].encode()
            need(pin(body) == expected and body.startswith(("fn " + name + "(").encode()),
                 "complete selected body against original full index: " + name)
        if source is not None:
            body = source[row["offset"]:row["end"]]
            need(pin(body) == expected and body.startswith(("fn " + name + "(").encode()),
                 "complete aggregate body against original full index: " + name)
            if name in capture["bodies"]:
                need(body == capture["bodies"][name].encode(), "selected whole aggregate body equality")
        position = row["end"]
    need(position == AGGREGATE["bytes"] and set(capture["bodies"]).issubset(names),
         "complete original index covers source and every selected body")
    if source is not None:
        need(source.startswith(capture["source_prefix"].encode()), "whole original source header")
    for name, row in list(ledger.items()):
        read(Path(name), {key: row[key] for key in ("bytes", "sha256")}, ledger)
    output.mkdir(parents=True, exist_ok=False)
    outputs = {"capture.json.gz": packed, "capture.json": raw}
    for name, value in outputs.items():
        target = output / name
        with target.open("xb") as stream:
            stream.write(value)
        target.chmod(0o644)
        need(target.read_bytes() == value, "complete new output readback")
    report = dict(schema="heptatorch.portable.source-capture-restoration.v1",
                  status="PASS_COMPLETE_ORIGINAL_CAPTURE_RESTORATION", index=INDEX,
                  compressed=COMPRESSED, decompressed=DECOMPRESSED, aggregate=AGGREGATE,
                  selected_bodies=280, full_index_functions=3836,
                  aggregate_bodies_checked=3836 if source is not None else 0,
                  whole_aggregate_supplied=source is not None, inputs=ledger,
                  outputs={name: pin(value) for name, value in outputs.items()},
                  complete_all_body_capture=False, compiler_executed=False,
                  native_executed=False, Torch_executed=False, full_rewrite_closed=False)
    with (output / "report.json").open("x") as stream:
        json.dump(report, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    (output / "report.json").chmod(0o644)
    return report


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--aggregate", type=Path)
    args = parser.parse_args()
    report = restore(args.repository, args.output, args.aggregate)
    print(json.dumps({key: report[key] for key in (
        "status", "selected_bodies", "full_index_functions", "aggregate_bodies_checked")}, sort_keys=True))


if __name__ == "__main__":
    main()
