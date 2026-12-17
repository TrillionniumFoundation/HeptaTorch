#!/usr/bin/env python3
"""Restore the complete fourth-CI joint JSON from its exact retained gzip."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import zlib


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--compressed", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    compressed = args.compressed.read_bytes()
    if len(compressed) != 3484318 or hashlib.sha256(compressed).hexdigest() != "eadb1021de40a0bb2b71dc43340d4046899a1c5afb1051e01404c954dac61855":
        raise ValueError("complete retained gzip identity mismatch")
    original = gzip.decompress(compressed)
    if len(original) != 46788255 or hashlib.sha256(original).hexdigest() != "b5b13ac87143953a5d81c8ee66e9d9901e750e34f380323989f8df8a98054daf" or format(zlib.crc32(original) & 0xFFFFFFFF, "08x") != "76202605":
        raise ValueError("complete original JSON identity mismatch")
    value = json.loads(original)
    if value["status"] != "PASS_INDEPENDENT_DEFAULT2350_FRESH_PRIVATE_ORIGINAL131_AND_COMPLETE_PURE_CI" or value["counts"]["cases"] != 131 or value["complete_bound_files"] != len(value["inputs"]) or len(value["inputs"]) != len(value["physical_inputs"]) or len(value["inputs"]) != 70879:
        raise ValueError("whole original joint report shape mismatch")
    with args.output.open("xb") as stream:
        stream.write(original)
    if args.output.read_bytes() != original:
        raise ValueError("complete restored bytes mismatch")
    print(json.dumps({"status": "PASS_COMPLETE_ORIGINAL_JOINT_JSON_RESTORED", "path": str(args.output), "bytes": len(original), "sha256": hashlib.sha256(original).hexdigest(), "original_bound_files_locally_reread": False}, sort_keys=True))


if __name__ == "__main__":
    main()
