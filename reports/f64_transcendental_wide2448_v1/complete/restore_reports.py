#!/usr/bin/env python3
"""Recover all five exact original reports from the retained textual gzip envelopes."""
import argparse
import base64
import gzip
import hashlib
import json
from pathlib import Path


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--input-directory", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source = args.input_directory.resolve(strict=True)
    index = json.loads((source / "report-index.json").read_bytes())
    expected_names = {"native", "pure", "actual_reference", "reference", "preflight"}
    if len(index["files"]) != 5 or {row["name"] for row in index["files"]} != expected_names:
        raise ValueError("complete five-report inventory required")
    recovered = []
    for row in index["files"]:
        if row["filename"] != row["name"] + ".json.gz.base64":
            raise ValueError("invalid original report envelope name")
        encoded = (source / row["filename"]).read_bytes()
        if len(encoded) != row["bytes"] or digest(encoded) != row["sha256"] or not encoded.endswith(b"\n"):
            raise ValueError("complete textual envelope identity mismatch")
        compressed = base64.b64decode(encoded[:-1], validate=True)
        if len(compressed) != row["compressed_bytes"] or digest(compressed) != row["compressed_sha256"]:
            raise ValueError("complete original gzip identity mismatch")
        raw = gzip.decompress(compressed)
        if len(raw) != row["original_bytes"] or digest(raw) != row["original_sha256"]:
            raise ValueError("complete original JSON identity mismatch")
        value = json.loads(raw)
        recovered.append((row["name"], raw, value.get("status")))
    args.output.mkdir(parents=True, exist_ok=False)
    result = []
    for name, raw, status in recovered:
        path = args.output / (name + ".json")
        with path.open("xb") as stream:
            stream.write(raw)
        if path.read_bytes() != raw:
            raise ValueError("restored bytes changed")
        result.append({"name": name, "path": str(path), "bytes": len(raw), "sha256": digest(raw), "original_status": status})
    print(json.dumps({"status": "PASS_FIVE_COMPLETE_ORIGINAL_REPORTS_RESTORED", "files": result, "native_executed": False, "Torch_executed": False}, sort_keys=True))


if __name__ == "__main__":
    main()
