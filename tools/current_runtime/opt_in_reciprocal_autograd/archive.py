#!/usr/bin/env python3
"""Retain the complete successful execution and explicitly named failed attempts."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import sys
import tarfile

HERE = Path(__file__).resolve().parent
PART_BYTES = 8 * 1024 * 1024


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("run", "parent", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).absolute(), required=True)
    parser.add_argument("--failure", type=lambda value: Path(value).absolute(), action="append", default=[])
    parser.add_argument("--supplement", type=lambda value: Path(value).absolute(), action="append", default=[])
    args = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    report = json.loads((args.run / "ci.json").read_bytes())
    assert report["status"] == "SCOPED_PASS" and report["two_cold_builds_identical"]
    for path, expected in report["source_inputs"].items():
        assert sha(Path(path).read_bytes()) == expected, ("executed input changed before archive", path)
    sources = {"run": args.run, "parent": args.parent, "executed-extension": HERE,
               "executed-gradient-layout": HERE.parent / "native_gradient_layout"}
    for number, path in enumerate(args.failure):
        sources["failed/" + str(number) + "-" + path.name] = path
    for number, path in enumerate(args.supplement):
        sources["supplement/" + str(number) + "-" + path.name] = path
    files = {}
    for prefix, directory in sources.items():
        for path in sorted(directory.rglob("*")):
            assert not path.is_symlink(), ("symlink is not an evidence member", path)
            if path.is_file():
                name = prefix + "/" + path.relative_to(directory).as_posix()
                assert name not in files
                files[name] = path
    args.output.mkdir(parents=True, exist_ok=False)
    archive = args.output / "evidence.tar.xz"
    members = []
    with tarfile.open(archive, "w:xz", preset=6) as target:
        for name, path in sorted(files.items()):
            raw = path.read_bytes()
            info = tarfile.TarInfo(name)
            info.size, info.mode, info.mtime = len(raw), 0o644, 0
            target.addfile(info, io.BytesIO(raw))
            members.append({"path": name, "bytes": len(raw), "sha256": sha(raw)})
    summary = (args.run / "ci.json").read_bytes()
    (args.output / "summary.json").write_bytes(summary)
    with archive.open("rb") as stream:
        archive_sha = hashlib.file_digest(stream, "sha256").hexdigest()
    manifest = {"schema": "heptatorch.reciprocal-f32-autograd-archive.v1",
                "source_sha256": report["source_sha256"], "native_sha256": report["native_sha256"],
                "native_functions": report["functions"], "archive_sha256": archive_sha,
                "archive_bytes": archive.stat().st_size, "summary_sha256": sha(summary),
                "member_count": len(members), "members": members,
                "failed_attempts": [str(path) for path in args.failure],
                "supplements": [str(path) for path in args.supplement],
                "new_native_execution": False, "full_pytorch_rewrite_complete": False}
    # Keep the compressed stream unchanged while fitting each binary
    # publication into the connector's bounded base64 request envelope.
    if archive.stat().st_size > PART_BYTES:
        parts = []
        with archive.open("rb") as stream:
            while raw := stream.read(PART_BYTES):
                name = "evidence.tar.xz.part%02d" % (len(parts) + 1)
                (args.output / name).write_bytes(raw)
                parts.append({"path": name, "bytes": len(raw), "sha256": sha(raw)})
        manifest["archive_parts"] = parts
        assert sum(part["bytes"] for part in parts) == manifest["archive_bytes"]
        archive.unlink()
    (args.output / "archive.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: manifest[key] for key in ("archive_sha256", "archive_bytes", "member_count")}, sort_keys=True))


if __name__ == "__main__":
    main()
