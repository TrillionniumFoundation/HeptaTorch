#!/usr/bin/env python3
"""Emit complete stopped scheduler SOURCE files under a fixed 2MiB console budget."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import stat
import sys

LIMIT = 2097152
CHUNK = 24576

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def line(kind, value):
    return ("BASH_SCHEDULER-SOURCE-" + kind + " " +
            json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--scope", required=True)
    args = parser.parse_args()
    root = Path(args.scope).absolute()
    if root.resolve(strict=True) != root or not root.is_dir():
        raise ValueError("canonical stopped SOURCE root")
    used = 0
    for path in sorted(root.rglob("*")):
        before = path.lstat()
        if stat.S_ISDIR(before.st_mode):
            continue
        if not stat.S_ISREG(before.st_mode) or path.resolve(strict=True) != path:
            raise ValueError("regular complete stopped SOURCE file required")
        raw = path.read_bytes()
        after = path.lstat()
        if (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns) != (
            after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns):
            raise ValueError("stopped SOURCE file changed during complete read")
        role = path.relative_to(root).as_posix().replace("/", "--")
        parts = [raw[n:n+CHUNK] for n in range(0, len(raw), CHUNK)] or [b""]
        packet = line("COMPLETE", dict(role=role, identity=identity(raw), parts=len(parts)))
        for index, part in enumerate(parts):
            packet += line("PART", dict(role=role, index=index, bytes=len(part),
                                       sha256=hashlib.sha256(part).hexdigest(),
                                       base64=base64.b64encode(part).decode("ascii")))
        if used + len(packet) > LIMIT:
            raise ValueError("complete bounded SOURCE output exceeds 2MiB; full original files remain in artifact")
        sys.stdout.buffer.write(packet)
        used += len(packet)
    sys.stdout.buffer.flush()

if __name__ == "__main__":
    main()
