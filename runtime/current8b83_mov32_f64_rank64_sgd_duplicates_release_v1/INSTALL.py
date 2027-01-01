#!/usr/bin/env python3
"""Install the complete pinned HIA runtime, sources and Python transport offline."""
import argparse
import base64
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import resource
import signal
import stat
import struct
import time
import zipfile
import zlib

EXPECTED_MANIFEST = {'bytes': 60512, 'sha256': '26e80857568b587a48fe467bc383caae7706a6cc907b25ab48e938c0b626e6ac'}


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def parse(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    def invalid(value):
        raise ValueError("nonfinite JSON value")
    value = json.loads(raw, object_pairs_hook=pairs, parse_constant=invalid)
    need(type(value) is dict, "JSON object required")
    return value


def canonical(name):
    need(type(name) is str and name and "\\" not in name and "\0" not in name,
         "canonical relative member required")
    path = PurePosixPath(name)
    need(not path.is_absolute() and path.as_posix() == name
         and all(part not in (".", "..") for part in path.parts), "relative member traversal refused")
    return path


def clean(path):
    path = Path(os.path.abspath(path))
    need(not any(p.is_symlink() for p in (path, *path.parents)), "symlink path refused")
    return path


def version(path):
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode), "regular file required")
    return (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns)


def read(path, expected, watched):
    path = clean(path)
    before = version(path)
    need(before[4] == expected["bytes"], "fixed input size")
    raw = path.read_bytes()
    need(version(path) == before and pin(raw) == {k: expected[k] for k in ("bytes", "sha256")},
         "complete fixed input mismatch: " + str(path))
    watched.append((path, before, expected))
    return raw


def put(path, raw, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    need(not any(p.is_symlink() for p in (path, *path.parents)), "ordinary output path")
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "complete output write")
        stream.flush()
    os.chmod(path, mode)
    need(path.read_bytes() == raw and stat.S_IMODE(path.stat().st_mode) == mode,
         "complete installed contents and mode")


def member_bytes(body, archive, info, expected):
    need(info.filename == expected["path"] and info.file_size == expected["bytes"]
         and info.CRC == expected["crc32"] and info.compress_type == zipfile.ZIP_DEFLATED
         and not info.flag_bits & 1 and not info.is_dir(), "exact ordinary compressed member")
    need(stat.S_IFMT(info.external_attr >> 16) == stat.S_IFREG
         and stat.S_IMODE(info.external_attr >> 16) == expected["mode"], "fixed regular member mode")
    offset = info.header_offset
    need(offset >= 0 and body[offset:offset + 4] == b"PK\x03\x04", "whole ZIP local header")
    name_size, extra_size = struct.unpack_from("<2H", body, offset + 26)
    start = offset + 30 + name_size + extra_size
    need(start + info.compress_size <= len(body), "complete compressed interval")
    decoder = zlib.decompressobj(-15)
    raw = decoder.decompress(body[start:start + info.compress_size], expected["bytes"] + 1)
    raw += decoder.flush()
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,
         "complete DEFLATE EOF")
    need(pin(raw) == {k: expected[k] for k in ("bytes", "sha256")}
         and zlib.crc32(raw) & 0xffffffff == expected["crc32"]
         and archive.read(info) == raw, "complete member CRC and SHA256")
    return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True,
                        help="new directory; existing paths are never overwritten")
    args = parser.parse_args()
    started, cpu = time.monotonic(), time.process_time()
    resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
    resource.setrlimit(resource.RLIMIT_AS, (512 << 20, 512 << 20))
    signal.alarm(90)
    os.nice(max(0, 19 - os.nice(0)))
    source, output = clean(Path(__file__).resolve().parent), clean(args.output)
    need(not output.exists() and output != source and output not in source.parents,
         "fresh output directory required")
    watched = []
    manifest_raw = read(source / "MANIFEST.json", EXPECTED_MANIFEST, watched)
    manifest = parse(manifest_raw)
    need(manifest["schema"] == "heptatorch.offline-runtime-release.v1"
         and manifest["file_count"] == 130 and manifest["source_file_count"] == 113
         and manifest["client_file_count"] == 14 and not manifest["full_PyTorch"],
         "complete fixed release population")
    parts, offset = [], 0
    for item in manifest["parts"]:
        name = canonical(item["path"])
        raw = read(source.joinpath(*name.parts), item, watched)
        part = parse(raw)
        need(part["schema"] == "heptatorch.offline-release-part.v1"
             and part["archive_sha256"] == manifest["archive"]["sha256"]
             and part["offset"] == item["offset"] == offset
             and part["decoded"] == item["decoded"], "contiguous fixed transport part")
        decoded = base64.b64decode(part["base64"], validate=True)
        need(pin(decoded) == part["decoded"], "entire transport interval")
        parts.append(decoded)
        offset += len(decoded)
    body = b"".join(parts)
    need(pin(body) == manifest["archive"] and offset == len(body), "whole release archive")
    rows = manifest["files"]
    need(len(rows) == 130 and len({r["path"] for r in rows}) == 130,
         "unique complete release members")
    for row in rows:
        canonical(row["path"])
        need(row["mode"] in (0o644, 0o755), "bounded ordinary member mode")
    with zipfile.ZipFile(io.BytesIO(body)) as archive:
        infos = archive.infolist()
        need(len(infos) == len(rows) and {i.filename for i in infos} == {r["path"] for r in rows},
             "complete archive membership")
        for row in rows:
            member_bytes(body, archive, archive.getinfo(row["path"]), row)
        output.mkdir(parents=True, exist_ok=False)
        for row in rows:
            name = canonical(row["path"])
            raw = member_bytes(body, archive, archive.getinfo(row["path"]), row)
            put(output.joinpath(*name.parts), raw, row["mode"])
    for path, before, expected in watched:
        need(version(path) == before and pin(path.read_bytes()) == {k: expected[k] for k in ("bytes", "sha256")}
             and version(path) == before, "complete transport inputs retained")
    put(output / "RELEASE.json", manifest_raw)
    report = {"schema": "heptatorch.offline-runtime-install.v1", "status": "PASS_COMPLETE_OFFLINE_INSTALL",
              "manifest": EXPECTED_MANIFEST, "payload_files": 130, "payload_bytes": manifest["decoded_bytes"],
              "source_files": 113, "client_files": 14, "native_image": manifest["image"],
              "complete_crc_hash_eof_and_written_file_checks": True, "existing_files_overwritten": False,
              "source_directory": str(source), "output_directory": str(output),
              "native_executed": False, "compiler_executed": False, "network_used": False,
              "CPU_seconds": time.process_time() - cpu, "wall_seconds": time.monotonic() - started,
              "limits": {"CPU_seconds": 60, "wall_seconds": 90, "AS_bytes": 512 << 20, "nice": 19},
              "full_PyTorch": False}
    put(output / "INSTALLATION.json", (json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n").encode())
    print(json.dumps(report, sort_keys=True), flush=True)
    signal.alarm(0)


if __name__ == "__main__":
    main()
