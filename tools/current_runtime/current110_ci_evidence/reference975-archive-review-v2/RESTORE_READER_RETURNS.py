#!/usr/bin/env python3
"""Restore both complete original Python-reader returns; execute no captured code."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import zlib


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh output directory required")
    manifest = json.loads(args.manifest.read_bytes())
    need(manifest["schema"] == "heptatorch.root.complete975-reader-return-archive.v1"
         and set(manifest["roles"]) == {"original731", "additional244"}, "both complete reader roles")
    complete = {}
    for role, item in manifest["roles"].items():
        need(0 < item["raw"]["bytes"] <= 12 * 1024 * 1024, "bounded full return")
        parts = []
        for index, row in enumerate(item["chunks"]):
            name = role + ".json.zlib.base64." + str(index).zfill(3)
            need(row["name"] == name, "closed ordered chunk name")
            encoded = (args.manifest.parent / name).read_bytes()
            need(pin(encoded) == row["encoded"] and encoded.endswith(b"\n"), "whole encoded chunk")
            decoded = base64.b64decode(encoded[:-1], validate=True)
            need(pin(decoded) == row["decoded"] and base64.b64encode(decoded) + b"\n" == encoded,
                 "whole canonical decoded chunk")
            parts.append(decoded)
        compressed = b"".join(parts)
        need(pin(compressed) == item["compressed"], "whole original zlib stream")
        decoder = zlib.decompressobj()
        raw = decoder.decompress(compressed, item["raw"]["bytes"] + 1)
        need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
             and decoder.flush() == b"" and pin(raw) == item["raw"],
             "one complete reader return without truncation or trailing stream")
        complete[role] = raw
    args.output.mkdir(parents=True)
    for role, raw in complete.items():
        (args.output / (role + ".complete-reader-result.json")).write_bytes(raw)
    print(json.dumps({"roles": {k: pin(v) for k, v in complete.items()}, "captured_code_executed": False}, sort_keys=True))


if __name__ == "__main__":
    main()
