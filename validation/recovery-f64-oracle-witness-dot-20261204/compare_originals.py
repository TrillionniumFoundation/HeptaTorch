#!/usr/bin/env python3
"""Compare the original #132 failing and #134 passing F64 recovery ZIPs."""
import argparse
import hashlib
from pathlib import Path
import struct
import sys
import zipfile


def sha(data):
    return hashlib.sha256(data).hexdigest()


def archive(path, expected):
    with path.open("rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == expected
    archive = zipfile.ZipFile(path)
    assert archive.testzip() is None
    return archive


def frames(data, magic):
    offset = 0
    while offset < len(data):
        actual, size = struct.unpack_from("<8sQ", data, offset)
        assert actual == magic and 32 <= size <= 1 << 20
        end = offset + 16 + size
        assert end <= len(data)
        yield data[offset + 16:end]
        offset = end
    assert offset == len(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("failed_zip", type=Path)
    parser.add_argument("passed_zip", type=Path)
    args = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    root = "heptatorch-recovery-f64-strided/rounding/"
    qualifier = root + "execution/qualification/"
    with archive(args.failed_zip, "a4926dfc48dd75b9d636ec8f549dd320e8224050e49ffbf865c87cb47382a779") as failed, archive(
        args.passed_zip, "7b066d32d543e3d67ec13e3cfb68c9e4d0a3a1b43f7f873bff1b429e87cf6132"
    ) as passed:
        for suffix in ("cold-a/native/heptatorch", "cold-b/native/heptatorch",
                       "cold-a/aggregate.hepta", "cold-b/aggregate.hepta",
                       "execution/qualification/oracle/oracle-inputs/build/pytorch-install.json"):
            original = failed.read(root + suffix)
            assert original == passed.read(root + suffix), suffix
            print(suffix, sha(original))
        matched = {}
        for name, magic in (("requests", b"HTOWNR01"), ("responses", b"HTOWNS01")):
            path = qualifier + f"strided/{name}.frames.bin"
            prefix = list(frames(failed.read(path), magic))
            complete = list(frames(passed.read(path), magic))
            assert len(prefix) == 117 and len(complete) == 4323
            assert prefix == complete[:len(prefix)]
            matched[name] = prefix
        req = matched["requests"]
        # One-based frames 111, 112, 115, 117: create, view, trunc, read.
        assert [struct.unpack_from("<Q", req[i - 1], 32)[0] for i in (111, 112, 115, 117)] == [97, 111, 3, 98]
        assert struct.unpack_from("<Q", req[114], 40)[0] == 19
        expected_path = qualifier + "oracle-words/004-trunc.logical.bin"
        assert expected_path not in failed.namelist()
        expected = passed.read(expected_path)
        assert len(expected) == 24 * 8 and matched["responses"][-1][-len(expected):] == expected
        print("117 exact native request/response pairs; passed oracle matches failed-run native: 24 words", sha(expected))
        print("The failed run's own oracle words were not retained.")


if __name__ == "__main__":
    main()
