#!/usr/bin/env python3
"""Lossless whole-Owner evidence packaging with shared64 KiB byte blocks.

Metadata and framed traffic are copied byte-for-byte. Complete uncompressed
Owner contents retain their original SHA256. Original gzip-stream hashes are
also recorded; they are container identities, not the physical observation.
"""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import shutil

SIZE = 65536


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pack(source, output):
    if output.exists():raise ValueError("fresh block package required")
    output.mkdir(parents=True)
    blocks = output / "owner-blocks"; blocks.mkdir()
    unique, owner_count, logical, compressed_original = set(), 0, 0, 0
    files = sorted(p for p in source.rglob("*") if p.is_file())
    metadata = []
    with gzip.open(output / "owner-blocks.jsonl.gz", "wt", encoding="utf-8") as index:
        for path in files:
            relative = path.relative_to(source)
            if path.is_symlink():raise ValueError("regular evidence files required")
            raw = path.read_bytes()
            if relative.parent.name == "owners" and path.name.endswith(".bin.gz"):
                body = gzip.decompress(raw)
                digest = sha(body)
                if path.name != digest + ".bin.gz":raise ValueError("original Owner content identity")
                pieces = []
                for start in range(0, len(body), SIZE):
                    chunk = body[start:start + SIZE]; key = sha(chunk); pieces.append(key)
                    if key not in unique:
                        target = blocks / (key + ".gz")
                        target.write_bytes(gzip.compress(chunk, compresslevel=6, mtime=0))
                        unique.add(key)
                index.write(json.dumps(dict(path=str(relative), bytes=len(body), sha256=digest, blocks=pieces,
                                            original_gzip_sha256=sha(raw), original_gzip_bytes=len(raw)),
                                       sort_keys=True, separators=(",", ":")) + "\n")
                owner_count += 1; logical += len(body); compressed_original += len(raw)
                if owner_count % 500 == 0:print(json.dumps(dict(owners_packed=owner_count, unique_blocks=len(unique))), flush=True)
            else:
                target = output / relative; target.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(path, target)
                metadata.append(dict(path=str(relative), bytes=len(raw), sha256=sha(raw)))
    report = dict(schema="heptatorch.lossless-owner-blocks.v1", status="PASS_LOSSLESS_OWNER_BLOCK_PACKAGING",
                  block_bytes=SIZE, unique_blocks=len(unique), unique_owner_files=owner_count,
                  complete_owner_file_bytes=logical, original_gzip_bytes=compressed_original,
                  original_gzip_representation_retained=False, raw_owner_byte_exact=True,
                  metadata_files=metadata, index_sha256=sha((output / "owner-blocks.jsonl.gz").read_bytes()),
                  native_executed=False, full_pytorch_rewrite_complete=False)
    report["stored_block_bytes"] = sum(p.stat().st_size for p in blocks.iterdir())
    (output / "owner-block-package.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = pack(args.source, args.output)
    print(json.dumps({k: v for k, v in report.items() if k != "metadata_files"}, sort_keys=True))


if __name__ == "__main__":main()
