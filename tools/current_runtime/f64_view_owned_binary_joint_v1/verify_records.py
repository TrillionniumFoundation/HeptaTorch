#!/usr/bin/env python3
"""Verify each embedded byte payload in a compact cold-build record archive."""
import argparse
import base64
import gzip
import hashlib
import json
from pathlib import Path, PurePosixPath

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--output", type=Path, help="optional absent extraction directory")
    args = parser.parse_args()
    packed = args.archive.read_bytes()
    value = json.loads(gzip.decompress(packed))
    files = value["files"]
    if not isinstance(files, dict):
        raise ValueError("record files must be a map")
    decoded = {}
    for name, row in files.items():
        path = PurePosixPath(name)
        if path.is_absolute() or ".." in path.parts or not name:
            raise ValueError("unsafe record path: " + name)
        raw = base64.b64decode(row["data_base64"], validate=True)
        if len(raw) != row["bytes"] or hashlib.sha256(raw).hexdigest() != row["sha256"]:
            raise ValueError("record payload differs: " + name)
        decoded[name] = raw
    if args.output is not None:
        if args.output.exists() or args.output.is_symlink():
            raise ValueError("extraction directory must be absent")
        args.output.mkdir(parents=True)
        for name, raw in decoded.items():
            path = args.output / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
    print(json.dumps({"schema": "heptatorch.embedded-record-verification.v1",
                      "status": "PASS_EMBEDDED_RECORD_BYTES",
                      "archive_sha256": hashlib.sha256(packed).hexdigest(),
                      "files": len(decoded), "bytes": sum(map(len, decoded.values())),
                      "native_executed": False}, sort_keys=True))

if __name__ == "__main__":
    main()
