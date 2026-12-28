#!/usr/bin/env python3
"""Archive complete named evidence trees and verify every member by readback."""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import tarfile


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--tree", nargs=2, action="append", required=True, metavar=("LABEL", "PATH"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    index = output.with_suffix(output.suffix + ".index.json")
    if output.exists() or index.exists():
        raise ValueError("fresh archive and index required")
    files, roots = {}, {}
    for label, supplied in args.tree:
        if not label or PurePosixPath(label).parts != (label,) or label in (".", "..") or label in roots:
            raise ValueError("unique plain labels required")
        root = Path(supplied).absolute()
        if not root.is_dir() or any(p.is_symlink() for p in (root, *root.parents)):
            raise ValueError("regular evidence directory required")
        roots[label] = str(root)
        for path in sorted(root.rglob("*")):
            if path.is_symlink() or not (path.is_file() or path.is_dir()):
                raise ValueError("ordinary evidence files required: " + str(path))
            if path.is_file():
                name = label + "/" + path.relative_to(root).as_posix()
                files[name] = (path, identity(path.read_bytes()))
    if not files:
        raise ValueError("empty evidence")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(output, "x:xz", format=tarfile.PAX_FORMAT) as archive:
        for name, (path, expected) in sorted(files.items()):
            raw = path.read_bytes()
            if identity(raw) != expected:
                raise ValueError("evidence changed during archive: " + name)
            entry = tarfile.TarInfo(name)
            entry.size, entry.mode, entry.mtime = len(raw), 0o644, 0
            archive.addfile(entry, io.BytesIO(raw))
    observed = {}
    with tarfile.open(output, "r:xz") as archive:
        for entry in archive:
            if entry.name in observed or entry.name not in files or not entry.isfile():
                raise ValueError("unexpected archive entry")
            with archive.extractfile(entry) as stream:
                actual = identity(stream.read())
            if actual != files[entry.name][1]:
                raise ValueError("archive member mismatch: " + entry.name)
            observed[entry.name] = actual
    if set(observed) != set(files):
        raise ValueError("incomplete archive")
    for name, (path, expected) in files.items():
        if identity(path.read_bytes()) != expected:
            raise ValueError("original evidence changed: " + name)
    report = {"schema": "heptatorch.complete-evidence-archive.v1", "status": "PASS_FULL_READBACK",
              "roots": roots, "archive": {"name": output.name, **identity(output.read_bytes())},
              "files": observed, "file_count": len(observed),
              "uncompressed_bytes": sum(row["bytes"] for row in observed.values()),
              "native_execution": False}
    index.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "archive", "file_count", "uncompressed_bytes")}))


if __name__ == "__main__":
    main()
