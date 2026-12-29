#!/usr/bin/env python3
"""Reassemble the exact complete successor archive from its committed byte parts."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def need(value, message):
    if not value:
        raise ValueError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--parts", type=Path,
                        default=Path(__file__).resolve().parent / "evidence/successor")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    directory, output = args.parts.resolve(strict=True), args.output.absolute()
    manifest = json.loads((directory / "ARCHIVE_PARTS.json").read_bytes())
    need(manifest["schema"] == "heptatorch.exact-archive-parts.v1"
         and manifest["every_original_byte_preserved"] is True, "complete original archive-parts manifest")
    need(not output.exists() and not output.is_symlink(), "fresh restored archive path required")
    pieces, offset, names = [], 0, set()
    for part in manifest["parts"]:
        name = PurePosixPath(part["name"])
        need(len(name.parts) == 1 and not name.is_absolute() and ".." not in name.parts
             and str(name) == part["name"] and part["name"] not in names, "unique ordinary part name")
        path = directory / part["name"]
        need(path.is_file() and not path.is_symlink(), "regular archive part")
        raw = path.read_bytes()
        need(part["offset"] == offset and pin(raw) == {key: part[key] for key in ("bytes", "sha256")},
             "exact part bytes and contiguous position")
        pieces.append(raw)
        offset += len(raw)
        names.add(part["name"])
    restored = b"".join(pieces)
    expected = {key: manifest["archive"][key] for key in ("bytes", "sha256")}
    need(pin(restored) == expected, "complete original archive identity")
    with output.open("xb") as stream:
        stream.write(restored)
    need(pin(output.read_bytes()) == expected, "complete restored archive readback")
    print(json.dumps({"status": "PASS_EXACT_ARCHIVE_RESTORATION", "archive": expected,
                      "parts": len(pieces), "output": str(output)}, sort_keys=True))


if __name__ == "__main__":
    main()
