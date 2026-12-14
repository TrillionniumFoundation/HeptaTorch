#!/usr/bin/env python3
"""Retain declared originals in exact hashed, bounded gzip archive parts."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import tarfile


def need(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    spec = json.loads(args.spec.read_text())
    args.output.mkdir(parents=True, exist_ok=False)
    archive = args.output / "records.tar.gz"
    rows, names = [], set()
    with archive.open("xb") as stream, gzip.GzipFile(fileobj=stream, mode="wb", filename="", mtime=0, compresslevel=6) as compressed:
        with tarfile.open(fileobj=compressed, mode="w|", format=tarfile.PAX_FORMAT) as bundle:
            for item in spec["roots"]:
                root = Path(item["source"])
                prefix = PurePosixPath(item["prefix"])
                need(root.exists() and not root.is_symlink(), "one existing original root")
                need(not prefix.is_absolute() and ".." not in prefix.parts and "\\" not in str(prefix), "safe archive prefix")
                originals = sorted(root.rglob("*")) if root.is_dir() else [root]
                for path in originals:
                    need(not path.is_symlink(), "no symlink originals")
                    if path.is_dir():
                        continue
                    need(path.is_file(), "regular original")
                    relative = path.relative_to(root) if root.is_dir() else Path()
                    name = str(prefix / relative.as_posix())
                    need(name not in names, "unique original archive name")
                    names.add(name)
                    before = path.stat()
                    data = path.read_bytes()
                    after = path.stat()
                    need(before.st_size == after.st_size == len(data) and before.st_mtime_ns == after.st_mtime_ns,
                         "original stable while read: " + str(path))
                    row = dict(path=name, bytes=len(data), mode=before.st_mode & 0o777,
                               sha256=hashlib.sha256(data).hexdigest())
                    header = tarfile.TarInfo(name)
                    header.size, header.mode, header.mtime = len(data), row["mode"], 0
                    bundle.addfile(header, io.BytesIO(data))
                    rows.append(row)
    digest = hashlib.sha256()
    parts, offset = [], 0
    with archive.open("rb") as stream:
        while True:
            raw = stream.read(8 * 1024 * 1024 - 128)
            if not raw:
                break
            name = f"records.tar.gz.part-{len(parts):03d}"
            (args.output / name).write_bytes(raw)
            parts.append(dict(name=name, offset=offset, bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()))
            offset += len(raw)
            digest.update(raw)
    manifest = dict(schema="heptatorch.retained-native-records.v2", archive=archive.name,
                    archive_bytes=offset, archive_sha256=digest.hexdigest(), archive_parts=parts,
                    files=rows, files_count=len(rows), total_file_bytes=sum(r["bytes"] for r in rows),
                    full_pytorch_rewrite_complete=False)
    (args.output / "manifest.json").write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n")
    archive.unlink()
    print(json.dumps({k: v for k, v in manifest.items() if k != "files"}, sort_keys=True))


if __name__ == "__main__":
    main()
