#!/usr/bin/env python3
"""Verify every published scalar1893 archive part and complete original member."""
import hashlib
import io
import json
import lzma
from pathlib import Path, PurePosixPath
import tarfile


def main():
    root = Path(__file__).resolve().parent
    index = json.loads((root / "archive-index.json").read_bytes())
    parts = []
    for record in index["parts"]:
        name = record["path"]
        if Path(name).name != name:
            raise ValueError("ordinary part filename required")
        data = (root / name).read_bytes()
        if len(data) != record["bytes"] or hashlib.sha256(data).hexdigest() != record["sha256"]:
            raise ValueError("complete archive part mismatch: " + name)
        parts.append(data)
    archive = b"".join(parts)
    if len(archive) != index["archive"]["bytes"] or hashlib.sha256(archive).hexdigest() != index["archive"]["sha256"]:
        raise ValueError("complete archive mismatch")
    manifest_raw = lzma.decompress((root / index["manifest"]["path"]).read_bytes())
    if len(manifest_raw) != index["manifest"]["uncompressed_bytes"] or hashlib.sha256(manifest_raw).hexdigest() != index["manifest"]["uncompressed_sha256"]:
        raise ValueError("complete external manifest mismatch")
    manifest = json.loads(manifest_raw)
    files = manifest["files"]
    if len(files) != index["originals"] or sum(x["bytes"] for x in files.values()) != index["original_bytes"]:
        raise ValueError("complete original population mismatch")
    seen = set()
    with lzma.open(io.BytesIO(archive), "rb") as compressed:
        with tarfile.open(fileobj=compressed, mode="r|") as tar:
            for member in tar:
                path = PurePosixPath(member.name)
                if not member.isfile() or member.name in seen or path.is_absolute() or ".." in path.parts:
                    raise ValueError("unique ordinary relative original required")
                seen.add(member.name)
                stream = tar.extractfile(member)
                if member.name == "MANIFEST.json":
                    if stream.read() != manifest_raw:
                        raise ValueError("complete embedded manifest mismatch")
                    continue
                expected = files[member.name]
                digest = hashlib.sha256()
                size = 0
                for block in iter(lambda: stream.read(1 << 20), b""):
                    digest.update(block)
                    size += len(block)
                if dict(bytes=size, sha256=digest.hexdigest(), mode=member.mode) != expected:
                    raise ValueError("complete original member mismatch: " + member.name)
    if seen != set(files) | {"MANIFEST.json"} or len(seen) != index["archive_members"]:
        raise ValueError("complete member census mismatch")
    print(json.dumps(dict(status="PASS_ALL_PUBLISHED_ORIGINAL_BYTES_MODES_AND_CENSUS",
        originals=len(files), original_bytes=index["original_bytes"], archive_sha256=index["archive"]["sha256"],
        native_execution_repeated=False, full_pytorch_rewrite_complete=False), sort_keys=True))


if __name__ == "__main__":
    main()
