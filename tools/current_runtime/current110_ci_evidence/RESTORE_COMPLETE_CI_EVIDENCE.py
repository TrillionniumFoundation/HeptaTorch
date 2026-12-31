#!/usr/bin/env python3
"""Restore complete archived CI outputs without running their contents."""
import argparse
import base64
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import stat
import zipfile


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def member(name):
    path = PurePosixPath(name)
    need(str(path) == name and not path.is_absolute() and ".." not in path.parts
         and all(part not in ("", ".") for part in path.parts), "canonical relative member")
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    manifest_path = args.manifest.resolve(strict=True)
    manifest = json.loads(manifest_path.read_bytes())
    need(manifest["schema"] == "heptatorch.complete-original-output-archive.v1", "complete archive schema")
    output = args.output.absolute()
    need(not output.exists() and not output.is_symlink()
         and output.parent.resolve(strict=True) == output.parent, "fresh physical output directory")
    need(manifest_path.parent != output and output not in manifest_path.parents,
         "output distinct from evidence source")
    parts, offset = [], 0
    for row in manifest["chunks"]:
        name = member(row["name"])
        need(len(name.parts) == 1 and row["offset"] == offset, "ordered complete chunk")
        encoded = manifest_path.parent.joinpath(*name.parts).read_bytes()
        need(pin(encoded) == row["encoded"] and encoded.endswith(b"\n")
             and encoded.count(b"\n") == 1, "entire encoded chunk bytes")
        raw = base64.b64decode(encoded[:-1], validate=True)
        need(pin(raw) == row["decoded"], "entire decoded chunk bytes")
        offset += len(raw)
        need(offset <= 134217728, "bounded complete archive")
        parts.append(raw)
    packed = b"".join(parts)
    need(pin(packed) == manifest["archive"], "whole original output archive")
    rows = manifest["members"]
    need(len(rows) == manifest["member_count"] <= 32768
         and len({row["name"] for row in rows}) == len(rows), "whole unique member inventory")
    need(sum(row["bytes"] for row in rows) <= 536870912, "bounded whole decoded inventory")
    output.mkdir(mode=0o700)
    with zipfile.ZipFile(io.BytesIO(packed)) as archive:
        need(archive.namelist() == [row["name"] for row in rows], "exact ordered archive inventory")
        for row, info in zip(rows, archive.infolist()):
            path = member(row["name"])
            need(stat.S_ISREG(info.external_attr >> 16) and info.file_size == row["bytes"]
                 and 0 <= info.file_size <= 67108864, "bounded regular original member")
            raw = archive.read(info)
            need(pin(raw) == {key: row[key] for key in ("bytes", "sha256")}, "whole member CRC and SHA256")
            destination = output.joinpath(*path.parts)
            destination.parent.mkdir(parents=True, exist_ok=True)
            with destination.open("xb") as stream:
                stream.write(raw)
            need(destination.read_bytes() == raw, "complete restored byte readback")
    print(json.dumps({"status": "PASS_COMPLETE_ARCHIVED_OUTPUT_RESTORE", "run_id": manifest["run_id"],
                      "files": len(rows), "bytes": sum(row["bytes"] for row in rows),
                      "output": str(output), "original_JSON_reserialized": False,
                      "archived_code_executed": False, "new_runtime_qualification": None}, sort_keys=True))


if __name__ == "__main__":
    main()
