#!/usr/bin/env python3
"""Restore the entire original native975 reports and artifact inventories."""
import argparse
import base64
import hashlib
import json
from pathlib import Path, PurePosixPath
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
    need(not args.output.exists(), "fresh output required")
    manifest = json.loads(args.manifest.read_bytes())
    need(manifest["schema"] == "heptatorch.root.native975-complete-report-transports.v1"
         and len(manifest["files"]) == 5, "complete five-report transport inventory")
    restored = {}
    for row in manifest["files"]:
        need(Path(row["name"]).name == row["name"], "single transport filename")
        encoded = (args.manifest.parent / row["name"]).read_bytes()
        need(pin(encoded) == {k: row[k] for k in ("bytes", "sha256")}, "whole transport envelope")
        envelope = json.loads(encoded)
        need(envelope["schema"] == "heptatorch.root.complete-zlib-byte-envelope.v1"
             and envelope["codec"] == "zlib-single-stream"
             and envelope["decoded"] == row["decoded"], "exact original report identity")
        name = envelope["original_relative_path"]
        path = PurePosixPath(name)
        need(not path.is_absolute() and str(path) == name and ".." not in path.parts
             and name == row["original"] and name not in restored, "closed unique relative report path")
        need(0 <= envelope["decoded"]["bytes"] <= 32 * 1024 * 1024, "bounded complete report")
        compressed = base64.b64decode(envelope["data_base64"], validate=True)
        need(base64.b64encode(compressed).decode() == envelope["data_base64"]
             and pin(compressed) == envelope["compressed"], "whole canonical compressed bytes")
        decoder = zlib.decompressobj()
        raw = decoder.decompress(compressed, envelope["decoded"]["bytes"] + 1)
        need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
             and decoder.flush() == b"" and pin(raw) == envelope["decoded"],
             "complete single original stream without trailing or truncated bytes")
        restored[name] = raw
    args.output.mkdir(parents=True)
    for name, raw in restored.items():
        path = args.output / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        need(path.read_bytes() == raw, "whole final report restoration")
    print(json.dumps({"complete_original_files": {k: pin(v) for k, v in restored.items()},
                      "original_JSON_reserialized": False, "captured_code_executed": False}, sort_keys=True))


if __name__ == "__main__":
    main()
