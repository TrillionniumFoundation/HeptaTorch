#!/usr/bin/env python3
"""Create bounded base64 transport blocks without changing archive bytes."""
from __future__ import annotations
import argparse
import base64
import hashlib
import json
from pathlib import Path

RAW_BLOCK = 49152
PUBLISH_PART = 6 * 1024 * 1024

def sha(data):
    return hashlib.sha256(data).hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    directory = args.directory.resolve()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    index_path = directory / "archive.json"
    index_data = index_path.read_bytes()
    index = json.loads(index_data)
    whole, offset, ordinal = hashlib.sha256(), 0, 0
    rows, parts = [], []
    for part_number, part in enumerate(index["parts"]):
        source = directory / part["path"]
        assert source.is_file() and not source.is_symlink()
        assert source.stat().st_size == part["bytes"]
        assert 0 < part["bytes"] <= PUBLISH_PART
        if part_number < len(index["parts"]) - 1:
            assert part["bytes"] == PUBLISH_PART
        part_hash = hashlib.sha256()
        git_hash = hashlib.sha1(b"blob " + str(part["bytes"]).encode("ascii") + b"\0")
        start, part_offset, amount = ordinal, offset, 0
        with source.open("rb") as stream:
            while raw := stream.read(RAW_BLOCK):
                encoded = base64.b64encode(raw)
                name = f"chunk-{ordinal:06d}.b64"
                with (output / name).open("xb") as destination:
                    destination.write(encoded)
                reread = (output / name).read_bytes()
                assert reread == encoded and base64.b64decode(reread, validate=True) == raw
                rows.append({
                    "index": ordinal, "path": name, "offset": offset,
                    "raw_size": len(raw), "sha256": sha(raw),
                    "b64_size": len(encoded), "b64_sha256": sha(encoded),
                })
                whole.update(raw); part_hash.update(raw); git_hash.update(raw)
                offset += len(raw); amount += len(raw); ordinal += 1
        assert amount == part["bytes"] and part_hash.hexdigest() == part["sha256"]
        parts.append({
            "index": part_number, "path": part["path"], "offset": part_offset,
            "raw_size": amount, "sha256": part_hash.hexdigest(),
            "git_blob_sha1": git_hash.hexdigest(),
            "first_chunk": start, "chunk_count": ordinal - start,
        })
    assert offset == index["compressed_bytes"] and whole.hexdigest() == index["archive_sha256"]
    manifest = {
        "schema": "heptatorch-bounded-base64-archive-transport-v1",
        "encoding": "base64, ASCII bytes, no line breaks",
        "archive_sha256": whole.hexdigest(), "archive_size": offset,
        "archive_index_sha256": sha(index_data),
        "raw_block_bytes": RAW_BLOCK, "maximum_base64_block_bytes": 65536,
        "recommended_blocks_per_read": 3,
        "maximum_three_block_payload_bytes": 196608,
        "read_tool_limit_includes_metadata": True,
        "publish_part_bytes": PUBLISH_PART, "blocks_per_full_publish_part": 128,
        "chunks": rows, "publish_parts": parts,
        "original_archive_bytes_unchanged": True,
        "every_written_block_read_back_and_decoded": True,
    }
    payload = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    with (output / "manifest.json").open("xb") as destination:
        destination.write(payload)
    # The full external file manifest is required by the offline verifier.
    # Publish it as one Git blob, with the same bounded transport interface.
    file_source = directory / "manifest.json"
    assert file_source.is_file() and not file_source.is_symlink()
    file_size = file_source.stat().st_size
    assert 0 < file_size <= PUBLISH_PART
    file_output = output / "manifest-json"
    file_output.mkdir(exist_ok=False)
    file_hash = hashlib.sha256()
    file_git = hashlib.sha1(b"blob " + str(file_size).encode("ascii") + b"\0")
    file_rows, file_offset = [], 0
    with file_source.open("rb") as source:
        while raw := source.read(RAW_BLOCK):
            encoded = base64.b64encode(raw)
            ordinal = len(file_rows)
            name = f"chunk-{ordinal:06d}.b64"
            with (file_output / name).open("xb") as destination:
                destination.write(encoded)
            reread = (file_output / name).read_bytes()
            assert reread == encoded and base64.b64decode(reread, validate=True) == raw
            file_rows.append({"index": ordinal, "path": name, "offset": file_offset,
                              "raw_size": len(raw), "sha256": sha(raw),
                              "b64_size": len(encoded), "b64_sha256": sha(encoded)})
            file_hash.update(raw); file_git.update(raw); file_offset += len(raw)
    assert file_offset == file_size
    file_digest = file_hash.hexdigest()
    file_part = {"index": 0, "path": "manifest.json", "offset": 0, "raw_size": file_size,
                 "sha256": file_digest, "git_blob_sha1": file_git.hexdigest(),
                 "first_chunk": 0, "chunk_count": len(file_rows)}
    file_manifest = {**manifest, "source_kind": "external-file-manifest",
                     "source_file": "manifest.json", "archive_sha256": file_digest,
                     "archive_size": file_size, "chunks": file_rows, "publish_parts": [file_part]}
    file_payload = (json.dumps(file_manifest, indent=2, sort_keys=True) + "\n").encode()
    with (file_output / "manifest.json").open("xb") as destination:
        destination.write(file_payload)
    print(json.dumps({
        "status": "PASS", "output": str(output),
        "archive_sha256": whole.hexdigest(), "archive_size": offset,
        "chunks": len(rows), "publish_parts": parts,
        "manifest_sha256": sha(payload),
        "external_manifest_transport": {"output": str(file_output), "sha256": file_digest,
            "bytes": file_size, "chunks": len(file_rows), "git_blob_sha1": file_git.hexdigest(),
            "transport_manifest_sha256": sha(file_payload)},
    }, sort_keys=True), flush=True)

if __name__ == "__main__":
    main()
