#!/usr/bin/env python3
"""Export the complete actual build reports as lossless original bytes."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import stat
import sys
import zlib

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def binary_chunks(member, raw, role):
    """Transmit every original byte as one complete zlib stream, never as parsed numerical results."""
    compressed = zlib.compress(raw, 9)
    decoder = zlib.decompressobj()
    restored = decoder.decompress(compressed, len(raw) + 1)
    if not decoder.eof or decoder.unused_data or decoder.unconsumed_tail:
        raise ValueError("whole original report zlib EOF")
    restored += decoder.flush()
    if restored != raw:
        raise ValueError("whole original report roundtrip")
    encoded = base64.b64encode(compressed).decode("ascii")
    count = (len(encoded) + 16383) // 16384
    return [dict(status="COMPLETE_ORIGINAL_BINARY_ZLIB_CHUNK", original_member=member,
        role=role, complete_identity=identity(raw), compressed_identity=identity(compressed),
        encoding="base64-zlib", chunk_index=index, chunk_count=count, text_offset=offset,
        chunk_text_sha256=identity(encoded[offset:offset + 16384].encode("ascii"))["sha256"],
        complete_zlib_EOF_and_byte_roundtrip=True,
        encoded=encoded[offset:offset + 16384])
        for index, offset in enumerate(range(0, len(encoded), 16384))]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    args = parser.parse_args()
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        raise ValueError("Python -I -S -B with assertions")
    names = ("admission/result.json", "native-pair/result.json", "custody/result.json",
             "native-pair/a/native/build.json", "native-pair/b/native/build.json",
             "toolchain/build.json", "linker32/build.json", "linker16/build.json",
             "admission/source-check.json", "admission/composed/source-admission.json",
             "native-pair/a/source/partition.json", "native-pair/b/source/partition.json",
             "admission/processes/source-check/runner.json", "admission/processes/compose/runner.json",
             "native-pair/processes/a-partition/runner.json", "native-pair/processes/a-native/runner.json",
             "native-pair/processes/b-partition/runner.json", "native-pair/processes/b-native/runner.json")
    for name in names:
        path = args.root / name
        if not path.exists():
            print(json.dumps(dict(status="MISSING_COMPLETE_BUILD_REPORT", original_member=name,
                                  earlier_failure_conclusions_changed=False), sort_keys=True), flush=True)
            continue
        before = path.lstat()
        if not stat.S_ISREG(before.st_mode) or path.resolve(strict=True) != path.absolute():
            raise ValueError("canonical ordinary original build report")
        raw = path.read_bytes()
        after = path.lstat()
        fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
        if any(getattr(before, field) != getattr(after, field) for field in fields):
            raise ValueError("original complete report changed during export")
        for record in binary_chunks(name, raw, "actual-scoped-main-typed-triangle-double-cold-original-report"):
            print(json.dumps(record, sort_keys=True), flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
