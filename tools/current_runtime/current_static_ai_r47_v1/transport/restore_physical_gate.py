"""Restore and verify the original physical-gate zlib from complete Git parts."""
import base64
import hashlib
import json
import os
import sys
import zlib
from pathlib import Path

INDEX_PIN = {"bytes":6807,"sha256":"c6701f1055946f5b6d9f8319c156b7b27e60355dcd21b529a1437667b056814c"}
COMPRESSED = {"bytes":9862257,"sha256":"ddc87c50cdd3a557185684c8e6376657907cec4ac42b467c92df097849d971f4"}
DECODED = {"bytes":56277536,"sha256":"655d1250f202416bb208ad7786672c95a2035992f2afc0330c467134b3362a77"}

def pin(data):
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}

def require(value, message):
    if not value:
        raise ValueError(message)

def main():
    require(len(sys.argv) == 2, "usage: restore_physical_gate.py NEW_OUTPUT.zlib")
    root = Path(__file__).resolve().parents[1]
    directory = root / "actual_v2/complete-static/COMPLETE_CURRENT_PHYSICAL_GATE.json.zlib.parts"
    raw_index = (directory / "INDEX.json").read_bytes()
    require(pin(raw_index) == INDEX_PIN, "complete pinned index")
    index = json.loads(raw_index)
    require(index["schema"] == "r47.complete-original-physical-gate-git-parts.v1"
            and index["part_count"] == len(index["parts"]) == 15
            and index["compressed"] == COMPRESSED and index["decoded"] == DECODED,
            "complete original payload identities")
    chunks = []
    offset = 0
    for number, row in enumerate(index["parts"]):
        require(row["index"] == number and row["offset"] == offset
                and row["file"] == f"part-{number:04d}.b64", "ordered bounded part")
        text = (directory / row["file"]).read_bytes()
        require(pin(text) == row["encoded"], "whole encoded part")
        require(text.endswith(b"\n") and b"\n" not in text[:-1] and b"\r" not in text,
                "one canonical base64 line")
        data = base64.b64decode(text[:-1], validate=True)
        require(pin(data) == row["raw"], "whole decoded part")
        chunks.append(data)
        offset += len(data)
    payload = b"".join(chunks)
    require(pin(payload) == COMPRESSED and offset == COMPRESSED["bytes"], "whole original zlib")
    decoder = zlib.decompressobj()
    decoded = decoder.decompress(payload, DECODED["bytes"] + 1)
    require(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,
            "one complete bounded zlib stream")
    decoded += decoder.flush()
    require(pin(decoded) == DECODED, "complete original decoded bytes")
    decoded.decode("utf-8")
    output = Path(sys.argv[1])
    with output.open("xb") as stream:
        stream.write(payload)
        stream.flush()
        os.fsync(stream.fileno())
    require(pin(output.read_bytes()) == COMPRESSED, "whole restored output")
    print(json.dumps({"status": "PASS_COMPLETE_PHYSICAL_ARTIFACT_RESTORATION",
                      "output": str(output), "parts": 15,
                      "compressed": COMPRESSED, "decoded": DECODED,
                      "SOURCE_executed": False, "full_SOURCE_admission": None},
                     sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
