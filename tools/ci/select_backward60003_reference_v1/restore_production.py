#!/usr/bin/env python3
"""Restore fixed production records as data; never execute restored sources or images."""
import argparse
import base64
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import sys
import tarfile

HERE = Path(__file__).resolve().parent
PACKAGE = "tests/rankn_select_backward60003_v2_reference"


def fact(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "output", "report"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--carrier-lock-sha256", required=True)
    a = p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    root = a.repository.resolve(strict=True)
    raw_lock = (HERE / "production-carriers.json").read_bytes()
    assert hashlib.sha256(raw_lock).hexdigest() == a.carrier_lock_sha256
    lock = json.loads(raw_lock)
    inventory_raw = (root / PACKAGE / "native-evidence-lock.json").read_bytes()
    assert fact(inventory_raw) == lock["native_evidence_lock"]
    inventory = json.loads(inventory_raw)
    archive = bytearray()
    for i, piece in enumerate(lock["pieces"]):
        relative = PurePosixPath(piece["path"])
        assert relative.parts == ("production-carriers", f"part-{i:03d}.b64")
        encoded = (HERE / str(relative)).read_bytes()
        assert fact(encoded) == piece["carrier"]
        raw = base64.b64decode(encoded, validate=True)
        assert fact(raw) == piece["raw"]
        archive.extend(raw)
    assert fact(archive) == lock["archive"]
    expected = {row["path"]: row for row in inventory["files"]}
    assert len(expected) == inventory["file_count"] == 2598
    out = a.output.absolute()
    assert out.parent.resolve(strict=True) == out.parent and not out.exists()
    restored = {}
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:xz") as stream:
        members = stream.getmembers()
        assert len(members) == len(expected) and {m.name for m in members} == set(expected)
        out.mkdir()
        for member in members:
            name = PurePosixPath(member.name)
            assert member.isfile() and not name.is_absolute() and ".." not in name.parts
            assert name.parts[0] in inventory["source_roots"]
            assert all("fault_fixture" not in part for part in name.parts)
            wanted = expected[member.name]
            raw = stream.extractfile(member).read()
            assert fact(raw) == {key: wanted[key] for key in ("bytes", "sha256", "git_blob_sha1")}
            assert member.mode == int(wanted["mode"], 8)
            target = out / str(name)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as output:
                output.write(raw)
                os.fchmod(output.fileno(), member.mode)
            assert target.read_bytes() == raw
            restored[member.name] = fact(raw)
    result = dict(schema="heptatorch.select60003.restored-original-production.v1",
        status="PASS_FIXED_ORIGINAL_BYTES_RESTORED_AS_DATA", archive=lock["archive"],
        carrier_lock=fact(raw_lock), files=len(restored), total_bytes=sum(x["bytes"] for x in restored.values()),
        output=str(out), native_executed=False, Torch_executed=False,
        original_process_rerun=False, new_qualification_claimed=False)
    with a.report.open("x") as output:
        json.dump(result, output, indent=2, sort_keys=True)
        output.write("\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
